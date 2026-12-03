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

Multi land patterns: one slot maps to several alternative EAGLE elements. The
first is the default layout position; every compatible order code receives its
own verified pad registration, STEP orientation, and body center.
"""

from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

from emc_filter.core.boards import get_board
from emc_filter.core.eagle import (
    element_contacts,
    element_pads,
    extract_board_graphics,
    parse_brd,
    register_footprint_to_board,
)

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "frontend/public/assets/boards"
OUT = REPO / "backend/src/emc_filter/data/layouts.json"

# board order code -> (source file stem, {slot: [EAGLE elements, first = used]})
FOOTPRINT_DIR = REPO / "backend/src/emc_filter/data/footprints"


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


def part_allowed(slot, item: dict) -> bool:
    if slot.fixed_part:
        return item["part_id"] == slot.fixed_part
    kind = slot.kind
    if kind == "x_cap":
        accepted = item["kind"] == "capacitor" and item.get("safety_class") == "X2"
    elif kind == "y_cap":
        accepted = item["kind"] == "capacitor" and "Y" in (item.get("safety_class") or "")
    elif kind == "smt_cap":
        accepted = item["kind"] == "capacitor"
    elif kind in {"fuse", "vdr"}:
        accepted = item["kind"] == "protection" and item.get("protection_kind") == kind
    else:
        accepted = item["kind"] == kind
    if not accepted:
        return False
    if slot.allowed_series and item["series"] not in slot.allowed_series:
        return False
    return not slot.allowed_order_prefixes or any(
        (item.get("order_code") or "").startswith(prefix) for prefix in slot.allowed_order_prefixes
    )


def registration_error(kicad_pads, eagle_contacts, transform) -> float:
    rotation, tx, ty, axis = transform
    angle = math.radians(rotation)
    error = 0.0
    for _, x, y in kicad_pads:
        if axis == "x":
            x = -x
        elif axis == "y":
            y = -y
        px = x * math.cos(angle) - y * math.sin(angle) + tx
        py = x * math.sin(angle) + y * math.cos(angle) + ty
        error += min((px - contact["x"]) ** 2 + (py - contact["y"]) ** 2 for contact in eagle_contacts)
    return math.sqrt(error / len(kicad_pads))


def compose_step_orientation(registration):
    """Compose KiCad registration with the STEP files' intrinsic Y flip."""
    rotation, tx, ty, axis = registration
    angle = math.radians(rotation)
    mirror = (
        np.array([[-1.0, 0.0], [0.0, 1.0]])
        if axis == "x"
        else np.array([[1.0, 0.0], [0.0, -1.0]])
        if axis == "y"
        else np.eye(2)
    )
    rotate = np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]])
    step_y_flip = np.array([[1.0, 0.0], [0.0, -1.0]])
    combined = rotate @ mirror @ step_y_flip
    if np.linalg.det(combined) < 0:
        combined = combined @ step_y_flip
        model_mirror = "y"
    else:
        model_mirror = ""
    model_rotation = math.degrees(math.atan2(combined[1, 0], combined[0, 0])) % 360
    return model_rotation, tx, ty, model_mirror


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
    kit = json.loads((REPO / "backend/src/emc_filter/data/components.json").read_text())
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
            per_part = {}
            compatible = []
            slot_info = get_board(order_code).slot(slot)
            for item in kit:
                if not part_allowed(slot_info, item):
                    continue
                fp = item.get("footprint")
                if not fp:
                    compatible.append(item["part_id"])
                    continue
                kp = kicad_pads_for_package(fp)
                if not kp:
                    continue
                candidates = []
                for match in entries:
                    contacts = element_contacts(root, match)
                    if len(contacts) != len(kp):
                        continue
                    ep = [(contact["name"], contact["x"], contact["y"]) for contact in contacts]
                    registration = register_footprint_to_board(kp, ep)
                    candidates.append((registration_error(kp, contacts, registration), match, contacts, registration))
                if not candidates:
                    continue
                error, match, ep, registration = min(candidates, key=lambda candidate: candidate[0])
                is_smd = all(contact["kind"] == "smd" for contact in ep)
                if error > (0.35 if is_smd else 0.025):
                    continue
                model_rotation = None
                model_mirror = None
                if not is_smd:
                    model_rotation, _, _, model_mirror = compose_step_orientation(registration)
                compatible.append(item["part_id"])
                r2, tx2, ty2, a2 = registration
                placement = re.fullmatch(r"(M?)R([-+]?\d+(?:\.\d+)?)", match.rot)
                if not placement:
                    raise ValueError(f"unsupported EAGLE rotation {match.rot!r}")
                per_part[item["part_id"]] = {
                    "rot": r2,
                    "tx": round(tx2 - ox, 4),
                    "ty": round(ty2 - oy, 4),
                    "mirror": a2 or "",
                    "placement_rot": float(placement.group(2)),
                    "placement_mirror": "x" if placement.group(1) else "",
                    "body_tx": round(match.x - ox, 4),
                    "body_ty": round(match.y - oy, 4),
                    "registration_error_mm": round(error, 6),
                    "model_rot": model_rotation,
                    "model_mirror": model_mirror,
                    "mounting": "smd" if is_smd else "tht",
                    "eagle_element": match.name,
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
                "compatible_parts": compatible,
            }
            if transform is not None:
                slots[slot]["model_transform"] = transform
            if per_part:
                slots[slot]["transforms"] = per_part
        holes = []
        for h in root.findall("./drawing/board/plain/hole"):
            holes.append(
                {
                    "x": round(float(h.get("x")) - ox, 3),
                    "y": round(float(h.get("y")) - oy, 3),
                    "drill": float(h.get("drill")),
                }
            )
        graphics = extract_board_graphics(path, (ox, oy))
        layouts[order_code] = {
            "size_mm": [round(v, 3) for v in board.size_mm],
            "outline": [[round(x, 3), round(y, 3)] for x, y in board.outline_mm],
            "source": path.name,
            "slots": slots,
            "holes": holes,
            **graphics,
        }
        print(f"{order_code}: {board.size_mm[0]:.1f} x {board.size_mm[1]:.1f} mm, {len(slots)} slots")
    OUT.write_text(json.dumps(layouts, indent=2) + "\n")
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
