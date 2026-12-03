"""Readers for the public Autodesk EAGLE XML design files (.brd / .sch)."""

from __future__ import annotations

import math
import re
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
    dimension = root.findall("./drawing/board/plain/wire[@layer='20']")
    xs = [float(w.get(attr, "0")) for w in dimension for attr in ("x1", "x2")]
    ys = [float(w.get(attr, "0")) for w in dimension for attr in ("y1", "y2")]
    if not xs:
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
        pins = [(p.get("part", ""), p.get("pin", "")) for p in net.findall(".//pinref")]
        nets.setdefault(name, []).extend(pins)
    return SchematicFile(nets)


def _rotation(rot: str | None) -> tuple[float, bool]:
    match = re.fullmatch(r"(M?R)([-+]?\d+(?:\.\d+)?)", rot or "R0")
    if not match:
        raise ValueError(f"unsupported EAGLE rotation {rot!r}")
    return float(match.group(2)), match.group(1).startswith("M")


def _rotate(px: float, py: float, rot: str) -> tuple[float, float]:
    """Rotate a package-local point by an orthogonal EAGLE element rotation."""
    angle, mirrored = _rotation(rot)
    if mirrored:
        px = -px
    radians = math.radians(angle)
    return px * math.cos(radians) - py * math.sin(radians), px * math.sin(radians) + py * math.cos(radians)


def _unit_mm(value: str) -> float:
    match = re.fullmatch(r"([-+]?\d+(?:\.\d+)?)(mm|mil|in)?", value)
    if not match:
        raise ValueError(f"unsupported EAGLE design-rule unit {value!r}")
    number = float(match.group(1))
    unit = match.group(2) or "mm"
    return number * {"mm": 1.0, "mil": 0.0254, "in": 25.4}[unit]


def _auto_diameter(drill: float, rules: dict[str, str], kind: str, side: str) -> float:
    if kind == "via":
        ratio_name, min_name, max_name = "rvViaOuter", "rlMinViaOuter", "rlMaxViaOuter"
    else:
        ratio_name = f"rvPad{side}"
        min_name, max_name = f"rlMinPad{side}", f"rlMaxPad{side}"
    ratio = float(rules.get(ratio_name, "0.25"))
    minimum = _unit_mm(rules.get(min_name, "0.2286"))
    maximum = _unit_mm(rules.get(max_name, "0.508"))
    restring = min(max(drill * ratio, minimum), maximum)
    return drill + 2 * restring


def _copper_kind(kind: str, layer: str) -> str:
    return f"{kind}_bottom" if layer == "16" else kind


def extract_board_graphics(path: str | Path, origin: tuple[float, float]) -> dict[str, list[dict]]:
    """Extract visible board and package geometry without merging or redrawing it.

    Coordinates are normalized to the Dimension outline's lower-left corner.
    Package placement, mirroring, rotations, curved vertices and EAGLE's
    design-rule-derived annular rings are resolved here. The returned records
    retain their source layer and package so clients can apply the appropriate
    copper, solder-mask or silkscreen appearance.
    """
    root = ET.parse(path).getroot()
    board = root.find("./drawing/board")
    if board is None:
        raise ValueError(f"not an EAGLE board: {path}")
    ox, oy = origin
    traces: list[dict] = []
    pads: list[dict] = []
    silkscreen: list[dict] = []
    solder_mask: list[dict] = []
    rules = {p.get("name", ""): p.get("value", "") for p in board.findall("./designrules/param")}
    layers = {layer.get("number", ""): layer.get("name", "") for layer in root.findall("./drawing/layers/layer")}
    print_names = {"tplace", "bplace", "tprint", "bprint", "customsilk"}
    silk_layers = {number for number, name in layers.items() if name.lower() in print_names}
    mirrored_layers = {"1": "16", "16": "1", "21": "22", "22": "21", "29": "30", "30": "29"}

    def side(layer: str) -> str:
        return "bottom" if layers.get(layer, "").lower() in {"bottom", "bplace", "bprint", "bstop"} else "top"

    def point(x: float, y: float, dx: float, dy: float, angle: float, mirrored: bool) -> tuple[float, float]:
        if mirrored:
            x = -x
        radians = math.radians(angle)
        return (
            round(dx + x * math.cos(radians) - y * math.sin(radians) - ox, 6),
            round(dy + x * math.sin(radians) + y * math.cos(radians) - oy, 6),
        )

    def emit(
        element: ET.Element,
        layer: str,
        source: str,
        dx: float = 0,
        dy: float = 0,
        angle: float = 0,
        mirrored: bool = False,
    ) -> None:
        layer = mirrored_layers.get(layer, layer) if mirrored else layer
        kind = element.tag
        base: dict = {"layer": layer, "source": source, "side": side(layer)}
        if kind == "wire":
            x1, y1 = point(float(element.get("x1", "0")), float(element.get("y1", "0")), dx, dy, angle, mirrored)
            x2, y2 = point(float(element.get("x2", "0")), float(element.get("y2", "0")), dx, dy, angle, mirrored)
            curve = float(element.get("curve") or 0)
            base.update(
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2,
                width=float(element.get("width") or 0),
                curve=-curve if mirrored else curve,
                cap=element.get("cap", "round"),
            )
        elif kind == "polygon":
            vertices = []
            for vertex in element.findall("vertex"):
                x, y = point(float(vertex.get("x", "0")), float(vertex.get("y", "0")), dx, dy, angle, mirrored)
                curve = float(vertex.get("curve") or 0)
                vertices.append([x, y, -curve if mirrored else curve])
            base["vertices"] = vertices
        elif kind == "rectangle":
            x1, y1 = float(element.get("x1", "0")), float(element.get("y1", "0"))
            x2, y2 = float(element.get("x2", "0")), float(element.get("y2", "0"))
            cx, cy = point((x1 + x2) / 2, (y1 + y2) / 2, dx, dy, angle, mirrored)
            local_angle = float(_rotation(element.get("rot"))[0])
            base.update(
                x1=(x1 - x2) / 2,
                y1=(y1 - y2) / 2,
                x2=(x2 - x1) / 2,
                y2=(y2 - y1) / 2,
                x=cx,
                y=cy,
                rot=angle + (-local_angle if mirrored else local_angle),
            )
            kind = "rect"
        elif kind == "circle":
            x, y = point(float(element.get("x", "0")), float(element.get("y", "0")), dx, dy, angle, mirrored)
            base.update(x=x, y=y, radius=float(element.get("radius", "0")), width=float(element.get("width") or 0))
        elif kind == "text":
            content = (element.text or "").strip()
            if not content:
                return
            x, y = point(float(element.get("x", "0")), float(element.get("y", "0")), dx, dy, angle, mirrored)
            local_angle = float(_rotation(element.get("rot"))[0])
            base.update(
                text=content,
                x=x,
                y=y,
                size=float(element.get("size") or 1),
                rot=angle + (-local_angle if mirrored else local_angle),
                align=element.get("align", "bottom-left"),
                ratio=float(element.get("ratio") or 8),
                mirrored=mirrored,
            )
        else:
            return

        base["kind"] = _copper_kind(kind, layer) if layer in {"1", "16"} else kind
        if layer in {"1", "16"}:
            traces.append(base)
        elif layer in silk_layers:
            silkscreen.append(base)
        elif layer in {"29", "30"}:
            solder_mask.append(base)

    def emit_container(container: ET.Element, source: str = "board", **transform) -> None:
        for element in container:
            layer = element.get("layer", "")
            if layer in {"1", "16", "29", "30"} | silk_layers:
                emit(element, layer, source, **transform)

    emit_container(board.find("plain"))
    for signal in board.findall("./signals/signal"):
        emit_container(signal)

    for via in board.findall("./signals/signal/via"):
        drill = float(via.get("drill", "0"))
        diameter = float(via.get("diameter") or 0)
        traces.append(
            {
                "kind": "via",
                "layer": via.get("extent", "1-16"),
                "source": "board",
                "x": round(float(via.get("x", "0")) - ox, 6),
                "y": round(float(via.get("y", "0")) - oy, 6),
                "drill": drill,
                "diameter": diameter or _auto_diameter(drill, rules, "via", "Top"),
                "shape": via.get("shape", "round"),
            }
        )

    packages = {p.get("name"): p for p in board.findall("./libraries/library/packages/package")}
    for placed in board.findall("./elements/element"):
        package = packages.get(placed.get("package", ""))
        if package is None:
            continue
        angle, mirrored = _rotation(placed.get("rot"))
        dx, dy = float(placed.get("x", "0")), float(placed.get("y", "0"))
        source = package.get("name", "")
        emit_container(package, source, dx=dx, dy=dy, angle=angle, mirrored=mirrored)

        for smd in package.findall("smd"):
            x, y = point(float(smd.get("x", "0")), float(smd.get("y", "0")), dx, dy, angle, mirrored)
            source_layer = smd.get("layer", "1")
            layer = mirrored_layers.get(source_layer, source_layer) if mirrored else source_layer
            local_angle = float(_rotation(smd.get("rot"))[0])
            pads.append(
                {
                    "kind": "smd",
                    "layer": layer,
                    "source": source,
                    "side": side(layer),
                    "name": smd.get("name", ""),
                    "x": x,
                    "y": y,
                    "dx": float(smd.get("dx", "0")),
                    "dy": float(smd.get("dy", "0")),
                    "rot": angle + (-local_angle if mirrored else local_angle),
                    "roundness": float(smd.get("roundness") or 0),
                }
            )
        for pad in package.findall("pad"):
            x, y = point(float(pad.get("x", "0")), float(pad.get("y", "0")), dx, dy, angle, mirrored)
            drill = float(pad.get("drill", "0"))
            diameter = float(pad.get("diameter") or 0)
            local_angle = float(_rotation(pad.get("rot"))[0])
            pads.append(
                {
                    "kind": "tht",
                    "layer": "1-16",
                    "source": source,
                    "name": pad.get("name", ""),
                    "x": x,
                    "y": y,
                    "drill": drill,
                    "diameter": diameter or _auto_diameter(drill, rules, "pad", "Top"),
                    "shape": pad.get("shape", "round"),
                    "rot": angle + (-local_angle if mirrored else local_angle),
                }
            )
    return {"traces": traces, "pads": pads, "silkscreen": silkscreen, "solder_mask": solder_mask}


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


def element_contacts(root, element) -> list[dict]:
    """THT and SMD contacts of an EAGLE element in board coordinates."""
    packages = {p.get("name"): p for p in root.findall(".//package")}
    pkg = packages.get(element.package)
    if pkg is None:
        return []
    out = []
    for kind in ("pad", "smd"):
        for contact in pkg.findall(kind):
            px, py = _rotate(float(contact.get("x", "0")), float(contact.get("y", "0")), element.rot)
            out.append(
                {
                    "name": contact.get("name", ""),
                    "x": element.x + px,
                    "y": element.y + py,
                    "kind": "tht" if kind == "pad" else "smd",
                    "drill": float(contact.get("drill") or 0),
                    "dx": float(contact.get("dx") or 0),
                    "dy": float(contact.get("dy") or 0),
                    "rot": element.rot,
                }
            )
    return out


def element_pads(root, element):
    """THT pad positions of an EAGLE element after its rotation."""
    return [
        (contact["name"], contact["x"], contact["y"])
        for contact in element_contacts(root, element)
        if contact["kind"] == "tht"
    ]
