"""Diagrams for the project guide, drawn with ReportLab graphics.

Each function takes the available width (in points) and returns a Drawing.
In PROJECT_GUIDE.md, a line like [[diagram:pipeline]] places one.
"""

import math

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

TEAL = colors.HexColor("#0f766e")
AMBER = colors.HexColor("#d97706")
SLATE = colors.HexColor("#475569")
LIGHT = colors.HexColor("#e5e7eb")
INK = colors.HexColor("#1f2937")
MUTED = colors.HexColor("#6b7280")
RED = colors.HexColor("#b91c1c")


def text(d, x, y, s, size=8, color=INK, bold=False, anchor="middle"):
    d.add(String(x, y, s, fontName="Helvetica-Bold" if bold else "Helvetica",
                 fontSize=size, fillColor=color, textAnchor=anchor))


def box(d, x, y, w, h, lines, fill, color=colors.white, size=8.5):
    """A rounded box with centred lines of text; the first line is bold."""
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=None))
    step = size + 2.5
    top = y + h / 2 + (len(lines) - 1) * step / 2 - size * 0.35
    for i, line in enumerate(lines):
        text(d, x + w / 2, top - i * step, line, size if i == 0 else size - 1,
             color, bold=(i == 0))


def arrow(d, x1, y1, x2, y2, color=SLATE, width=1.3, dash=None):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=width,
               strokeDashArray=dash))
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 5
    left = (x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45))
    right = (x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45))
    d.add(Polygon([x2, y2, *left, *right], fillColor=color, strokeColor=color))


def legend(d, x, y, items):
    for label, fill in items:
        d.add(Rect(x, y, 9, 9, fillColor=fill, strokeColor=None))
        text(d, x + 13, y + 1.5, label, 7.5, MUTED, anchor="start")
        x += 26 + stringWidth(label, "Helvetica", 7.5)


def row_of_boxes(d, width, y, h, specs, box_w):
    gap = (width - len(specs) * box_w) / (len(specs) - 1)
    xs = [i * (box_w + gap) for i in range(len(specs))]
    for x, (lines, fill, color) in zip(xs, specs):
        box(d, x, y, box_w, h, lines, fill, color)
    for x in xs[:-1]:
        arrow(d, x + box_w + 2, y + h / 2, x + box_w + gap - 2, y + h / 2)
    return xs


def pipeline(width):
    """The whole system, left to right, coloured by progress."""
    d = Drawing(width, 125)
    w, white = 72, colors.white
    specs = [
        (["Open-Meteo", "air data source"], SLATE, white),
        (["fetch.py", "downloads"], TEAL, white),
        (["data.csv", "raw data"], TEAL, white),
        (["aqi.py", "Indian AQI"], AMBER, white),
        (["Model", "24-72 h ahead"], LIGHT, INK),
        (["Website", "and API"], LIGHT, INK),
    ]
    xs = row_of_boxes(d, width, 45, 46, specs, w)
    # Automation loop under the boxes: one daily job runs download and retraining.
    a, b, y = xs[1] + w / 2, xs[4] + w / 2, 22
    d.add(Line(a, y, b, y, strokeColor=MUTED, strokeWidth=1, strokeDashArray=[3, 2]))
    arrow(d, a, y, a, 43, MUTED, 1, [3, 2])
    arrow(d, b, y, b, 43, MUTED, 1, [3, 2])
    text(d, (a + b) / 2, 8, "Automation (later): every day, download new data and retrain",
         7.5, MUTED)
    legend(d, 0, 108, [("Done", TEAL), ("Working on it", AMBER),
                       ("Not started", LIGHT), ("Outside source", SLATE)])
    return d


def timeline(width):
    """Empty years, then real data with the four winters marked."""
    d = Drawing(width, 120)
    bar_y, bar_h = 40, 24
    # Squashed empty part.
    d.add(Rect(0, bar_y, 105, bar_h, fillColor=LIGHT, strokeColor=None))
    text(d, 52, bar_y + 14, "2013 - Jul 2022", 7.5, INK, bold=True)
    text(d, 52, bar_y + 4.5, "empty rows (NaN)", 7, MUTED)
    text(d, 112, bar_y + 9, "//", 9, MUTED)

    start, end = 2022.5, 2027.05
    x0, x1 = 125, width

    def x(year):
        return x0 + (year - start) / (end - start) * (x1 - x0)

    data_start, today = 2022 + 216 / 365, 2026 + 350 / 365
    d.add(Rect(x(data_start), bar_y, x(today) - x(data_start), bar_h,
               fillColor=TEAL, strokeColor=None))
    text(d, (x(data_start) + x(today)) / 2, bar_y + 9,
         "Real data: 38,203 hours (about 4.4 years)", 8, colors.white, bold=True)

    for year in range(2023, 2027):
        d.add(Line(x(year), bar_y, x(year), bar_y - 5, strokeColor=MUTED))
        text(d, x(year), bar_y - 15, str(year), 7.5, MUTED)
    text(d, x(data_start), bar_y - 27, "5 Aug 2022: data starts", 7.5, TEAL, bold=True,
         anchor="start")

    # Winters: 1 Oct to 31 Jan.
    for i, year in enumerate(range(2022, 2027)):
        left, right = x(year + 0.75), x(min(year + 1.085, today))
        ongoing = year == 2026
        d.add(Rect(left, bar_y + bar_h + 6, right - left, 16, rx=3, ry=3,
                   fillColor=AMBER if not ongoing else colors.HexColor("#fcd34d"),
                   strokeColor=None))
        text(d, (left + right) / 2, bar_y + bar_h + 11, "now" if ongoing else f"W{i + 1}",
             7.5, INK if ongoing else colors.white, bold=True)
    text(d, x(today), bar_y - 15, "today", 7.5, AMBER, bold=True, anchor="end")
    legend(d, x0, 104, [("Winter, Oct-Jan (worst air)", AMBER), ("Real data", TEAL),
                        ("Empty", LIGHT)])
    return d


SCALE = [
    ("Good", 0, 50, "#2e9e44", "white"),
    ("Satisfactory", 51, 100, "#8cc63f", "ink"),
    ("Moderate", 101, 200, "#f2d43d", "ink"),
    ("Poor", 201, 300, "#f28c28", "white"),
    ("Very Poor", 301, 400, "#e03a2f", "white"),
    ("Severe", 401, 500, "#8b1a1a", "white"),
]


def scale(width):
    """India's AQI categories, drawn to scale."""
    d = Drawing(width, 62)
    y, h = 26, 26
    for name, lo, hi, fill, ink in SCALE:
        left = (lo if lo == 0 else lo - 1) / 500 * width
        right = hi / 500 * width
        d.add(Rect(left, y, right - left, h, fillColor=colors.HexColor(fill),
                   strokeColor=colors.white, strokeWidth=1))
        size = 8
        while stringWidth(name, "Helvetica-Bold", size) > right - left - 4:
            size -= 0.5
        text(d, (left + right) / 2, y + 9.5, name, size,
             colors.white if ink == "white" else INK, bold=True)
        text(d, (left + right) / 2, y - 12, f"{lo}-{hi}", 7.5, MUTED)
    text(d, 0, 4, "Cleaner air", 7.5, MUTED, anchor="start")
    text(d, width, 4, "Dirtier air", 7.5, MUTED, anchor="end")
    return d


def aqi_steps(width):
    """From hourly numbers to one AQI, with a worked example under each step."""
    d = Drawing(width, 112)
    w, white = 86, colors.white
    specs = [
        (["1. Hourly data", "6 pollutants"], SLATE, white),
        (["2. Average", "24 h or 8 h"], TEAL, white),
        (["3. Sub-index", "one per pollutant"], TEAL, white),
        (["4. Biggest wins", "take the maximum"], TEAL, white),
        (["Result", "AQI + top pollutant"], AMBER, white),
    ]
    xs = row_of_boxes(d, width, 58, 42, specs, w)
    examples = [
        ("PM2.5 each hour:", "92, 88, 79 ..."),
        ("PM2.5 24-h average", "= 85 µg/m³"),
        ("PM2.5: 183", "PM10: 120, NO2: 60 ..."),
        ("max(183, 120, 60 ...)", "= 183"),
        ("AQI 183, Moderate", "prominent: PM2.5"),
    ]
    for x, (a, b) in zip(xs, examples):
        text(d, x + w / 2, 40, a, 7.5, INK)
        text(d, x + w / 2, 29, b, 7.5, MUTED)
    text(d, width / 2, 6, "Example numbers, for one hour of one day", 7, MUTED)
    d.add(Line(0, 18, width, 18, strokeColor=LIGHT))
    return d


def subindex(width):
    """The straight-line rule inside the PM2.5 Moderate band."""
    d = Drawing(width, 170)
    px0, px1, py0, py1 = 60, 320, 30, 155
    cx0, cx1, ay0, ay1 = 55, 95, 90, 210

    def px(c):
        return px0 + (c - cx0) / (cx1 - cx0) * (px1 - px0)

    def py(a):
        return py0 + (a - ay0) / (ay1 - ay0) * (py1 - py0)

    d.add(Line(px0, py0, px1, py0, strokeColor=INK))
    d.add(Line(px0, py0, px0, py1, strokeColor=INK))
    text(d, (px0 + px1) / 2, 4, "PM2.5, 24-hour average (µg/m³)", 7.5, MUTED)
    text(d, px0 - 4, py1 + 6, "AQI", 7.5, MUTED, anchor="end")
    d.add(Line(px(61), py(101), px(90), py(200), strokeColor=TEAL, strokeWidth=2.5))

    for c, a, color in [(61, 101, MUTED), (90, 200, MUTED), (85, 183, AMBER)]:
        dash = [2, 2]
        d.add(Line(px(c), py0, px(c), py(a), strokeColor=color, strokeDashArray=dash))
        d.add(Line(px0, py(a), px(c), py(a), strokeColor=color, strokeDashArray=dash))
        text(d, px(c), py0 - 11, str(c), 7.5, color, bold=(c == 85))
        text(d, px0 - 4, py(a) - 2.5, str(a), 7.5, color, anchor="end", bold=(c == 85))
    d.add(Rect(px(85) - 3.5, py(183) - 3.5, 7, 7, fillColor=AMBER, strokeColor=None))

    notes = [
        ("Moderate band:", True), ("pollution 61-90, AQI 101-200", False), ("", False),
        ("Inside a band, AQI rises", False), ("in a straight line.", False), ("", False),
        ("85 is 24/29 of the way", False), ("from 61 to 90.", False), ("", False),
        ("So the AQI is 24/29 of the", False), ("way from 101 to 200:", False),
        ("about 183", True),
    ]
    for i, (line, bold) in enumerate(notes):
        text(d, 345, 150 - i * 11, line, 8, AMBER if line == "about 183" else INK,
             bold=bold, anchor="start")
    return d


def split(width):
    """Right and wrong ways to split data for testing."""
    d = Drawing(width, 108)
    left = 78
    span = width - left
    cut = left + span * 0.78
    text(d, 0, 78, "Right:", 8.5, TEAL, bold=True, anchor="start")
    text(d, 0, 67, "split by time", 7.5, MUTED, anchor="start")
    d.add(Rect(left, 66, cut - left, 22, fillColor=TEAL, strokeColor=None))
    d.add(Rect(cut, 66, width - cut, 22, fillColor=AMBER, strokeColor=None))
    text(d, (left + cut) / 2, 74, "Train: the model learns from older data", 8,
         colors.white, bold=True)
    text(d, (cut + width) / 2, 74, "Test: newest", 8, colors.white, bold=True)

    text(d, 0, 34, "Wrong:", 8.5, RED, bold=True, anchor="start")
    text(d, 0, 23, "random shuffle", 7.5, MUTED, anchor="start")
    pattern = "TTATTTATTATTTTATTATTTATTTATTTTATTATTTA"
    step = span / len(pattern)
    for i, kind in enumerate(pattern):
        d.add(Rect(left + i * step, 22, step, 22, fillColor=TEAL if kind == "T" else AMBER,
                   strokeColor=colors.white, strokeWidth=0.5))
    text(d, left, 8, "Test hours sit between training hours, so the model has seen "
         "their neighbours. Its score looks too good.", 7.5, MUTED, anchor="start")
    arrow(d, left, 98, width, 98, MUTED, 1)
    text(d, left, 101, "older", 7, MUTED, anchor="start")
    text(d, width - 8, 101, "newer", 7, MUTED, anchor="end")
    return d


def git(width):
    """How a change travels from my editor to GitHub."""
    d = Drawing(width, 82)
    white = colors.white
    specs = [
        (["My files", "edit and Ctrl+S"], SLATE, white),
        (["Staging", "git add"], TEAL, white),
        (["Local commits", "git commit"], TEAL, white),
        (["GitHub", "git push"], AMBER, white),
    ]
    row_of_boxes(d, width, 28, 42, specs, 100)
    text(d, width / 2, 8, "Each arrow is one command. Nothing reaches GitHub until you push.",
         7.5, MUTED)
    return d


DIAGRAMS = {
    "pipeline": pipeline,
    "timeline": timeline,
    "scale": scale,
    "aqi_steps": aqi_steps,
    "subindex": subindex,
    "split": split,
    "git": git,
}
