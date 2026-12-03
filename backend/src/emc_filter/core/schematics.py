"""Schematic drawings for the four evaluation board designs, in the visual
style of the official WE reference figures: red filter box with title, CMC
windings stacked in the middle with horizontal core lines, ground terminal on
the left, Y-cap midpoint with a horizontal (right-facing) ground symbol.

One layout definition per board, two render backends:

- :class:`Svg` - inline SVG for the frontend (slot groups carry ``data-slot``
  attributes for click handling and ``data-slot-series`` / ``data-slot-value``
  text nodes for the live series and order code)
- :class:`RlCanvas` - vector reportlab Drawing for the PDF summary

Coordinates: logical 900 x 480 canvas; L rail at y=100, N rail at y=380,
y pointing DOWN (RlCanvas flips to reportlab's bottom-up coordinates).
"""

from __future__ import annotations

import math

from reportlab.graphics.shapes import Circle, Drawing, Line, Path, Rect, String
from reportlab.lib.colors import black

W, H = 900, 480
_Y_L, _Y_N = 100, 380
_MID = 240
# CMC windings sit close together in the middle of the drawing
_CMC_TOP, _CMC_BOT = 200, 280


class Canvas:
    """Backend interface: logical drawing primitives."""

    def new(self) -> Canvas:
        raise NotImplementedError

    def wire(self, x1: float, y1: float, x2: float, y2: float) -> None:
        raise NotImplementedError

    def text(self, x: float, y: float, s: str, cls: str = "label") -> None:
        raise NotImplementedError

    def terminal(self, x: float, y: float, label: str) -> None:
        raise NotImplementedError

    def ground(self, x: float, y: float) -> None:
        self.wire(x, y, x, y + 10)
        for i, w in enumerate((28, 18, 8)):
            self.wire(x - w / 2, y + 10 + 7 * i, x + w / 2, y + 10 + 7 * i)

    def ground_h(self, x: float, y: float) -> None:
        """Ground symbol rotated 90 deg: vertical lines to the right."""
        self.wire(x, y, x + 14, y)
        for i, h in enumerate((28, 18, 8)):
            self.wire(x + 14 + 7 * i, y - h / 2, x + 14 + 7 * i, y + h / 2)

    def cap(self, x: float, y: float) -> None:
        self.wire(x, y - 22, x, y - 6)
        self.wire(x, y + 6, x, y + 22)
        self.wire(x - 16, y - 6, x + 16, y - 6)
        self.wire(x - 16, y + 6, x + 16, y + 6)

    def inductor(self, x: float, y: float, bulge: int = -1) -> None:
        self.wire(x - 42, y, x - 30, y)
        self.wire(x + 30, y, x + 42, y)
        for i in range(4):
            self.arc(x - 30 + 15 * i, y, 7.5, bulge)

    def arc(self, x: float, y: float, r: float, bulge: int = -1) -> None:
        """Semicircle from (x, y) to (x + 2r, y). bulge=-1: down, +1: up
        (logical y, which points down)."""
        raise NotImplementedError

    def resistor(self, x: float, y: float, vertical: bool = True) -> None:
        w, h = (18, 56) if vertical else (56, 18)
        self.box(x - w / 2, y - h / 2, w, h)
        if vertical:
            self.wire(x, y - h / 2 - 22, x, y - h / 2)
            self.wire(x, y + h / 2, x, y + h / 2 + 22)
        else:
            self.wire(x - w / 2 - 22, y, x - w / 2, y)
            self.wire(x + w / 2, y, x + w / 2 + 22, y)

    def box(self, x: float, y: float, w: float, h: float) -> None:
        raise NotImplementedError

    def fuse(self, x: float, y: float) -> None:
        # distinct fuse symbol: slim elongated box with a straight line through
        self.box(x - 30, y - 7, 60, 14)
        self.wire(x - 42, y, x + 42, y)

    def vdr(self, x: float, y: float) -> None:
        self.resistor(x, y, vertical=True)
        self.wire(x - 26, y + 34, x + 26, y - 34)

    def dot(self, x: float, y: float) -> None:
        raise NotImplementedError

    def slot_group(
        self,
        slot: str,
        label_x: float,
        label_y: float,
        body: Canvas,
        value_x: float | None = None,
        value_y: float | None = None,
        value_anchor: str = "middle",
    ) -> None:
        raise NotImplementedError


# ---------------------------------------------------------------------------
# SVG backend (frontend)


class Svg(Canvas):
    def __init__(self) -> None:
        self.parts: list[str] = []

    def new(self) -> Svg:
        return Svg()

    def add(self, s: str) -> None:
        self.parts.append(s)

    def wire(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="wire"/>')

    def text(self, x: float, y: float, s: str, cls: str = "label") -> None:
        self.add(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="middle">{s}</text>')

    def terminal(self, x: float, y: float, label: str) -> None:
        self.add(f'<circle cx="{x}" cy="{y}" r="7" class="terminal"/>')
        self.text(x, y - 16, label, "terminal-label")

    def arc(self, x: float, y: float, r: float, bulge: int = -1) -> None:
        sweep = 0 if bulge < 0 else 1
        self.add(f'<path d="M {x} {y} A {r} {r} 0 0 {sweep} {x + 2 * r} {y}" class="coil"/>')

    def box(self, x: float, y: float, w: float, h: float) -> None:
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="component"/>')

    def dot(self, x: float, y: float) -> None:
        self.add(f'<circle cx="{x}" cy="{y}" r="3" class="dot"/>')

    def slot_group(
        self,
        slot: str,
        label_x: float,
        label_y: float,
        body: Canvas,
        value_x: float | None = None,
        value_y: float | None = None,
        value_anchor: str = "middle",
    ) -> None:
        assert isinstance(body, Svg)
        value_x = label_x if value_x is None else value_x
        value_y = label_y + 16 if value_y is None else value_y
        self.add(f'<g class="slot-symbol" data-slot="{slot}">')
        self.parts.extend(body.parts)
        self.add(f'<text x="{label_x}" y="{label_y}" class="slot-label" text-anchor="middle">{slot}</text>')
        self.add(
            f'<text x="{value_x}" y="{value_y}" class="slot-value" '
            f'text-anchor="{value_anchor}" data-slot-series="{slot}"></text>'
        )
        self.add(
            f'<text x="{value_x}" y="{value_y + 14}" class="slot-value" '
            f'text-anchor="{value_anchor}" data-slot-value="{slot}"></text>'
        )
        self.add("</g>")

    def render(self, title: str) -> str:
        body = "\n".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            'width="100%" height="100%" preserveAspectRatio="xMidYMid meet" class="board-schematic">'
            f"<title>{title}</title>\n{body}\n</svg>"
        )


# ---------------------------------------------------------------------------
# reportlab backend (PDF)


class RlCanvas(Canvas):
    def __init__(self, values: dict[str, tuple[str, str]] | None = None):
        self.values = values or {}
        self.shapes: list = []

    def new(self) -> RlCanvas:
        return RlCanvas(self.values)

    @staticmethod
    def fy(y: float) -> float:
        return H - y

    def wire(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.shapes.append(Line(x1, self.fy(y1), x2, self.fy(y2), strokeWidth=2.2))

    def text(self, x: float, y: float, s: str, cls: str = "label") -> None:
        size = {"terminal-label": 24, "slot-label": 16, "slot-value": 10}.get(cls, 14)
        bold = cls in ("terminal-label", "slot-label")
        self.shapes.append(
            String(
                x, self.fy(y), s, fontSize=size, textAnchor="middle", fontName="Helvetica-Bold" if bold else "Helvetica"
            )
        )

    def terminal(self, x: float, y: float, label: str) -> None:
        self.shapes.append(Circle(x, self.fy(y), 7, fillColor=None, strokeWidth=2.2))
        self.text(x, y - 16, label, "terminal-label")

    def arc(self, x: float, y: float, r: float, bulge: int = -1) -> None:
        p = Path()
        pts = [(x + r - r * math.cos(t), y - bulge * r * math.sin(t)) for t in [i * math.pi / 12 for i in range(13)]]
        p.moveTo(pts[0][0], self.fy(pts[0][1]))
        for px, py in pts[1:]:
            p.lineTo(px, self.fy(py))
        p.strokeWidth = 2.2
        self.shapes.append(p)

    def box(self, x: float, y: float, w: float, h: float) -> None:
        self.shapes.append(Rect(x, self.fy(y + h), w, h, fillColor=None, strokeWidth=2.2))

    def dot(self, x: float, y: float) -> None:
        self.shapes.append(Circle(x, self.fy(y), 3, fillColor=black))

    def slot_group(
        self,
        slot: str,
        label_x: float,
        label_y: float,
        body: Canvas,
        value_x: float | None = None,
        value_y: float | None = None,
        value_anchor: str = "middle",
    ) -> None:
        assert isinstance(body, RlCanvas)
        self.shapes.extend(body.shapes)
        self.text(label_x, label_y, slot, "slot-label")
        value = self.values.get(slot)
        if value:
            value_x = label_x if value_x is None else value_x
            value_y = label_y + 16 if value_y is None else value_y
            for line, text in enumerate(value):
                self.shapes.append(
                    String(
                        value_x,
                        self.fy(value_y + 14 * line),
                        text,
                        fontSize=10,
                        textAnchor=value_anchor,
                        fontName="Helvetica",
                    )
                )

    def drawing(self) -> Drawing:
        d = Drawing(W, H)
        for s in self.shapes:
            d.add(s)
        return d


# ---------------------------------------------------------------------------
# shared layout code


def _terminals(s: Canvas) -> None:
    s.terminal(40, _Y_L, "L")
    s.terminal(40, _Y_N, "N")
    s.terminal(860, _Y_L, "L'")
    s.terminal(860, _Y_N, "N'")
    # ground terminal on the left, as in the WE reference figures
    s.terminal(40, _MID, "")
    s.ground(40, _MID + 14)


def _rails(s: Canvas, cmc_xs: list[float], breaks_l=None, breaks_n=None) -> None:
    """L/N rails with in-line gaps (series elements) and jogs at the CMCs."""
    for y, extra in ((_Y_L, breaks_l or []), (_Y_N, breaks_n or [])):
        x0 = 40
        for b0, b1 in sorted(extra):
            s.wire(x0, y, b0, y)
            x0 = b1
        s.wire(x0, y, 860, y)


def _cmc(s: Canvas, slot: str, x: float) -> None:
    """CMC with the two windings stacked in the middle of the drawing.

    The L rail jogs down to the top winding, the N rail jogs up to the bottom
    winding; core lines are horizontal between them (WE reference style).
    """
    body = s.new()
    # stubs from the rails to the stacked windings
    body.wire(x - 42, _Y_L, x - 42, _CMC_TOP)
    body.wire(x + 42, _CMC_TOP, x + 42, _Y_L)
    body.wire(x - 42, _Y_N, x - 42, _CMC_BOT)
    body.wire(x + 42, _CMC_BOT, x + 42, _Y_N)
    body.inductor(x, _CMC_TOP, bulge=-1)  # top coil bulges down to the core
    body.inductor(x, _CMC_BOT, bulge=1)  # bottom coil bulges up
    for dy in (-6, 2):
        body.wire(x - 34, _MID + dy, x + 34, _MID + dy)
    body.dot(x - 40, _CMC_TOP + 10)
    body.dot(x - 40, _CMC_BOT - 10)
    s.slot_group(slot, x, _CMC_BOT + 30, body)


def _shunt_cap(
    s: Canvas,
    slot: str,
    x: float,
    value_x: float | None = None,
    value_y: float | None = None,
    value_anchor: str = "start",
) -> None:
    body = s.new()
    body.cap(x, _MID)
    body.wire(x, _Y_L, x, _MID - 22)
    body.wire(x, _MID + 22, x, _Y_N)
    s.slot_group(
        slot,
        x - 40,
        _MID + 6,
        body,
        value_x=x + 22 if value_x is None else value_x,
        value_y=value_y,
        value_anchor=value_anchor,
    )


def _shunt_resistor(s: Canvas, slot: str, x: float) -> None:
    body = s.new()
    body.resistor(x, _MID)
    body.wire(x, _Y_L, x, _MID - 50)
    body.wire(x, _MID + 50, x, _Y_N)
    s.slot_group(slot, x - 36, _MID + 6, body, value_x=x + 20, value_anchor="start")


def _series_choke(s: Canvas, slot: str, x: float, y: float) -> None:
    body = s.new()
    body.inductor(x, y)
    s.slot_group(slot, x, y - 28, body, value_x=x + 68, value_y=y - 28, value_anchor="start")


def _cy_pair(s: Canvas, x: float) -> None:
    """Series Y pair between the rails with right-facing ground at midpoint."""
    cy1 = s.new()
    cy1.cap(x, 170)
    cy1.wire(x, _Y_L, x, 148)
    cy1.wire(x, 192, x, _MID)
    s.slot_group("CY1", x - 40, 176, cy1, value_x=x + 22, value_anchor="start")
    cy2 = s.new()
    cy2.cap(x, 310)
    cy2.wire(x, _Y_N, x, 332)
    cy2.wire(x, 288, x, _MID)
    s.slot_group("CY2", x - 40, 316, cy2, value_x=x + 22, value_anchor="start")
    s.ground_h(x, _MID)
    s.text(x + 56, _MID - 20, "PE")


def _build(order_code: str, s: Canvas) -> None:
    _terminals(s)
    variant = order_code in {"7449981-1", "7449981-2", "7449981-3", "7449981-4"}
    if order_code == "7449981" or variant:
        _rails(s, [420], [(378, 462)], [(378, 462)])
        _shunt_resistor(s, "R", 150)
        _shunt_cap(s, "CX" if variant else "CX1", 250)
        _cmc(s, "CMC", 420)
        if not variant:
            _shunt_cap(s, "CX2", 600)
        _cy_pair(s, 700)
    elif order_code == "7449982":
        _rails(s, [400], [(358, 442), (658, 742)], [(358, 442), (658, 742)])
        _shunt_resistor(s, "R", 140)
        _shunt_cap(s, "CX", 240)
        _cmc(s, "CMC", 400)
        _cy_pair(s, 520)
        _series_choke(s, "L1", 700, _Y_L)
        _series_choke(s, "L2", 700, _Y_N)
    elif order_code == "7449983":
        _rails(s, [260, 720], [(218, 302), (678, 762)], [(218, 302), (678, 762)])
        _shunt_cap(s, "CX1", 140)
        _cmc(s, "CMC1", 260)
        _shunt_cap(s, "CX2", 360)
        _cy_pair(s, 480)
        _shunt_cap(s, "CX3", 590)
        _cmc(s, "CMC2", 720)
        _shunt_cap(s, "CX4", 810)
        # two red boxes around the pi stages, shared title on top
        if isinstance(s, Svg):
            # alternative second stage, toggled by the frontend
            alt1, alt2 = s.new(), s.new()
            alt1.inductor(700, _CMC_TOP)
            alt2.inductor(700, _CMC_BOT)
            s.add('<g class="second-stage-alt" data-alt="diff" style="display:none">')
            s.slot_group("L1", 700, _CMC_TOP - 30, alt1, value_x=778, value_y=_CMC_TOP - 30, value_anchor="start")
            s.slot_group("L2", 700, _CMC_BOT + 30, alt2, value_x=778, value_y=_CMC_BOT + 30, value_anchor="start")
            s.add("</g>")
    elif order_code == "7449984":
        _rails(s, [520], [(100, 180), (478, 562)], [(478, 562)])
        fuse = s.new()
        fuse.fuse(140, _Y_L)
        s.slot_group("F", 140, _Y_L + 32, fuse)
        vdr = s.new()
        vdr.vdr(220, _MID)
        vdr.wire(220, _Y_L, 220, _MID - 50)
        vdr.wire(220, _MID + 50, 220, _Y_N)
        s.slot_group("VDR", 176, _MID + 6, vdr, value_x=252, value_anchor="start")
        _shunt_cap(s, "CX1", 310, value_y=292)
        _shunt_resistor(s, "R", 390)
        _cmc(s, "CMC", 520)
        _shunt_cap(s, "CX2", 650)
        _cy_pair(s, 760)
    else:
        raise KeyError(order_code)


def schematic_svg(order_code: str) -> str:
    s = Svg()
    _build(order_code, s)
    return s.render(order_code)


def schematic_drawing(order_code: str, values: dict[str, tuple[str, str]] | None = None) -> Drawing:
    """Vector drawing for the PDF, with populated series and order codes."""
    s = RlCanvas(values)
    _build(order_code, s)
    return s.drawing()
