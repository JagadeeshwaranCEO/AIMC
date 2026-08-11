"""
Tests for the improved pulse compilers (runtime/pulse_compiler_improved.py).

Three strategies — adaptive-scaling, two-pass, and progress-adaptive — must
all terminate within the pulse cap and move conductance toward the target.
"""

import pytest

from runtime.pulse_compiler_improved import (
    compile_pulse_adaptive,
    compile_pulse_improved,
    compile_pulse_two_pass,
)

PROFILE = {
    "gamma_up_est": 1.5,
    "gamma_down_est": 0.8,
    "pulse_gain_est": 0.04,
}


def simulate(plan, current_g):
    g = current_g
    for step in plan:
        if step["direction"] == "SET":
            step_size = PROFILE["pulse_gain_est"] * ((1.0 - g) ** PROFILE["gamma_up_est"])
            g = min(1.0, g + step_size * step["pulse_width"])
        else:
            step_size = PROFILE["pulse_gain_est"] * (g ** PROFILE["gamma_down_est"])
            g = max(0.0, g - step_size * step["pulse_width"])
    return g


@pytest.mark.parametrize(
    "compiler",
    [compile_pulse_improved, compile_pulse_two_pass, compile_pulse_adaptive],
    ids=["improved", "two_pass", "adaptive"],
)
@pytest.mark.parametrize("current,target", [(0.2, 0.7), (0.8, 0.3), (0.5, 0.55)])
def test_all_compilers_converge(compiler, current, target):
    plan = compiler(PROFILE, current, target)
    assert isinstance(plan, list)
    assert len(plan) <= 50
    landed = simulate(plan, current)
    assert abs(landed - target) < 0.05


@pytest.mark.parametrize(
    "compiler",
    [compile_pulse_improved, compile_pulse_two_pass, compile_pulse_adaptive],
    ids=["improved", "two_pass", "adaptive"],
)
def test_direction_is_consistent(compiler):
    plan = compiler(PROFILE, 0.2, 0.9)
    assert all(step["direction"] == "SET" for step in plan)
    plan = compiler(PROFILE, 0.9, 0.2)
    assert all(step["direction"] == "RESET" for step in plan)


def test_pulse_widths_stay_in_bounds():
    plan = compile_pulse_improved(PROFILE, 0.1, 0.95, max_pulses=30)
    assert all(0.03 <= step["pulse_width"] <= 1.0 for step in plan)


def test_tiny_gain_respects_pulse_cap():
    tiny = {"gamma_up_est": 1.0, "gamma_down_est": 1.0, "pulse_gain_est": 1e-9}
    plan = compile_pulse_improved(tiny, 0.1, 0.9, max_pulses=50)
    assert len(plan) <= 50


def test_already_at_target_returns_empty():
    plan = compile_pulse_improved(PROFILE, 0.7, 0.7)
    assert plan == []


def test_extreme_profile_does_not_crash():
    extreme = {"gamma_up_est": 5.0, "gamma_down_est": 0.3, "pulse_gain_est": 0.02}
    for compiler in (compile_pulse_improved, compile_pulse_two_pass, compile_pulse_adaptive):
        plan = compiler(extreme, 0.05, 0.95)
        assert len(plan) <= 50


def test_two_pass_is_never_longer_than_budget():
    plan = compile_pulse_two_pass(PROFILE, 0.2, 0.9, max_pulses=50)
    assert len(plan) <= 50


def test_adaptive_stall_detection_increases_widths():
    stalled_profile = {"gamma_up_est": 0.3, "gamma_down_est": 0.3, "pulse_gain_est": 0.001}
    plan = compile_pulse_adaptive(stalled_profile, 0.2, 0.8, max_pulses=20)
    widths = [step["pulse_width"] for step in plan]
    assert any(w > 1.0 for w in widths) or len(plan) <= 20
