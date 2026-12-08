"""The rights teacher's screen: teacher-core's board, plus two calm pictures.

* **The hand** – while the child thinks of five grown-ups they feel safe
  with: an open hand, a coloured fingertip for each grown-up (the same hand
  as the icon).
* **The number** – when the helpline is said: its name, and the number big,
  written the way the helpline writes it.

Everything else is teacher-core's board (the line being said, written).
"""
from html import escape

from ovos_teacher_core import board as core

FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
TIPS = ("#b07cf0", "#4cd28a", "#ef5b5b", "#f5c518", core.ACCENT)


def _frame(width, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
            f'<rect width="{width}" height="{height}" fill="{core.BACKGROUND}"/>',
            f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{core.CARD}" '
            f'stroke="{core.LINE}" stroke-width="3"/>']


def _current(board, width, height):
    """The line being said, at the bottom, wrapped to three lines at most."""
    from textwrap import wrap
    text = board.get("current") or ""
    rows = wrap(text, 52)[:3]
    y = height - 60 - 44 * (len(rows) - 1)
    return [f'<text x="{width / 2}" y="{y + 44 * i}" {FONT} font-size="32" font-weight="bold" '
            f'fill="{core.ACCENT}" text-anchor="middle">{escape(r)}</text>' for i, r in enumerate(rows)]


def hand(cx, cy, scale=1.0):
    """The open hand of the icon, its middle at (cx, cy)."""
    parts = ['<path d="M372 352 L424 286" stroke="#fff" stroke-width="52" stroke-linecap="round"/>']
    parts += [f'<rect x="{x}" y="{y}" width="50" height="{300 - y}" rx="25" fill="#fff"/>'
              for x, y in ((146, 196), (202, 140), (258, 124), (314, 150))]
    parts.append('<rect x="146" y="250" width="234" height="178" rx="76" fill="#fff"/>')
    parts += [f'<circle cx="{x}" cy="{y}" r="17" fill="{c}"/>'
              for (x, y), c in zip(((171, 222), (227, 166), (283, 150), (339, 176), (424, 286)), TIPS)]
    return (f'<g transform="translate({cx - 285 * scale:.0f} {cy - 276 * scale:.0f}) scale({scale})">'
            + "".join(parts) + "</g>")


def svg(board: dict, width: int = 960, height: int = 600) -> str:
    drawing = board.get("drawing") or {}
    kind = drawing.get("kind")
    if kind == "hand":
        out = _frame(width, height) + [hand(width / 2, height / 2 - 40, 1.05)] + _current(board, width, height)
    elif kind == "number":
        out = _frame(width, height) + [
            f'<text x="{width / 2}" y="170" {FONT} font-size="48" fill="{core.DIM}" text-anchor="middle">'
            f'{escape(str(drawing.get("name", "")))}</text>',
            f'<text x="{width / 2}" y="320" {FONT} font-size="120" font-weight="bold" fill="{core.TEXT}" '
            f'text-anchor="middle">{escape(str(drawing.get("number", "")))}</text>'] + _current(board, width, height)
    else:
        return core.svg(board, width, height)
    out.append("</svg>")
    return "".join(out)
