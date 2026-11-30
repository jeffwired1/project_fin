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
from reportlab.lib.enums import TA_LEFT

# =====================================================
# SETTINGS
# =====================================================

# INPUT_FILE = "flyer_data_2026_12.json"
INPUT_FILE = "flyer_data.json"
OUTPUT_FILE = "December_2026_Flyer.pdf"

MONTH_TEXT = "December 2026 Class Schedule"

HEADER_IMAGE = "header.jpg"

# =====================================================
# LOAD CLASS DATA
# =====================================================

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    classes = json.load(f)

# =====================================================
# HEADER IMAGE ONLY
# =====================================================

def draw_header(canvas, doc):

    canvas.drawImage(
        HEADER_IMAGE,
        x=30,
        y=700,
        width=530,
        height=130,
        preserveAspectRatio=False
    )

# =====================================================
# PDF SETUP
# =====================================================

pdf = SimpleDocTemplate(
    OUTPUT_FILE,
    leftMargin=36,
    rightMargin=36,
    topMargin=40,      # reduced from 170
    bottomMargin=36
)

styles = getSampleStyleSheet()

title_style = styles["Title"]
title_style.fontName = "Times-Bold"
title_style.alignment = TA_LEFT
title_style.leftIndent = 110
title_style.fontSize = 32     # title size
title_style.leading = 32      # line height

month_style = styles["Heading2"]
month_style.alignment = TA_CENTER

cell_style = styles["BodyText"]
cell_style.leading = 14

footer_style = styles["BodyText"]
footer_style.alignment = TA_CENTER

elements = []

# =====================================================
# TITLE SECTION
# =====================================================

elements.append(
    Paragraph(
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;The PC Club<br/>"
        "Classes and Announcements",
        title_style
    )
)

# This sets the gap between title and table
elements.append(Spacer(1, 20))

elements.append(
    Paragraph(
        MONTH_TEXT,
        month_style
    )
)

elements.append(Spacer(1, 1))

# =====================================================
# TABLE DATA
# =====================================================

table_data = [[
    Paragraph("<b>Class</b>", cell_style),
    Paragraph("<b>Date</b>", cell_style),
    Paragraph("<b>Time</b>", cell_style),
    Paragraph("<b>Instructor</b>", cell_style)
]]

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
    colWidths=[300, 55, 70, 110],
    repeatRows=1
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
        [colors.white, colors.whitesmoke]
    )

]))

elements.append(table)

elements.append(Spacer(1, 20))

# =====================================================
# FOOTER
# =====================================================

footer_text = """
Classes may be changed or cancelled at any time without prior notice.<br/>
Please check the PC Club website for the latest schedule.<br/><br/>
<b>Register for classes at www.thepcclub.org</b>
"""

elements.append(
    Paragraph(
        footer_text,
        footer_style
    )
)

# =====================================================
# BUILD PDF
# =====================================================

pdf.build(
    elements,
    onFirstPage=draw_header,
    onLaterPages=draw_header
)

print("PDF Created:", OUTPUT_FILE)