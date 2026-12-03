"""Extract real board layouts from the WE EAGLE design files.

Reads the .brd files (Autodesk EAGLE XML) supplied for design kit 744998 and
writes ``src/emc_filter/data/layouts.json``: board outline size and the
position of every component slot, normalized to the board origin (lower-left
of the Dimension outline), in mm, x right / y up.

Slot-to-element mapping was validated against the .sch netlists:
- Linefilter_Rev16d        = 7449981 (also the four 7339981-x size variants)
- Differentialfilter_Rev16b = 7449982
- DC_2stepCMC_Filter_Rev16c = 7449983
- Multiple-Line-Filter_Rev17b = 7449984

Multi land patterns: one slot maps to several alternative EAGLE elements; we
keep the first (smallest footprint) as the render position and record all
alternatives in "also".
"""

from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from emc_filter.core.eagle import element_pads, extract_traces_and_pads, parse_brd, register_footprint_to_board
from emc_filter.core.render import render_copper_png

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "frontend/public/assets/boards"
OUT = REPO / "backend/src/emc_filter/data/layouts.json"

# board order code -> (source file stem, {slot: [EAGLE elements, first = used]})
FOOTPRINT_DIR = REPO / "backend/src/emc_filter/data/footprints"


def extract_silkscreen(root: ET.Element, origin: tuple[float, float]) -> list[dict]:
    """Collect board silk and place each package's local silk on the board."""
    ox, oy = origin
    silk = []

    def add_wire(wire: ET.Element, x_offset: float, y_offset: float,
                 angle: float = 0, mirrored: bool = False) -> None:
        radians = math.radians(angle)

        def place(x: float, y: float) -> tuple[float, float]:
            if mirrored:
                x = -x
            return (
                round(x_offset + x * math.cos(radians) - y * math.sin(radians) - ox, 3),
                round(y_offset + x * math.sin(radians) + y * math.cos(radians) - oy, 3),
            )

        x1, y1 = place(float(wire.get("x1")), float(wire.get("y1")))
        x2, y2 = place(float(wire.get("x2")), float(wire.get("y2")))
        silk.append({
            "kind": "wire", "layer": wire.get("layer"),
            "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "width": float(wire.get("width") or 0.127),
            "curve": float(wire.get("curve") or 0),
        })

    def add_text(text: ET.Element, x_offset: float, y_offset: float,
                 angle: float = 0, mirrored: bool = False) -> None:
        content = (text.text or "").strip()
        if not content:
            return
        radians = math.radians(angle)
        x, y = float(text.get("x")), float(text.get("y"))
        if mirrored:
            x = -x
        silk.append({
            "kind": "text", "layer": text.get("layer"), "text": content,
            "x": round(x_offset + x * math.cos(radians) - y * math.sin(radians) - ox, 3),
            "y": round(y_offset + x * math.sin(radians) + y * math.cos(radians) - oy, 3),
            "size": float(text.get("size") or 1.0),
        })

    layers = ("21", "22", "102", "103")
    for layer in layers:
        for wire in root.findall(f"./drawing/board/plain/wire[@layer='{layer}']"):
            add_wire(wire, 0, 0)
        for text in root.findall(f"./drawing/board/plain/text[@layer='{layer}']"):
            add_text(text, 0, 0)

    packages = {
        package.get("name"): package
        for package in root.findall("./drawing/board/libraries/library/packages/package")
    }
    for element in root.findall("./drawing/board/elements/element"):
        package = packages.get(element.get("package"))
        if package is None:
            continue
        rotation = element.get("rot", "R0")
        match = re.fullmatch(r"(M?R)([-+]?\d+(?:\.\d+)?)", rotation)
        if not match:
            raise ValueError(f"unsupported EAGLE element rotation {rotation!r}")
        mirrored = match.group(1).startswith("M")
        angle = float(match.group(2))
        x_offset = float(element.get("x"))
        y_offset = float(element.get("y"))
        for layer in layers:
            for wire in package.findall(f".//wire[@layer='{layer}']"):
                add_wire(wire, x_offset, y_offset, angle, mirrored)
            for text in package.findall(f".//text[@layer='{layer}']"):
                add_text(text, x_offset, y_offset, angle, mirrored)
    return silk


def kicad_pads_for_package(package: str) -> list[tuple[str, float, float]]:
    """Pad coordinates from the matching KiCad footprint (same WE package name)."""
    import re as _re

    def norm(s: str) -> str:
        return s.lower().replace("_", "-")

    candidates = [p for p in sorted(FOOTPRINT_DIR.glob("*.kicad_mod")) if norm(package) in norm(p.name)]
    if not candidates:
        return []
    text = candidates[0].read_text()
    return [
        (m.group(1), float(m.group(2)), float(m.group(3)))
        for m in _re.finditer(r'\(pad "(\d+)"[^()]*\(at ([-\d.]+) ([-\d.]+)\)', text)
    ]


BOARDS = {
    "7449981": (
        "Design your EMC-Filter_Linefilter_Rev16d",
        {
            "R": ["R1"],
            "CX1": ["C5", "C6", "C7"],
            "CMC": ["L1"],
            "CX2": ["C8", "C9", "C10"],
            "CY1": ["C3"],
            "CY2": ["C4"],
        },
    ),
    "7449981-1": (
        "Design your EMC-Filter_7339981-1",
        {
            "R": ["R1"],
            "CX": ["X1", "X2"],
            "CMC": ["L1"],
            "CY1": ["C1", "C4"],
            "CY2": ["C2", "C3"],
        },
    ),
    "7449981-2": (
        "Design your EMC-Filter_7339981-2",
        {
            "R": ["R1"],
            "CX": ["X1", "X2"],
            "CMC": ["L3"],  # variant 2 names the CMC L3
            "CY1": ["C1", "C4"],
            "CY2": ["C2", "C3"],
        },
    ),
    "7449981-3": (
        "Design your EMC-Filter_7339981-3",
        {
            "R": ["R1"],
            "CX": ["X1", "X2"],
            "CMC": ["L1"],
            "CY1": ["C1", "C4"],
            "CY2": ["C2", "C3"],
        },
    ),
    "7449981-4": (
        "Design your EMC-Filter_7339981-4",
        {
            "R": ["R1"],
            "CX": ["X1", "X2"],
            "CMC": ["L1"],
            "CY1": ["C1", "C4"],
            "CY2": ["C2", "C3"],
        },
    ),
    "7449984": (
        "DesignYourEMCFilter_Multiple-Line-Filter_Rev_17b",
        {
            "F": ["K1"],
            "VDR": ["RV1", "RV2", "RV3"],
            "CX1": ["C4", "C5", "C6"],
            "R": ["R1"],
            "CMC": ["L1", "L2", "L3", "L4", "L5"],
            "CX2": ["C1", "C2", "C3"],
            "CY1": ["CY1", "C9", "C11"],
            "CY2": ["CY2", "C10", "C12"],
        },
    ),
    "7449982": (
        "Design your EMC-Filter_Differentialfilter_Rev16b",
        {
            "R": ["R1"],
            "CX": ["C5", "C6", "C7"],
            "CMC": ["L10", "L2"],  # WE-CMB_L or WE-CMBH alternative footprints
            "CY1": ["C3"],
            "CY2": ["C4"],
            "L1": ["L3", "L6", "L7"],  # WE-FI alternatives; WE-TIS: L4, L8
            "L2": ["L1", "L5", "L11"],  # WE-TIS: L15, L16
        },
    ),
    "7449983": (
        "DC_2stepCMC_Filter_Rev16c",
        {
            "CX1": ["C1", "C2", "C3", "C4", "C5"],
            "CMC1": ["L1"],
            "CX2": ["C6", "C7", "C8", "C9", "C10"],
            "CY1": ["C16", "C17", "C18", "C19", "C20"],  # line A to GND
            "CY2": ["C11", "C12", "C13", "C14", "C15"],  # line B to GND
            "CX3": ["C21", "C22", "C23", "C24", "C25"],
            "CMC2": ["L2"],
            "L1": ["L3", "L7"],  # WE-PBF_7427932 alternative to CMC1
            "L2": ["L4", "L6"],  # WE-PBF_7427931
            "CX4": ["C26", "C27", "C28", "C29", "C30"],
        },
    ),
}


def main() -> None:
    layouts = {}
    for order_code, (stem, slot_map) in BOARDS.items():
        path = SRC / f"{stem}.brd"
        board = parse_brd(path)
        root = ET.parse(path).getroot()
        ox, oy = board.origin_mm
        by_name = {e.name: e for e in board.elements}
        slots = {}
        for slot, names in slot_map.items():
            entries = [by_name[n] for n in names if n in by_name]
            if not entries:
                raise SystemExit(f"{order_code}: no element for slot {slot}")
            e = entries[0]
            # for multi-size slots (e.g. CMC on 7449984) also compute a
            # transform for each kit part whose package matches an alternative
            per_part = {}
            if order_code == "7449984" and slot == "CMC":
                import json as _json
                kit = _json.loads((REPO / "backend/src/emc_filter/data/components.json").read_text())
                for item in kit:
                    if item["kind"] != "cmc":
                        continue
                    fp = item.get("footprint")
                    if not fp:
                        continue
                    # match alternative by size class (XS/S/M/L/XL)
                    size = fp.split("-")[-1].split("_")[0].lower()
                    match = next((x for x in entries if size in x.package.lower()), None)
                    if match is None:
                        continue
                    kp = kicad_pads_for_package(match.package)
                    if not kp:
                        continue
                    ep = element_pads(root, match)
                    if not ep:
                        continue
                    r2, tx2, ty2, a2 = register_footprint_to_board(kp, ep)
                    per_part[item["part_id"]] = {
                        "rot": r2,
                        "tx": round(tx2 - ox, 4),
                        "ty": round(ty2 - oy, 4),
                        "mirror": a2 or "",
                    }
            pads = kicad_pads_for_package(e.package)
            transform = None
            eagle_pads = element_pads(root, e)
            if pads and eagle_pads:
                rot, tx, ty, axis = register_footprint_to_board(pads, eagle_pads)
                # normalize to the board origin, same as the slot positions
                transform = {
                    "rot": rot,
                    "tx": round(tx - ox, 4),
                    "ty": round(ty - oy, 4),
                    "mirror": axis or "",
                }
            slots[slot] = {
                "x": round(e.x - ox, 3),
                "y": round(e.y - oy, 3),
                "rot": e.rot,
                "package": e.package,
                "also": [x.name for x in entries[1:]],
            }
            if transform is not None:
                slots[slot]["model_transform"] = transform
            if per_part:
                slots[slot]["transforms"] = per_part
        holes = []
        for h in root.findall("./drawing/board/plain/hole"):
            holes.append({
                "x": round(float(h.get("x")) - ox, 3),
                "y": round(float(h.get("y")) - oy, 3),
                "drill": float(h.get("drill")),
            })
        traces, pads = extract_traces_and_pads(path)
        root = ET.parse(path).getroot()
        silkscreen = extract_silkscreen(root, (ox, oy))
        for t in traces:
            if t["kind"] in ("wire", "wire_bottom", "rect", "rect_bottom"):
                t["x1"], t["y1"] = round(t["x1"] - ox, 3), round(t["y1"] - oy, 3)
                t["x2"], t["y2"] = round(t["x2"] - ox, 3), round(t["y2"] - oy, 3)
            elif t["kind"] == "via":
                t["x"], t["y"] = round(t["x"] - ox, 3), round(t["y"] - oy, 3)
            else:
                t["vertices"] = [[round(x - ox, 3), round(y - oy, 3)] for x, y in t["vertices"]]
        for pd in pads:
            pd["x"], pd["y"] = round(pd["x"] - ox, 3), round(pd["y"] - oy, 3)
        layouts[order_code] = {
            "size_mm": [round(v, 3) for v in board.size_mm],
            "outline": [[round(x, 3), round(y, 3)] for x, y in board.outline_mm],
            "source": path.name,
            "slots": slots,
            "holes": holes,
            "traces": traces,
            "pads": pads,
            "silkscreen": silkscreen,
        }
        # exact copper texture (top and bottom) as a PNG asset for the UI
        tex_dir = REPO / "frontend/public/assets/boards/textures"
        tex_dir.mkdir(parents=True, exist_ok=True)
        render_copper_png(layouts[order_code], tex_dir / f"{order_code}.png")
        print(f"{order_code}: {board.size_mm[0]:.1f} x {board.size_mm[1]:.1f} mm, "
              f"{len(slots)} slots")
    OUT.write_text(json.dumps(layouts, indent=2) + "\n")
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
