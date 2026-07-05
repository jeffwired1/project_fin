"""
honeywell_t9.py

Minimal Honeywell T9 / Honeywell Home v2 API client.

You need:
- API key (client_id)
- Client secret
- Redirect URL
- One-time manual step to get the initial authorization code from:
  https://api.honeywellhome.com/oauth2/authorize?client_id=...&response_type=code&redirect_uri=...

Then exchange that code for tokens using HoneywellT9.exchange_code_for_tokens().
Store tokens (e.g., in a JSON file) and reuse them.
"""

import json
import time
from typing import Any, Dict, List, Optional

import requests


class HoneywellT9:
    BASE_URL = "https://api.honeywellhome.com"

    def __init__(
        self,
        api_key: str,
        client_secret: str,
        redirect_uri: str,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
        token_store_path: Optional[str] = None,
    ):
        self.api_key = api_key
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_store_path = token_store_path
        self._token_expires_at: Optional[float] = None

        if self.token_store_path and (self.access_token is None or self.refresh_token is None):
            self._load_tokens_from_file()

    # ------------------------------------------------------------------
    # Token handling
    # ------------------------------------------------------------------

    def _save_tokens_to_file(self) -> None:
        if not self.token_store_path:
            return
        data = {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "token_expires_at": self._token_expires_at,
        }
        with open(self.token_store_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _load_tokens_from_file(self) -> None:
        try:
            with open(self.token_store_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            self._token_expires_at = data.get("token_expires_at")
        except FileNotFoundError:
            pass

    def exchange_code_for_tokens(self, auth_code: str) -> None:
        """
        Call once after user authorizes your app and you receive ?code=... at your redirect URI.
        """
        url = f"{self.BASE_URL}/oauth2/token"
        resp = requests.post(
            url,
            data={
                "grant_type": "authorization_code",
                "code": auth_code,
                "client_id": self.api_key,
                "client_secret": self.client_secret,
                "redirect_uri": self.redirect_uri,
            },
        )
        resp.raise_for_status()
        tokens = resp.json()
        self.access_token = tokens["access_token"]
        self.refresh_token = tokens["refresh_token"]
        # expires_in is seconds from now
        self._token_expires_at = time.time() + tokens.get("expires_in", 3600)
        self._save_tokens_to_file()

    def refresh_access_token(self) -> None:
        """
        Refresh access token using refresh_token.
        """
        if not self.refresh_token:
            raise RuntimeError("No refresh_token available. You must exchange an auth code first.")

        url = f"{self.BASE_URL}/oauth2/token"
        resp = requests.post(
            url,
            data={
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token,
                "client_id": self.api_key,
                "client_secret": self.client_secret,
            },
        )
        resp.raise_for_status()
        tokens = resp.json()
        self.access_token = tokens["access_token"]
        self.refresh_token = tokens.get("refresh_token", self.refresh_token)
        self._token_expires_at = time.time() + tokens.get("expires_in", 3600)
        self._save_tokens_to_file()

    def _ensure_token_valid(self) -> None:
        if not self.access_token:
            raise RuntimeError("No access_token set. Call exchange_code_for_tokens() first.")
        if self._token_expires_at is None or time.time() > self._token_expires_at - 60:
            self.refresh_access_token()

    # ------------------------------------------------------------------
    # Low-level request helpers
    # ------------------------------------------------------------------

    def _headers(self) -> Dict[str, str]:
        self._ensure_token_valid()
        return {
            "Authorization": f"Bearer {self.access_token}",
            "apikey": self.api_key,
            "Content-Type": "application/json",
        }

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.BASE_URL}{path}"
        resp = requests.get(url, headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, payload: Dict[str, Any]) -> Any:
        url = f"{self.BASE_URL}{path}"
        resp = requests.post(url, headers=self._headers(), json=payload)
        resp.raise_for_status()
        if resp.text:
            return resp.json()
        return None

    def _put(self, path: str, payload: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.BASE_URL}{path}"
        resp = requests.put(url, headers=self._headers(), json=payload)
        resp.raise_for_status()
        if resp.text:
            return resp.json()
        return None

    # ------------------------------------------------------------------
    # Device discovery
    # ------------------------------------------------------------------

    def get_locations(self) -> List[Dict[str, Any]]:
        """
        Returns all locations and devices associated with the account.
        """
        return self._get("/v2/locations")

    def get_first_thermostat_id(self) -> str:
        """
        Convenience: return the first thermostat deviceID found.
        """
        locations = self.get_locations()
        for loc in locations:
            for dev in loc.get("devices", []):
                if dev.get("deviceClass") == "Thermostat":
                    return dev["deviceID"]
        raise RuntimeError("No thermostat found in locations.")

    # ------------------------------------------------------------------
    # Thermostat status & control
    # ------------------------------------------------------------------

    def get_thermostat_status(self, device_id: str) -> Dict[str, Any]:
        """
        GET /v2/devices/thermostats/{deviceId}
        """
        return self._get(f"/v2/devices/thermostats/{device_id}")

    def set_mode_and_setpoints(
        self,
        device_id: str,
        mode: str,
        heat_setpoint: Optional[float] = None,
        cool_setpoint: Optional[float] = None,
        hold: str = "PermanentHold",
    ) -> Any:
        """
        POST /v2/devices/thermostats/{deviceId}

        mode: "Heat", "Cool", "Auto", "Off"
        hold: "NoHold", "TemporaryHold", "PermanentHold"
        """
        payload: Dict[str, Any] = {
            "mode": mode,
            "thermostatSetpointStatus": hold,
        }
        if heat_setpoint is not None:
            payload["heatSetpoint"] = heat_setpoint
        if cool_setpoint is not None:
            payload["coolSetpoint"] = cool_setpoint
        return self._post(f"/v2/devices/thermostats/{device_id}", payload)

    def set_heat(
        self,
        device_id: str,
        temperature_f: float,
        hold: str = "PermanentHold",
    ) -> Any:
        return self.set_mode_and_setpoints(
            device_id=device_id,
            mode="Heat",
            heat_setpoint=temperature_f,
            cool_setpoint=None,
            hold=hold,
        )

    def set_cool(
        self,
        device_id: str,
        temperature_f: float,
        hold: str = "PermanentHold",
    ) -> Any:
        return self.set_mode_and_setpoints(
            device_id=device_id,
            mode="Cool",
            heat_setpoint=None,
            cool_setpoint=temperature_f,
            hold=hold,
        )

    def set_auto(
        self,
        device_id: str,
        heat_setpoint_f: float,
        cool_setpoint_f: float,
        hold: str = "PermanentHold",
    ) -> Any:
        return self.set_mode_and_setpoints(
            device_id=device_id,
            mode="Auto",
            heat_setpoint=heat_setpoint_f,
            cool_setpoint=cool_setpoint_f,
            hold=hold,
        )

    def set_fan_mode(self, device_id: str, fan_mode: str) -> Any:
        """
        Some Honeywell Home APIs allow fan control via thermostat payload.
        Common values: "Auto", "On", "Circulate".
        """
        payload = {
            "fanMode": fan_mode,
        }
        return self._post(f"/v2/devices/thermostats/{device_id}", payload)

    def resume_schedule(self, device_id: str) -> Any:
        """
        PUT /v2/devices/schedule/{deviceId}/status/resume
        """
        return self._put(f"/v2/devices/schedule/{device_id}/status/resume")

    # ------------------------------------------------------------------
    # T9/T10 room priority
    # ------------------------------------------------------------------

    def set_priority_pick_rooms(self, device_id: str, rooms: List[str]) -> Any:
        """
        PUT /v2/devices/thermostats/{deviceId}/priority

        priorityType: "PickARoom"
        rooms: list of room names as configured in the T9 app.
        """
        payload = {
            "priorityType": "PickARoom",
            "rooms": rooms,
        }
        return self._put(f"/v2/devices/thermostats/{device_id}/priority", payload)

    def set_priority_average_all(self, device_id: str) -> Any:
        """
        Use all rooms for averaging.
        """
        payload = {
            "priorityType": "AverageAll",
        }
        return self._put(f"/v2/devices/thermostats/{device_id}/priority", payload)


# ----------------------------------------------------------------------
# Simple CLI usage example
# ----------------------------------------------------------------------

def main():
    """
    Example usage:

    1) First run (after you manually get auth_code from the browser):
       python honeywell_t9.py exchange AUTH_CODE

    2) Then:
       python honeywell_t9.py status
       python honeywell_t9.py heat 70
       python honeywell_t9.py cool 75
       python honeywell_t9.py auto 68 74
       python honeywell_t9.py resume
       python honeywell_t9.py priority_pick "Living Room" "Bedroom"
       python honeywell_t9.py priority_all
    """
    import sys

    # Fill these with your values or load from env/config
    API_KEY = "YOUR_API_KEY"
    CLIENT_SECRET = "YOUR_CLIENT_SECRET"
    REDIRECT_URI = "YOUR_REDIRECT_URI"
    TOKEN_STORE = "honeywell_tokens.json"

    client = HoneywellT9(
        api_key="xGiCtTwmFAEhkeuyYdbhAUxqlTUkCzZN",
        client_secret="XAgd6oR8mDGbwldI",
        redirect_uri="https://oauth.pstmn.io/v1/callback",
        token_store_path=TOKEN_STORE,
    )

    if len(sys.argv) < 2:
        print("Usage: python honeywell_t9.py <command> [args...]")
        return

    cmd = sys.argv[1]

    if cmd == "exchange":
        if len(sys.argv) < 3:
            print("Usage: python honeywell_t9.py exchange AUTH_CODE")
            return
        auth_code = sys.argv[2]
        client.exchange_code_for_tokens(auth_code)
        print("Tokens stored.")
        return

    # For all other commands, we need a thermostat id
    device_id = client.get_first_thermostat_id()

    if cmd == "status":
        status = client.get_thermostat_status(device_id)
        print(json.dumps(status, indent=2))
    elif cmd == "heat":
        temp = float(sys.argv[2])
        client.set_heat(device_id, temp)
        print(f"Set heat to {temp}°F")
    elif cmd == "cool":
        temp = float(sys.argv[2])
        client.set_cool(device_id, temp)
        print(f"Set cool to {temp}°F")
    elif cmd == "auto":
        heat = float(sys.argv[2])
        cool = float(sys.argv[3])
        client.set_auto(device_id, heat, cool)
        print(f"Set auto: heat {heat}°F, cool {cool}°F")
    elif cmd == "fan":
        mode = sys.argv[2]
        client.set_fan_mode(device_id, mode)
        print(f"Set fan mode to {mode}")
    elif cmd == "resume":
        client.resume_schedule(device_id)
        print("Schedule resumed.")
    elif cmd == "priority_pick":
        rooms = sys.argv[2:]
        client.set_priority_pick_rooms(device_id, rooms)
        print(f"Priority set to rooms: {rooms}")
    elif cmd == "priority_all":
        client.set_priority_average_all(device_id)
        print("Priority set to AverageAll.")
    else:
        print(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
