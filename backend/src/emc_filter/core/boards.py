"""Evaluation-board definitions for the WE "Design Your EMC-Filter" kit (744998).

The kit ships ten PCBs in four designs. Each design is modelled here as a set
of component slots plus a hardcoded topology builder that maps a slot
assignment to a :class:`~emc_filter.core.engine.Network`.

External nodes of every board:
  L, N    - input (mains / DC in)
  Lo, No  - output (to the EUT)
  0       - protective earth / chassis (solver reference)

Topologies were derived from the public product pages and schematic figures:
  https://www.we-online.com/en/components/products/DYEF_7449981
  https://www.we-online.com/en/components/products/EVALUATION_BOARD_DIFFERENTIAL_FILTER
  https://www.we-online.com/en/components/products/EVALUATION_BOARD_DC_CMC_FILTER
  https://www.we-online.com/en/components/products/EVALUATION_BOARD_MULTIPLE_LINE_FILTER
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass
from importlib import resources
from typing import Literal

from emc_filter.core.components import (
    CapacitorPart,
    CMCPart,
    DiffChokePart,
    LibraryEntry,
    ResistorPart,
)
from emc_filter.core.engine import (
    Capacitor,
    CoupledInductors,
    Element,
    Inductor,
    Network,
    Resistor,
)
from emc_filter.core.spice_model import we_model_element

SlotKind = Literal["x_cap", "y_cap", "smt_cap", "cmc", "diff_choke", "resistor", "fuse", "vdr"]

SHORT_OHM = 1e-3  # jumper for an unpopulated series slot


class IncompletePartDataError(ValueError):
    pass


@dataclass(frozen=True)
class Slot:
    slot_id: str
    kind: SlotKind
    label: str
    optional: bool = True
    # restrict selectable series per slot (mechanical/functional fit);
    # None = any series of the right kind
    allowed_series: tuple[str, ...] | None = None
    # size restriction per board variant (order-code prefixes)
    allowed_order_prefixes: tuple[str, ...] | None = None
    # exact per-part mechanical compatibility from the EAGLE land patterns
    allowed_part_ids: tuple[str, ...] | None = None
    # slots that are always populated with a fixed part (e.g. the fuse holder
    # on 7449984) cannot be changed or depopulated in the UI
    fixed_part: str | None = None


@dataclass(frozen=True)
class Board:
    order_code: str
    name: str
    description: str
    voltage_rating: str
    mounting: str
    slots: tuple[Slot, ...]
    # reference placement for KiCad export / 3D view (NOT the original gerber
    # coordinates, which are not publicly distributed); board size L x W in mm
    size_mm: tuple[float, float] = (100.0, 70.0)
    outline: tuple[tuple[float, float], ...] = ()
    layout: tuple[tuple[str, float, float], ...] = ()
    layout_rot: dict[str, str] = dataclasses.field(default_factory=dict)
    # mounting holes from the EAGLE design file (x, y, drill in mm)
    holes: tuple[tuple[float, float, float], ...] = ()
    traces: tuple = ()
    pads: tuple = ()
    model_transforms: dict = dataclasses.field(default_factory=dict)
    silkscreen: tuple = ()
    solder_mask: tuple = ()

    def slot(self, slot_id: str) -> Slot:
        for s in self.slots:
            if s.slot_id == slot_id:
                return s
        raise KeyError(f"board {self.order_code} has no slot {slot_id!r}")

    def build(self, assignment: dict[str, LibraryEntry | None]) -> Network:
        """Materialise the board network for a given slot assignment.

        Unpopulated (None) slots become opens for shunt parts and shorts for
        series parts, matching a jumpered/unfitted evaluation board.
        """
        builder = _BUILDERS[self.order_code]
        return Network(builder(assignment))


# ---------------------------------------------------------------------------
# element helpers


def _cap(entry: LibraryEntry | None, n1: str, n2: str, ref: str) -> list[Element]:
    if entry is None:
        return []  # open
    part = entry.part
    if not isinstance(part, CapacitorPart):
        raise TypeError(f"{entry.part_id} is not a capacitor")
    if part.spice_model and part.spice_lib:
        try:
            return [we_model_element(part.spice_lib, part.spice_model, [n1, n2], ref)]
        except (KeyError, FileNotFoundError):
            pass  # fall through to the lumped model
    if part.capacitance_f is None:
        raise IncompletePartDataError(f"{entry.part_id}: capacitance not yet extracted from public datasheet")
    return [
        Capacitor(
            n1,
            n2,
            part.capacitance_f,
            part.esr_ohm,
            part.esl_h,
            ref=ref,
            spice_model=part.spice_model or "",
            spice_lib=part.spice_lib or "",
        )
    ]


def _cmc(entry: LibraryEntry | None, in1: str, in2: str, out1: str, out2: str, ref: str) -> list[Element]:
    if entry is None:
        # unpopulated CMC footprint is jumpered: both windings shorted
        return [
            Resistor(in1, out1, SHORT_OHM, ref=f"{ref}_jmp1"),
            Resistor(in2, out2, SHORT_OHM, ref=f"{ref}_jmp2"),
        ]
    part = entry.part
    if not isinstance(part, CMCPart):
        raise TypeError(f"{entry.part_id} is not a common mode choke")
    if part.spice_model and part.spice_lib:
        try:
            # WE CMC pin order: 1 2 3 4 = winding1 in/out, winding2 in/out
            return [we_model_element(part.spice_lib, part.spice_model, [in1, out1, in2, out2], ref)]
        except (KeyError, FileNotFoundError):
            pass  # fall through to the lumped model
    return [
        CoupledInductors(
            in1,
            out1,
            in2,
            out2,
            l1=part.inductance_h,
            l2=part.inductance_h,
            k=part.coupling,
            dcr1=part.dcr_ohm,
            dcr2=part.dcr_ohm,
            cp1=part.winding_cap_f,
            cp2=part.winding_cap_f,
            ref=ref,
            spice_model=part.spice_model or "",
            spice_lib=part.spice_lib or "",
        )
    ]


def _diff_choke(entry: LibraryEntry | None, n_in: str, n_out: str, ref: str) -> list[Element]:
    if entry is None:
        return [Resistor(n_in, n_out, SHORT_OHM, ref=f"{ref}_jmp")]
    part = entry.part
    if not isinstance(part, DiffChokePart):
        raise TypeError(f"{entry.part_id} is not a differential choke")
    if part.spice_model and part.spice_lib:
        try:
            return [we_model_element(part.spice_lib, part.spice_model, [n_in, n_out], ref)]
        except (KeyError, FileNotFoundError):
            pass  # fall through to the lumped model
    if part.inductance_h is None:
        raise IncompletePartDataError(f"{entry.part_id}: no inductance value or model")
    return [Inductor(n_in, n_out, part.inductance_h, part.dcr_ohm, part.parallel_cap_f, ref=ref)]


def _resistor(entry: LibraryEntry | None, n1: str, n2: str, ref: str) -> list[Element]:
    if entry is None:
        return []  # open
    part = entry.part
    if not isinstance(part, ResistorPart):
        raise TypeError(f"{entry.part_id} is not a resistor")
    return [Resistor(n1, n2, part.resistance_ohm, ref=ref)]


def _fuse(entry: LibraryEntry | None, n_in: str, n_out: str, ref: str) -> list[Element]:
    if entry is None:
        return [Resistor(n_in, n_out, SHORT_OHM, ref=f"{ref}_jmp")]
    return [Resistor(n_in, n_out, entry.part.resistance_ohm, ref=ref)]  # type: ignore[union-attr]


def _vdr(entry: LibraryEntry | None, n1: str, n2: str, ref: str) -> list[Element]:
    if entry is None:
        return []  # open; varistor is transparent for small-signal AC anyway
    return [Resistor(n1, n2, entry.part.resistance_ohm, ref=ref)]  # type: ignore[union-attr]


def _ground_if(node: str, *entries: LibraryEntry | None) -> list[Element]:
    if any(e is not None for e in entries):
        return [Resistor(node, "0", SHORT_OHM, ref="GND_jmp")]
    return []


# ---------------------------------------------------------------------------
# topology builders (hardcoded per board design)


def _build_7449981(a: dict[str, LibraryEntry | None]) -> list[Element]:
    """Line Filter: R || CX1 at input, CMC, then CX2 and CY1/CY2 at output."""
    return [
        *_resistor(a.get("R"), "L", "N", "R"),
        *_cap(a.get("CX1"), "L", "N", "CX1"),
        *_cmc(a.get("CMC"), "L", "N", "Lo", "No", "CMC"),
        *_cap(a.get("CX2"), "Lo", "No", "CX2"),
        *_cap(a.get("CY1"), "Lo", "0", "CY1"),
        *_cap(a.get("CY2"), "No", "0", "CY2"),
    ]


def _build_7449982(a: dict[str, LibraryEntry | None]) -> list[Element]:
    """Differential Filter (T): R || CX at input, CMC, CY series pair, L1/L2."""
    return [
        *_resistor(a.get("R"), "L", "N", "R"),
        *_cap(a.get("CX"), "L", "N", "CX"),
        *_cmc(a.get("CMC"), "L", "N", "a", "b", "CMC"),
        *_cap(a.get("CY1"), "a", "g", "CY1"),
        *_cap(a.get("CY2"), "g", "b", "CY2"),
        *_ground_if("g", a.get("CY1"), a.get("CY2")),
        *_diff_choke(a.get("L1"), "a", "Lo", "L1"),
        *_diff_choke(a.get("L2"), "b", "No", "L2"),
    ]


def _build_7449983(a: dict[str, LibraryEntry | None]) -> list[Element]:
    """DC 2-step CMC Filter (2 Pi stages, SMT, 80 V DC).

    Second stage is either CMC2 or the differential-choke pair L1/L2.
    """
    second_stage: list[Element]
    if a.get("CMC2") is not None or (a.get("L1") is None and a.get("L2") is None):
        second_stage = _cmc(a.get("CMC2"), "a", "b", "Lo", "No", "CMC2")
    else:
        second_stage = [
            *_diff_choke(a.get("L1"), "a", "Lo", "L1"),
            *_diff_choke(a.get("L2"), "b", "No", "L2"),
        ]
    return [
        *_cap(a.get("CX1"), "L", "N", "CX1"),
        *_cmc(a.get("CMC1"), "L", "N", "a", "b", "CMC1"),
        *_cap(a.get("CX2"), "a", "b", "CX2"),
        *_cap(a.get("CY1"), "a", "g", "CY1"),
        *_cap(a.get("CY2"), "g", "b", "CY2"),
        *_ground_if("g", a.get("CY1"), a.get("CY2")),
        *_cap(a.get("CX3"), "a", "b", "CX3"),
        *second_stage,
        *_cap(a.get("CX4"), "Lo", "No", "CX4"),
    ]


def _build_7449984(a: dict[str, LibraryEntry | None]) -> list[Element]:
    """Multiple Line Filter: Fuse, VDR, CX1 || R, CMC, CX2, CY1/CY2."""
    return [
        *_fuse(a.get("F"), "L", "Lf", "F1"),
        *_vdr(a.get("VDR"), "Lf", "N", "VDR1"),
        *_cap(a.get("CX1"), "Lf", "N", "CX1"),
        *_resistor(a.get("R"), "Lf", "N", "R"),
        *_cmc(a.get("CMC"), "Lf", "N", "a", "b", "CMC"),
        *_cap(a.get("CX2"), "a", "b", "CX2"),
        *_cap(a.get("CY1"), "a", "0", "CY1"),
        *_cap(a.get("CY2"), "b", "0", "CY2"),
        Resistor("a", "Lo", SHORT_OHM, ref="OUT_jmp1"),
        Resistor("b", "No", SHORT_OHM, ref="OUT_jmp2"),
    ]


def _build_line_variant(a: dict[str, LibraryEntry | None]) -> list[Element]:
    """Line-filter variants (7449981-1..4): R || CX at input, CMC, CY pair
    at the output. These boards have no output X capacitor slot."""
    return [
        *_resistor(a.get("R"), "L", "N", "R"),
        *_cap(a.get("CX"), "L", "N", "CX"),
        *_cmc(a.get("CMC"), "L", "N", "Lo", "No", "CMC"),
        *_cap(a.get("CY1"), "Lo", "0", "CY1"),
        *_cap(a.get("CY2"), "No", "0", "CY2"),
    ]


_BUILDERS = {
    "7449981": _build_7449981,
    "7449981-1": _build_line_variant,
    "7449981-2": _build_line_variant,
    "7449981-3": _build_line_variant,
    "7449981-4": _build_line_variant,
    "7449982": _build_7449982,
    "7449983": _build_7449983,
    "7449984": _build_7449984,
}

# ---------------------------------------------------------------------------
# board catalogue

BOARDS: tuple[Board, ...] = (
    Board(
        order_code="7449981",
        layout=(("R", 15, 20), ("CX1", 30, 20), ("CMC", 50, 35), ("CX2", 72, 20), ("CY1", 86, 20), ("CY2", 86, 50)),
        name="Evaluation Board Line Filter",
        description=(
            "Classic AC line filter: discharge resistor and X capacitor at the input, "
            "common mode choke, X capacitor and Y capacitor pair at the output."
        ),
        voltage_rating="250 V AC",
        mounting="THT",
        slots=(
            Slot("R", "resistor", "Discharge resistor"),
            Slot("CX1", "x_cap", "X capacitor (input)"),
            Slot("CMC", "cmc", "Common mode choke", optional=False),
            Slot("CX2", "x_cap", "X capacitor (output)"),
            Slot("CY1", "y_cap", "Y capacitor (L-PE)"),
            Slot("CY2", "y_cap", "Y capacitor (N-PE)"),
        ),
    ),
    Board(
        order_code="7449982",
        layout=(
            ("R", 12, 20),
            ("CX", 25, 20),
            ("CMC", 43, 35),
            ("CY1", 58, 20),
            ("CY2", 58, 50),
            ("L1", 76, 20),
            ("L2", 76, 50),
        ),
        name="Evaluation Board Differential Filter",
        description=(
            "T filter optimised for differential mode suppression: R || CX at the input, "
            "common mode choke, series Y capacitor pair and differential chokes L1/L2."
        ),
        voltage_rating="250 V AC",
        mounting="THT",
        slots=(
            Slot("R", "resistor", "Discharge resistor"),
            Slot("CX", "x_cap", "X capacitor (input)"),
            Slot("CMC", "cmc", "Common mode choke", optional=False),
            Slot("CY1", "y_cap", "Y capacitor (upper)"),
            Slot("CY2", "y_cap", "Y capacitor (lower)"),
            Slot("L1", "diff_choke", "Differential choke (L line)"),
            Slot("L2", "diff_choke", "Differential choke (N line)"),
        ),
    ),
    Board(
        order_code="7449983",
        layout=(
            ("CX1", 10, 20),
            ("CMC1", 28, 35),
            ("CX2", 43, 20),
            ("CY1", 52, 50),
            ("CY2", 60, 50),
            ("CX3", 60, 20),
            ("CMC2", 78, 35),
            ("L1", 78, 20),
            ("L2", 78, 50),
            ("CX4", 92, 20),
        ),
        name="Evaluation Board DC 2stepCMC Filter",
        description=(
            "Two pi stages for DC applications up to 80 V. The second stage accepts "
            "either a second common mode choke (CMC2) or two differential chokes (L1/L2)."
        ),
        voltage_rating="80 V DC",
        mounting="SMT",
        slots=(
            Slot("CX1", "smt_cap", "X capacitor (input)"),
            Slot("CMC1", "cmc", "Common mode choke 1", optional=False),
            Slot("CX2", "smt_cap", "X capacitor (middle)"),
            Slot("CY1", "smt_cap", "Y capacitor (upper)"),
            Slot("CY2", "smt_cap", "Y capacitor (lower)"),
            Slot("CX3", "smt_cap", "X capacitor (middle 2)"),
            Slot("CMC2", "cmc", "Common mode choke 2"),
            Slot("L1", "diff_choke", "Differential choke (alternative to CMC2)"),
            Slot("L2", "diff_choke", "Differential choke (alternative to CMC2)"),
            Slot("CX4", "smt_cap", "X capacitor (output)"),
        ),
    ),
    Board(
        order_code="7449984",
        layout=(
            ("F", 10, 20),
            ("VDR", 20, 50),
            ("CX1", 30, 20),
            ("R", 38, 50),
            ("CMC", 55, 35),
            ("CX2", 75, 20),
            ("CY1", 88, 20),
            ("CY2", 88, 50),
        ),
        name="Evaluation Board Multiple Line Filter",
        description=(
            "Line filter with overvoltage protection (fuse + varistor), CX1 || R at the "
            "input, common mode choke (multi land pattern), CX2 and Y capacitors."
        ),
        voltage_rating="250 V AC",
        mounting="THT",
        slots=(
            Slot("F", "fuse", "Fuse (fixed on this board)", fixed_part="fuse-3.15a"),
            Slot("VDR", "vdr", "Varistor"),
            Slot("CX1", "x_cap", "X capacitor (input)"),
            Slot("R", "resistor", "Discharge resistor"),
            Slot("CMC", "cmc", "Common mode choke", optional=False),
            Slot("CX2", "x_cap", "X capacitor (output)"),
            Slot("CY1", "y_cap", "Y capacitor (L-PE)"),
            Slot("CY2", "y_cap", "Y capacitor (N-PE)"),
        ),
    ),
)


_VARIANTS = (
    ("7449981-1", "Line Filter - WE-LF SH", ("WE-LF",), ("744662",)),
    ("7449981-2", "Line Filter - WE-CMB S", ("WE-CMB",), ("744822",)),
    ("7449981-3", "Line Filter - WE-CMB M / WE-CMBNC M", ("WE-CMB", "WE-CMBNC"), ("744823", "7448030509")),
    ("7449981-4", "Line Filter - WE-CMB L / WE-CMBNC L", ("WE-CMB", "WE-CMBNC"), ("744824", "7448040707")),
)

BOARDS = BOARDS + tuple(
    Board(
        order_code=code,
        name=f"Evaluation Board {label}",
        description=(
            "Line-filter variant with a single input X capacitor and the Y-capacitor "
            "pair at the output. Accepts only the chokes of its footprint size."
        ),
        voltage_rating="250 V AC",
        mounting="THT",
        slots=(
            Slot("R", "resistor", "Discharge resistor"),
            Slot("CX", "x_cap", "X capacitor (input)", allowed_series=("WCAP-FTX2",)),
            Slot(
                "CMC",
                "cmc",
                "Common mode choke",
                optional=False,
                allowed_series=series,
                allowed_order_prefixes=prefixes,
            ),
            Slot("CY1", "y_cap", "Y capacitor (L-PE)", allowed_series=("WCAP-CSSA",)),
            Slot("CY2", "y_cap", "Y capacitor (N-PE)", allowed_series=("WCAP-CSSA",)),
        ),
    )
    for code, label, series, prefixes in _VARIANTS
)


def get_board(order_code: str) -> Board:
    for b in BOARDS:
        if b.order_code == order_code:
            return b
    raise KeyError(f"unknown board: {order_code!r}")


def _apply_real_layouts(boards: tuple[Board, ...]) -> tuple[Board, ...]:
    """Replace reference layouts with the real EAGLE placements where available."""
    try:
        raw = json.loads(resources.files("emc_filter").joinpath("data/layouts.json").read_text())
    except FileNotFoundError:
        return boards
    out = []
    for b in boards:
        if b.order_code not in raw:
            out.append(b)
            continue
        data = raw[b.order_code]
        b = dataclasses.replace(
            b,
            size_mm=tuple(data["size_mm"]),
            outline=tuple(tuple(point) for point in data.get("outline", [])),
            layout=tuple((s, v["x"], v["y"]) for s, v in data["slots"].items()),
            layout_rot={s: v.get("rot", "R0") for s, v in data["slots"].items()},
            holes=tuple((h["x"], h["y"], h["drill"]) for h in data.get("holes", [])),
            traces=tuple(data.get("traces", [])),
            pads=tuple(data.get("pads", [])),
            silkscreen=tuple(data.get("silkscreen", [])),
            solder_mask=tuple(data.get("solder_mask", [])),
            slots=tuple(
                dataclasses.replace(
                    slot,
                    allowed_part_ids=(
                        tuple(data["slots"][slot.slot_id]["compatible_parts"])
                        if "compatible_parts" in data["slots"][slot.slot_id]
                        else slot.allowed_part_ids
                    ),
                )
                for slot in b.slots
            ),
            model_transforms={
                s: {
                    **({"__default": v["model_transform"]} if "model_transform" in v else {}),
                    **v.get("transforms", {}),
                }
                for s, v in data["slots"].items()
            },
        )
        out.append(b)
    return tuple(out)


BOARDS = _apply_real_layouts(BOARDS)


# series that actually fit each board (from the EAGLE design files' package
# variants and the kit contents). Applied per slot kind.
_BOARD_SERIES: dict[str, dict[str, tuple[str, ...]]] = {
    "7449981": {
        "cmc": ("WE-CMB", "WE-LF", "WE-CMBNC"),
        "x_cap": ("WCAP-FTX2",),
        "y_cap": ("WCAP-CSSA",),
    },
    "7449982": {
        "cmc": ("WE-CMB", "WE-LF", "WE-CMBNC"),
        "x_cap": ("WCAP-FTX2",),
        "y_cap": ("WCAP-CSSA",),
        "diff_choke": ("WE-FI",),
    },
    "7449983": {
        "cmc": ("WE-UCF",),
        "smt_cap": ("WCAP-CSGP", "WCAP-CSSA"),
        "diff_choke": ("WE-PBF",),
    },
    "7449984": {
        "cmc": ("WE-CMB", "WE-CMBNC"),
        "x_cap": ("WCAP-FTX2",),
        "y_cap": ("WCAP-CSSA",),
    },
}


def _apply_series_policy(boards: tuple[Board, ...]) -> tuple[Board, ...]:
    out = []
    for b in boards:
        policy = _BOARD_SERIES.get(b.order_code, {})
        out.append(
            dataclasses.replace(
                b,
                slots=tuple(
                    dataclasses.replace(slot, allowed_series=policy.get(slot.kind, slot.allowed_series))
                    for slot in b.slots
                ),
            )
        )
    return tuple(out)


BOARDS = _apply_series_policy(BOARDS)
