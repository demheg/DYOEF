"""Minimal reader for Autodesk EAGLE XML design files (.brd / .sch).

Only what the tool needs: board outline + component placement from .brd, and
the netlist (net name -> part pins) from .sch for topology validation.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PlacedElement:
    name: str
    package: str
    x: float  # mm, EAGLE XML units
    y: float
    rot: str = "R0"


@dataclass
class BoardFile:
    size_mm: tuple[float, float]
    origin_mm: tuple[float, float]
    outline_mm: tuple[tuple[float, float], ...] = ()
    elements: list[PlacedElement] = field(default_factory=list)


@dataclass
class SchematicFile:
    nets: dict[str, list[tuple[str, str]]]  # net -> [(part, pin)]


def parse_brd(path: str | Path) -> BoardFile:
    root = ET.parse(path).getroot()
    elements = [
        PlacedElement(
            name=e.get("name", ""),
            package=e.get("package", ""),
            x=float(e.get("x", "0")),
            y=float(e.get("y", "0")),
            rot=e.get("rot", "R0"),
        )
        for e in root.findall("./drawing/board/elements/element")
    ]
    # Board-level Dimension wires live in <plain>; package outlines do not.
    dimension = root.findall("./drawing/board/plain/wire[@layer='20']")
    xs = [float(w.get(attr, "0")) for w in dimension for attr in ("x1", "x2")]
    ys = [float(w.get(attr, "0")) for w in dimension for attr in ("y1", "y2")]
    if not xs:  # fall back to component bounds
        xs = [e.x for e in elements] or [0.0]
        ys = [e.y for e in elements] or [0.0]
    ox, oy = min(xs), min(ys)
    outline: list[tuple[float, float]] = []
    if dimension:
        segments = [
            (
                (float(w.get("x1", "0")), float(w.get("y1", "0"))),
                (float(w.get("x2", "0")), float(w.get("y2", "0"))),
            )
            for w in dimension
        ]
        start, end = segments.pop(0)
        outline = [start, end]
        while segments and end != start:
            for index, (first, second) in enumerate(segments):
                if first == end:
                    end = second
                elif second == end:
                    end = first
                else:
                    continue
                outline.append(end)
                segments.pop(index)
                break
            else:
                raise ValueError(f"disconnected Dimension outline in {path}")
        if end != start:
            raise ValueError(f"open Dimension outline in {path}")
        outline.pop()
    return BoardFile(
        size_mm=(max(xs) - ox, max(ys) - oy),
        origin_mm=(ox, oy),
        outline_mm=tuple((x - ox, y - oy) for x, y in outline),
        elements=elements,
    )


def parse_sch(path: str | Path) -> SchematicFile:
    root = ET.parse(path).getroot()
    nets: dict[str, list[tuple[str, str]]] = {}
    for net in root.findall(".//net"):
        name = net.get("name", "")
        pins = [
            (p.get("part", ""), p.get("pin", "")) for p in net.findall(".//pinref")
        ]
        nets.setdefault(name, []).extend(pins)
    return SchematicFile(nets)


def _rotate(px: float, py: float, rot: str) -> tuple[float, float]:
    """Rotate a package-local point by the EAGLE element rotation."""
    if rot == "R90":
        return -py, px
    if rot == "R180":
        return -px, -py
    if rot == "R270":
        return py, -px
    return px, py


def extract_traces_and_pads(path):
    """Copper traces (layer 1 top) and all element pads from an EAGLE .brd file."""
    root = ET.parse(path).getroot()
    traces = []
    for w in root.findall(".//wire[@layer='1']"):
        traces.append({
            "kind": "wire",
            "x1": float(w.get("x1")), "y1": float(w.get("y1")),
            "x2": float(w.get("x2")), "y2": float(w.get("y2")),
            "width": float(w.get("width") or 0.254),
        })
    for poly in root.findall(".//polygon[@layer='1']"):
        vertices = [
            (float(v.get("x")), float(v.get("y"))) for v in poly.findall("vertex")
        ]
        traces.append({"kind": "polygon", "vertices": vertices})

    # fine trace rectangles on the top layer (EAGLE <rectangle>)
    for r in root.findall(".//rectangle[@layer='1']"):
        traces.append({
            "kind": "rect",
            "x1": float(r.get("x1")), "y1": float(r.get("y1")),
            "x2": float(r.get("x2")), "y2": float(r.get("y2")),
        })
    for r in root.findall(".//rectangle[@layer='16']"):
        traces.append({
            "kind": "rect_bottom",
            "x1": float(r.get("x1")), "y1": float(r.get("y1")),
            "x2": float(r.get("x2")), "y2": float(r.get("y2")),
        })

    # merge the fine trace rectangles into solid copper polygons (EAGLE
    # represents filled areas as many small rectangles; a union gives the
    # actual solid pour instead of a hatch pattern)
    try:
        from shapely.geometry import box as _box
        from shapely.ops import unary_union

        rects = [t for t in traces if t["kind"] in ("rect", "rect_bottom")]
        if rects:
            merged = unary_union([
                _box(min(t["x1"], t["x2"]), min(t["y1"], t["y2"]),
                     max(t["x1"], t["x2"]), max(t["y1"], t["y2"]))
                for t in rects
            ])
            for geom in merged.geoms if hasattr(merged, "geoms") else [merged]:
                traces.append({
                    "kind": "polygon" if all(t["kind"] == "rect" for t in rects) else "polygon_bottom",
                    "vertices": list(geom.exterior.coords),
                })
            traces = [t for t in traces if t["kind"] not in ("rect", "rect_bottom")]
    except ImportError:
        pass  # shapely unavailable: keep the individual rectangles

    # vias: plated through-holes on the board (only the <plain> section; the
    # <signals> section references the same vias again)
    for via in root.findall(".//via"):
        traces.append({
            "kind": "via",
            "x": float(via.get("x")),
            "y": float(via.get("y")),
            "drill": float(via.get("drill")),
            "diameter": float(via.get("diameter") or 0.0),
        })
    # the WE logo is a package element (copper pads/polygons)
    for el in root.findall(".//element"):
        if "LOGO" in (el.get("package") or "").upper():
            pkg = root.find(f".//package[@name='{el.get('package')}']")
            if pkg is not None:
                for poly in pkg.findall(".//polygon"):
                    traces.append({
                        "kind": "polygon",
                        "vertices": [
                            (float(v.get("x")) + float(el.get("x")), float(v.get("y")) + float(el.get("y")))
                            for v in poly.findall("vertex")
                        ],
                    })

    # bottom copper too (layer 16)
    for w in root.findall(".//wire[@layer='16']"):
        traces.append({
            "kind": "wire_bottom",
            "x1": float(w.get("x1")), "y1": float(w.get("y1")),
            "x2": float(w.get("x2")), "y2": float(w.get("y2")),
            "width": float(w.get("width") or 0.254),
        })
    for poly in root.findall(".//polygon[@layer='16']"):
        traces.append({
            "kind": "polygon_bottom",
            "vertices": [(float(v.get("x")), float(v.get("y"))) for v in poly.findall("vertex")],
        })

    # silkscreen: tPlace(21)/bPlace(22) and WE's tPrint(102)/bPrint(103)
    silk = []
    for layer in ("21", "22", "102", "103"):
        for w in root.findall(f".//wire[@layer='{layer}']"):
            silk.append({
                "kind": "wire", "layer": layer,
                "x1": float(w.get("x1")), "y1": float(w.get("y1")),
                "x2": float(w.get("x2")), "y2": float(w.get("y2")),
                "width": float(w.get("width") or 0.127),
            })
        for t in root.findall(f".//text[@layer='{layer}']"):
            if not t.text:
                continue
            silk.append({
                "kind": "text", "layer": layer, "text": t.text,
                "x": float(t.get("x")), "y": float(t.get("y")),
                "size": float(t.get("size") or 1.0),
            })

    # merge the fine trace rectangles into solid copper polygons (EAGLE
    # represents filled areas as many small rectangles; a union gives the
    # actual solid pour instead of a hatch pattern)
    try:
        from shapely.geometry import box as _box
        from shapely.ops import unary_union

        rects = [t for t in traces if t["kind"] in ("rect", "rect_bottom")]
        if rects:
            merged = unary_union([
                _box(min(t["x1"], t["x2"]), min(t["y1"], t["y2"]),
                     max(t["x1"], t["x2"]), max(t["y1"], t["y2"]))
                for t in rects
            ])
            for geom in merged.geoms if hasattr(merged, "geoms") else [merged]:
                traces.append({
                    "kind": "polygon" if all(t["kind"] == "rect" for t in rects) else "polygon_bottom",
                    "vertices": list(geom.exterior.coords),
                })
            traces = [t for t in traces if t["kind"] not in ("rect", "rect_bottom")]
    except ImportError:
        pass  # shapely unavailable: keep the individual rectangles

    # the WE logo is a package element (copper pads/polygons)
    for el in root.findall(".//element"):
        if "LOGO" in (el.get("package") or "").upper():
            pkg = root.find(f".//package[@name='{el.get('package')}']")
            if pkg is not None:
                for poly in pkg.findall(".//polygon"):
                    traces.append({
                        "kind": "polygon",
                        "vertices": [
                            (float(v.get("x")) + float(el.get("x")), float(v.get("y")) + float(el.get("y")))
                            for v in poly.findall("vertex")
                        ],
                    })

    # bottom copper too (layer 16)
    for w in root.findall(".//wire[@layer='16']"):
        traces.append({
            "kind": "wire_bottom",
            "x1": float(w.get("x1")), "y1": float(w.get("y1")),
            "x2": float(w.get("x2")), "y2": float(w.get("y2")),
            "width": float(w.get("width") or 0.254),
        })
    for poly in root.findall(".//polygon[@layer='16']"):
        traces.append({
            "kind": "polygon_bottom",
            "vertices": [(float(v.get("x")), float(v.get("y"))) for v in poly.findall("vertex")],
        })

    packages = {p.get("name"): p for p in root.findall(".//package")}
    pads = []
    for el in root.findall(".//element"):
        pkg = packages.get(el.get("package", ""))
        if pkg is None:
            continue
        ex, ey, rot = float(el.get("x")), float(el.get("y")), el.get("rot", "R0")
        for smd in pkg.findall(".//smd"):
            px, py = _rotate(float(smd.get("x")), float(smd.get("y")), rot)
            pads.append({
                "kind": "smd", "x": ex + px, "y": ey + py,
                "dx": float(smd.get("dx")), "dy": float(smd.get("dy")),
            })
        for pad in pkg.findall(".//pad"):
            px, py = _rotate(float(pad.get("x")), float(pad.get("y")), rot)
            pads.append({
                "kind": "tht", "x": ex + px, "y": ey + py,
                "drill": float(pad.get("drill")),
            })
    return traces, pads


def register_footprint_to_board(kicad_pads, eagle_pads):
    """Find rotation+translation aligning a KiCad footprint pad set with the
    EAGLE element's pad set. Pads are (name, x, y) in mm.

    Returns (rotation_degrees, tx, ty): board = R(rot) * kicad + t.
    """
    if not kicad_pads or not eagle_pads:
        return 0, 0.0, 0.0

    def rotate(pads, deg):
        out = []
        for name, x, y in pads:
            if deg == 90:
                out.append((name, -y, x))
            elif deg == 180:
                out.append((name, -x, -y))
            elif deg == 270:
                out.append((name, y, -x))
            else:
                out.append((name, x, y))
        return out

    def centroid(pads):
        return (
            sum(p[1] for p in pads) / len(pads),
            sum(p[2] for p in pads) / len(pads),
        )

    def error(rotated):
        # optimal translation = difference of centroids
        cxk, cyk = centroid(rotated)
        cxe, cye = centroid(eagle_pads)
        tx, ty = cxe - cxk, cye - cyk
        err = 0.0
        for _, x, y in rotated:
            d = min((x + tx - ex) ** 2 + (y + ty - ey) ** 2 for _, ex, ey in eagle_pads)
            err += d
        return err, tx, ty

    def mirror(pads, axis):
        if axis == "y":
            return [(n, x, -y) for n, x, y in pads]
        if axis == "x":
            return [(n, -x, y) for n, x, y in pads]
        return pads

    best = (0, 0.0, 0.0)
    best_err = float("inf")
    for deg in (0, 90, 180, 270):
        for axis in (None, "x", "y"):
            err, tx, ty = error(rotate(mirror(kicad_pads, axis), deg))
            if err < best_err:
                best_err, best = err, (deg, tx, ty, axis)
    return best


def element_pads(root, element):
    """Pad positions of an EAGLE element after its rotation, in file coords."""
    packages = {p.get("name"): p for p in root.findall(".//package")}
    pkg = packages.get(element.package)
    if pkg is None:
        return []
    out = []
    for pad in pkg.findall(".//pad"):
        px, py = _rotate(float(pad.get("x")), float(pad.get("y")), element.rot)
        out.append((pad.get("name"), element.x + px, element.y + py))
    return out
