"""Cross-validation of the engine against real ngspice.

Skipped when the ngspice binary is not installed. The exported netlist and
the in-app engine solve the same circuit two ways; they must agree.
"""

import math
import shutil
import subprocess

import pytest

from emc_filter.core.boards import BOARDS, get_board
from emc_filter.core.components import ComponentLibrary
from emc_filter.core.simulate import SimConditions, simulate
from emc_filter.export.spice import export_spice

pytestmark = pytest.mark.skipif(
    shutil.which("ngspice") is None, reason="ngspice not installed"
)

lib = ComponentLibrary.load_default()


def _ngspice_load_voltages(deck: str) -> list[tuple[complex, complex]]:
    """(V(Lo), V(No)) per frequency point from a batch-mode AC run."""
    proc = subprocess.run(
        ["ngspice", "-b", "/dev/stdin"],
        input=deck,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert "Error" not in proc.stdout, proc.stdout[-2000:]
    tables = proc.stdout.split("AC Analysis")[1:]
    assert len(tables) == 2

    def parse(t: str) -> list[complex]:
        out = []
        for line in t.splitlines():
            f = line.split()
            if len(f) == 4 and f[0].isdigit():
                out.append(complex(float(f[2]), float(f[3])))
        return out

    return list(zip(parse(tables[0]), parse(tables[1]), strict=True))


@pytest.mark.parametrize(
    "cmc_part",
    ["we-cmb-10m-2a", "we-cmbnc-9m-5a"],  # lumped fallback + genuine model
)
def test_engine_matches_ngspice_dm(cmc_part):
    board = get_board("7449981")
    assignment = {"CMC": lib.get(cmc_part), "CX2": lib.get("wcap-ftx2-890324023025")}
    cond = SimConditions(mode="dm", points=5)  # 1 pt/decade, exact grid match
    deck = export_spice(board, assignment, cond, "ngspice")
    voltages = _ngspice_load_voltages(deck)
    sweep = simulate(board, assignment, cond)
    assert len(voltages) == len(sweep)
    for (v_lo, v_no), pt in zip(voltages, sweep, strict=True):
        il_ngspice = 20 * math.log10(0.5 / abs(v_lo - v_no))
        assert il_ngspice == pytest.approx(pt.insertion_loss_db, abs=2.0)


def test_all_boards_simulate_with_genuine_models():
    """Every board accepts genuine models in both modes without solver errors."""
    full = {
        "CMC": "we-cmbnc-9m-5a",
        "CMC1": "we-cmbnc-9m-5a",
        "CMC2": "we-cmb-10m-2a",
        "CX": "wcap-ftx2-890324023025",
        "CX1": "wcap-ftx2-890324023025",
        "CX2": "wcap-ftx2-890324023006",
        "CX3": "wcap-ftx2-890324023006",
        "CX4": "wcap-ftx2-890324023025",
        "CY1": "wcap-cssa-8853522130151",
        "CY2": "wcap-cssa-8853522130151",
        "R": "bleeder-1m",
        "F": "fuse-3.15a",
        "VDR": "vdr-275vac",
    }
    for board in BOARDS:
        assignment = {s.slot_id: lib.get(full[s.slot_id]) for s in board.slots if s.slot_id in full}
        for mode in ("dm", "cm"):
            sweep = simulate(board, assignment, SimConditions(mode=mode, points=11))
            assert len(sweep) == 11
            assert all(math.isfinite(p.insertion_loss_db) for p in sweep)


def test_genuine_cmc_model_has_more_dm_attenuation_than_lumped():
    """The genuine ladder model includes the real leakage path; the lumped
    k=0.999 approximation underestimates differential-mode attenuation."""
    board = get_board("7449981")
    cond = SimConditions(mode="dm", f_start_hz=1e5, f_stop=1e5, points=2)
    genuine = simulate(board, {"CMC": lib.get("we-cmbnc-9m-5a")}, cond)
    lumped = simulate(board, {"CMC": lib.get("we-cmb-10m-2a")}, cond)
    assert genuine[0].insertion_loss_db > lumped[0].insertion_loss_db + 20
