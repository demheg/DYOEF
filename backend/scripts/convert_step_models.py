"""Convert genuine WE STEP models (KiCad-Library 3dmodels/) to STL for the UI.

The default converter uses ``gmsh``. ``--method ocp`` instead uses the optional
``cadquery-ocp`` + VTK packages for direct OpenCASCADE tessellation, which can
handle models that gmsh cannot mesh. Neither is an application runtime dependency.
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


def convert(step: Path, out: Path, heal: bool = False) -> None:
    import gmsh

    with step.open("rb") as fh:
        fh.seek(max(0, step.stat().st_size - 100))
        tail = fh.read()
    if b"END-ISO-10303-21;" not in tail:
        raise ValueError(f"{step.name} is truncated (download incomplete)")

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        if heal:
            gmsh.model.occ.importShapes(str(step))
            gmsh.model.occ.healShapes(tolerance=1e-6)
            gmsh.model.occ.synchronize()
        else:
            gmsh.open(str(step))
        # Frontal-Delaunay handles the periodic faces in the WE-FI models.
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.2)
        gmsh.option.setNumber("Mesh.MeshSizeMin", 0.1)
        gmsh.option.setNumber("Mesh.Algorithm", 6)
        gmsh.model.mesh.generate(2)
        gmsh.write(str(out))
    finally:
        gmsh.finalize()
    _ascii_to_binary_stl(out)


def convert_ocp(step: Path, out: Path, deflection: float = 1.0, angular_deflection: float = 0.35) -> None:
    """Use OpenCASCADE directly, bypassing gmsh's periodic-surface mesher.

    Requires the optional ``cadquery-ocp`` and VTK conversion-time packages.
    """
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    from OCP.StlAPI import StlAPI_Writer

    reader = STEPControl_Reader()
    if reader.ReadFile(str(step)) != IFSelect_RetDone:
        raise ValueError(f"OpenCASCADE cannot read {step.name}")
    reader.TransferRoots()
    shape = reader.OneShape()
    BRepMesh_IncrementalMesh(shape, deflection, False, angular_deflection, True)
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    if not writer.Write(shape, str(out)):
        raise ValueError(f"OpenCASCADE cannot write {out.name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step_dir", type=Path)
    ap.add_argument("--method", choices=("gmsh", "ocp"), default="gmsh")
    ap.add_argument("--heal", action="store_true", help="repair OpenCASCADE shapes before gmsh meshing")
    ap.add_argument("--deflection", type=float, default=1.0, help="OCP mesh deflection in mm")
    ap.add_argument("--angular-deflection", type=float, default=0.35, help="OCP angular tolerance in radians")
    ap.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "frontend/public/assets/models",
    )
    args = ap.parse_args()
    if args.heal and args.method != "gmsh":
        ap.error("--heal is only used by the gmsh method")
    args.out.mkdir(parents=True, exist_ok=True)
    for step in sorted(args.step_dir.glob("*.step")):
        out = args.out / f"{step.stem}.stl"
        try:
            if args.method == "ocp":
                convert_ocp(
                    step,
                    out,
                    deflection=args.deflection,
                    angular_deflection=args.angular_deflection,
                )
            else:
                convert(step, out, heal=args.heal)
        except Exception as e:  # noqa: BLE001 - keep converting the rest
            print(f"SKIPPED {step.name}: {e}")
            continue
        print(f"{step.name} -> {out.name} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
