"""Build docs/PROJECT_GUIDE.pdf from docs/PROJECT_GUIDE.md.

Supports a small Markdown subset: #/##/### headings, paragraphs, - and 1. lists,
| tables |, ``` code blocks, **bold**, *italic* and `code`.
A line [[diagram:name]] inserts a drawing from diagrams.py.

Run from the project root:
    uv run --no-project --with reportlab python docs/build_pdf.py
"""

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    CondPageBreak, ListFlowable, ListItem, PageBreak, Paragraph, Preformatted,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

from diagrams import DIAGRAMS

DOCS = Path(__file__).parent
SOURCE = DOCS / "PROJECT_GUIDE.md"
OUTPUT = DOCS / "PROJECT_GUIDE.pdf"

INK = colors.HexColor("#1f2937")
ACCENT = colors.HexColor("#0f766e")
RULE = colors.HexColor("#d1d5db")
SHADE = colors.HexColor("#f3f4f6")

base = getSampleStyleSheet()
STYLES = {
    "title": ParagraphStyle("title", parent=base["Title"], fontSize=24, leading=30,
                            textColor=INK, alignment=TA_CENTER, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=base["Heading1"], fontSize=16, leading=20,
                         textColor=ACCENT, spaceBefore=6, spaceAfter=8),
    "h3": ParagraphStyle("h3", parent=base["Heading2"], fontSize=12, leading=15,
                         textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("body", parent=base["BodyText"], fontSize=10, leading=14,
                           textColor=INK, spaceAfter=6),
    "cell": ParagraphStyle("cell", parent=base["BodyText"], fontSize=8.5, leading=11,
                           textColor=INK),
    "head": ParagraphStyle("head", parent=base["BodyText"], fontSize=8.5, leading=11,
                           textColor=colors.white, fontName="Helvetica-Bold"),
    "code": ParagraphStyle("code", parent=base["Code"], fontSize=8.5, leading=11,
                           backColor=SHADE, borderPadding=6, spaceBefore=4, spaceAfter=10),
}


def inline(text):
    """Escape XML and convert **bold**, *italic* and `code` to ReportLab markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", r'<font face="Courier" color="#9f1239">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", text)
    return text


def make_table(rows, width):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-+:?", c) for c in r)]
    data = [[Paragraph(inline(c), STYLES["head" if i == 0 else "cell"]) for c in r]
            for i, r in enumerate(cells)]
    # Share the width by how long each column's text is, with a floor for short columns.
    longest = [max(len(r[c]) for r in cells) ** 0.6 for c in range(len(cells[0]))]
    shares = [max(s / sum(longest), 0.1) for s in longest]
    widths = [width * s / sum(shares) for s in shares]
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SHADE]),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def make_list(items, numbered):
    flow = [ListItem(Paragraph(inline(t), STYLES["body"]), leftIndent=14) for t in items]
    kwargs = {"bulletType": "1"} if numbered else {"bulletType": "bullet", "start": "•"}
    return ListFlowable(flow, leftIndent=14, bulletFontSize=9, **kwargs)


def parse(markdown, width):
    story, lines, i = [], markdown.splitlines(), 0
    first_h2 = True
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            story.append(Preformatted("\n".join(block), STYLES["code"]))
            i += 1
        elif m := re.fullmatch(r"\[\[diagram:(\w+)\]\]", line.strip()):
            story.append(Spacer(1, 4))
            story.append(DIAGRAMS[m.group(1)](width))
            story.append(Spacer(1, 12))
            i += 1
        elif line.startswith("# "):
            story.append(Spacer(1, 40))
            story.append(Paragraph(inline(line[2:]), STYLES["title"]))
            i += 1
        elif line.startswith("## "):
            if not first_h2:
                story.append(PageBreak())
            first_h2 = False
            story.append(Paragraph(inline(line[3:]), STYLES["h2"]))
            i += 1
        elif line.startswith("### "):
            story.append(CondPageBreak(70))  # don't leave a heading alone at a page bottom
            story.append(Paragraph(inline(line[4:]), STYLES["h3"]))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            story.append(make_table(rows, width))
            story.append(Spacer(1, 10))
        elif re.match(r"(- |\d+\. )", line):
            numbered = bool(re.match(r"\d+\. ", line))
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            story.append(make_list(items, numbered))
            story.append(Spacer(1, 6))
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||```|- |\d+\. |\[\[)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            story.append(Paragraph(inline(" ".join(para)), STYLES["body"]))
    return story


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(doc.leftMargin, 12 * mm, "AQI Forecaster: Project Guide")
    canvas.drawRightString(A4[0] - doc.rightMargin, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def main():
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, title="AQI Forecaster: Project Guide",
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=18 * mm, bottomMargin=20 * mm)
    story = parse(SOURCE.read_text(encoding="utf-8"), doc.width)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
