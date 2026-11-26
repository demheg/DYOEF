"""Genuine Würth Elektronik SPICE subcircuit models.

Parses the public WurthElektronik/LTspice-Library .lib files (shipped under
``data/spice/``) into engine primitives. The WE wrappers pass parameters to a
shared base subckt (CMB1/CMBNC/...) whose header often lacks default
declarations; :func:`flatten_model` therefore substitutes the wrapper's
parameter values into the base body, yielding a self-contained subckt with
literal values — accepted by LTspice, QSPICE and ngspice alike, and stampable
by our own MNA engine via :class:`SubcktInstance`.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass
from functools import cache
from importlib import resources

import numpy as np

from emc_filter.core.engine import REFERENCE_NODE, Element, _stamp_admittance

SI = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "meg": 1e6, "g": 1e9}


def si(text: str) -> float:
    """Parse a SPICE value with optional SI prefix and trailing unit letters."""
    m = re.fullmatch(r"([0-9]*\.?[0-9]+(?:[eE][+-]?[0-9]+)?)([a-zA-Z]*)", text.strip())
    if not m:
        raise ValueError(f"not a SPICE value: {text!r}")
    suffix = m.group(2).lower()
    if suffix in SI:
        return float(m.group(1)) * SI[suffix]
    # tolerate trailing unit letters like "1.2pF" or "60mOhm"
    for n in range(len(suffix) - 1, 0, -1):
        if suffix[:n] in SI:
            return float(m.group(1)) * SI[suffix[:n]]
    return float(m.group(1))


_lib_cache: dict[str, str] = {}


def load_lib(lib: str) -> str:
    if lib not in _lib_cache:
        _lib_cache[lib] = (
            resources.files("emc_filter")
            .joinpath(f"data/spice/{lib}")
            .read_text(encoding="latin-1")
        )
    return _lib_cache[lib]


def extract_subckt(lib_text: str, name: str) -> str:
    """The full '.subckt name ... .ends name' block from a WE .lib file."""
    m = re.search(rf"^\.subckt {re.escape(name)}\b.*?^\.ends[^\n]*", lib_text, re.S | re.M)
    if not m:
        raise KeyError(f"subcircuit {name!r} not found in library")
    return m.group(0)


def _parse_params(block: str) -> dict[str, str]:
    m = re.search(r"PARAMS:(.*?)(?=\n[^+\s]|\Z)", block, re.S)
    if not m:
        return {}
    return {k.lower(): v for k, v in re.findall(r"(\w+)\s*=\s*(\S+)", m.group(1))}


def _parse_dotparams(block: str) -> dict[str, str]:
    """Values from '.param name=value' lines inside a subckt body."""
    return {
        k.lower(): v
        for k, v in re.findall(r"^\.param\s+(\w+)\s*=\s*(\S+)", block, re.M | re.I)
    }


def _substitute(body: str, params: dict[str, str], name: str) -> str:
    def sub(m: re.Match) -> str:
        key = m.group(1).lower()
        if key not in params:
            raise KeyError(f"parameter {key!r} unresolved for {name!r}")
        return params[key]

    flat = re.sub(r"\{(\w+)\}", sub, body)
    if "{" in flat:
        raise KeyError(f"unresolved parameters remain in {name!r}")
    return flat


def _expand_element_params(body: str) -> str:
    """Expand LTspice-only element parameters (Rpar/Cpar/Rser on inductors)
    into explicit parallel/series elements so ngspice accepts the deck."""
    out: list[str] = []
    for line in body.splitlines():
        tok = line.split()
        if tok and tok[0].upper().startswith("L") and len(tok) > 4:
            name, n1, n2, value = tok[0], tok[1], tok[2], tok[3]
            extras = dict(
                (k.lower(), v) for k, v in (t.split("=", 1) for t in tok[4:] if "=" in t)
            )
            n_l1 = n1
            if "rser" in extras:
                n_l1 = f"{name}_rser"
                out.append(f"R{name}_rser {n1} {n_l1} {extras['rser']}")
            out.append(f"{name} {n_l1} {n2} {value}")
            if "rpar" in extras:
                out.append(f"R{name}_rpar {n1} {n2} {extras['rpar']}")
            if "cpar" in extras:
                out.append(f"C{name}_cpar {n1} {n2} {extras['cpar']}")
        else:
            out.append(line)
    return "\n".join(out)


def flatten_model(lib_text: str, name: str) -> str:
    """Self-contained .subckt for `name` with literal values everywhere."""
    wrapper = extract_subckt(lib_text, name)
    x = re.search(r"^X\S+\s+(?:\S+\s+)*?(\w+)\s+PARAMS:", wrapper, re.M)
    if not x:
        # self-contained wrapper (caps, WE-FI/PBF) or .param-style model (UCF):
        # resolve {param} from PARAMS:/.param declarations and strip them
        params = {**_parse_params(wrapper), **_parse_dotparams(wrapper)}
        body = re.search(r"^\.subckt[^\n]*\n(.*)^\.ends", wrapper, re.S | re.M)
        header = re.match(r"^\.subckt[^\n]*", wrapper)
        assert header is not None and body is not None
        flat_body = _substitute(
            "\n".join(
                ln for ln in body.group(1).splitlines() if not ln.strip().lower().startswith(".param")
            ),
            params,
            name,
        )
        return f"{header.group(0)}\n{_expand_element_params(flat_body)}\n.ends {name}"
    base = extract_subckt(lib_text, x.group(1))
    params = {**_parse_params(base), **_parse_dotparams(base)}
    params.update(_parse_params(wrapper))
    params.update(_parse_dotparams(wrapper))

    header = re.match(r"^\.subckt[^\n]*", base)
    assert header is not None
    pins = " ".join(header.group(0).split("PARAMS:")[0].split()[2:])
    body = re.search(r"PARAMS:.*?\n(.*)^\.ends", base, re.S | re.M)
    body_text = body.group(1) if body else ""
    flat_body = _expand_element_params(_substitute(body_text, params, name))
    return f".subckt {name} {pins}\n{flat_body}\n.ends {name}"


def model_complete(lib_text: str, name: str) -> bool:
    """True if the model can be flattened into a self-contained subckt."""
    try:
        flatten_model(lib_text, name)
        return True
    except KeyError:
        return False


@dataclass(frozen=True)
class ParsedModel:
    """A flattened subckt as engine primitives. Inductors keep their names
    because K-lines couple them."""

    pins: list[str]
    resistors: list[tuple[str, str, float]]
    capacitors: list[tuple[str, str, float]]
    inductors: list[tuple[str, str, str, float]]  # name, n1, n2, L
    couplings: list[tuple[str, str, float]]  # lname1, lname2, k


def parse_flat_subckt(text: str) -> ParsedModel:
    header = re.match(r"^\.subckt[^\n]*", text)
    assert header is not None
    pins = header.group(0).split()[2:]
    resistors: list[tuple[str, str, float]] = []
    capacitors: list[tuple[str, str, float]] = []
    inductors: list[tuple[str, str, float, float]] = []
    couplings: list[tuple[str, str, float]] = []
    for line in text.splitlines()[1:]:
        tok = line.split()
        if len(tok) < 3 or line.startswith(("*", ".")):
            continue
        kind = tok[0][0].upper()
        if kind == "R":
            resistors.append((tok[1], tok[2], si(tok[3])))
        elif kind == "C":
            capacitors.append((tok[1], tok[2], si(tok[3])))
        elif kind == "L":
            inductors.append((tok[0], tok[1], tok[2], si(tok[3])))
        elif kind == "K":
            # SPICE K statements may couple more than two inductors: expand to pairs
            for l_a, l_b in itertools.combinations(tok[1:-1], 2):
                couplings.append((l_a, l_b, float(tok[-1])))
    return ParsedModel(pins, resistors, capacitors, inductors, couplings)  # type: ignore[arg-type]


class SubcktInstance(Element):
    """A flattened WE subckt instantiated on external nodes.

    Internal nodes are prefixed with ``ref__`` so they never collide with
    board nodes. Coupled inductor clusters are stamped as dense n-port
    admittances; exact k=1 couplings are clamped by 1e-9 to keep the
    impedance matrix invertible (physically irrelevant at our frequencies).
    """

    def __init__(
        self,
        model: ParsedModel,
        pin_nodes: list[str],
        ref: str,
        spice_model: str = "",
        spice_lib: str = "",
    ):
        if len(pin_nodes) != len(model.pins):
            raise ValueError(f"{ref}: model has {len(model.pins)} pins, got {len(pin_nodes)}")
        self.model = model
        self.ref = ref
        self.pin_nodes = list(pin_nodes)
        self.spice_model = spice_model
        self.spice_lib = spice_lib
        self._pin_map = dict(zip(model.pins, pin_nodes, strict=True))

    def _map(self, node: str) -> str:
        if node in self._pin_map:
            return self._pin_map[node]
        if node == REFERENCE_NODE or node == "0":
            return REFERENCE_NODE
        return f"{self.ref}__{node}"

    def nodes(self) -> list[str]:
        out: set[str] = set()
        pairs = (
            [(n1, n2) for n1, n2, _ in self.model.resistors]
            + [(n1, n2) for n1, n2, _ in self.model.capacitors]
            + [(n1, n2) for _, n1, n2, _ in self.model.inductors]
        )
        for pair in pairs:
            for n in pair:
                mapped = self._map(n)
                if mapped != REFERENCE_NODE:
                    out.add(mapped)
        return sorted(out)

    def stamp(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        for n1, n2, r in self.model.resistors:
            i1, i2 = self._idx(idx, n1), self._idx(idx, n2)
            _stamp_admittance(g, i1, i2, 1.0 / r)
        for n1, n2, c in self.model.capacitors:
            i1, i2 = self._idx(idx, n1), self._idx(idx, n2)
            _stamp_admittance(g, i1, i2, 1j * omega * c)
        self._stamp_inductors(g, idx, omega)

    def _idx(self, idx: dict[str, int], node: str) -> int | None:
        mapped = self._map(node)
        return idx.get(mapped) if mapped != REFERENCE_NODE else None

    def _stamp_inductors(self, g: np.ndarray, idx: dict[str, int], omega: float) -> None:
        ind = {name: (n1, n2, value) for name, n1, n2, value in self.model.inductors}
        # build coupling clusters via union-find over K lines
        parent = {name: name for name in ind}

        def find(x: str) -> str:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for l1, l2, _k in self.model.couplings:
            if l1 in ind and l2 in ind:
                parent[find(l1)] = find(l2)
        kmap = {(l1, l2): k for l1, l2, k in self.model.couplings}

        clusters: dict[str, list[str]] = {}
        for name in ind:
            clusters.setdefault(find(name), []).append(name)

        for members in clusters.values():
            self._stamp_cluster(g, idx, omega, members, ind, kmap)

    def _stamp_cluster(
        self,
        g: np.ndarray,
        idx: dict[str, int],
        omega: float,
        members: list[str],
        ind: dict[str, tuple[str, str, float]],
        kmap: dict[tuple[str, str], float],
    ) -> None:
        n = len(members)
        z = np.zeros((n, n), dtype=complex)
        for i, mi in enumerate(members):
            z[i, i] = 1j * omega * ind[mi][2]
            for j in range(i + 1, n):
                k = kmap.get((mi, members[j]), kmap.get((members[j], mi)))
                if k is not None:
                    k = min(abs(k), 1.0 - 1e-6)  # clamp exact k=1 (conditioning)
                    z[i, j] = z[j, i] = 1j * omega * k * (ind[mi][2] * ind[members[j]][2]) ** 0.5
        y = np.linalg.inv(z)
        node_pairs = [(ind[m][0], ind[m][1]) for m in members]
        bmat = np.zeros((2 * n, n))
        for br in range(n):
            bmat[2 * br, br] = 1.0
            bmat[2 * br + 1, br] = -1.0
        flat_nodes = [self._map(nd) for pair in node_pairs for nd in pair]
        y_nodes = bmat @ y @ bmat.T
        for r, nr in enumerate(flat_nodes):
            ir = idx.get(nr) if nr != REFERENCE_NODE else None
            if ir is None:
                continue
            for c, nc in enumerate(flat_nodes):
                ic = idx.get(nc) if nc != REFERENCE_NODE else None
                if ic is not None:
                    g[ir, ic] += y_nodes[r, c]


@cache
def _parsed(lib: str, name: str) -> ParsedModel:
    return parse_flat_subckt(flatten_model(load_lib(lib), name))


def we_model_element(lib: str, name: str, pin_nodes: list[str], ref: str) -> SubcktInstance:
    """Instantiate a genuine WE model on the given external nodes."""
    return SubcktInstance(_parsed(lib, name), pin_nodes, ref, spice_model=name, spice_lib=lib)
