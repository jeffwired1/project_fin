import requests
import json

USERNAME = "LagunaWoodsPCClubApi"
PASSWORD = "tEVdtAFw"

url = "https://api134.imperisoft.com/api/ProgramList?$top=2000"

response = requests.get(
    url,
    auth=(USERNAME, PASSWORD)
)

response.raise_for_status()

data = response.json()

with open("programs.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print(f"Retrieved {len(data)} programs")