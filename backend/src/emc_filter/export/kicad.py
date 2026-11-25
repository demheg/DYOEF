"""KiCad export: generates a KiCad 7+ project bundle for the populated board.

The bundle contains a .kicad_pcb with the selected parts placed at the board's
slot positions, a minimal symbol library and placeholder footprints. Real
production footprints come from the official WurthElektronik/KiCad-Library
(https://github.com/WurthElektronik/KiCad-Library); the generated files name
each part's WE order code so the librarian step can substitute exact
footprints. Slot coordinates are approximate reference placements, not the
original evaluation-board gerber data (not publicly distributed).
"""

from __future__ import annotations

import time
import uuid

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry

# slot pitch for the reference placement grid, in mm
_PITCH = 20.0
_ORIGIN_X = 60.0
_ORIGIN_Y = 60.0

_KIND_FOOTPRINT = {
    "x_cap": "WE_EMC_Kit:C_X_radial",
    "y_cap": "WE_EMC_Kit:C_Y_radial",
    "smt_cap": "WE_EMC_Kit:C_1206",
    "cmc": "WE_EMC_Kit:L_CommonModeChoke",
    "diff_choke": "WE_EMC_Kit:L_PowerInductor",
    "resistor": "WE_EMC_Kit:R_axial",
    "fuse": "WE_EMC_Kit:Fuse_THT",
    "vdr": "WE_EMC_Kit:Varistor_disc",
}


def _slot_xy(index: int) -> tuple[float, float]:
    return _ORIGIN_X + index * _PITCH, _ORIGIN_Y


def _footprint(libref: str, ref: str, value: str, x: float, y: float) -> str:
    return f"""  (footprint "{libref}" (layer "F.Cu")
    (tedit {int(time.time()):X}) (tstamp {uuid.uuid4()})
    (at {x:.3f} {y:.3f})
    (property "Reference" "{ref}" (at 0 -5 0) (layer "F.SilkS") (tstamp {uuid.uuid4()})
      (effects (font (size 1 1) (thickness 0.15))))
    (property "Value" "{value}" (at 0 5 0) (layer "F.Fab") (tstamp {uuid.uuid4()})
      (effects (font (size 1 1) (thickness 0.15))))
    (pad "1" thru_hole circle (at -2.54 0) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask") (tstamp {uuid.uuid4()}))
    (pad "2" thru_hole circle (at 2.54 0) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask") (tstamp {uuid.uuid4()}))
  )"""


def generate_pcb(board: Board, assignment: dict[str, LibraryEntry | None]) -> str:
    footprints: list[str] = []
    for i, slot in enumerate(board.slots):
        entry = assignment.get(slot.slot_id)
        if entry is None:
            continue
        value = entry.part.order_code or entry.part_id
        x, y = _slot_xy(i)
        footprints.append(_footprint(_KIND_FOOTPRINT[slot.kind], slot.slot_id, value, x, y))

    fp_text = "\n".join(footprints)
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


def generate_project(board: Board) -> str:
    return """{
  "board": {"design_settings": {}, "layer_presets": []},
  "boards": [],
  "cvpcb": {"equivalence_files": []},
  "erc": {"erc_exclusions": [], "meta": {"version": 0}, "pin_map": [], "rule_severities": {}},
  "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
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
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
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
    return {
        f"{board.order_code}_design/design.kicad_pcb": generate_pcb(board, assignment).encode(),
        f"{board.order_code}_design/design.kicad_pro": generate_project(board).encode(),
        f"{board.order_code}_design/we_emc_kit.kicad_sym": generate_symbol_library(
            board, assignment
        ).encode(),
        f"{board.order_code}_design/README.txt": (
            b"Reference placement generated by emc-filter-designer.\n"
            b"Install the official Wuerth Elektronik KiCad library for production\n"
            b"footprints: https://github.com/WurthElektronik/KiCad-Library\n"
        ),
    }
