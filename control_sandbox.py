import requests
import json

# -----------------------------
# CONFIGURATION — EDIT THESE
# -----------------------------
SITE = "https://thepcclub.org"
PAGE_ID = 13612   # <-- replace with your numeric page ID
WP_USER = "jeff_wired@yahoo.com"
WP_APP_PASS = "wq8W 7R6L vP8s FGk0 YVVw weM8"
TARGET_CSS_ID = "header2"   # <-- the CSS ID of the heading you want to update
NEW_HEADING_TEXT = "A place for the Webmaster to test new features"
# -----------------------------

auth = (WP_USER, WP_APP_PASS)

# ----------------------------------------------------
# STEP 1 — GET PAGE + META
# ----------------------------------------------------
url = f"{SITE}/wp-json/wp/v2/pages/{PAGE_ID}?context=edit"
page = requests.get(url, auth=auth).json()

meta = page.get("meta", {})
if "_elementor_data" not in meta:
    raise Exception("Elementor data not found in post meta.")

elementor_json = json.loads(meta["_elementor_data"])

# ----------------------------------------------------
# STEP 2 — UPDATE ONLY THE HEADING WITH THE MATCHING CSS ID
# ----------------------------------------------------
def update_heading_by_css_id(elements):
    for element in elements:

        if element.get("widgetType") == "heading":
            css_id_old = element["settings"].get("_css_id", "")
            css_id_new = element["settings"].get("_element_id", "")

            print(f"Found heading IDs: old='{css_id_old}', new='{css_id_new}'")

            if css_id_old == TARGET_CSS_ID or css_id_new == TARGET_CSS_ID:
                print(f"Updating heading '{css_id_old or css_id_new}' -> {NEW_HEADING_TEXT}")
                element["settings"]["title"] = NEW_HEADING_TEXT

        if "elements" in element:
            update_heading_by_css_id(element["elements"])

update_heading_by_css_id(elementor_json)

# ----------------------------------------------------
# STEP 3 — SAVE UPDATED JSON BACK TO WORDPRESS
# ----------------------------------------------------
payload = {
    "meta": {
        "_elementor_data": json.dumps(elementor_json)
    }
}

update = requests.post(
    f"{SITE}/wp-json/wp/v2/pages/{PAGE_ID}",
    auth=auth,
    json=payload
)

# print("\nWORDPRESS RESPONSE:\n")
# print(update.json())
