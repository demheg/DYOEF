"""Component library: equivalent-circuit (EC) models of the design-kit parts.

Data lives in ``data/components.json``. Values originate from public Würth
Elektronik sources: the design-kit product page (ratings), datasheets and the
public WurthElektronik/LTspice-Library subcircuits (parasitics). Fields that
have not been extracted yet are ``None`` and fall back to the documented
defaults in :class:`ComponentDefaults`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from typing import Literal


@dataclass(frozen=True)
class CapacitorPart:
    order_code: str | None
    series: str  # e.g. "WCAP-FTX2", "WCAP-CSSA"
    safety_class: str | None  # "X2", "X1/Y2", None
    capacitance_f: float | None  # None until datasheet extraction completes
    esr_ohm: float = 0.0
    esl_h: float = 0.0
    rated_voltage_v: str | None = None
    footprint: str | None = None  # footprint name in the WE KiCad library
    spice_lib: str | None = None  # .lib file in data/spice/
    spice_model: str | None = None  # .subckt name in that library
    dims_mm: list[float] | None = None  # L, W, H from the public datasheet


@dataclass(frozen=True)
class CMCPart:
    order_code: str | None
    series: str  # "WE-CMB", "WE-LF", "WE-CMBNC"
    inductance_h: float  # common-mode inductance per winding
    dcr_ohm: float  # per winding
    rated_current_a: float
    coupling: float = 0.999
    winding_cap_f: float = 0.0  # parasitic capacitance across each winding
    rated_voltage_v: str | None = None
    footprint: str | None = None
    spice_lib: str | None = None
    spice_model: str | None = None
    dims_mm: list[float] | None = None

    @property
    def leakage_h(self) -> float:
        """Leakage inductance per winding (acts as differential inductance)."""
        return self.inductance_h * (1.0 - self.coupling**2)


@dataclass(frozen=True)
class DiffChokePart:
    order_code: str | None
    series: str
    inductance_h: float | None  # None for ferrite beads (model-based only)
    dcr_ohm: float
    rated_current_a: float
    parallel_cap_f: float = 0.0
    footprint: str | None = None
    spice_lib: str | None = None
    spice_model: str | None = None
    dims_mm: list[float] | None = None
    impedance_at_100mhz_ohm: float | None = None  # ferrite beads (WE-PBF)
    rated_voltage_v: str | None = None


@dataclass(frozen=True)
class ResistorPart:
    order_code: str | None
    series: str
    resistance_ohm: float
    footprint: str | None = None
    spice_lib: str | None = None
    spice_model: str | None = None
    dims_mm: list[float] | None = None


@dataclass(frozen=True)
class ProtectionPart:
    """Fuse or varistor. Electrically near-transparent for small-signal AC."""

    order_code: str | None
    series: str
    protection_kind: Literal["fuse", "vdr"]
    resistance_ohm: float = 0.01  # fuse cold resistance; vdr -> open (1e9)
    rated_voltage_v: str | None = None
    peak_current_a: float | None = None
    dims_mm: list[float] | None = None
    footprint: str | None = None
    spice_lib: str | None = None
    spice_model: str | None = None
    dims_mm: list[float] | None = None


Part = CapacitorPart | CMCPart | DiffChokePart | ResistorPart | ProtectionPart

_KIND_MAP = {
    "capacitor": CapacitorPart,
    "cmc": CMCPart,
    "diff_choke": DiffChokePart,
    "resistor": ResistorPart,
    "protection": ProtectionPart,
}


@dataclass
class LibraryEntry:
    part_id: str
    kind: str
    part: Part


class ComponentLibrary:
    def __init__(self, entries: list[LibraryEntry]):
        self._by_id = {e.part_id: e for e in entries}

    @classmethod
    def load_default(cls) -> ComponentLibrary:
        text = (
            resources.files("emc_filter").joinpath("data/components.json").read_text("utf-8")
        )
        raw = json.loads(text)
        entries = []
        for item in raw:
            kind = item.pop("kind")
            part_id = item.pop("part_id")
            entries.append(LibraryEntry(part_id, kind, _KIND_MAP[kind](**item)))
        return cls(entries)

    def get(self, part_id: str) -> LibraryEntry:
        try:
            return self._by_id[part_id]
        except KeyError:
            raise KeyError(f"unknown component: {part_id!r}") from None

    def for_slot(self, kind: str) -> list[LibraryEntry]:
        return [e for e in self._by_id.values() if e.kind == kind]

    def all(self) -> list[LibraryEntry]:
        return list(self._by_id.values())
