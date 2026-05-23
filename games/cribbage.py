"""
Cribbage (2-4 players) — one-page rules summary.

Uses the shared gamerules module for layout, palette, and text flow.
Game-specific drawing helpers (playing-card icons, cribbage board) and
content live here.
"""
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas

from gamerules import (
    PAGE_W, PAGE_H,
    BG, INK, GREY,
    RED, LIGHT_RED, BLUE, LIGHT_BLUE, GOLD, LIGHT_GOLD,
    TEAL, LIGHT_TEAL, PURPLE, LIGHT_PURPLE, ORANGE, LIGHT_ORANGE,
    GREEN, LIGHT_GREEN,
    BODY_STYLE,
    section_header, flow_text, flow_bullets, flow_numbered, draw_score_row,
    draw_background, draw_title_bar, draw_footer, two_column_layout,
)


CARD_BG = HexColor("#FFFFFF")


# ---------- Drawing helpers ----------

def draw_card(c, cx, cy, w, h, rank, suit, suit_color=INK, body=CARD_BG):
    """Tiny playing-card icon."""
    c.setFillColor(body)
    c.setStrokeColor(INK)
    c.setLineWidth(0.7)
    c.roundRect(cx - w/2, cy - h/2, w, h, 2, fill=1, stroke=1)
    c.setFillColor(suit_color)
    c.setFont("Helvetica-Bold", h * 0.42)
    c.drawString(cx - w/2 + 1.5, cy + h/2 - h*0.42 - 1, rank)
    c.setFont("Helvetica-Bold", h * 0.38)
    c.drawCentredString(cx + w*0.18, cy - h/2 + 2, suit)


def draw_crib_board(c, x0, y0, w, h):
    """Stylized cribbage board: 4 rows of peg holes with start/finish pegs."""
    c.setFillColor(HexColor("#A0703F"))
    c.setStrokeColor(INK)
    c.setLineWidth(1.2)
    c.roundRect(x0, y0, w, h, 5, fill=1, stroke=1)

    panel_pad = 6
    c.setFillColor(HexColor("#8B5A2B"))
    c.setStrokeColor(HexColor("#6B4220"))
    c.setLineWidth(0.5)
    c.roundRect(x0 + panel_pad, y0 + panel_pad,
                w - 2*panel_pad, h - 2*panel_pad, 3, fill=1, stroke=1)

    rows, cols = 4, 30
    inner_x = x0 + panel_pad + 4
    inner_y = y0 + panel_pad + 3
    inner_w = w - 2*panel_pad - 8
    inner_h = h - 2*panel_pad - 6

    mid_y = inner_y + inner_h / 2
    c.setStrokeColor(HexColor("#6B4220"))
    c.setLineWidth(0.8)
    c.line(inner_x - 2, mid_y, inner_x + inner_w + 2, mid_y)

    track_h = inner_h / rows
    hole_r = min(track_h * 0.20, inner_w / cols * 0.32)
    c.setFillColor(HexColor("#3E2A14"))
    c.setStrokeColor(HexColor("#3E2A14"))
    for r in range(rows):
        cy = inner_y + r * track_h + track_h/2
        for col in range(cols):
            cx = inner_x + (col + 0.5) * inner_w / cols
            c.circle(cx, cy, hole_r, fill=1, stroke=0)

    peg_r = hole_r * 1.6

    def peg_at(r, col, color):
        cy = inner_y + r * track_h + track_h/2
        cx = inner_x + (col + 0.5) * inner_w / cols
        c.setFillColor(color)
        c.setStrokeColor(INK)
        c.setLineWidth(0.4)
        c.circle(cx, cy, peg_r, fill=1, stroke=1)

    peg_at(0, 2, RED)
    peg_at(0, 6, RED)
    peg_at(3, 4, BLUE)
    peg_at(3, 9, BLUE)

    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 6)
    c.drawString(inner_x - 4, inner_y - 8, "START")
    c.drawRightString(inner_x + inner_w + 4, inner_y - 8, "FINISH (121)")


# ---------- Title-bar decorations ----------

def cribbage_left_decor(c, x1, cy, x2, cy2):
    # 3 cards
    draw_card(c, x1, cy, 22, 30, "5", "♥", suit_color=RED)
    draw_card(c, x2, cy2, 22, 30, "5", "♦", suit_color=RED)
    draw_card(c, x2 + 30, cy2, 22, 30, "5", "♣", suit_color=INK)


def cribbage_right_decor(c, x1, cy, x2, cy2):
    draw_card(c, x2 - 30, cy2, 22, 30, "J", "♠", suit_color=INK)
    draw_card(c, x2, cy2, 22, 30, "5", "♠", suit_color=INK)
    draw_card(c, x1, cy, 22, 30, "5", "♥", suit_color=RED)


# ---------- Main page ----------

def build(path):
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))

    draw_background(c)
    draw_title_bar(c,
        title="CRIBBAGE",
        subtitle="First to 121: peg points for 15s, pairs, runs, flushes, and nobs",
        byline="2–4 Players  •  Standard 52-card deck  •  Cribbage board for pegging  •  ~30 min",
        left_decor=cribbage_left_decor,
        right_decor=cribbage_right_decor,
    )

    layout = two_column_layout(margin=22, col_gap=12, header_gap=12)
    left_x = layout['left_x']
    right_x = layout['right_x']
    col_w = layout['col_w']
    top_y = layout['top_y']
    margin = layout['margin']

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
        "Be first to peg <b>121 points</b> around the cribbage board. Score "
        "by laying cards in <b>The Play</b> and by showing combinations in "
        "<b>The Show</b>.",
        gap_after=6)
    y = flow_text(c, inner_left_x, y, inner_w,
        "<b>CARD VALUES (for counting):</b> A = 1; 2–10 = face value; "
        "J, Q, K = 10. <b>Rank order for runs:</b> A-2-3-…-J-Q-K (A is low).",
        gap_after=4)

    # ----- DEAL & CRIB -----
    section_header(c, left_x, y - H, col_w, H, BLUE, LIGHT_BLUE,
                   "DEAL & CRIB (2 PLAYERS)")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "Deal rotates each hand (clockwise with 3+ players).",
        gap_after=4)
    y = flow_numbered(c, inner_left_x, y, inner_w, [
        "Dealer deals 6 cards to each player.",
        "Each player <b>discards 2 cards</b> face-down to form the "
        "<b>crib</b> — a 4-card extra hand that only the <b>dealer</b> "
        "scores at the end.",
        "Player <b>left of dealer cuts</b> the deck. Dealer flips the top "
        "card of the bottom half: the <b>starter</b>. If it's a <b>Jack</b>, "
        "dealer pegs <b>2</b> (called \"his heels\").",
    ], gap_between=3, gap_after=4)

    # ----- THE PLAY -----
    section_header(c, left_x, y - H, col_w, H, TEAL, LIGHT_TEAL,
                   "THE PLAY (PEGGING)")
    y -= H + 8
    y = flow_text(c, inner_left_x, y - 2, inner_w,
        "The player <b>left of the dealer leads</b>; play continues "
        "clockwise. Each turn, lay one card face-up in front of yourself and "
        "say the new running total aloud. The count may <b>NOT exceed 31</b>.",
        gap_after=4)
    y = flow_text(c, inner_left_x, y, inner_w,
        "If you can't play under 31 on your turn, say <b>\"GO\"</b> — you're "
        "skipped, but you're still in the round. Play moves to the next "
        "player clockwise.",
        gap_after=4)
    y = flow_text(c, inner_left_x, y, inner_w,
        "When <b>no one</b> can play any more, the <b>last player to lay a "
        "card</b> pegs 1 (or 2 if the count hit 31 exactly). The count resets "
        "to 0, and the player <b>left of that last card-layer</b> leads the "
        "next pile. Continue until everyone has played all 4 cards.",
        gap_after=6)

    # ----- PLAY SCORING TABLE -----
    section_header(c, left_x, y - H, col_w, H, GOLD, LIGHT_GOLD,
                   "SCORING DURING THE PLAY")
    y -= H + 8
    table_w = col_w - 12
    y = draw_score_row(c, left_x + 6, y - 2, table_w, [
        ("Reach a count of exactly 15", "2"),
        ("Reach a count of exactly 31", "2"),
        ("Last card played (not 31)", "1  \"go\""),
        ("Pair (matching rank, just played)", "2"),
        ("Pair royal (3 in a row, same rank)", "6"),
        ("Double pair royal (4 in a row)", "12"),
        ("Run of 3 (last 3 cards form a run, any order)", "3"),
        ("Run of 4 (any order)", "4"),
        ("Run of 5+ (any order)", "1 per card"),
    ])
    y -= 6

    # ============================================================
    # RIGHT COLUMN
    # ============================================================
    y = top_y

    # ----- THE SHOW -----
    section_header(c, right_x, y - H, col_w, H, PURPLE, LIGHT_PURPLE,
                   "THE SHOW (COUNTING)")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "After all cards are played, each player picks their 4 hand cards "
        "back up and scores their hand <b>together with the starter card</b> "
        "(5 cards total) for combinations.",
        gap_after=4)
    y = flow_text(c, inner_right_x, y, inner_w,
        "Counting order: starting <b>left of dealer</b> and moving "
        "clockwise, then <b>dealer</b>, then <b>dealer's crib</b> last "
        "(also counted with the starter).",
        gap_after=4)
    y = flow_text(c, inner_right_x, y, inner_w,
        "First to hit 121 wins the moment they get there — so the player "
        "counting first has an edge.",
        gap_after=6)

    # ----- SHOW SCORING TABLE -----
    section_header(c, right_x, y - H, col_w, H, GREEN, LIGHT_GREEN,
                   "SCORING IN THE SHOW")
    y -= H + 8
    table_w = col_w - 12
    y = draw_score_row(c, right_x + 6, y - 2, table_w, [
        ("Each combo of cards adding to 15", "2"),
        ("Each pair (count every pair separately)", "2"),
        ("Run of 3 cards", "3"),
        ("Run of 4 cards", "4"),
        ("Run of 5 cards", "5"),
        ("Flush — 4 hand cards same suit", "4"),
        ("Flush — all 5 incl. starter same suit", "5"),
        ("Flush in CRIB needs all 5 same suit", "5 only"),
        ("\"His nobs\" — J in hand matching", "1"),
        ("    the starter's suit", ""),
    ])
    y -= 4

    # Combo example note
    note_style = ParagraphStyle(
        'note_local', parent=BODY_STYLE,
        fontName='Helvetica-Oblique', fontSize=7.2, leading=8.6,
        textColor=GREY,
    )
    y = flow_text(c, right_x + 6, y, inner_w,
        "Count every distinct combination separately — e.g. three 5s + a 10 = "
        "four fifteens (8 pts) + pair royal (6) = <b>14</b>.",
        style=note_style, gap_after=8)

    # ----- WINNING -----
    section_header(c, right_x, y - H, col_w, H, RED, LIGHT_RED,
                   "WINNING & SKUNKS")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "First to peg exactly 121 (or beyond) wins — the game ends the "
        "instant they get there, even mid-hand or mid-count.",
        gap_after=4)
    y = flow_text(c, inner_right_x, y, inner_w,
        "<b>Skunk:</b> if the loser hasn't reached 91, the winner scores a "
        "double game. Under 61 = a <b>double skunk</b> (quadruple game).",
        gap_after=6)

    # ----- HAND SEQUENCE -----
    section_header(c, right_x, y - H, col_w, H, ORANGE, LIGHT_ORANGE,
                   "HAND SEQUENCE")
    y -= H + 8
    y = flow_numbered(c, inner_right_x, y - 2, inner_w, [
        "Deal cards (6 in 2-player, 5 otherwise).",
        "Each player discards to the crib (see right).",
        "Cut for starter (Jack = 2 to dealer).",
        "The Play: peg until everyone is out of cards.",
        "The Show: count hands left-of-dealer first, moving clockwise, "
        "then <b>dealer's crib</b> last.",
        "Deal passes clockwise. Repeat until someone hits 121.",
    ], gap_between=2, gap_after=6)

    # ----- 3 & 4 PLAYERS -----
    section_header(c, right_x, y - H, col_w, H, TEAL, LIGHT_TEAL,
                   "3 & 4 PLAYERS")
    y -= H + 8
    y = flow_text(c, inner_right_x, y - 2, inner_w,
        "Same rules, but the deal & crib change:", gap_after=3)
    y = flow_text(c, inner_right_x, y, inner_w,
        "<b>Three players:</b> deal 5 cards each; each player discards 1 to "
        "the crib; dealer also burns 1 from the deck into the crib (4 total). "
        "Each player keeps their own score.",
        gap_after=3)
    y = flow_text(c, inner_right_x, y, inner_w,
        "<b>Four players:</b> play as 2 partnerships sitting across; deal 5 "
        "each; each discards 1 to the crib (4 total). Each <b>team</b> shares "
        "one score track.",
        gap_after=3)
    y = flow_text(c, inner_right_x, y, inner_w,
        "In every variant the player <b>left of dealer leads</b> the Play "
        "and the deal rotates clockwise.")

    # ============================================================
    # BOTTOM: cribbage board illustration spanning full width
    # ============================================================
    board_x = left_x
    board_y = 30
    board_w = PAGE_W - 2 * margin
    board_h = 60
    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawCentredString(PAGE_W/2, board_y + board_h + 6,
                        "Each player has 2 pegs and tracks score around the "
                        "board — front peg = current, rear peg = previous score")
    draw_crib_board(c, board_x, board_y, board_w, board_h)

    draw_footer(c, left_text="CRIBBAGE  •  2–4 player rules")

    c.showPage()
    c.save()


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    out = "out/Cribbage_Rules_Summary.pdf"
    build(out)
    print(f"Wrote {out}")
