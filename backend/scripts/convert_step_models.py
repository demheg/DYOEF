"""Convert genuine WE STEP models (KiCad-Library 3dmodels/) to STL for the UI.

Requires the ``gmsh`` package (OpenCASCADE-based STEP import + surface mesh).
Input: directory of .step files downloaded from
https://github.com/WurthElektronik/KiCad-Library (see the repo's license
terms). Output: binary STL files in frontend/public/assets/models/, named
after the KiCad footprint the model belongs to (board3d.component.ts maps
part.footprint -> assets/models/<footprint>.stl).
"""

from __future__ import annotations

import argparse
from pathlib import Path


def _ascii_to_binary_stl(path: Path) -> None:
    """Gmsh writes ASCII STL; convert to binary (about 5x smaller)."""
    import struct

    facets: list[tuple[float, ...]] = []
    with path.open("r", errors="replace") as fh:
        normal = (0.0, 0.0, 0.0)
        verts: list[float] = []
        for line in fh:
            tok = line.split()
            if not tok:
                continue
            if tok[0] == "facet" and tok[1] == "normal":
                normal = tuple(map(float, tok[2:5]))
            elif tok[0] == "vertex":
                verts.extend(map(float, tok[1:4]))
            elif tok[0] == "endloop":
                facets.append((*normal, *verts))
                verts = []
    with path.open("wb") as fh:
        fh.write(b"WE-EMC-filter-designer (gmsh)".ljust(80, b" "))
        fh.write(struct.pack("<I", len(facets)))
        for facet in facets:
            fh.write(struct.pack("<12fH", *facet, 0))


def convert(step: Path, out: Path) -> None:
    import gmsh

    with step.open("rb") as fh:
        fh.seek(max(0, step.stat().st_size - 100))
        tail = fh.read()
    if b"END-ISO-10303-21;" not in tail:
        raise ValueError(f"{step.name} is truncated (download incomplete)")

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.open(str(step))
    # Frontal-Delaunay also handles the periodic faces in the WE-FI models.
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.05)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    gmsh.write(str(out))
    gmsh.finalize()
    _ascii_to_binary_stl(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step_dir", type=Path)
    ap.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "frontend/public/assets/models",
    )
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for step in sorted(args.step_dir.glob("*.step")):
        out = args.out / f"{step.stem}.stl"
        try:
            convert(step, out)
        except Exception as e:  # noqa: BLE001 - keep converting the rest
            print(f"SKIPPED {step.name}: {e}")
            continue
        print(f"{step.name} -> {out.name} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
