"""Unit tests for board topologies and the insertion-loss simulation."""

import math

import pytest

from emc_filter.core.boards import BOARDS, IncompletePartDataError, get_board
from emc_filter.core.components import (
    CapacitorPart,
    CMCPart,
    DiffChokePart,
    LibraryEntry,
)
from emc_filter.core.simulate import SimConditions, frequency_axis, simulate


def cmc_entry(inductance=10e-3, dcr=0.1, cw=0.0, k=0.999):
    return LibraryEntry(
        "test-cmc",
        "cmc",
        CMCPart("000000000", "WE-CMB", inductance, dcr, 1.0, coupling=k, winding_cap_f=cw),
    )


def cap_entry(c=100e-9, esr=0.0, esl=0.0):
    return LibraryEntry("test-cap", "capacitor", CapacitorPart("000000000000", "WCAP-FTX2", "X2", c, esr, esl))


def test_all_boards_build_empty():
    for board in BOARDS:
        net = board.build({})
        assert net.elements, board.order_code


def test_real_board_outlines_match_board_extents():
    for board in BOARDS:
        if not board.outline:
            continue
        xs, ys = zip(*board.outline, strict=False)
        assert min(xs) == pytest.approx(0)
        assert min(ys) == pytest.approx(0)
        assert max(xs) == pytest.approx(board.size_mm[0])
        assert max(ys) == pytest.approx(board.size_mm[1])
        for item in board.silkscreen:
            if "vertices" in item:
                item_x, item_y = zip(*(vertex[:2] for vertex in item["vertices"]), strict=False)
            elif item["kind"] == "wire":
                item_x = (item["x1"], item["x2"])
                item_y = (item["y1"], item["y2"])
            else:
                item_x = (item["x"],)
                item_y = (item["y"],)
            assert all(0 <= x <= board.size_mm[0] for x in item_x)
            assert all(0 <= y <= board.size_mm[1] for y in item_y)


def test_unknown_board_raises():
    with pytest.raises(KeyError):
        get_board("0000000")


def test_incomplete_capacitor_data_raises():
    board = get_board("7449981")
    bad = LibraryEntry("bad-cap", "capacitor", CapacitorPart(None, "WCAP-FTX2", "X2", None))
    with pytest.raises(IncompletePartDataError):
        board.build({"CX1": bad})


def test_wrong_part_kind_rejected():
    board = get_board("7449981")
    with pytest.raises(TypeError):
        board.build({"CX1": cmc_entry()})


def test_frequency_axis_log_spacing():
    cond = SimConditions(f_start_hz=1e4, f_stop=1e6, points=3)
    axis = frequency_axis(cond)
    assert axis == pytest.approx([1e4, 1e5, 1e6])


def test_empty_board_has_no_attenuation():
    """Jumpered board (no components) should show ~0 dB insertion loss."""
    board = get_board("7449984")
    cond = SimConditions(points=11)
    sweep = simulate(board, {}, cond)
    assert max(abs(p.insertion_loss_db) for p in sweep) < 0.5


def test_rc_board_attenuates_above_cutoff():
    """7449981 with only CX2: C across the output behind 50+50 ohm.

    fc = 1/(2*pi*(Zs||ZL)*C) with Zs||ZL = 25 ohm, C = 100 nF -> ~63.7 kHz.
    Well above fc the insertion loss rises with ~20 dB/decade.
    """
    board = get_board("7449981")
    cond = SimConditions(f_start_hz=1e6, f_stop=1e8, points=21)
    sweep = simulate(board, {"CX2": cap_entry(100e-9)}, cond)
    il_low, il_high = sweep[0].insertion_loss_db, sweep[-1].insertion_loss_db
    assert il_low > 10  # already attenuating at 1 MHz
    assert il_high - il_low == pytest.approx(40, abs=3)  # two decades, 20 dB/dec


def test_cmc_blocks_cm_but_not_dm():
    """A CMC-only board attenuates CM strongly and DM barely at midband."""
    board = get_board("7449981")
    assignment = {"CMC": cmc_entry(inductance=10e-3)}
    cm = simulate(board, assignment, SimConditions(mode="cm", f_start_hz=1e6, f_stop=1e6, points=2))
    dm = simulate(board, assignment, SimConditions(mode="dm", f_start_hz=1e6, f_stop=1e6, points=2))
    # CM at 1 MHz: Z_cm = 2*pi*1e6*10mH = 62.8 kohm -> large IL
    assert cm[0].insertion_loss_db > 50
    # DM at 1 MHz: leakage only (k=0.999 -> 2*L*(1-k^2) ~ 40 uH) -> small IL
    assert dm[0].insertion_loss_db < 6


def test_input_impedance_approaches_load_at_low_freq():
    board = get_board("7449981")
    cond = SimConditions(f_start_hz=1e3, f_stop=1e3, points=2, z_load_ohm=75.0)
    sweep = simulate(board, {"CMC": cmc_entry()}, cond)
    assert sweep[0].zin_mag_ohm == pytest.approx(75.0, rel=0.05)


def test_diff_choke_variant_of_7449983():
    board = get_board("7449983")
    assignment = {
        "CMC1": cmc_entry(),
        "L1": LibraryEntry("d1", "diff_choke", DiffChokePart(None, "WE-PD", 22e-6, 0.05, 2.0)),
        "L2": LibraryEntry("d2", "diff_choke", DiffChokePart(None, "WE-PD", 22e-6, 0.05, 2.0)),
    }
    sweep = simulate(board, assignment, SimConditions(f_start_hz=1e5, f_stop=1e8, points=11))
    assert all(math.isfinite(p.insertion_loss_db) for p in sweep)
    # DM attenuation must grow with frequency (series L + shunt nothing)
    assert sweep[-1].insertion_loss_db > sweep[0].insertion_loss_db
