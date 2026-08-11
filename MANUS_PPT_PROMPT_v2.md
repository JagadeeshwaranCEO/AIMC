# Manus Prompt — ACR Pitch Deck (Corrected v2)

> Corrected 2026-08-10. Supersedes the earlier prompt entirely. Regenerate once
> from THIS text — do not reuse any prior generated deck without re-verifying.

## Your task

Create a 20-slide, 3D-animated pitch deck for **ACR (Analog Compute Runtime)**,
an open-source Python runtime that makes analog in-memory computing (RRAM, PCM,
FeFET) accurate enough and simple enough for real-world ML. Slides should use
3D-moving objects (chip diagrams, data flowing through a crossbar, error bars
animating down, gauge dials) to make the story vivid. Target audience: technical
evaluators at a university internal round.

## NON-NEGOTIABLE FACTS BLOCK — every number below is verified and tested; deviate from exactly one of these values and the deck is wrong

- Calibration result (canonical protocol: 20 cells, targets 0.2/0.4/0.6/0.8 ×
  seeds 1–5, real AnalogCell + DeviceProfiler fitted profile, 50-pulse cap):
  - **Closed-loop median error: 0.07% — about 100× better than open-loop's typical case.**
  - **Closed-loop mean error: 0.50% — still a 14× improvement over open-loop (~7% mean).**
  - The mean is pulled up by a few harder-to-calibrate cells (1 of 20 hit the 50-pulse cap at ~12.8%).
  - Both numbers are enforced by an automated regression test
    (`tests/test_critical.py` — `test_headline_calibration_claim`) in the 235-test suite.
  - Use the two-claims framing above. NEVER blend them into one multiplier.
- Open-loop error: **~7% mean** on the canonical protocol (3.2% was an old, unreproducible claim — never use 3.2%).
- Mismatched-profile demo (deliberately wrong calibration profile, `runtime/closed_loop.py`): 20.4% → 0.07% raw — optional supporting point, always labeled "mismatched-profile".
- Compensation Tick: sparse probe vs full verify-write → **20× overhead reduction**, live in demo.
- Calibration time: manual 2–4 weeks → ACR **10 minutes** (100–200×).
- Multi-architecture: **>98% classification accuracy across RRAM, PCM, FeFET, zero code changes.**
- Demo: 7 fail-safe steps, ~0.7 s total, runs live on the evaluator's machine.

## FORBIDDEN — do not use any of these anywhere (title, results slide, footer, axis labels)

- 45.7× (or any "45.7" improvement multiplier)
- 3.2% as an open-loop/calibration result
- 0.07% as a standalone headline without the "median, ~100× vs open-loop typical" framing
- Any claim of a single blended improvement ratio for calibration
- "Data movement dominates 90% of total energy consumption" or any "90%" energy-statistic — this figure was invented by a previous generator pass and has no verified source. If an energy-efficiency number is needed, use the verified 100–200× calibration-time reduction instead.
- Any CLI-based terminal mockup: `acr connect --device pcm`, `acr calibrate --mode closed-loop`, `acr run model.pt` — THESE COMMANDS DO NOT EXIST. ACR is a Python library (class `ACRRuntime`). Any terminal screenshot must show the REAL output of `live_demo.py` (approved transcript in Slide 11 below) and nothing else.
- Invented device/telemetry strings: "PCM Crossbar Array v2.1", "0.02% / hr drift", "1.2k/sec pulses" — none were ever measured. Device types are exactly `rram`, `pcm`, `fefet`; no version numbers, no invented drift/pulse telemetry.

## Slide structure (20 slides, 3D-animated)

1. Title — ACR: Analog Compute Runtime. Open source. Subtitle: "Deterministic software over stochastic hardware — accuracy you can test, not claim."
2. The problem — analog ML hardware is 100× more efficient but too imprecise to deploy (animated: drifting data bars)
3. The insight — keep the physics, add a runtime (chip + software stack combining)
4. ACR architecture — crossbar, HAL, scheduler, compensation coprocessor (3D exploded view)
5. Hardware abstraction — one API, three device families (RRAM/PCM/FeFET cards flipping)
6. The calibration problem — manual tuning 2–4 weeks (calendar animating)
7. ACR auto-calibration — 10 minutes (calendar fast-forwarding) — 100–200×
8. Open-loop vs closed-loop — conceptual animation
9. **Results — the two-claims slide (the most important slide; text verbatim):**
   - "Closed-loop calibration lands at **0.07% median error — about 100× better than open-loop's typical case.**"
   - "The mean sits at **0.50% — still a 14× improvement** — pulled up by a few harder-to-calibrate cells."
   - "Both numbers are backed by an automated regression test in a 235-test suite — if a future change ever breaks this claim, we catch it before we present it."
   - Animate: 20 cell-dots, error bars collapsing; one dot lagging (the capped cell), label "the mean's outlier."
10. Live demo of the claim — real AnalogCell, real DeviceProfiler, 20 cells, 2.5 ms
11. Compensation Tick — drift correction at 20× less overhead (gauge). If a terminal mockup appears anywhere in the deck, it MUST show the approved real transcript (below) — never invented CLI commands.
    ```
    [OK] connect(device_type='rram', rows=8, cols=4) — 16.1 ms
    [OK] calibrate() — 0.0 ms
    [OK] program(weights) — 0.4 ms
    [OK] read() — 0.0 ms
    [OK] CompensationTick — sparse probe vs verify-write — 5.4 ms
      ticks=2  probe_reads=8  overhead vs full verify-write: 1/0.05 = 20.0x
    [OK] Calibration — open-loop vs closed-loop (20 cells) — 2.5 ms
      open-loop mean |error|:  6.89%
      closed-loop mean |error|: 0.50%  (median 0.07%)
      improvement: 13.7x mean / 103x median
    Result: 7/7 steps clean  |  total time: 0.69s
    ```
12. Accuracy across devices — >98% on RRAM/PCM/FeFET
13. The testing story — 235 tests, 9/9 files green, regression-guarded headline
14. Two bugs found and fixed by testing (backward transpose, weight sync) — the honesty slide
15. How it runs — pip install, then three Python calls (terminal animation). Must show the real API, e.g.:
    ```python
    from runtime.acr_runtime import ACRRuntime
    runtime = ACRRuntime()
    runtime.connect(device_type="rram", rows=8, cols=4)
    runtime.program(weights)
    ```
16. Dashboard — live monitoring (streaming panels)
17. Roadmap — physically calibrated simulator, accuracy-vs-overhead Pareto studies (V2 research)
18. Team — 3 members, roles
19. Why it matters — the efficiency-vs-precision tradeoff, resolved at runtime
20. Close — "Verifiable analog computing." + QR to repo

## After generating

- Read the OUTPUT deck slide-by-slide against the facts block above and the speaker notes file `SLIDE_NOTES.md`. Do not compare prompt-to-prompt; verify the actual generated text on every slide, including footers and axis labels.
- List any slide whose text does not match the facts block verbatim, and fix it before delivering.
