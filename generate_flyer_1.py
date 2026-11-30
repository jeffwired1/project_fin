import requests
import json
from datetime import datetime

# ==========================================
# SETTINGS
# ==========================================

USERNAME = "LagunaWoodsPCClubApi"
PASSWORD = "tEVdtAFw"

MONTH = 12
YEAR = 2026

URL = "https://api134.imperisoft.com/api/ProgramList?$top=2000"

# ==========================================
# DOWNLOAD DATA
# ==========================================

response = requests.get(
    URL,
    auth=(USERNAME, PASSWORD)
)

response.raise_for_status()

programs = response.json()

print(f"Retrieved {len(programs)} programs")

# ==========================================
# BUILD FLYER ROWS
# ==========================================

flyer_rows = []

for p in programs:

    # Skip canceled classes
    if p.get("StatusDescription") == "Canceled":
        continue

    start_date_string = p.get("StartDate")

    if not start_date_string:
        continue

    try:
        start_date = datetime.fromisoformat(start_date_string)
    except:
        continue

    # Filter by month/year
    if start_date.month != MONTH or start_date.year != YEAR:
        continue

    # Format date
    flyer_date = start_date.strftime("%b %d").replace(" 0", " ")

    # Format time
    start_time_string = p.get("StartTime")

    try:
        start_time = datetime.fromisoformat(start_time_string)
        flyer_time = start_time.strftime("%I:%M %p").lstrip("0")
    except:
        flyer_time = ""

    # Clean instructor name
    instructor = p.get("InstructorListWithID", "")

    if ":" in instructor:
        instructor = instructor.split(":", 1)[1]

    flyer_rows.append({
        "title": p.get("Title", ""),
        "date": flyer_date,
        "time": flyer_time,
        "instructor": instructor
    })

# Sort by date

flyer_rows.sort(key=lambda x: x["date"])

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\nFLYER DATA\n")

for row in flyer_rows:

    print(
        f"{row['title']} | "
        f"{row['date']} | "
        f"{row['time']} | "
        f"{row['instructor']}"
    )

# ==========================================
# SAVE FOR PDF GENERATOR
# ==========================================

# output_file = f"flyer_data_{YEAR}_{MONTH:02d}.json"
output_file = f"flyer_data.json"

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(flyer_rows, f, indent=2)

print(f"\nSaved {len(flyer_rows)} classes to {output_file}")