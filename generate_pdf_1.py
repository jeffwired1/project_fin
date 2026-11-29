import json

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

# ==========================================
# SETTINGS
# ==========================================

INPUT_FILE = "flyer_data_2026_12.json"
OUTPUT_FILE = "December_2026_Flyer.pdf"

# ==========================================
# LOAD DATA
# ==========================================

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    classes = json.load(f)

# ==========================================
# PDF SETUP
# ==========================================

pdf = SimpleDocTemplate(
    OUTPUT_FILE,
    leftMargin=36,
    rightMargin=36,
    topMargin=36,
    bottomMargin=36
)

styles = getSampleStyleSheet()

title_style = styles["Title"]
title_style.alignment = TA_CENTER

cell_style = styles["BodyText"]
cell_style.leading = 14

elements = []

# ==========================================
# TITLE
# ==========================================

elements.append(
    Paragraph(
        "PC CLUB DECEMBER 2026 CLASS SCHEDULE",
        title_style
    )
)

elements.append(Spacer(1, 20))

# ==========================================
# TABLE DATA
# ==========================================

table_data = [
    [
        Paragraph("<b>Class</b>", cell_style),
        Paragraph("<b>Date</b>", cell_style),
        Paragraph("<b>Time</b>", cell_style),
        Paragraph("<b>Instructor</b>", cell_style)
    ]
]

for c in classes:

    table_data.append([
        Paragraph(c["title"], cell_style),
        Paragraph(c["date"], cell_style),
        Paragraph(c["time"], cell_style),
        Paragraph(c["instructor"], cell_style)
    ])

# ==========================================
# TABLE
# ==========================================

table = Table(
    table_data,
    colWidths=[
        300,  # Class title
        55,   # Date
        70,   # Time
        110   # Instructor
    ]
)

table.setStyle(TableStyle([

    # Header row
    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

    # Grid
    ("GRID", (0, 0), (-1, -1), 1, colors.black),

    # Alignment
    ("VALIGN", (0, 0), (-1, -1), "TOP"),

    # Padding
    ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),

    # Alternate row colors
    ("ROWBACKGROUNDS",
     (0, 1),
     (-1, -1),
     [colors.white, colors.whitesmoke]),

]))

elements.append(table)

elements.append(Spacer(1, 20))

# ==========================================
# FOOTER
# ==========================================

footer = """
Classes may be changed or cancelled at any time without prior notice.
Please check the PC Club website for the latest schedule.
<br/><br/>
<b>Register for classes at www.thepcclub.org</b>
"""

elements.append(
    Paragraph(
        footer,
        styles["BodyText"]
    )
)

# ==========================================
# BUILD PDF
# ==========================================

pdf.build(elements)

print(f"PDF created: {OUTPUT_FILE}")