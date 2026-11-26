"""KiCad export: generates a KiCad 7+ project bundle for the populated board.

Footprints are the genuine Würth Elektronik footprints from the public
WurthElektronik/KiCad-Library repository
(https://github.com/WurthElektronik/KiCad-Library), shipped under
``data/footprints/`` and embedded into the generated .kicad_pcb. The bundle
also contains the .kicad_mod files and the WE license terms.

Slot coordinates are a reference placement grid, not the original
evaluation-board gerber data (not publicly distributed).
"""

from __future__ import annotations

import re
import time
import uuid
from importlib import resources

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry

# slot pitch for the reference placement grid, in mm
_PITCH = 25.0
_ORIGIN_X = 60.0
_ORIGIN_Y = 60.0

# generic 2-pad placeholder for slots without a WE library footprint
_PLACEHOLDER = """(footprint "WE_EMC_Kit:{name}" (layer "F.Cu")
    (fp_text reference "REF**" (at 0 -3.5) (layer "F.SilkS")
      (effects (font (size 1 1) (thickness 0.15))))
    (fp_text value "{name}" (at 0 3.5) (layer "F.Fab")
      (effects (font (size 1 1) (thickness 0.15))))
    (pad "1" thru_hole circle (at -2.54 0) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask"))
    (pad "2" thru_hole circle (at 2.54 0) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask"))
  )"""

_KIND_PLACEHOLDER = {
    "x_cap": "C_X_radial",
    "y_cap": "C_Y_radial",
    "smt_cap": "C_SMD",
    "cmc": "L_CommonModeChoke",
    "diff_choke": "L_PowerInductor",
    "resistor": "R_axial",
    "fuse": "Fuse_THT",
    "vdr": "Varistor_disc",
}


def _load_footprint(name: str) -> str | None:
    try:
        return (
            resources.files("emc_filter")
            .joinpath(f"data/footprints/{name}.kicad_mod")
            .read_text("utf-8")
        )
    except FileNotFoundError:
        return None


def _instantiate(template: str, ref: str, value: str, x: float, y: float) -> str:
    """Embed a .kicad_mod footprint into a pcb: set ref/value and position."""
    s = template.strip()
    s = re.sub(r'\(fp_text reference "[^"]*"', f'(fp_text reference "{ref}"', s, count=1)
    s = re.sub(r'\(fp_text value "[^"]*"', f'(fp_text value "{value}"', s, count=1)
    placement = f'(layer "F.Cu")\n    (tedit {int(time.time()):X}) (tstamp {uuid.uuid4()})\n    (at {x:.3f} {y:.3f})'
    s = s.replace('(layer "F.Cu")', placement, 1)
    return s


def _slot_xy(index: int) -> tuple[float, float]:
    return _ORIGIN_X + index * _PITCH, _ORIGIN_Y


def used_footprints(board: Board, assignment: dict[str, LibraryEntry | None]) -> dict[str, str]:
    """footprint name -> .kicad_mod content for every populated slot."""
    result: dict[str, str] = {}
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        if entry is None:
            continue
        name = entry.part.footprint
        if name:
            content = _load_footprint(name)
            if content:
                result[name] = content
    return result


def _slot_positions(board: Board) -> dict[str, tuple[float, float]]:
    """Real EAGLE placements (y flipped to KiCad's down-positive axis)."""
    placed = {s: (x, board.size_mm[1] - y) for s, x, y in board.layout}
    for i, slot in enumerate(board.slots):
        if slot.slot_id not in placed:
            placed[slot.slot_id] = (_ORIGIN_X + i * _PITCH, _ORIGIN_Y)
    return placed


def generate_pcb(board: Board, assignment: dict[str, LibraryEntry | None]) -> str:
    positions = _slot_positions(board)
    footprints: list[str] = []
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        if entry is None:
            continue
        value = entry.part.order_code or entry.part_id
        x, y = positions[slot.slot_id]
        template = None
        if entry.part.footprint:
            template = _load_footprint(entry.part.footprint)
        if template is None:
            template = _PLACEHOLDER.format(name=_KIND_PLACEHOLDER[slot.kind])
        footprints.append(_instantiate(template, slot.slot_id, value, x, y))

    fp_text = "\n".join("  " + fp.replace("\n", "\n  ") for fp in footprints)
    return f"""(kicad_pcb (version 20221018) (generator "emc-filter-designer")
  (general (thickness 1.6))
  (paper "A4")
  (title_block (title "{board.order_code} {board.name}" (comment 1 "Reference placement - not the original WE gerber data")))
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (44 "Edge.Cuts" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup (pad_to_mask_clearance 0))
  (net 0 "")
  (net 1 "L")
  (net 2 "N")
  (net 3 "PE")
  (net 4 "Lo")
  (net 5 "No")
{fp_text}
)
"""


def generate_project() -> str:
    return """{
  "board": {"design_settings": {}, "layer_presets": []},
  "boards": [],
  "cvpcb": {"equivalence_files": []},
  "erc": {"erc_exclusions": [], "meta": {"version": 0}, "pin_map": [], "rule_severities": {}},
  "libraries": {"pinned_footprint_libs": ["WE_EMC_Kit"], "pinned_symbol_libs": ["we_emc_kit"]},
  "meta": {"filename": "design.kicad_pro", "version": 1},
  "net_settings": {"classes": [], "meta": {"version": 3}},
  "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
  "schematic": {"drawing": {}, "legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1}, "page_layout_descr_file": "", "plot_directory": "", "spice_adjust_passive_values": false, "spice_external_command": "spice \\\"%I\\\"", "subpart_first_id": 65, "subpart_id_separator": 0},
  "sheets": [],
  "text_variables": {}
}
"""


def generate_symbol_library(board: Board, assignment: dict[str, LibraryEntry | None]) -> str:
    """Minimal .kicad_sym library: one generic symbol per used part."""
    symbols: list[str] = []
    seen: set[str] = set()
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        if entry is None or entry.part_id in seen:
            continue
        seen.add(entry.part_id)
        value = entry.part.order_code or entry.part_id
        symbols.append(
            f"""  (symbol "{entry.part_id}" (pin_numbers hide) (pin_names (offset 0.254)) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{value}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{entry.part.footprint or ''}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://www.we-online.com" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  )"""
        )
    body = "\n".join(symbols)
    return (
        '(kicad_symbol_lib (version 20220914) (generator "emc-filter-designer")\n'
        f"{body}\n)\n"
    )


def generate_bundle(board: Board, assignment: dict[str, LibraryEntry | None]) -> dict[str, bytes]:
    """All files of the KiCad export, keyed by archive-relative path."""
    root = f"{board.order_code}_design"
    bundle: dict[str, bytes] = {
        f"{root}/design.kicad_pcb": generate_pcb(board, assignment).encode(),
        f"{root}/design.kicad_pro": generate_project().encode(),
        f"{root}/we_emc_kit.kicad_sym": generate_symbol_library(board, assignment).encode(),
    }
    for name, content in used_footprints(board, assignment).items():
        bundle[f"{root}/WE_EMC_Kit.pretty/{name}.kicad_mod"] = content.encode()
    for lic in ("License_Terms_WE_KiCad_library.pdf",):
        bundle[f"{root}/{lic}"] = (
            resources.files("emc_filter").joinpath(f"data/license/{lic}").read_bytes()
        )
    bundle[f"{root}/README.txt"] = (
        b"KiCad export generated by emc-filter-designer.\n"
        b"Footprints are the genuine Wuerth Elektronik footprints from\n"
        b"https://github.com/WurthElektronik/KiCad-Library (license terms attached).\n"
        b"Placement is a reference grid, not the original evaluation-board gerber data.\n"
    )
    return bundle
