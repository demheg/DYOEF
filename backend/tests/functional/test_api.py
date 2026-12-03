"""Functional tests for the HTTP API (end-to-end through FastAPI TestClient)."""

import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from emc_filter.api.app import app

client = TestClient(app)

DESIGN = {
    "board": "7449981",
    "assignment": {
        "CMC": "we-cmb-10m-2a",
        "CX1": "wcap-ftx2-890324023025",
        "CX2": "wcap-ftx2-890324023025",
        "CY1": "wcap-cssa-8853522130151",
        "CY2": "wcap-cssa-8853522130151",
        "R": "bleeder-1m",
    },
    "conditions": {"mode": "dm", "z_source_ohm": 50, "z_load_ohm": 50, "points": 51},
}


def test_list_boards():
    res = client.get("/api/boards")
    assert res.status_code == 200
    boards = res.json()
    assert {b["order_code"] for b in boards} == {
        "7449981-1",
        "7449981-2",
        "7449981-3",
        "7449981-4",
        "7449982",
        "7449983",
        "7449984",
    }
    assert all(b["slots"] for b in boards)


def test_list_components_filtered():
    res = client.get("/api/components", params={"kind": "cmc"})
    assert res.status_code == 200
    entries = res.json()
    assert len(entries) == 32  # 21 kit THT chokes + 11 WE-UCF SMD chokes
    assert all(e["kind"] == "cmc" for e in entries)
    assert all(e["order_code"] for e in entries)


def test_simulate_dm_and_cm():
    """One request returns both modes."""
    res = client.post("/api/simulate", json=DESIGN)
    assert res.status_code == 200
    body = res.json()
    assert set(body) == {"dm", "cm"}
    for mode in ("dm", "cm"):
        assert body[mode]["mode"] == mode
        assert len(body[mode]["points"]) == 51
        ils = [p["insertion_loss_db"] for p in body[mode]["points"]]
        assert max(ils) > 40, f"filter should attenuate strongly in {mode}"


def test_simulate_unknown_board_404():
    res = client.post("/api/simulate", json={**DESIGN, "board": "nope"})
    assert res.status_code == 404


def test_simulate_unknown_component_422():
    bad = {**DESIGN, "assignment": {"CMC": "no-such-part"}}
    res = client.post("/api/simulate", json=bad)
    assert res.status_code == 422


@pytest.mark.parametrize("sim", ["ltspice", "qspice", "ngspice"])
def test_spice_export(sim):
    res = client.post(f"/api/export/spice/{sim}", json=DESIGN)
    assert res.status_code == 200
    text = res.text
    assert ".ac dec" in text
    assert "K" in text  # coupled inductor of the CMC (lumped fallback)
    assert "Rload" in text
    # the X2 capacitor has a complete genuine WE model -> X + .subckt embedded
    assert "XCX2" in text
    assert ".subckt 890324023025_150nF" in text
    assert text.rstrip().endswith(".end")


@pytest.mark.parametrize("sim", ["ltspice", "qspice", "ngspice"])
def test_spice_export_genuine_cmc_model(sim):
    """WE-CMBNC chokes have complete models in the WE library (CMBNC base)."""
    req = {**DESIGN, "assignment": {**DESIGN["assignment"], "CMC": "we-cmbnc-9m-5a"}}
    res = client.post(f"/api/export/spice/{sim}", json=req)
    assert res.status_code == 200
    text = res.text
    assert "XCMC" in text
    assert ".subckt M_7448030509_9m" in text
    assert "{" not in text  # fully flattened, simulator-agnostic


def test_spice_export_warns_on_incomplete_upstream_model():
    """WE-CMB.lib on master lacks the CMB base subckt -> lumped fallback + warning."""
    res = client.post("/api/export/spice/ltspice", json=DESIGN)
    assert res.status_code == 200
    assert "WARNING" in res.text


def test_kicad_export_zip():
    res = client.post("/api/export/kicad", json=DESIGN)
    assert res.status_code == 200
    zf = zipfile.ZipFile(io.BytesIO(res.content))
    names = zf.namelist()
    assert any(n.endswith(".kicad_pcb") for n in names)
    assert any(n.endswith(".kicad_sym") for n in names)
    # genuine WE footprints embedded in the pcb and shipped as a library
    assert any("WE_EMC_Kit.pretty/" in n for n in names)
    assert any("License_Terms_WE_KiCad" in n for n in names)
    pcb = zf.read([n for n in names if n.endswith(".kicad_pcb")][0]).decode()
    assert "L_Wurth_WE-CMB-M_744823210" in pcb  # CMC footprint for we-cmb-10m-2a
    assert 'fp_text reference "CMC"' in pcb  # slot refdes substituted


def test_summary_export():
    res = client.post("/api/export/summary", json=DESIGN)
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("application/pdf")
    assert res.content.startswith(b"%PDF")
    assert len(res.content) > 20000  # contains schematic, charts, render, BOM


def test_summary_markdown_export():
    res = client.post("/api/export/summary.md", json=DESIGN)
    assert res.status_code == 200
    text = res.text
    assert "7449981" in text
    assert "Bill of materials" in text
    assert "744823210" in text
    assert "dB" in text


def test_schematic_svg_endpoint():
    for oc in (
        "7449981",
        "7449981-1",
        "7449981-2",
        "7449981-3",
        "7449981-4",
        "7449982",
        "7449983",
        "7449984",
    ):
        res = client.get(f"/api/boards/{oc}/schematic.svg")
        assert res.status_code == 200
        assert res.headers["content-type"].startswith("image/svg")
        assert 'viewBox="0 0 900 480"' in res.text
        assert 'width="100%" height="100%"' in res.text
        assert 'preserveAspectRatio="xMidYMid meet"' in res.text
        assert 'data-slot="CMC' in res.text  # interactive slot groups present
        assert "slot-value" in res.text
        assert 'data-slot-series="CMC' in res.text
        if oc.startswith("7449981-"):
            assert 'data-slot="CX"' in res.text
            assert 'data-slot="CX1"' not in res.text
            assert 'data-slot="CX2"' not in res.text


def test_fuse_fixed_on_7449984():
    """The fuse is part of the board: populated even with an empty assignment."""
    res = client.post("/api/export/spice/ltspice", json={"board": "7449984", "assignment": {}})
    assert res.status_code == 200
    assert "RF1" in res.text  # fuse resistor emitted with the fixed part

    # ...and an explicit (ignored) assignment cannot remove it
    res = client.post(
        "/api/export/spice/ltspice",
        json={"board": "7449984", "assignment": {"F": None}},
    )
    assert res.status_code == 200
    assert "RF1" in res.text
