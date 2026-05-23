"""
gamerules.py — shared building blocks for one-page game-rule PDFs.

Each game script imports from here and only needs to supply:
  - game-specific content (text, scoring tables, tips, etc.)
  - game-specific diagram-drawing functions (dice, hexes, boards, cards, …)

The shared layer covers:
  - Color palette (every accent color used by section headers)
  - Page constants (letter, margins, two-column layout)
  - Section header bar (`section_header`)
  - Text-flowing helpers built on reportlab.platypus.Paragraph
    (`flow_text`, `flow_bullets`, `flow_numbered`) — these wrap text to a
    given width and report back the actual height used, so callers can
    thread y through the layout without hand-breaking lines.
  - Page chrome: `draw_background`, `draw_title_bar`, `draw_footer`
  - A small legacy `body_text` for hand-broken text, kept for diagrams or
    short inline labels where Paragraph would be overkill.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white, black
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY


# ---------- Page geometry ----------
PAGE_W, PAGE_H = letter   # 612 × 792 points


# ---------- Color palette ----------
# Pairs: a vivid accent + a pale tint used as the section-header background.
BG          = HexColor("#FFFFFF")   # stark white, for printing
INK         = HexColor("#1B1B2F")   # text / dark UI
GREY        = HexColor("#5A5A6E")
LIGHT_GREY  = HexColor("#E5E5EC")
CREAM       = HexColor("#FFF8E7")

RED         = HexColor("#E63946")
LIGHT_RED   = HexColor("#FCE4E6")
BLUE        = HexColor("#1D70B8")
LIGHT_BLUE  = HexColor("#E1ECF7")
GOLD        = HexColor("#F4B400")
LIGHT_GOLD  = HexColor("#FDF3D0")
TEAL        = HexColor("#2A9D8F")
LIGHT_TEAL  = HexColor("#DCF1EE")
PURPLE      = HexColor("#6A4C93")
LIGHT_PURPLE= HexColor("#EAE2F4")
ORANGE      = HexColor("#F77F00")
LIGHT_ORANGE= HexColor("#FDE8D6")
GREEN       = HexColor("#2E8B57")
LIGHT_GREEN = HexColor("#DDEFE2")


# ---------- Paragraph styles ----------
# These let us hand prose to ReportLab's Paragraph engine, which wraps to fit
# whatever column width we ask for and reports the height used back via wrap().

BODY_STYLE = ParagraphStyle(
    'body',
    fontName='Helvetica',
    fontSize=8.2,
    leading=10.2,
    textColor=INK,
    alignment=TA_LEFT,
    spaceBefore=0,
    spaceAfter=0,
)

BULLET_STYLE = ParagraphStyle(
    'bullet',
    parent=BODY_STYLE,
    leftIndent=10,
    bulletIndent=0,
    bulletFontName='Helvetica',
    bulletFontSize=8.2,
)

NUMBER_STYLE = ParagraphStyle(
    'number',
    parent=BODY_STYLE,
    leftIndent=14,
    bulletIndent=0,
)

NOTE_STYLE = ParagraphStyle(
    'note',
    parent=BODY_STYLE,
    fontName='Helvetica-Oblique',
    fontSize=7.2,
    leading=8.6,
    textColor=GREY,
)


# ---------- Flowing-text helpers ----------

def flow_text(c, x, y, w, html, style=BODY_STYLE, gap_after=0):
    """Render an HTML-marked string as a Paragraph at width w, top-anchored at y.
    Returns the new y (top of next content). The Paragraph itself measures how
    much vertical space it needs at this width via wrap()."""
    p = Paragraph(html, style)
    pw, ph = p.wrap(w, 10000)
    p.drawOn(c, x, y - ph)
    return y - ph - gap_after


def flow_bullets(c, x, y, w, items, style=BULLET_STYLE, bullet="•",
                 gap_between=2, gap_after=0):
    """Render a sequence of bulleted Paragraphs. Each item is an HTML string."""
    for item in items:
        p = Paragraph(item, style, bulletText=bullet)
        pw, ph = p.wrap(w, 10000)
        p.drawOn(c, x, y - ph)
        y -= ph + gap_between
    return y - gap_after


def flow_numbered(c, x, y, w, items, style=NUMBER_STYLE, gap_between=2,
                  gap_after=0, start=1):
    """Like flow_bullets but with numeric bullets (1., 2., …)."""
    for i, item in enumerate(items, start=start):
        p = Paragraph(item, style, bulletText=f"{i}.")
        pw, ph = p.wrap(w, 10000)
        p.drawOn(c, x, y - ph)
        y -= ph + gap_between
    return y - gap_after


# ---------- Legacy text helper ----------
# Kept for diagram labels and short captions — anywhere Paragraph machinery
# would be overkill. Lays out a list of pre-broken lines directly.

def body_text(c, x, y, lines, font="Helvetica", size=8.2, leading=10, color=INK):
    c.setFillColor(color)
    c.setFont(font, size)
    for line in lines:
        c.drawString(x, y, line)
        y -= leading
    return y


# ---------- Section header bar ----------

def section_header(c, x, y, w, h, color, light_color, title):
    """Colored header bar with a left accent tab, used at the top of every
    rules section. Caller draws the body content below it."""
    c.setFillColor(light_color)
    c.setStrokeColor(color)
    c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    c.setFillColor(color)
    c.setStrokeColor(color)
    c.roundRect(x, y, 8, h, 2, fill=1, stroke=0)
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(x + 14, y + h/2 - 3.5, title)


# ---------- Score / reference table ----------

def draw_score_row(c, x, y, w, items, font_size=7.8, leading=9.5,
                   label_color=INK, value_color=PURPLE):
    """A column of 'label … value' rows with right-aligned values.
    items: list of (label, value_text) tuples."""
    c.setFont("Helvetica", font_size)
    for label, val in items:
        c.setFillColor(label_color)
        c.drawString(x, y, label)
        c.setFillColor(value_color)
        c.setFont("Helvetica-Bold", font_size)
        c.drawRightString(x + w, y, val)
        c.setFont("Helvetica", font_size)
        y -= leading
    return y


# ---------- Page chrome ----------

def draw_background(c, color=BG):
    """Fill the whole page with the cream background."""
    c.setFillColor(color)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)


def draw_title_bar(c, title, subtitle=None, byline=None,
                   left_decor=None, right_decor=None, bar_height=70):
    """Draw the dark title bar at the top of the page.

    title:        the big white title text
    subtitle:     gold italic line below the title (e.g. tagline)
    byline:       muted small line below the subtitle (designer / specs)
    left_decor:   optional function(c, cx, cy) called twice on the left side
                  to draw decorative icons (dice, cards, pieces). Receives
                  the title-bar's vertical center as cy.
    right_decor:  same for the right side.

    Decor callbacks get (canvas, cx, cy) and should draw something centered
    on that point. The bar provides four slots: two on each side at fixed x
    positions (50, 85 and PAGE_W-50, PAGE_W-85).
    """
    bar_y = PAGE_H - bar_height
    c.setFillColor(INK)
    c.rect(0, bar_y, PAGE_W, bar_height, fill=1, stroke=0)

    cy = bar_y + bar_height / 2

    if left_decor:
        left_decor(c, 50, cy, 85, cy)
    if right_decor:
        right_decor(c, PAGE_W - 50, cy, PAGE_W - 85, cy)

    # Title
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(PAGE_W / 2, bar_y + bar_height - 32, title)

    if subtitle:
        c.setFillColor(GOLD)
        c.setFont("Helvetica-Oblique", 10.5)
        c.drawCentredString(PAGE_W / 2, bar_y + bar_height - 48, subtitle)

    if byline:
        c.setFillColor(HexColor("#BBBBCF"))
        c.setFont("Helvetica", 8)
        c.drawCentredString(PAGE_W / 2, bar_y + bar_height - 60, byline)


def draw_footer(c, left_text="", right_text="One-page rules summary",
                margin=24, height=18):
    """Dark footer bar at the bottom of the page."""
    c.setFillColor(INK)
    c.rect(0, 0, PAGE_W, height, fill=1, stroke=0)
    if left_text:
        c.setFillColor(GOLD)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawString(margin, 6, left_text)
    if right_text:
        c.setFillColor(white)
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawRightString(PAGE_W - margin, 6, right_text)


# ---------- Two-column layout ----------

def two_column_layout(margin=24, col_gap=14, header_height=70, header_gap=14):
    """Compute standard two-column layout coordinates for the body area.

    Returns a dict with: left_x, right_x, col_w, top_y.
      left_x  — left edge of the left column
      right_x — left edge of the right column
      col_w   — width of each column
      top_y   — y at the top of the columns (just below the title bar)
    """
    col_w = (PAGE_W - 2 * margin - col_gap) / 2
    return {
        'margin': margin,
        'col_gap': col_gap,
        'left_x': margin,
        'right_x': margin + col_w + col_gap,
        'col_w': col_w,
        'top_y': PAGE_H - header_height - header_gap,
    }
