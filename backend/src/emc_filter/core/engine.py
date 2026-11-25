"""Passive element models and nodal AC solver.

All elements stamp a (possibly frequency-dependent) branch admittance into a
nodal admittance matrix. Coupled inductors (common mode chokes) stamp a dense
2x2 branch admittance obtained by inverting the winding impedance matrix.

Node naming: the string "0" is the global reference (PE / chassis ground).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

REFERENCE_NODE = "0"


class Element:
    """Base class for anything that can stamp into the nodal matrix."""

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        raise NotImplementedError

    def nodes(self) -> list[str]:
        """Non-reference nodes touched by this element."""
        out: set[str] = set()
        for attr in ("n1", "n2", "a1", "a2", "b1", "b2"):
            n = getattr(self, attr, None)
            if isinstance(n, str) and n != REFERENCE_NODE:
                out.add(n)
        return sorted(out)

    def _pair(self, idx: dict[str, int], n1: str, n2: str) -> tuple[int | None, int | None]:
        i1 = idx.get(n1)
        i2 = idx.get(n2)
        return (i1 if n1 != REFERENCE_NODE else None, i2 if n2 != REFERENCE_NODE else None)


def _stamp_admittance(g: np.ndarray, i1: int | None, i2: int | None, y: complex) -> None:
    if i1 is not None:
        g[i1, i1] += y
    if i2 is not None:
        g[i2, i2] += y
    if i1 is not None and i2 is not None:
        g[i1, i2] -= y
        g[i2, i1] -= y


@dataclass(frozen=True)
class Resistor(Element):
    n1: str
    n2: str
    r: float  # ohm
    ref: str = ""

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        i1, i2 = self._pair(idx, self.n1, self.n2)
        _stamp_admittance(g, i1, i2, 1.0 / self.r)


@dataclass(frozen=True)
class Capacitor(Element):
    """Capacitor with series ESR and ESL (series RLC branch)."""

    n1: str
    n2: str
    c: float  # farad
    esr: float = 0.0  # ohm
    esl: float = 0.0  # henry
    ref: str = ""
    spice_model: str = ""  # .subckt name in the WE LTspice library, if available
    spice_lib: str = ""  # .lib file the model lives in

    def impedance(self, omega: float) -> complex:
        return complex(self.esr, omega * self.esl - 1.0 / (omega * self.c))

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        i1, i2 = self._pair(idx, self.n1, self.n2)
        _stamp_admittance(g, i1, i2, 1.0 / self.impedance(omega))


@dataclass(frozen=True)
class Inductor(Element):
    """Inductor with winding DCR and parallel winding capacitance."""

    n1: str
    n2: str
    inductance: float  # henry
    dcr: float = 0.0  # ohm
    cp: float = 0.0  # farad, parallel across the winding
    ref: str = ""

    def impedance(self, omega: float) -> complex:
        z_series = complex(self.dcr, omega * self.inductance)
        if self.cp <= 0.0:
            return z_series
        z_parallel = complex(0.0, -1.0 / (omega * self.cp))
        return z_series * z_parallel / (z_series + z_parallel)

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        i1, i2 = self._pair(idx, self.n1, self.n2)
        _stamp_admittance(g, i1, i2, 1.0 / self.impedance(omega))


@dataclass(frozen=True)
class CoupledInductors(Element):
    """Two-winding common mode choke.

    Winding 1 between a1-a2, winding 2 between b1-b2. M = k*sqrt(l1*l2).
    Winding capacitances cp1/cp2 are across each winding.
    """

    a1: str
    a2: str
    b1: str
    b2: str
    l1: float
    l2: float
    k: float = 0.999
    dcr1: float = 0.0
    dcr2: float = 0.0
    cp1: float = 0.0
    cp2: float = 0.0
    ref: str = ""
    spice_model: str = ""  # .subckt name in the WE LTspice library, if available
    spice_lib: str = ""

    @property
    def mutual(self) -> float:
        return self.k * math.sqrt(self.l1 * self.l2)

    @property
    def leakage_per_winding(self) -> float:
        return self.l1 * (1.0 - self.k**2)

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        z = np.array(
            [
                [complex(self.dcr1, omega * self.l1), 1j * omega * self.mutual],
                [1j * omega * self.mutual, complex(self.dcr2, omega * self.l2)],
            ],
            dtype=complex,
        )
        y_branch = np.linalg.inv(z)
        nodes = [self.a1, self.a2, self.b1, self.b2]
        # incidence: branch 1 = a1->a2, branch 2 = b1->b2
        b = np.zeros((4, 2))
        b[0, 0] = 1.0
        b[1, 0] = -1.0
        b[2, 1] = 1.0
        b[3, 1] = -1.0
        y_nodes = b @ y_branch @ b.T
        for r, nr in enumerate(nodes):
            ir = idx.get(nr) if nr != REFERENCE_NODE else None
            if ir is None:
                continue
            for c, nc in enumerate(nodes):
                ic = idx.get(nc) if nc != REFERENCE_NODE else None
                if ic is not None:
                    g[ir, ic] += y_nodes[r, c]
        # winding capacitances as plain capacitive branches
        for n1, n2, cp in ((self.a1, self.a2, self.cp1), (self.b1, self.b2, self.cp2)):
            if cp > 0.0:
                i1, i2 = self._pair(idx, n1, n2)
                _stamp_admittance(g, i1, i2, 1j * omega * cp)


@dataclass(frozen=True)
class CurrentInjection:
    """Norton source: current entering n_pos and leaving n_neg."""

    n_pos: str
    n_neg: str
    current: complex


@dataclass
class Network:
    """A flat collection of passive elements over named nodes."""

    elements: list[Element] = field(default_factory=list)

    def nodes(self) -> list[str]:
        seen: set[str] = set()
        for el in self.elements:
            seen.update(el.nodes())
        return sorted(seen)

    def solve(
        self, frequency: float, injections: list[CurrentInjection]
    ) -> dict[str, complex]:
        """Solve node voltages (vs. reference) at one frequency."""
        node_list = self.nodes()
        idx = {n: i for i, n in enumerate(node_list)}
        omega = 2.0 * math.pi * frequency
        g = np.zeros((len(node_list), len(node_list)), dtype=complex)
        for el in self.elements:
            el.stamp(g, idx, omega)
        rhs = np.zeros(len(node_list), dtype=complex)
        for inj in injections:
            if inj.n_pos != REFERENCE_NODE:
                rhs[idx[inj.n_pos]] += inj.current
            if inj.n_neg != REFERENCE_NODE:
                rhs[idx[inj.n_neg]] -= inj.current
        v = np.linalg.solve(g, rhs)
        result = {n: v[i] for n, i in idx.items()}
        result[REFERENCE_NODE] = 0j
        return result
