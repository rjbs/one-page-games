# Game Rules One-Pagers

Compact, colorful single-page PDF rule summaries for board and card games.
Each one fits on a single US Letter page, lays out in two columns, and includes
small diagrams next to the rules they illustrate.

Currently included:

| Game        | Players | Source                |
|-------------|---------|-----------------------|
| Chase       | 2       | `games/chase.py`      |
| Push Fight  | 2       | `games/pushfight.py`  |
| Cribbage    | 2–4     | `games/cribbage.py`   |

## Building

Run from the project root:

```sh
pip install -r requirements.txt
python -m games.chase       # → out/Chase_TSR_Rules_Summary.pdf
python -m games.pushfight   # → out/Push_Fight_Rules_Summary.pdf
python -m games.cribbage    # → out/Cribbage_Rules_Summary.pdf
```

Each script's `__main__` block creates `out/` if needed and writes its PDF
there. Change the path in the `__main__` block if you want the PDF to land
somewhere else.

## How it's structured

```
gamerules.py        shared module: layout, palette, header/footer, text-flow helpers
games/chase.py      game-specific: dice/hex drawing, Chase content
games/pushfight.py  game-specific: piece/board drawing, Push Fight content
games/cribbage.py   game-specific: card/board drawing, Cribbage content
out/                generated PDFs (gitignored)
```

`gamerules.py` owns everything that's the same across games:

- The page background, dark title bar, and dark footer (`draw_background`,
  `draw_title_bar`, `draw_footer`).
- The two-column body layout (`two_column_layout`).
- Section-header bars in seven accent colors (`section_header`).
- Score-table rendering (`draw_score_row`).
- Text-flow helpers built on ReportLab's `Paragraph`: `flow_text`,
  `flow_bullets`, `flow_numbered`. These wrap prose to a width you supply and
  return the new y, so columns flow naturally instead of being hand-broken.
- A small legacy `body_text` for short diagram labels where Paragraph would be
  overkill.

Each game script imports from `gamerules` and only contains the things that
actually differ: the game's diagrams, its color choices, and the text of the
rules themselves.

### Inline formatting

The `flow_*` helpers accept ReportLab's mini-HTML. Use `<b>...</b>` to bold
keywords like rules terms, `<i>...</i>` for italics, `<font color='...'>...
</font>` for inline color. Literal `<` and `>` in text must be escaped as
`&lt;` and `&gt;`.

## Adding a new game

1. Copy one of the existing scripts in `games/` as a starting point — Chase
   is probably the simplest, Cribbage the most feature-rich (score tables,
   multi-section right column, board diagram spanning full width).
2. Replace the title bar text, decorative helpers, and decor-callback
   functions to match the new game's vibe.
3. Write a `build(path)` function that opens a canvas, calls
   `draw_background`, `draw_title_bar`, computes the layout, threads `y`
   through `section_header` + `flow_*` calls section by section, then
   `draw_footer` and `c.showPage(); c.save()`.
4. Add a `__main__` block that calls `build` with an output path.

### Diagrams

Diagrams stay direct-canvas calls: shapes, text, lines drawn straight onto
the ReportLab canvas with `c.setFillColor`, `c.rect`, `c.circle`, etc. The
flow helpers are for prose; diagrams are bespoke per game and there's no
benefit to abstracting them through the same path.

If a diagram you want exists in another game's script (a die face, a hexagon,
a playing card icon), feel free to lift the helper into `gamerules.py` and
import it — that's the natural next refactor as the library grows.

## Design conventions

- Page is letter (8.5" × 11", or 612 × 792 points in ReportLab's units).
- Default body font is Helvetica at 8.2pt with 10.2pt leading. Tight, but
  readable.
- Section headers are 16pt tall, in one of seven accent colors with a thicker
  left-edge tab.
- After every `section_header`, leave `H + 8` points (header height + gap)
  before drawing body content. This is the breathing room that keeps headers
  from crashing into text below them.
- Diagrams are small (60–80pt tall) and live immediately next to the section
  they illustrate, not in a separate "figures" area.
