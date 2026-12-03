"""Per-board component compatibility and genuine models for the added series
(WE-UCF / WE-PBF / WE-FI / WCAP-CSGP)."""

import math

import pytest
from fastapi.testclient import TestClient

from emc_filter.api.app import app
from emc_filter.core.spice_model import flatten_model, load_lib

client = TestClient(app)


def test_slots_carry_allowed_series():
    boards = {b["order_code"]: b for b in client.get("/api/boards").json()}
    for code, expected in {
        "7449981-1": {"WE-LF"},
        "7449981-2": {"WE-CMB"},
        "7449981-3": {"WE-CMB", "WE-CMBNC"},
        "7449981-4": {"WE-CMB", "WE-CMBNC"},
    }.items():
        cmc = next(s for s in boards[code]["slots"] if s["kind"] == "cmc")
        assert set(cmc["allowed_series"]) == expected
    ucf = next(s for s in boards["7449983"]["slots"] if s["kind"] == "cmc")
    assert ucf["allowed_series"] == ["WE-UCF"]
    fi = next(s for s in boards["7449982"]["slots"] if s["kind"] == "diff_choke")
    assert fi["allowed_series"] == ["WE-FI"]


def test_every_selectable_we_part_has_a_verified_registration():
    boards = client.get("/api/boards").json()
    components = {c["part_id"]: c for c in client.get("/api/components").json()}
    checked = 0
    for board in boards:
        for slot in board["slots"]:
            for part_id in slot["allowed_part_ids"]:
                if not components[part_id].get("footprint"):
                    continue
                transform = board["model_transforms"][slot["slot_id"]][part_id]
                assert transform["eagle_element"]
                assert transform["placement_rot"] is not None
                tolerance = 0.35 if transform["mounting"] == "smd" else 0.025
                assert transform["registration_error_mm"] <= tolerance
                if transform["mounting"] == "tht":
                    assert transform["model_registration_error_mm"] <= 0.025
                    assert transform["lead_diameter_mm"] > 0
                checked += 1
    assert checked == 213


def test_7449982_offers_each_matching_x_cap_land_pattern():
    board = next(b for b in client.get("/api/boards").json() if b["order_code"] == "7449982")
    slot = next(s for s in board["slots"] if s["slot_id"] == "CX")
    expected = {
        "wcap-ftx2-890324024005": "C5",
        "wcap-ftx2-890324025045": "C6",
        "wcap-ftx2-890324026027": "C7",
    }
    assert set(slot["allowed_part_ids"]) == set(expected)
    for part, element in expected.items():
        transform = board["model_transforms"]["CX"][part]
        assert transform["eagle_element"] == element
        assert transform["registration_error_mm"] == 0


def test_incompatible_through_hole_parts_are_not_selectable():
    boards = {b["order_code"]: b for b in client.get("/api/boards").json()}
    cx1 = next(s for s in boards["7449984"]["slots"] if s["slot_id"] == "CX1")
    assert "wcap-ftx2-890324022007" not in cx1["allowed_part_ids"]
    assert len(cx1["allowed_part_ids"]) == 4
    cmc = next(s for s in boards["7449982"]["slots"] if s["slot_id"] == "CMC")
    assert "we-cmb-10m-2a" not in cmc["allowed_part_ids"]
    assert "we-cmb-20m-2a" in cmc["allowed_part_ids"]


def test_step_registration_handles_arbitrary_rotation_and_explicit_no_mirror():
    boards = {b["order_code"]: b for b in client.get("/api/boards").json()}
    cmb_s = boards["7449981-2"]["model_transforms"]["CMC"]["we-cmb-20m-0.5a"]
    assert cmb_s["model_registration_error_mm"] == pytest.approx(0, abs=1e-6)
    assert cmb_s["lead_diameter_mm"] == pytest.approx(0.7, abs=1e-5)
    cmb_m = boards["7449981-3"]["model_transforms"]["CMC"]["we-cmb-10m-2a"]
    assert cmb_m["model_registration_error_mm"] == pytest.approx(0, abs=1e-6)
    assert cmb_m["model_mirror"] == ""


def test_new_series_models_flatten_to_literal_values():
    for lib, name in (
        ("WE-UCF.lib", "1712_744290121_0.12m"),
        ("WE-PBF.lib", "7847_7427932_98ohm"),
        ("WE-FI.lib", "7447053_12u"),
        ("WCAP-CSGP_50V.lib", "1206_885012208087_100nF"),
    ):
        flat = flatten_model(load_lib(lib), name)
        assert "{" not in flat, f"{name} still has unresolved parameters"


@pytest.mark.parametrize(
    "board, assignment",
    [
        (
            "7449982",
            {"CMC": "we-cmb-20m-2a", "L1": "we-fi-7447053", "L2": "we-fi-7447053", "CX": "wcap-ftx2-890324026027"},
        ),
        (
            "7449983",
            {
                "CMC1": "we-ucf-744290121",
                "CMC2": "we-ucf-744290321",
                "CX1": "wcap-csgp-885012208087",
                "CX4": "wcap-csgp-885012210031",
                "CY1": "wcap-cssa-8853522130151",
                "CY2": "wcap-cssa-8853522130151",
            },
        ),
        # differential chokes instead of the second CMC (genuine bead models)
        (
            "7449983",
            {
                "CMC1": "we-ucf-744290121",
                "L1": "we-pbf-7427932",
                "L2": "we-pbf-7427932",
                "CX1": "wcap-csgp-885012208087",
            },
        ),
    ],
)
def test_simulate_with_new_series(board, assignment):
    res = client.post("/api/simulate", json={"board": board, "assignment": assignment})
    assert res.status_code == 200
    body = res.json()
    for mode in ("dm", "cm"):
        pts = body[mode]["points"]
        assert all(math.isfinite(p["insertion_loss_db"]) for p in pts)
        assert max(p["insertion_loss_db"] for p in pts) > 10


def test_line_filter_variants_exist_and_restrict_choke_size():
    boards = {b["order_code"]: b for b in client.get("/api/boards").json()}
    for code in ("7449981-1", "7449981-2", "7449981-3", "7449981-4"):
        assert code in boards
        slots = {s["slot_id"]: s for s in boards[code]["slots"]}
        assert "CX" in slots and "CX2" not in slots  # variants have no output X cap
        assert slots["CMC"]["allowed_order_prefixes"]

    # variant -2 accepts only WE-CMB S chokes (744822 prefix)
    cmc = next(s for s in boards["7449981-2"]["slots"] if s["slot_id"] == "CMC")
    assert cmc["allowed_order_prefixes"] == ["744822"]


def test_variant_simulates():
    res = client.post(
        "/api/simulate",
        json={"board": "7449981-1", "assignment": {"CMC": "we-lf-27m-0.4a"}},
    )
    assert res.status_code == 200
    assert set(res.json()) == {"dm", "cm"}
