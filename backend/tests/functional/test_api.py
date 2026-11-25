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
    assert {b["order_code"] for b in boards} == {"7449981", "7449982", "7449983", "7449984"}
    assert all(b["slots"] for b in boards)


def test_list_components_filtered():
    res = client.get("/api/components", params={"kind": "cmc"})
    assert res.status_code == 200
    entries = res.json()
    assert len(entries) == 21
    assert all(e["kind"] == "cmc" for e in entries)
    assert all(e["order_code"] for e in entries)


def test_simulate_dm_and_cm():
    for mode in ("dm", "cm"):
        req = {**DESIGN, "conditions": {**DESIGN["conditions"], "mode": mode}}
        res = client.post("/api/simulate", json=req)
        assert res.status_code == 200
        body = res.json()
        assert body["mode"] == mode
        assert len(body["points"]) == 51
        ils = [p["insertion_loss_db"] for p in body["points"]]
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
    assert "K" in text  # coupled inductor of the CMC
    assert "Rload" in text
    assert text.rstrip().endswith(".end")


def test_kicad_export_zip():
    res = client.post("/api/export/kicad", json=DESIGN)
    assert res.status_code == 200
    zf = zipfile.ZipFile(io.BytesIO(res.content))
    names = zf.namelist()
    assert any(n.endswith(".kicad_pcb") for n in names)
    assert any(n.endswith(".kicad_sym") for n in names)
    pcb = zf.read([n for n in names if n.endswith(".kicad_pcb")][0]).decode()
    assert "744823210" in pcb or "we-cmb-10m-2a" in pcb


def test_summary_export():
    res = client.post("/api/export/summary", json=DESIGN)
    assert res.status_code == 200
    text = res.text
    assert "7449981" in text
    assert "Bill of materials" in text
    assert "744823210" in text
    assert "dB" in text
