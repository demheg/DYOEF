"""PDF design summary: schematic, insertion-loss chart, board render and BOM.

Pure reportlab (vector graphics throughout): title block, operating
conditions, board photo, the same vector schematic the UI shows, a DM+CM
insertion loss chart, a parametric isometric board render and the BOM.
"""

from __future__ import annotations

import io
import math
from datetime import date
from importlib import resources

from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing, Line, Polygon, PolyLine, Rect, String
from reportlab.lib.colors import Color, HexColor, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry
from emc_filter.core.schematics import schematic_drawing
from emc_filter.core.simulate import SimConditions, SweepPoint

WE_RED = HexColor("#cc0000")
DM_COLOR = HexColor("#cc0000")
CM_COLOR = HexColor("#333333")
GREY = HexColor("#666666")


def _fmt_eng(value: float, unit: str) -> str:
    for prefix, scale in (("M", 1e6), ("k", 1e3), ("", 1.0), ("m", 1e-3), ("u", 1e-6), ("n", 1e-9), ("p", 1e-12)):
        if abs(value) >= scale:
            return f"{value / scale:.3g} {prefix}{unit}"
    return f"{value:.3g} {unit}"


# ---------------------------------------------------------------------------
# vector insertion-loss chart


def _chart_drawing(sweeps: dict[str, list[SweepPoint]], w: float = 700, h: float = 250) -> Drawing:
    d = Drawing(w, h)
    left, bottom, right, top = 52, 34, w - 16, h - 16
    d.add(Rect(0, 0, w, h, fillColor=white, strokeColor=None))
    d.add(Rect(left, bottom, right - left, top - bottom, fillColor=None, strokeColor=GREY, strokeWidth=0.8))

    all_pts = [p for pts in sweeps.values() for p in pts]
    if not all_pts:
        return d
    f_lo = min(p.frequency_hz for p in all_pts)
    f_hi = max(p.frequency_hz for p in all_pts)
    il_lo, il_hi = min(p.insertion_loss_db for p in all_pts), max(p.insertion_loss_db for p in all_pts)
    span = max(10.0, il_hi - il_lo)
    il_lo, il_hi = il_lo - 0.05 * span, il_hi + 0.08 * span

    def px(f: float) -> float:
        return left + (math.log10(f) - math.log10(f_lo)) / (math.log10(f_hi) - math.log10(f_lo)) * (right - left)

    def py(il: float) -> float:
        return bottom + (il - il_lo) / (il_hi - il_lo) * (top - bottom)

    # grid: decade ticks + rounded IL ticks
    for dec in range(int(math.floor(math.log10(f_lo))), int(math.ceil(math.log10(f_hi))) + 1):
        f = 10.0**dec
        if f_lo <= f <= f_hi:
            x = px(f)
            d.add(Line(x, bottom, x, top, strokeColor=HexColor("#dddddd"), strokeWidth=0.5))
            d.add(String(x, bottom - 14, _fmt_eng(f, "Hz"), fontSize=8, textAnchor="middle", fillColor=GREY))
    step = max(5.0, round(span / 6 / 5) * 5)
    tick = math.floor(il_lo / step) * step
    while tick <= il_hi:
        if il_lo <= tick <= il_hi:
            y = py(tick)
            d.add(Line(left, y, right, y, strokeColor=HexColor("#eeeeee"), strokeWidth=0.5))
            d.add(String(left - 6, y - 3, f"{tick:g}", fontSize=8, textAnchor="end", fillColor=GREY))
        tick += step
    d.add(String(left - 34, (top + bottom) / 2, "Insertion loss [dB]", fontSize=9, fillColor=GREY))
    d.add(String((left + right) / 2, 4, "Frequency [Hz]", fontSize=9, textAnchor="middle", fillColor=GREY))

    for mode, color, label in (("dm", DM_COLOR, "Differential mode"), ("cm", CM_COLOR, "Common mode")):
        pts = sweeps.get(mode, [])
        if len(pts) < 2:
            continue
        coords: list[float] = []
        for p in pts:
            coords += [px(p.frequency_hz), py(p.insertion_loss_db)]
        d.add(PolyLine(coords, fillColor=None, strokeColor=color, strokeWidth=1.5))
        d.add(
            Line(
                right - 150,
                top - 14 - (0 if mode == "dm" else 14),
                right - 132,
                top - 14 - (0 if mode == "dm" else 14),
                strokeColor=color,
                strokeWidth=2,
            )
        )
        d.add(String(right - 126, top - 17 - (0 if mode == "dm" else 14), label, fontSize=8, fillColor=color))
    return d


# ---------------------------------------------------------------------------
# isometric board render


def _iso(x: float, y: float, z: float) -> tuple[float, float]:
    return (x - y) * math.cos(math.radians(30)), (x + y) * 0.5 - z * 1.4


def _iso_box(d: Drawing, x, y, z, dx, dy, dz, color: Color, ox: float, oy: float, s: float) -> None:
    """Draw the three visible faces of an axis-aligned box."""
    top = [_iso(x, y, z + dz), _iso(x + dx, y, z + dz), _iso(x + dx, y + dy, z + dz), _iso(x, y + dy, z + dz)]
    side_r = [_iso(x + dx, y, z), _iso(x + dx, y + dy, z), _iso(x + dx, y + dy, z + dz), _iso(x + dx, y, z + dz)]
    side_f = [_iso(x, y + dy, z), _iso(x + dx, y + dy, z), _iso(x + dx, y + dy, z + dz), _iso(x, y + dy, z + dz)]

    def poly(pts, shade: float) -> None:
        coords: list[float] = []
        for px, py in pts:
            coords += [ox + px * s, oy + py * s]
        c = Color(color.red * shade, color.green * shade, color.blue * shade)
        d.add(Polygon(coords, fillColor=c, strokeColor=HexColor("#333333"), strokeWidth=0.4))

    poly(side_f, 0.55)
    poly(side_r, 0.75)
    poly(top, 1.0)


_KIND_COLORS = {
    "cmc": "#b87333",
    "diff_choke": "#b87333",
    "x_cap": "#cc0000",
    "y_cap": "#1f4e9c",
    "smt_cap": "#b5651d",
    "resistor": "#d8c8a0",
    "fuse": "#eeeeee",
    "vdr": "#e8a000",
}


def _board_render_drawing(board: Board, assignment: dict[str, LibraryEntry | None], w=700, h=250) -> Drawing:
    d = Drawing(w, h)
    bw, bh = board.size_mm
    placed = {s: (x, y) for s, x, y in board.layout}
    # painter's algorithm: sort by depth key
    items = []
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        if entry is None or slot.slot_id not in placed:
            continue
        x, y = placed[slot.slot_id]
        dims = entry.part.dims_mm or [6, 6, 6]
        items.append((x + y, slot, entry, x, y, dims))
    # fit projection into the canvas: analytic bounds of the iso projection
    cos30 = math.cos(math.radians(30))
    min_x, max_x = -bh * cos30, bw * cos30
    min_y, max_y = -38 * 1.4, (bw + bh) * 0.5
    s = min((w - 30) / (max_x - min_x), (h - 30) / (max_y - min_y))
    ox = (w - (max_x - min_x) * s) / 2 - min_x * s
    oy = 15 - min_y * s
    # PCB slab first (it is at the back by definition)
    _iso_box(d, 0, 0, 0, bw, bh, 1.6, HexColor("#c8c8c8"), ox, oy, s)
    for _, slot, _entry, x, y, (dx, dy, dz) in sorted(items):
        _iso_box(
            d, x - dx / 2, y - dy / 2, 1.6, dx, dy, dz, HexColor(_KIND_COLORS.get(slot.kind, "#888888")), ox, oy, s
        )
        sx, sy = _iso(x, y, 1.6 + dz)
        d.add(String(ox + sx * s, oy + sy * s + 5, slot.slot_id, fontSize=8, textAnchor="middle", fillColor=black))
    return d


# ---------------------------------------------------------------------------
# document


def generate_pdf(
    board: Board,
    assignment: dict[str, LibraryEntry | None],
    conditions: SimConditions,
    sweeps: dict[str, list[SweepPoint]],
) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    W, H = A4
    margin = 18 * mm
    y = H - margin

    def line(text: str, dy: float = 5 * mm, size: int = 10, bold: bool = False) -> None:
        nonlocal y
        y -= dy
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(margin, y, text)

    c.setFillColor(WE_RED)
    c.rect(0, H - 8 * mm, W, 8 * mm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(margin, H - 5.5 * mm, "EMC Filter Design Summary - Design Kit 744998")
    c.setFillColor(black)
    y = H - 16 * mm

    line(f"{board.name} (order code {board.order_code})", 6 * mm, 13, bold=True)
    line(f"Date: {date.today().isoformat()}   |   Rating: {board.voltage_rating}, {board.mounting}", 5 * mm, 9)

    import tempfile

    photo_bytes = resources.files("emc_filter").joinpath(f"data/images/{board.order_code}.jpg").read_bytes()
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=True) as tmp:
        tmp.write(photo_bytes)
        tmp.flush()
        c.drawImage(tmp.name, W - margin - 62 * mm, y - 40 * mm, 62 * mm, 40 * mm, preserveAspectRatio=True, anchor="c")

    line("Operating conditions", 8 * mm, 11, bold=True)
    line(
        f"Source impedance Zs: {conditions.z_source_ohm:g} ohm   |   Load impedance ZL: {conditions.z_load_ohm:g} ohm",
        4.5 * mm,
        9,
    )
    line(
        f"Sweep: {_fmt_eng(conditions.f_start_hz, 'Hz')} - {_fmt_eng(conditions.f_stop, 'Hz')}"
        f"   |   Modes: differential and common mode",
        4.5 * mm,
        9,
    )

    y -= 34 * mm
    line("Filter schematic", 6 * mm, 11, bold=True)
    values = {
        slot.slot_id: (entry.part.series, entry.part.order_code or entry.part_id)
        for slot in board.slots
        if (entry := assignment.get(slot.slot_id)) is not None
    }
    drawing = schematic_drawing(board.order_code, values)
    scale = (W - 2 * margin) / drawing.width
    drawing.scale(scale, scale)
    drawing.width *= scale
    drawing.height *= scale
    renderPDF.draw(drawing, c, margin, y - drawing.height - 4 * mm)
    y -= drawing.height + 12 * mm

    line("Insertion loss (DM and CM)", 4 * mm, 11, bold=True)
    chart = _chart_drawing(sweeps)
    cscale = (W - 2 * margin) / chart.width
    chart.scale(cscale, cscale)
    renderPDF.draw(chart, c, margin, y - chart.height * cscale - 4 * mm)
    y -= chart.height * cscale + 12 * mm

    c.showPage()
    y = H - margin
    line("Reference board render (populated)", 6 * mm, 11, bold=True)
    render = _board_render_drawing(board, assignment)
    rscale = (W - 2 * margin) / render.width
    render.scale(rscale, rscale)
    renderPDF.draw(render, c, margin, y - render.height * rscale - 4 * mm)
    y -= render.height * rscale + 12 * mm

    line("Bill of materials", 9 * mm, 11, bold=True)
    y -= 3 * mm
    c.setFont("Helvetica-Bold", 9)
    for x, t in (
        (margin, "Slot"),
        (margin + 22 * mm, "Series"),
        (margin + 62 * mm, "Order code"),
        (margin + 102 * mm, "Key ratings"),
    ):
        c.drawString(x, y, t)
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        y -= 5 * mm
        c.setFont("Helvetica", 9)
        c.drawString(margin, y, slot.slot_id)
        if entry is None:
            c.drawString(margin + 22 * mm, y, "(not populated)")
            continue
        part = entry.part
        c.drawString(margin + 22 * mm, y, part.series)
        c.drawString(margin + 62 * mm, y, part.order_code or "TBD")
        ratings = []
        if getattr(part, "inductance_h", None):
            ratings.append(_fmt_eng(part.inductance_h, "H"))
        if getattr(part, "capacitance_f", None):
            ratings.append(_fmt_eng(part.capacitance_f, "F"))
        if getattr(part, "rated_current_a", None):
            ratings.append(f"{part.rated_current_a:g} A")
        if getattr(part, "rated_voltage_v", None):
            ratings.append(str(part.rated_voltage_v))
        if getattr(part, "dcr_ohm", None):
            ratings.append(f"DCR {_fmt_eng(part.dcr_ohm, 'ohm')}")
        c.drawString(margin + 102 * mm, y, ", ".join(ratings))

    y -= 12 * mm
    line("Notes", 4 * mm, 10, bold=True)
    for t in (
        "Evaluation boards are for test and evaluation only; do not install in the final application.",
        "Component models: Wuerth Elektronik LTspice-Library (public). Board render is a reference",
        "placement, not the original gerber data. Insertion loss: 20*log10(|Vload,no filter|/|Vload,filter|).",
    ):
        line(t, 4.2 * mm, 8)

    c.save()
    return buf.getvalue()
