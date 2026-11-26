"""Minimal reader for Autodesk EAGLE XML design files (.brd / .sch).

Only what the tool needs: board outline + component placement from .brd, and
the netlist (net name -> part pins) from .sch for topology validation.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PlacedElement:
    name: str
    package: str
    x: float  # mm, EAGLE XML units
    y: float
    rot: str = "R0"


@dataclass
class BoardFile:
    size_mm: tuple[float, float]
    origin_mm: tuple[float, float]
    elements: list[PlacedElement] = field(default_factory=list)


@dataclass
class SchematicFile:
    nets: dict[str, list[tuple[str, str]]]  # net -> [(part, pin)]


def parse_brd(path: str | Path) -> BoardFile:
    root = ET.parse(path).getroot()
    elements = [
        PlacedElement(
            name=e.get("name", ""),
            package=e.get("package", ""),
            x=float(e.get("x", "0")),
            y=float(e.get("y", "0")),
            rot=e.get("rot", "R0"),
        )
        for e in root.findall(".//element")
    ]
    # board outline = wires on the Dimension layer (20)
    xs: list[float] = []
    ys: list[float] = []
    for w in root.findall(".//wire[@layer='20']"):
        for attr in ("x1", "x2"):
            xs.append(float(w.get(attr, "0")))
        for attr in ("y1", "y2"):
            ys.append(float(w.get(attr, "0")))
    if not xs:  # fall back to component bounds
        xs = [e.x for e in elements] or [0.0]
        ys = [e.y for e in elements] or [0.0]
    ox, oy = min(xs), min(ys)
    return BoardFile(
        size_mm=(max(xs) - ox, max(ys) - oy),
        origin_mm=(ox, oy),
        elements=elements,
    )


def parse_sch(path: str | Path) -> SchematicFile:
    root = ET.parse(path).getroot()
    nets: dict[str, list[tuple[str, str]]] = {}
    for net in root.findall(".//net"):
        name = net.get("name", "")
        pins = [
            (p.get("part", ""), p.get("pin", "")) for p in net.findall(".//pinref")
        ]
        nets.setdefault(name, []).extend(pins)
    return SchematicFile(nets)
