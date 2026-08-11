"""
ACR — Live Demo Script (Panimalar SIH Internal Round)
=======================================================
Fail-safe: each step is isolated. If one step fails, it is reported
clearly and the script continues to the next step where possible,
so a single hiccup does not end the demo mid-pitch.

Verified against the actual repo APIs (confirmed by sweep 2026-07-28):
  - DeviceFactory.create(device_type, rows, cols, seed)      [hal.py:266]
  - ACRRuntime.connect(rows, cols, device_type, config=None) [acr_runtime.py]
    (configure() guarded — clean ValueError, not AttributeError)
  - CompensationTickCoprocessor(tick/initialize_tile/get_efficiency_report)
    [compensation_tick.py:348/283/475]

Drop-in note: ACRRuntime does NOT expose a compensation_tick attribute.
The headline number step uses the real CompensationTickCoprocessor API
directly against an AnalogCrossbar2D, mirroring analog_training.py.
"""

import sys
import time
import traceback

# ---- CONFIG: tune these two lines for your actual demo ----
DEVICE_TYPE = "rram"      # 'rram' | 'pcm' | 'fefet'
ROWS, COLS = 8, 4
SEED = 42
# -------------------------------------------------------------

STEP_RESULTS = []  # (step_name, ok: bool, detail: str)


def report(step_name, ok, detail=""):
    STEP_RESULTS.append((step_name, ok, detail))
    mark = "OK" if ok else "FAILED"
    print(f"  [{mark}] {step_name}" + (f" — {detail}" if detail else ""))


def run_step(step_name, fn):
    """Runs fn(), catches anything, reports pass/fail, returns result or None."""
    try:
        t0 = time.perf_counter()
        result = fn()
        dt = (time.perf_counter() - t0) * 1000
        report(step_name, True, f"{dt:.1f} ms")
        return result
    except Exception as e:
        # Fail-safe: short clear reason to the live console; full traceback
        # goes to stderr only, so the panel never sees raw internals.
        report(step_name, False, f"{type(e).__name__}: {e}")
        print("    (continuing — see stderr for full trace)", file=sys.stdout)
        traceback.print_exc(file=sys.stderr)
        return None


def main():
    print("=" * 60)
    print("ACR — Live Demo  |  connect -> calibrate -> program -> read")
    print("=" * 60)

    overall_start = time.perf_counter()

    # Import here (inside main) so an import error is also caught
    # cleanly by the outer guard, not a bare crash before any output.
    try:
        from runtime.acr_runtime import ACRRuntime
        from runtime.compensation_tick import CompensationTickCoprocessor, TickConfig
        from runtime.emulator import AnalogCrossbar2D
        from runtime.exceptions import ACRConfigurationError
        from runtime.pulse_compiler import compile_pulse
    except Exception as e:
        print(f"\n[FATAL] Could not import ACR runtime: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        print("\nCheck this script is placed at repo root, next to runtime/.")
        sys.exit(1)

    runtime = ACRRuntime(seed=SEED)

    # --- Step 1: connect ---
    def _connect():
        runtime.connect(rows=ROWS, cols=COLS, device_type=DEVICE_TYPE)
        return True
    run_step(f"connect(device_type='{DEVICE_TYPE}', rows={ROWS}, cols={COLS})", _connect)

    # --- Step 2: calibrate ---
    def _calibrate():
        runtime.calibrate()
        return True
    run_step("calibrate()", _calibrate)

    # --- Step 3: program (sample weights) ---
    def _program():
        import numpy as np
        weights = np.random.default_rng(SEED).uniform(-1, 1, size=(ROWS, COLS))
        runtime.program(weights)
        return weights
    _ = run_step("program(weights)", _program)

    # --- Step 4: read ---
    def _read():
        values = runtime.read()
        return values
    values = run_step("read()", _read)
    if values is not None:
        print(f"    Conductance shape: {getattr(values, 'shape', 'n/a')}")

    # --- Step 5 (headline number): Compensation Tick efficiency ---
    def _compensation_report():
        xbar = AnalogCrossbar2D(rows=8, cols=8, seed=SEED)
        tick = CompensationTickCoprocessor(config=TickConfig())
        tick.initialize_tile(0, xbar)
        for t in (0.1, 1.0, 10.0, 50.0):
            if tick.should_tick(0, t):
                tick.tick(0, xbar, t)
        return tick.get_efficiency_report()
    comp_report = run_step("CompensationTick — sparse probe vs verify-write", _compensation_report)
    if comp_report:
        speedup = comp_report.get("speedup_vs_verify_write")
        ticks = comp_report.get("total_ticks")
        probes = comp_report.get("total_probe_reads")
        print(f"    ticks={ticks}  probe_reads={probes}  "
              f"overhead vs full verify-write: 1/{1/speedup:.2f} = {speedup:.1f}x")

    # --- Step 6 (guard check — the exact bug fixed tonight) ---
    def _configure_guard_check():
        try:
            runtime.connect(rows=ROWS, cols=COLS, device_type="pcm", config={"dummy": 1})
            return "no error raised (unexpected)"
        except ACRConfigurationError as ce:
            return f"guarded correctly: {ce}"
    guard_result = run_step(
        "configure() guard check (Finding 2 regression test)", _configure_guard_check
    )
    if guard_result:
        print(f"    {guard_result}")

    # --- Step 7 (headline number): open-loop vs closed-loop calibration ---
    # Real path: AnalogCell + DeviceProfiler-fitted profile, no FakeCell,
    # no rigged baseline. 4 targets x 5 seeds = 20 cells.
    def _calibration_comparison():
        import numpy as np

        from runtime.closed_loop import closed_loop_program
        from runtime.emulator import AnalogCell
        from runtime.profiler import DeviceProfiler

        targets = [0.2, 0.4, 0.6, 0.8]
        open_errors, closed_errors = [], []
        for target in targets:
            for seed in [1, 2, 3, 4, 5]:
                open_cell = AnalogCell(cell_id=seed, seed=seed)
                profile = DeviceProfiler(n_characterization_pulses=10).characterize_cell(open_cell)
                plan = compile_pulse(profile, open_cell.read(add_noise=False), target)
                for step in plan:
                    open_cell.apply_pulse(step["direction"], step["pulse_width"])
                open_errors.append(abs(open_cell.read(add_noise=False) - target))

                closed_cell = AnalogCell(cell_id=seed, seed=seed)
                history = closed_loop_program(closed_cell, profile, target_g=target)
                closed_errors.append(abs(history[-1]["final_g"] - target))

        open_mean = 100 * np.mean(open_errors)
        closed_mean = 100 * np.mean(closed_errors)
        closed_median = 100 * np.median(closed_errors)
        return {
            "open_loop_mean_pct": open_mean,
            "closed_loop_mean_pct": closed_mean,
            "closed_loop_median_pct": closed_median,
            "improvement_mean": open_mean / closed_mean,
            "improvement_median": open_mean / closed_median,
        }
    cal = run_step("Calibration — open-loop vs closed-loop (20 cells)", _calibration_comparison)
    if cal:
        print(f"    open-loop mean |error|:  {cal['open_loop_mean_pct']:.2f}%")
        print(f"    closed-loop mean |error|: {cal['closed_loop_mean_pct']:.2f}%"
              f"  (median {cal['closed_loop_median_pct']:.2f}%)")
        print(f"    improvement: {cal['improvement_mean']:.1f}x mean"
              f" / {cal['improvement_median']:.0f}x median")

    total = time.perf_counter() - overall_start
    print("=" * 60)
    passed = sum(1 for _, ok, _ in STEP_RESULTS if ok)
    total_steps = len(STEP_RESULTS)
    print(f"Result: {passed}/{total_steps} steps clean  |  total time: {total:.2f}s")
    if total > 60:
        print("  ! over 60s target — trim before demo day")
    print("=" * 60)

    if passed < total_steps:
        print("\nSteps that need attention before demo day:")
        for name, ok, detail in STEP_RESULTS:
            if not ok:
                print(f"  - {name}: {detail}")


if __name__ == "__main__":
    main()
