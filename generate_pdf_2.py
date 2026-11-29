import json

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

# =====================================================
# SETTINGS
# =====================================================

INPUT_FILE = "flyer_data_2026_12.json"
OUTPUT_FILE = "December_2026_Flyer.pdf"

MONTH_TEXT = "December 2026"

HEADER_IMAGE = "header.jpg"

# =====================================================
# LOAD CLASS DATA
# =====================================================

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    classes = json.load(f)

# =====================================================
# OVERLAY FUNCTION
# =====================================================

def draw_header(canvas, doc):

    page_width = doc.pagesize[0]

    # Draw header graphic
    canvas.drawImage(
        HEADER_IMAGE,
        x=36,
        y=620,
        width=540,
        height=140,
        preserveAspectRatio=True
    )

    # Month / Year overlay
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 22)

    canvas.drawCentredString(
        page_width / 2,
        665,
        MONTH_TEXT
    )

# =====================================================
# PDF SETUP
# =====================================================

pdf = SimpleDocTemplate(
    OUTPUT_FILE,
    leftMargin=36,
    rightMargin=36,
    topMargin=170,   # leave room for banner
    bottomMargin=36
)

styles = getSampleStyleSheet()

title_style = styles["Title"]
title_style.alignment = TA_CENTER

cell_style = styles["BodyText"]
cell_style.leading = 14

elements = []

# =====================================================
# TITLE
# =====================================================

elements.append(
    Paragraph(
        "PC CLUB CLASS SCHEDULE",
        title_style
    )
)

elements.append(Spacer(1, 15))

# =====================================================
# TABLE DATA
# =====================================================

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

# =====================================================
# TABLE
# =====================================================

table = Table(
    table_data,
    colWidths=[300, 55, 70, 110]
)

table.setStyle(TableStyle([

    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),

    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

    ("GRID", (0, 0), (-1, -1), 1, colors.black),

    ("VALIGN", (0, 0), (-1, -1), "TOP"),

    ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),

    ("ROWBACKGROUNDS",
     (0, 1),
     (-1, -1),
     [colors.white, colors.whitesmoke])

]))

elements.append(table)

elements.append(Spacer(1, 20))

# =====================================================
# FOOTER
# =====================================================

footer_text = """
Classes may be changed or cancelled at any time without prior notice.
Please check the PC Club website for the latest schedule.

<br/><br/>

<b>Register for classes at www.thepcclub.org</b>
"""

elements.append(
    Paragraph(
        footer_text,
        styles["BodyText"]
    )
)

# =====================================================
# BUILD PDF
# =====================================================

pdf.build(
    elements,
    onFirstPage=draw_header
)

print("PDF Created:", OUTPUT_FILE)