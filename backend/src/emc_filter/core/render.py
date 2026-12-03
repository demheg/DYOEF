"""Rasterize EAGLE copper data into an exact texture image for the 3D board.

Drawing every copper feature as a 3D mesh causes triangulation artifacts on
complex pours. Instead, we render the copper as a 2D texture (top and bottom
of the board) and map it onto the slab in three.js.
"""

from __future__ import annotations

from PIL import Image, ImageDraw

COPPER = (201, 162, 39, 255)  # #c9a227, opaque


def render_copper_png(board: dict, out_path, pixels_per_mm: float = 16.0) -> None:
    w, h = board["size_mm"]
    width = max(1, round(w * pixels_per_mm))
    height = max(1, round(h * pixels_per_mm))
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    def xy(x: float, y: float) -> tuple[float, float]:
        return (x * pixels_per_mm, y * pixels_per_mm)

    for t in board.get("traces", []):
        kind = t["kind"]
        if kind in ("wire", "wire_bottom"):
            x1, y1 = xy(t["x1"], t["y1"])
            x2, y2 = xy(t["x2"], t["y2"])
            lw = max(1, round((t.get("width") or 0.254) * pixels_per_mm))
            dr.line([x1, y1, x2, y2], fill=COPPER, width=lw)
        elif kind in ("polygon", "polygon_bottom"):
            # pours sit under the soldermask: subdued, not fully hidden
            dr.polygon([xy(x, y) for x, y in t["vertices"]], fill=(201, 162, 39, 110))
        elif kind in ("rect", "rect_bottom"):
            x1, y1 = xy(t["x1"], t["y1"])
            x2, y2 = xy(t["x2"], t["y2"])
            dr.rectangle([x1, y1, x2, y2], fill=COPPER)

    img.save(out_path)
