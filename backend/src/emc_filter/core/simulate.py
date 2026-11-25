"""Frequency-sweep simulation of a populated board.

Insertion loss follows the CISPR 17 style definition:
    IL = 20 * log10(|V_load without filter| / |V_load with filter|)

Termination schemes
-------------------
DM  source Vs with impedance Zs across L-N, load ZL across Lo-No.
CM  source Vs behind impedance Zs from each of L and N to PE (50+50 ohm in a
    50 ohm system, i.e. 25 ohm common mode), load ZL from each of Lo and No
    to PE; the common mode voltage is the average of the line voltages.

Both baselines reduce to Vs * ZL / (Zs + ZL).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry
from emc_filter.core.engine import CurrentInjection, Network, Resistor

_SRC = "__src"


@dataclass(frozen=True)
class SimConditions:
    mode: Literal["dm", "cm"] = "dm"
    z_source_ohm: float = 50.0
    z_load_ohm: float = 50.0
    f_start_hz: float = 10e3
    f_stop: float = 100e6
    points: int = 201


@dataclass(frozen=True)
class SweepPoint:
    frequency_hz: float
    insertion_loss_db: float
    zin_mag_ohm: float
    zin_phase_deg: float


def frequency_axis(conditions: SimConditions) -> list[float]:
    if conditions.points < 2:
        raise ValueError("need at least 2 frequency points")
    lo, hi = math.log10(conditions.f_start_hz), math.log10(conditions.f_stop)
    step = (hi - lo) / (conditions.points - 1)
    return [10.0 ** (lo + i * step) for i in range(conditions.points)]


def _terminated_network(
    board: Board, assignment: dict[str, LibraryEntry | None], conditions: SimConditions
) -> tuple[Network, list[CurrentInjection]]:
    net = board.build(assignment)
    zs, zl = conditions.z_source_ohm, conditions.z_load_ohm
    vs = 1.0  # 1 V source amplitude; insertion loss is a ratio
    # weak PE reference so an all-floating network is never singular
    net.elements.append(Resistor("N", "0", 1e9, ref="Riso"))
    if conditions.mode == "dm":
        net.elements.append(Resistor("L", "N", zs, ref="Zs"))
        net.elements.append(Resistor("Lo", "No", zl, ref="ZL"))
        injections = [CurrentInjection("L", "N", vs / zs)]
    else:
        # CM: per-leg Norton equivalent of Vs behind Zs from each line to PE
        net.elements.append(Resistor("L", "0", zs, ref="Zs1"))
        net.elements.append(Resistor("N", "0", zs, ref="Zs2"))
        net.elements.append(Resistor("Lo", "0", zl, ref="ZL1"))
        net.elements.append(Resistor("No", "0", zl, ref="ZL2"))
        injections = [CurrentInjection("L", "0", vs / zs), CurrentInjection("N", "0", vs / zs)]
    return net, injections


def _baseline_vload(conditions: SimConditions) -> float:
    zs, zl = conditions.z_source_ohm, conditions.z_load_ohm
    return abs(zl / (zs + zl))  # |V_load| for Vs = 1 V without the filter


def simulate(
    board: Board,
    assignment: dict[str, LibraryEntry | None],
    conditions: SimConditions,
) -> list[SweepPoint]:
    net, injections = _terminated_network(board, assignment, conditions)
    v0 = _baseline_vload(conditions)
    zs = conditions.z_source_ohm

    results: list[SweepPoint] = []
    for f in frequency_axis(conditions):
        v = net.solve(f, injections)
        if conditions.mode == "dm":
            v_load = v["Lo"] - v["No"]
            v_in = v["L"] - v["N"]
            i_in = injections[0].current - v_in / zs
        else:
            v_load = (v["Lo"] + v["No"]) / 2.0
            v_in = (v["L"] + v["N"]) / 2.0
            i_in = 2.0 / zs - (v["L"] + v["N"]) / zs
        il_db = 20.0 * math.log10(v0 / max(abs(v_load), 1e-30))
        zin = v_in / i_in if abs(i_in) > 0 else complex(float("inf"))
        results.append(
            SweepPoint(
                frequency_hz=f,
                insertion_loss_db=il_db,
                zin_mag_ohm=abs(zin),
                zin_phase_deg=math.degrees(math.atan2(zin.imag, zin.real)),
            )
        )
    return results
