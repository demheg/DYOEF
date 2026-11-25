"""Export a populated board as a SPICE netlist (LTspice / QSPICE / ngspice).

Components with a genuine Würth Elektronik model in the public
WurthElektronik/LTspice-Library (shipped under ``data/spice/``) arrive from the
board builders as :class:`~emc_filter.core.spice_model.SubcktInstance` elements
and are emitted as X-subcircuit instances with the flattened (self-contained,
literal-value) WE model included in the deck. Everything else is plain
R/L/C/K. All three simulators accept this Berkeley-SPICE syntax.

Pin order for the WE CMC wrappers is ``1 2 3 4`` = winding 1 in/out, winding 2
in/out, matching the boards' (L->Lo, N->No) orientation.
"""

from __future__ import annotations

import math
from typing import Literal

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry
from emc_filter.core.engine import Capacitor, CoupledInductors, Element, Inductor, Resistor
from emc_filter.core.simulate import SimConditions
from emc_filter.core.spice_model import SubcktInstance, flatten_model, load_lib

Simulator = Literal["ltspice", "qspice", "ngspice"]


def _fmt(value: float) -> str:
    return f"{value:.6g}"


class _Emitter:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.models: list[tuple[str, str]] = []  # (lib, subckt name)
        self.warnings: list[str] = []
        self._auto = 0

    def _ref(self, prefix: str, ref: str) -> str:
        if ref:
            return f"{prefix}{ref}"
        self._auto += 1
        return f"{prefix}{self._auto}"

    def emit(self, el: Element) -> None:
        if isinstance(el, SubcktInstance):
            self.models.append((el.spice_lib, el.spice_model))
            self.lines.append(f"X{el.ref} {' '.join(el.pin_nodes)} {el.spice_model}")
        elif isinstance(el, Resistor):
            self.lines.append(f"R{self._ref('', el.ref)} {el.n1} {el.n2} {_fmt(el.r)}")
        elif isinstance(el, Capacitor):
            self._fallback_warning(el.ref, el.spice_model)
            self._cap(el)
        elif isinstance(el, Inductor):
            self._ind(el)
        elif isinstance(el, CoupledInductors):
            self._fallback_warning(el.ref, el.spice_model)
            self._cmc(el)
        else:  # pragma: no cover - defensive
            raise TypeError(f"cannot emit {type(el).__name__}")

    def _fallback_warning(self, ref: str, model: str) -> None:
        if model:
            self.warnings.append(
                f"model {model} incomplete in upstream WE library; "
                f"{ref or 'part'} exported as lumped R/L/C"
            )

    def _cap(self, el: Capacitor) -> None:
        ref = el.ref or "C"
        if el.esr == 0.0 and el.esl == 0.0:
            self.lines.append(f"C{ref} {el.n1} {el.n2} {_fmt(el.c)}")
            return
        n_esr, n_esl = f"{ref}_esr", f"{ref}_esl"
        self.lines.append(f"C{ref} {el.n1} {n_esr} {_fmt(el.c)}")
        self.lines.append(f"R{ref}_esr {n_esr} {n_esl} {_fmt(el.esr)}")
        self.lines.append(f"L{ref}_esl {n_esl} {el.n2} {_fmt(el.esl)}")

    def _ind(self, el: Inductor) -> None:
        ref = el.ref or "L"
        n_x = f"{ref}_x"
        self.lines.append(f"R{ref}_dcr {el.n1} {n_x} {_fmt(el.dcr)}")
        self.lines.append(f"L{ref} {n_x} {el.n2} {_fmt(el.inductance)}")
        if el.cp > 0.0:
            self.lines.append(f"C{ref}_p {el.n1} {el.n2} {_fmt(el.cp)}")

    def _cmc(self, el: CoupledInductors) -> None:
        ref = el.ref or "T"
        w1, w2 = f"{ref}_w1", f"{ref}_w2"
        self.lines.append(f"R{ref}_dcr1 {el.a1} {w1} {_fmt(el.dcr1)}")
        self.lines.append(f"L{ref}_1 {w1} {el.a2} {_fmt(el.l1)}")
        self.lines.append(f"R{ref}_dcr2 {el.b1} {w2} {_fmt(el.dcr2)}")
        self.lines.append(f"L{ref}_2 {w2} {el.b2} {_fmt(el.l2)}")
        self.lines.append(f"K{ref} L{ref}_1 L{ref}_2 {_fmt(el.k)}")
        if el.cp1 > 0.0:
            self.lines.append(f"C{ref}_p1 {el.a1} {el.a2} {_fmt(el.cp1)}")
        if el.cp2 > 0.0:
            self.lines.append(f"C{ref}_p2 {el.b1} {el.b2} {_fmt(el.cp2)}")

    def model_definitions(self) -> list[str]:
        """Flattened, self-contained WE .subckt blocks (deduped)."""
        seen: set[str] = set()
        blocks: list[str] = []
        for lib, name in self.models:
            if name in seen:
                continue
            seen.add(name)
            blocks.append(flatten_model(load_lib(lib), name))
        return blocks


def export_spice(
    board: Board,
    assignment: dict[str, LibraryEntry | None],
    conditions: SimConditions,
    simulator: Simulator = "ltspice",
) -> str:
    net = board.build(assignment)
    emitter = _Emitter()
    for el in net.elements:
        emitter.emit(el)

    zs, zl = conditions.z_source_ohm, conditions.z_load_ohm
    term = ["V1 VS 0 AC 1"]
    if conditions.mode == "dm":
        term += [
            f"Rsrc1 VS L {_fmt(zs / 2)}",
            f"Rsrc2 0 N {_fmt(zs / 2)}",
            f"Rload Lo No {_fmt(zl)}",
        ]
        measure = "* Differential insertion loss: 20*log10(0.5/abs(V(Lo)-V(No)))"
    else:
        term += [
            f"Rsrc1 VS L {_fmt(zs)}",
            f"Rsrc2 VS N {_fmt(zs)}",
            f"Rload1 Lo 0 {_fmt(zl)}",
            f"Rload2 No 0 {_fmt(zl)}",
        ]
        measure = "* Common mode insertion loss: use (V(Lo)+V(No))/2 vs PE"

    header = (
        f"* {board.order_code} {board.name} - {board.voltage_rating}\n"
        f"* Generated by emc-filter-designer for {simulator}\n"
        f"* Component models: (c) Wuerth Elektronik, from the public\n"
        f"* WurthElektronik/LTspice-Library - see License_Terms_LTspice_Library.pdf\n"
        f"* Mode: {conditions.mode.upper()}, Zs={_fmt(zs)} ohm, ZL={_fmt(zl)} ohm\n"
        f"{measure}"
    )
    # .ac dec takes points *per decade*; convert so the sweep grid matches the
    # in-app engine axis (points total across [f_start, f_stop])
    decades = math.log10(conditions.f_stop / conditions.f_start_hz)
    per_dec = max(1, round((conditions.points - 1) / decades))
    ac = f".ac dec {per_dec} {_fmt(conditions.f_start_hz)} {_fmt(conditions.f_stop)}"
    parts = [header, *emitter.lines, *term, ac]
    if simulator == "ngspice":
        # batch mode requires an output card; real+imag lets users compute
        # the differential V(Lo)-V(No) or common mode (V(Lo)+V(No))/2
        parts.append(".print ac vr(Lo) vi(Lo) vr(No) vi(No)")
    defs = emitter.model_definitions()
    if defs:
        parts.append("\n* ---- genuine WE component models ----")
        parts.extend(defs)
    for w in emitter.warnings:
        parts.append(f"* WARNING: {w}")
    parts += [".end", ""]
    return "\n".join(parts)
