"""Every footprint mapped in the component library must have a genuine WE 3D
model (STEP converted to STL) in the frontend assets - checked in CI."""

from pathlib import Path

import numpy as np

from emc_filter.core.components import ComponentLibrary

MODELS = Path(__file__).resolve().parents[3] / "frontend/public/assets/models"


def test_stl_model_exists_for_every_mapped_footprint():
    lib = ComponentLibrary.load_default()
    missing = []
    for entry in lib.all():
        fp = entry.part.footprint
        if not fp:
            continue
        # the WE-CMB-M package is shared; one model covers all order codes
        name = "L_Wurth_WE-CMB-M_744823210" if fp.startswith("L_Wurth_WE-CMB-M_") else fp
        if not (MODELS / f"{name}.stl").exists():
            missing.append(name)
    assert not missing, f"missing 3D models: {missing}"


def test_all_stl_models_are_complete_and_finite():
    dtype = np.dtype(
        [
            ("normal", "<f4", 3),
            ("vertices", "<f4", (3, 3)),
            ("attribute", "<u2"),
        ]
    )
    for path in MODELS.glob("*.stl"):
        data = path.read_bytes()
        facet_count = int(np.frombuffer(data, offset=80, count=1, dtype="<u4")[0])
        assert len(data) == 84 + 50 * facet_count, path.name
        facets = np.frombuffer(data, offset=84, count=facet_count, dtype=dtype)
        assert facet_count > 0, path.name
        assert np.isfinite(facets["normal"]).all(), path.name
        assert np.isfinite(facets["vertices"]).all(), path.name
