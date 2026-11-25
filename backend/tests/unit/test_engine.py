"""Unit tests for the nodal AC engine, checked against analytic solutions."""

import math

import pytest

from emc_filter.core.engine import (
    Capacitor,
    CoupledInductors,
    CurrentInjection,
    Inductor,
    Network,
    Resistor,
)


def test_resistor_divider():
    net = Network(
        [
            Resistor("in", "out", 50.0),
            Resistor("out", "0", 50.0),
            Resistor("in", "0", 50.0),  # Norton source impedance
        ]
    )
    # 1 V behind 50 ohm -> Norton 20 mA into "in"
    v = net.solve(1e6, [CurrentInjection("in", "0", 1.0 / 50.0)])
    # input node sees 50 || (50+50) = 33.33 ohm; divider halves again
    assert abs(v["out"] - 1.0 / 3.0) < 1e-9


def test_rc_lowpass_transfer():
    r, c = 159.15494309189535, 1e-8  # fc = 100 kHz
    net = Network([Resistor("in", "out", r), Capacitor("out", "0", c)])
    i_inj = 1e-9  # tiny current -> near-ideal current source
    v = net.solve(1e5, [CurrentInjection("in", "0", i_inj)])
    # V_out sees only the capacitor impedance: |V| = I / (2*pi*f*C)
    expected = i_inj / (2 * math.pi * 1e5 * c)
    assert abs(v["out"]) == pytest.approx(expected, rel=1e-9)


def test_capacitor_esr_esl_series_resonance():
    cap = Capacitor("a", "0", c=100e-9, esr=0.05, esl=10e-9)
    f_res = 1.0 / (2 * math.pi * math.sqrt(10e-9 * 100e-9))  # ~5.03 MHz
    omega = 2 * math.pi * f_res
    assert abs(cap.impedance(omega)) == pytest.approx(0.05, rel=1e-6)


def test_inductor_parallel_resonance():
    ind = Inductor("a", "0", inductance=10e-3, dcr=0.5, cp=50e-12)
    f_res = 1.0 / (2 * math.pi * math.sqrt(10e-3 * 50e-12))  # ~225 kHz
    z_res = abs(ind.impedance(2 * math.pi * f_res))
    z_low = abs(ind.impedance(2 * math.pi * 1e3))
    assert z_res > 1000 * z_low


def test_coupled_inductor_common_mode_blocks():
    # CM current: same direction into dotted ends of both windings -> high impedance
    net = Network(
        [
            CoupledInductors("in", "out", "in", "out", l1=10e-3, l2=10e-3, k=0.999),
            Resistor("out", "0", 50.0),
        ]
    )
    v = net.solve(1e6, [CurrentInjection("in", "0", 1e-3)])
    # both windings in parallel for CM: L=10mH -> |Z| ~ 2*pi*1e6*10e-3 = 62.8 kohm
    assert abs(v["in"]) > abs(v["out"]) * 100


def test_coupled_inductor_differential_passes():
    # DM current: in through winding 1, back through winding 2 -> leakage only
    net = Network(
        [
            CoupledInductors("in", "a", "out", "b", l1=10e-3, l2=10e-3, k=0.999),
            Resistor("a", "b", 100.0),
        ]
    )
    v = net.solve(50.0, [CurrentInjection("in", "out", 1e-3)])
    drop = v["in"] - v["out"]
    # at 50 Hz the leakage (2 * L * (1-k^2) ~ 40 uH) is negligible vs 100 ohm
    assert abs(drop) < 1.0  # << the 0.1 V across the load
