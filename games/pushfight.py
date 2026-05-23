"""
Push Fight (Brett Picotte) — one-page rules summary.

Uses the shared gamerules module for layout, palette, and text flow.
Game-specific drawing helpers (square / circle pieces, the irregular board
with rails) and content live here.
"""
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas

from gamerules import (
    PAGE_W, PAGE_H,
    BG, INK, GREY, LIGHT_GREY,
    RED, LIGHT_RED, BLUE, LIGHT_BLUE, GOLD, LIGHT_GOLD,
    TEAL, LIGHT_TEAL, PURPLE, LIGHT_PURPLE, ORANGE, LIGHT_ORANGE,
    section_header, flow_text, flow_bullets, flow_numbered,
    draw_background, draw_title_bar, draw_footer, two_column_layout,
)


# ---------- Game-specific colors ----------
BROWN = HexColor("#7A4E2E")
CREAM = HexColor("#F4E7C7")


# ---------- Piece-drawing helpers ----------

def draw_square_piece(c, cx, cy, size, body_color, border_color=INK,
                      border_w=1.0, anchor=False):
    """Square-top piece (a pusher). With anchor=True, paint the red anchor
    cube centered on top."""
    half = size / 2
    c.setFillColor(body_color)
    c.setStrokeColor(border_color)
    c.setLineWidth(border_w)
    c.roundRect(cx - half, cy - half, size, size, size * 0.12, fill=1, stroke=1)
    if anchor:
        a = size * 0.45
        c.setFillColor(RED)
        c.setStrokeColor(INK)
        c.setLineWidth(0.6)
        c.roundRect(cx - a/2, cy - a/2, a, a, a * 0.15, fill=1, stroke=1)


def draw_circle_piece(c, cx, cy, size, body_color, border_color=INK,
                      border_w=1.0):
    """Round-top piece (a mover)."""
    c.setFillColor(body_color)
    c.setStrokeColor(border_color)
    c.setLineWidth(border_w)
    c.circle(cx, cy, size / 2, fill=1, stroke=1)


def draw_board_cell(c, x, y, s, fill=LIGHT_GREY, stroke=INK, line_w=0.8):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(line_w)
    c.rect(x, y, s, s, fill=1, stroke=1)


# ---------- Board geometry ----------
# Standard Push Fight board: 26 cells total, rotationally symmetric.
#   Row 4 (top): cols c..g present  (a, b, h missing)
#   Row 3      : all 8 cols present (a..h)
#   Row 2      : all 8 cols present (a..h)
#   Row 1 (bot): cols b..f present  (a, g, h missing)

PF_COLS = 8
PF_ROWS = 4


def cell_present(col, row):
    if row == 3:                  # top row: c..g => indices 2..6
        return 2 <= col <= 6
    if row == 0:                  # bottom row: b..f => indices 1..5
        return 1 <= col <= 5
    return True


def draw_board(c, x0, y0, cell, with_rails=True, with_setup=False,
               with_labels=False):
    """Draw the Push Fight board with its irregular shape and side rails.
    (x0, y0) is the bottom-left of where column 'a' row 1 WOULD start."""
    # Cells
    for r in range(PF_ROWS):
        for col in range(PF_COLS):
            if not cell_present(col, r):
                continue
            draw_board_cell(c, x0 + col * cell, y0 + r * cell, cell)

    if with_rails:
        c.setStrokeColor(INK)
        c.setLineWidth(3.6)
        top_y = y0 + PF_ROWS * cell
        c.line(x0 + 2 * cell - 1, top_y, x0 + 7 * cell + 1, top_y)
        bot_y = y0
        c.line(x0 + 1 * cell - 1, bot_y, x0 + 6 * cell + 1, bot_y)
        cap = 3
        c.setLineWidth(2)
        c.line(x0 + 2 * cell - 1, top_y, x0 + 2 * cell - 1, top_y - cap)
        c.line(x0 + 7 * cell + 1, top_y, x0 + 7 * cell + 1, top_y - cap)
        c.line(x0 + 1 * cell - 1, bot_y, x0 + 1 * cell - 1, bot_y + cap)
        c.line(x0 + 6 * cell + 1, bot_y, x0 + 6 * cell + 1, bot_y + cap)

    # Center dividing line (between cols d and e)
    div_x = x0 + 4 * cell
    c.setStrokeColor(GREY)
    c.setLineWidth(0.9)
    c.setDash(2, 2)
    c.line(div_x, y0, div_x, y0 + PF_ROWS * cell)
    c.setDash()

    if with_labels:
        c.setFillColor(GREY)
        c.setFont("Helvetica-Oblique", 6.5)
        for col in range(PF_COLS):
            c.drawCentredString(x0 + col * cell + cell/2, y0 - 9,
                                chr(ord('a') + col))
        for r in range(PF_ROWS):
            c.drawRightString(x0 - 3, y0 + r * cell + cell/2 - 2, str(r + 1))

    if with_setup:
        def center(col_letter, row_num):
            ci = ord(col_letter) - ord('a')
            return (x0 + ci * cell + cell/2,
                    y0 + (row_num - 1) * cell + cell/2)

        ps = cell * 0.62
        white_pieces = [('c', 2, 'O'), ('d', 1, 'S'), ('d', 2, 'S'),
                        ('d', 3, 'S'), ('d', 4, 'O')]
        brown_pieces = [('e', 1, 'O'), ('e', 2, 'S'), ('e', 3, 'S'),
                        ('e', 4, 'S'), ('f', 3, 'O')]
        for col_l, row_n, kind in white_pieces:
            cx, cy = center(col_l, row_n)
            if kind == 'S':
                draw_square_piece(c, cx, cy, ps, body_color=CREAM,
                                  border_color=INK, border_w=0.9)
            else:
                draw_circle_piece(c, cx, cy, ps, body_color=CREAM,
                                  border_color=INK, border_w=0.9)
        for col_l, row_n, kind in brown_pieces:
            cx, cy = center(col_l, row_n)
            if kind == 'S':
                draw_square_piece(c, cx, cy, ps, body_color=BROWN,
                                  border_color=INK, border_w=0.9)
            else:
                draw_circle_piece(c, cx, cy, ps, body_color=BROWN,
                                  border_color=INK, border_w=0.9)


# ---------- Title-bar decorations ----------

def pf_left_decor(c, x1, cy, x2, cy2):
    draw_square_piece(c, x1, cy, 26, body_color=CREAM, border_color=white,
                      border_w=1.2)
    draw_circle_piece(c, x2 + 5, cy2, 26, body_color=CREAM, border_color=white,
                      border_w=1.2)


def pf_right_decor(c, x1, cy, x2, cy2):
    draw_square_piece(c, x2 - 5, cy2, 26, body_color=BROWN, border_color=white,
                      border_w=1.2, anchor=True)
    draw_circle_piece(c, x1, cy, 26, body_color=BROWN, border_color=white,
                      border_w=1.2)


# ---------- Main page ----------

def build(path):
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))

    draw_background(c)
    draw_title_bar(c,
        title="PUSH FIGHT",
        subtitle="Slide, shove, anchor — knock one opponent piece off the board",
        byline="Designed by Brett Picotte  •  Two Players  •  10–15 min  •  PSPACE-hard",
        left_decor=pf_left_decor,
        right_decor=pf_right_decor,
    )

    layout = two_column_layout()
    left_x = layout['left_x']
    right_x = layout['right_x']
    col_w = layout['col_w']
    top_y = layout['top_y']

    inner_left_x = left_x + 4
    inner_right_x = right_x + 4
    inner_w = col_w - 8

    H = 16

    # ============================================================
    # LEFT COLUMN
    # ============================================================
    y = top_y

    # ----- OBJECT -----
    section_header(c, left_x, y - H, col_w, H, RED, LIGHT_RED, "OBJECT")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Push <b>exactly one</b> of your opponent's pieces off the board "
        "(off either open end). That's it — the first piece to fall, wins it "
        "for the other side.",
        gap_after=8)

    # ----- COMPONENTS -----
    section_header(c, left_x, y - H, col_w, H, BLUE, LIGHT_BLUE, "COMPONENTS")
    y -= H + 8
    y = flow_bullets(c, inner_left_x, y - 2, inner_w, [
        "Irregular grid: 4 rows × 8 columns, with 3 cells missing in the top "
        "row and 3 in the bottom row (26 cells total).",
        "<b>Side rails</b> along the top and bottom edges (pieces cannot be "
        "pushed past them).",
        "Each player: <b>3 squares + 2 circles</b> (5 total).",
        "One shared red <b>anchor</b> cube.",
    ], gap_after=4)

    # Piece legend (vertical layout)
    legend_y = y - 20
    lx = left_x + 14
    sz = 16
    line_step = 18
    draw_square_piece(c, lx, legend_y, sz, body_color=CREAM, border_color=INK,
                      border_w=0.9)
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.8)
    c.drawString(lx + 14, legend_y - 2, "SQUARE — slides AND pushes")
    legend_y -= line_step
    draw_circle_piece(c, lx, legend_y, sz, body_color=CREAM, border_color=INK,
                      border_w=0.9)
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.8)
    c.drawString(lx + 14, legend_y - 2, "CIRCLE — slides only, cannot push")
    legend_y -= line_step
    draw_square_piece(c, lx, legend_y, sz, body_color=BROWN, border_color=INK,
                      border_w=0.9, anchor=True)
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.8)
    c.drawString(lx + 14, legend_y - 2, "Anchored piece (cannot be pushed)")
    y = legend_y - 12

    # ----- SETUP -----
    section_header(c, left_x, y - H, col_w, H, TEAL, LIGHT_TEAL, "SETUP")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "White picks a side of the dividing line and places their 5 pieces "
        "on it however they like; brown then places on the other half. The "
        "anchor starts off the board. <b>White takes the first turn.</b>",
        gap_after=8)

    # ----- ON YOUR TURN -----
    section_header(c, left_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE,
                   "ON YOUR TURN")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Two phases, in order:", gap_after=2)
    y = flow_numbered(c, inner_left_x, y, inner_w, [
        "<b>Move</b> 0, 1, or 2 of your pieces.",
        "<b>Push</b> exactly once with one of your squares.",
    ], gap_after=3)
    y = flow_text(c, inner_left_x, y, inner_w,
        "The push is <b>mandatory</b>; the moves are optional. If you have "
        "no legal push, you lose.",
        gap_after=8)

    # ----- MOVEMENT -----
    section_header(c, left_x, y - H, col_w, H, ORANGE, LIGHT_ORANGE, "MOVEMENT")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Slide a piece orthogonally through any number of empty squares. It "
        "may change direction freely (any path through empty cells), and "
        "stops on any empty square. Both squares and circles move the same "
        "way — only pushing differs.",
        gap_after=4)

    # ============================================================
    # RIGHT COLUMN
    # ============================================================
    y = top_y

    # ----- PUSH -----
    section_header(c, right_x, y - H, col_w, H, RED, LIGHT_RED, "THE PUSH")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Choose one of <b>your</b> squares and push it one space orthogonally "
        "into an adjacent piece. All pieces in that line shift one space "
        "along with it — friendly or enemy. The push must move at least one "
        "piece (no shoving into empty air, no pushing nothing).",
        gap_after=4)

    # Push illustration
    push_y = y - 24
    pcell = 18
    start_x = right_x + 18
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.drawString(start_x, push_y + 14, "Before:")
    for i in range(5):
        draw_board_cell(c, start_x + i * pcell, push_y - pcell/2, pcell,
                        fill=BG, stroke=GREY, line_w=0.4)
    draw_square_piece(c, start_x + 0*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=CREAM)
    draw_circle_piece(c, start_x + 1*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=BROWN)
    draw_square_piece(c, start_x + 2*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=BROWN)
    arrow_x = start_x + 5*pcell + 6
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(arrow_x, push_y - 4, "→")
    after_x = arrow_x + 18
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.drawString(after_x, push_y + 14, "After:")
    for i in range(5):
        draw_board_cell(c, after_x + i * pcell, push_y - pcell/2, pcell,
                        fill=BG, stroke=GREY, line_w=0.4)
    draw_square_piece(c, after_x + 1*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=CREAM, anchor=True)
    draw_circle_piece(c, after_x + 2*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=BROWN)
    draw_square_piece(c, after_x + 3*pcell + pcell/2, push_y, pcell*0.72,
                      body_color=BROWN)
    y = push_y - pcell/2 - 12

    # ----- PUSH LIMITS -----
    section_header(c, right_x, y - H, col_w, H, BLUE, LIGHT_BLUE, "PUSH LIMITS")
    y -= H + 8
    y = flow_bullets(c, inner_right_x, y - 2, inner_w, [
        "Only <b>squares</b> push; circles never push.",
        "Direction: one of the four orthogonal ways.",
        "Cannot push the <b>anchored</b> piece (or any line containing it).",
        "Cannot push pieces into the <b>side rails</b> — the rails stop a "
        "push cold (the move is illegal).",
        "Pieces <b>can</b> be pushed off the <b>open ends</b> — and that's "
        "how the game is won.",
    ], gap_after=8)

    # ----- ANCHOR -----
    section_header(c, right_x, y - H, col_w, H, GOLD, LIGHT_GOLD, "THE ANCHOR")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Immediately after you push, place the red anchor on the square that "
        "did the pushing. On your opponent's <b>next turn</b>, that piece "
        "cannot be pushed (and any line containing it is locked). When the "
        "other player then makes their own push, the anchor moves to "
        "<b>their</b> pusher — so the anchor alternates back and forth, "
        "marking the most recent shover.",
        gap_after=8)

    # ----- WINNING -----
    section_header(c, right_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE, "WINNING")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Push any one of your opponent's pieces off the board (off either "
        "open end — top and bottom are blocked by rails, so it's the "
        "left/right ends). You also win if your opponent has no legal push "
        "available on their turn.",
        gap_after=8)

    # ----- TIPS -----
    section_header(c, right_x, y - H, col_w, H, TEAL, LIGHT_TEAL, "TIPS")
    y -= H + 8
    y = flow_bullets(c, inner_right_x, y - 2, inner_w, [
        "Keep circles near the center — edge circles are easy push-off "
        "targets.",
        "The anchor protects, but also marks: an anchored square can't "
        "reposition without losing its shield.",
        "Build a long line of friendly pieces to deliver a push from across "
        "the board.",
        "Watch the dividing line on turn one — early pushes can decide the "
        "whole game.",
    ])

    # ============================================================
    # BOTTOM: board diagram with rails + example setup
    # ============================================================
    board_cell = 22
    board_w = PF_COLS * board_cell
    board_h = PF_ROWS * board_cell
    board_x = left_x + (col_w - board_w) / 2
    board_y = 64
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawCentredString(left_x + col_w/2, board_y + board_h + 22,
                        "Standard board — rails along top/bottom, "
                        "open ends left/right")
    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(left_x + col_w/2, board_y + board_h + 12,
                        "(example opening setup shown; placement is actually free)")
    draw_board(c, board_x, board_y, board_cell, with_rails=True,
               with_setup=True, with_labels=True)

    c.setFillColor(RED)
    c.setFont("Helvetica-Bold", 7)
    open_y = board_y + 2 * board_cell
    c.drawRightString(board_x - 4, open_y - 2, "OPEN →")
    c.drawString(board_x + board_w + 4, open_y - 2, "← OPEN")
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(board_x + 4.5 * board_cell, board_y + board_h + 4, "rail")
    c.drawCentredString(board_x + 3.5 * board_cell, board_y - 18, "rail")

    draw_footer(c, left_text="PUSH FIGHT®  •  Brett Picotte")

    c.showPage()
    c.save()


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    out = "out/Push_Fight_Rules_Summary.pdf"
    build(out)
    print(f"Wrote {out}")
