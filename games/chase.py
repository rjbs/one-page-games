"""
Chase (TSR, 1986) — one-page rules summary.

Uses the shared gamerules module for layout, palette, and text flow.
Game-specific drawing helpers (dice faces, hexagons) and content live here.
"""
import math
from reportlab.lib.colors import white
from reportlab.pdfgen import canvas

from gamerules import (
    PAGE_W, PAGE_H,
    BG, INK, CREAM, GREY,
    RED, LIGHT_RED, BLUE, LIGHT_BLUE, GOLD, LIGHT_GOLD,
    TEAL, LIGHT_TEAL, PURPLE, LIGHT_PURPLE, ORANGE, LIGHT_ORANGE,
    section_header, flow_text, flow_bullets, flow_numbered,
    draw_background, draw_title_bar, draw_footer, two_column_layout,
)


# ---------- Game-specific drawing helpers ----------

def draw_die(c, cx, cy, size, value, body_color=white, pip_color=INK,
             border_color=INK, border_w=1.5):
    """Draw a square die face with pips for given value (1-6)."""
    half = size / 2
    c.setFillColor(body_color)
    c.setStrokeColor(border_color)
    c.setLineWidth(border_w)
    c.roundRect(cx - half, cy - half, size, size, size * 0.18, fill=1, stroke=1)

    pip_r = size * 0.085
    c.setFillColor(pip_color)
    c.setStrokeColor(pip_color)
    positions = {
        1: [(0, 0)],
        2: [(-0.55, 0.55), (0.55, -0.55)],
        3: [(-0.55, 0.55), (0, 0), (0.55, -0.55)],
        4: [(-0.55, 0.55), (0.55, 0.55), (-0.55, -0.55), (0.55, -0.55)],
        5: [(-0.55, 0.55), (0.55, 0.55), (0, 0),
            (-0.55, -0.55), (0.55, -0.55)],
        6: [(-0.55, 0.6), (0.55, 0.6), (-0.55, 0), (0.55, 0),
            (-0.55, -0.6), (0.55, -0.6)],
    }
    for dx, dy in positions[value]:
        x = cx + dx * (size * 0.32)
        y = cy + dy * (size * 0.32)
        c.circle(x, y, pip_r, stroke=0, fill=1)


def hex_points(cx, cy, r):
    """Return 6 vertices of a flat-topped hexagon around (cx, cy)."""
    return [(cx + r * math.cos(math.radians(60 * i)),
             cy + r * math.sin(math.radians(60 * i)))
            for i in range(6)]


def draw_hex(c, cx, cy, r, fill=None, stroke=INK, line_w=1):
    pts = hex_points(cx, cy, r)
    p = c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    if fill is not None:
        c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(line_w)
    c.drawPath(p, fill=(1 if fill is not None else 0), stroke=1)


# ---------- Title-bar decorations ----------

def chase_left_decor(c, x1, cy, x2, cy2):
    draw_die(c, x1, cy, 28, 5, body_color=RED, pip_color=white,
             border_color=white, border_w=1.2)
    draw_die(c, x2, cy2, 28, 3, body_color=BLUE, pip_color=white,
             border_color=white, border_w=1.2)


def chase_right_decor(c, x1, cy, x2, cy2):
    draw_die(c, x1, cy, 28, 6, body_color=GOLD, pip_color=INK,
             border_color=INK, border_w=1.2)
    draw_die(c, x2, cy2, 28, 2, body_color=TEAL, pip_color=white,
             border_color=white, border_w=1.2)


# ---------- Main page ----------

def build(path):
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))

    draw_background(c)
    draw_title_bar(c,
        title="CHASE",
        subtitle="The Challenging Game of Changing Strategies",
        byline="Designed by Tom Kruszewski  •  Published by TSR, 1986  •  Two Players, ~45 min",
        left_decor=chase_left_decor,
        right_decor=chase_right_decor,
    )

    layout = two_column_layout()
    left_x = layout['left_x']
    right_x = layout['right_x']
    col_w = layout['col_w']
    top_y = layout['top_y']

    inner_left_x = left_x + 4
    inner_right_x = right_x + 4
    inner_w = col_w - 8

    H = 16  # section header height

    # ============================================================
    # LEFT COLUMN
    # ============================================================
    y = top_y

    # ----- OBJECT -----
    section_header(c, left_x, y - H, col_w, H, RED, LIGHT_RED, "OBJECT")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Reduce your opponent to <b>4 dice or fewer</b>. Players cannot show "
        "a total of 25 pips with only 4 dice (max = 24), so they automatically "
        "lose. Capture by landing on enemy dice with an exact-count move.",
        gap_after=8)

    # ----- SETUP -----
    section_header(c, left_x, y - H, col_w, H, BLUE, LIGHT_BLUE, "SETUP")
    y -= H + 8
    y = flow_bullets(c, inner_left_x, y - 2, inner_w, [
        "Hex-grid board (9 columns × 7 rows of hexes).",
        "10 red dice + 10 blue dice (1 spare each).",
        "Each player places 9 dice on their back row.",
        "Top faces must read: <b>1-2-3-4-5-4-3-2-1 = 25</b>.",
        "A team's pip total must always equal 25.",
    ], gap_after=4)

    # Setup row visualization
    setup_y = y - 16
    die_size = 16
    spacing = 18
    total_width = 9 * spacing
    start_x = left_x + (col_w - total_width) / 2 + spacing/2
    for i, v in enumerate([1, 2, 3, 4, 5, 4, 3, 2, 1]):
        draw_die(c, start_x + i * spacing, setup_y, die_size, v,
                 body_color=RED, pip_color=white, border_color=INK, border_w=0.8)
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawCentredString(left_x + col_w/2, setup_y - 18, "Starting row — pips total 25")
    y = setup_y - 22

    # ----- ON YOUR TURN -----
    section_header(c, left_x, y - H, col_w, H, TEAL, LIGHT_TEAL, "ON YOUR TURN")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Do exactly <b>one</b> of the following:", gap_after=2)
    y = flow_numbered(c, inner_left_x, y, inner_w, [
        "<b>Move</b> a die in a straight line.",
        "<b>Exchange</b> pips between two adjacent dice.",
    ], gap_after=8)

    # ----- MOVEMENT -----
    section_header(c, left_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE, "MOVEMENT")
    y -= H + 8
    y = flow_bullets(c, inner_left_x, y - 2, inner_w, [
        "Move a die exactly the number of hexes shown on its top face (its "
        "<b>speed</b>).",
        "Travel in any of the 6 hex directions, in a <b>straight line</b> — "
        "no turns mid-move.",
        "Cannot pass through any die (yours or foe's), and cannot pass "
        "through the central Chamber.",
        "<b>Wrap-around:</b> if a die runs off the side edge, it reappears "
        "on the opposite side and keeps going — the board is effectively a "
        "cylinder.",
    ], gap_after=8)

    # ----- EXCHANGE -----
    section_header(c, left_x, y - H, col_w, H, ORANGE, LIGHT_ORANGE, "EXCHANGE")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Two of <b>your</b> adjacent dice may swap pips. Their combined total "
        "must stay the same. Limits: no face below 1, none above 6. "
        "Example: a 4 + 2 pair can become 1+5, 3+3, 4+2, or 5+1.",
        gap_after=4)

    # Exchange illustration
    ex_y = y - 20
    cx = left_x + col_w / 2
    draw_die(c, cx - 50, ex_y, 18, 4, body_color=BLUE, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, cx - 28, ex_y, 18, 2, body_color=BLUE, pip_color=white,
             border_color=INK, border_w=0.8)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(cx, ex_y - 3, "→")
    draw_die(c, cx + 28, ex_y, 18, 3, body_color=BLUE, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, cx + 50, ex_y, 18, 3, body_color=BLUE, pip_color=white,
             border_color=INK, border_w=0.8)
    y = ex_y - 18

    # ----- RICOCHET -----
    section_header(c, left_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE, "RICOCHET")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "When a die hits the <b>top or bottom edge</b> before spending all "
        "its movement, it <b>bounces</b> off at the corresponding angle and "
        "finishes its move. (Side edges wrap around instead — only the top "
        "and bottom edges ricochet.)",
        gap_after=4)

    # Ricochet illustration
    ric_y = y - 44
    rx_left = left_x + 30
    rx_right = left_x + col_w - 30
    edge_y = ric_y + 24
    start_y = ric_y
    c.setStrokeColor(INK)
    c.setLineWidth(1.5)
    c.line(rx_left - 6, edge_y, rx_right + 6, edge_y)
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 6.5)
    c.drawString(rx_left - 6, edge_y + 3, "top edge")
    bounce_x = (rx_left + rx_right) / 2
    c.setStrokeColor(PURPLE)
    c.setLineWidth(1.6)
    c.setDash(3, 2)
    c.line(rx_left, start_y, bounce_x, edge_y)
    c.line(bounce_x, edge_y, rx_right, start_y)
    c.setDash()
    draw_die(c, rx_left, start_y, 14, 4, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.7)
    draw_die(c, rx_right, start_y, 14, 4, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.7)
    c.setFillColor(GOLD)
    c.setStrokeColor(INK)
    c.setLineWidth(0.8)
    c.circle(bounce_x, edge_y, 3, fill=1, stroke=1)
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(left_x + col_w/2, start_y - 14,
                        "Bounces off the top/bottom at the same angle")

    # ============================================================
    # RIGHT COLUMN
    # ============================================================
    y = top_y

    # ----- CAPTURE -----
    section_header(c, right_x, y - H, col_w, H, RED, LIGHT_RED, "CAPTURE")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Land on an enemy die by <b>exact count</b> to capture. Remove the "
        "captured die from play. Then add its pip value to one of your "
        "remaining dice (staying within 1–6 per face) to keep your team total "
        "at 25. If you can't legally absorb the pips, the capture isn't "
        "allowed.",
        gap_after=8)

    # ----- BUMP -----
    section_header(c, right_x, y - H, col_w, H, BLUE, LIGHT_BLUE, "BUMP (FRIENDLY)")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "End movement on <b>your own</b> die? Push it one hex further in the "
        "same direction. If that lands on another friendly die, it bumps too "
        "(a chain). A bump onto an enemy = capture. Dice cannot be bumped "
        "<b>into</b> the Chamber.",
        gap_after=4)

    # Bump illustration
    by = y - 22
    bx = right_x + 14
    draw_die(c, bx, by, 16, 3, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, bx + 22, by, 16, 5, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, bx + 44, by, 16, 2, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(bx + 59, by - 3, "→")
    draw_die(c, bx + 82, by, 16, 3, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, bx + 104, by, 16, 5, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    draw_die(c, bx + 126, by, 16, 2, body_color=RED, pip_color=white,
             border_color=INK, border_w=0.8)
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.drawString(bx, by + 14, "Chain bump: each die slides one hex →")
    y = by - 18

    # ----- CHAMBER -----
    section_header(c, right_x, y - H, col_w, H, GOLD, LIGHT_GOLD, "THE CHAMBER")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Land in the central hex by exact count to <b>split</b> your die into "
        "two. Bring on your spare die and divide the pips:",
        gap_after=3)
    y = flow_bullets(c, inner_right_x, y, inner_w, [
        "<b>Even</b> value → halved equally (e.g. 4 → 2 + 2).",
        "<b>Odd</b> value → larger half goes left of arrow (e.g. 5 → 3 + 2).",
        "A speed-1 die or no spare available? It just exits the Chamber "
        "instead — no split.",
    ], gap_after=3)
    y = flow_text(c, inner_right_x, y, inner_w,
        "The two dice exit to the <b>left</b> and <b>right</b> of the arrow "
        "tip on the Chamber. Splits may trigger captures or bumps where they "
        "land.",
        gap_after=4)

    # Chamber visualization
    chy = y - 40
    chx = right_x + col_w / 2
    hr = 16
    for ang in [0, 60, 120, 180, 240, 300]:
        nx = chx + (hr * math.sqrt(3)) * math.cos(math.radians(ang + 30))
        ny = chy + (hr * math.sqrt(3)) * math.sin(math.radians(ang + 30))
        draw_hex(c, nx, ny, hr, fill=CREAM, stroke=GREY, line_w=0.8)
    draw_hex(c, chx, chy, hr, fill=GOLD, stroke=INK, line_w=1.5)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(chx, chy - 3, "◆")
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7)
    cluster_bottom = chy - (hr * math.sqrt(3)) - hr/2
    c.drawCentredString(chx, cluster_bottom - 14, "Chamber: split a die into two")
    y = cluster_bottom - 24

    # ----- WINNING -----
    section_header(c, right_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE, "WINNING")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "You win when your opponent is reduced to <b>4 dice or fewer</b> "
        "(they can't make 25 anymore), or if they have no legal move on "
        "their turn.",
        gap_after=8)

    # ----- TIPS -----
    section_header(c, right_x, y - H, col_w, H, TEAL, LIGHT_TEAL, "TIPS")
    y -= H + 8
    y = flow_bullets(c, inner_right_x, y - 2, inner_w, [
        "Keep low-value dice safe — they're easy to trap with no escape "
        "squares.",
        "Use exchanges to manufacture exact-count attacks on enemy pieces.",
        "The Chamber is powerful but exposes you; splits can land your new "
        "die in danger.",
        "Wrap-around lets dice attack from behind.",
    ])

    draw_footer(c, left_text="CHASE™  •  TSR #1030  •  © 1986 Tom Kruszewski")

    c.showPage()
    c.save()


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    out = "out/Chase_TSR_Rules_Summary.pdf"
    build(out)
    print(f"Wrote {out}")
