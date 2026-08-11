# ACR — Slide Notes (SIH Internal Round)

> Locked 2026-08-10, after end-to-end verification of the live demo (7/7 steps,
> 0.69s) and a regression test that enforces the calibration claim.
> README updates deferred to the post-round list.

## Deck audit (2026-08-10) — what the generated deck actually contained

- The uploaded deck is **12 slides** (not the 20 the prompt specified) — the
  results slide (Slide 9) is correct verbatim, but the deck is an older/partial
  generation. Regenerate from `MANUS_PPT_PROMPT_v2.md` before the round.
- **Removed from the next generation:** the invented "90% of energy consumed by
  data movement" statistic (Slide 2 of the old deck — no verified source), and
  all fictional CLI output (`acr connect --device pcm` etc. — ACR is a Python
  API, not a shell CLI; those commands do not exist).
- Any terminal art in the deck must reproduce the real `live_demo.py` output
  (approved transcript in `MANUS_PPT_PROMPT_v2.md` Slide 11).
- Verify the OUTPUT deck slide-by-slide against this file and the facts block —
  never trust the prompt alone.

## Calibration Number — Speaker Script (memorize this, two claims, not one blended number)

> "On the real runtime — real AnalogCell, real DeviceProfiler, twenty cells —
> closed-loop calibration lands at 0.07% median error, about 100× better than
> open-loop's typical case. The mean sits at 0.50%, still a 14× improvement,
> pulled up by a few harder-to-calibrate cells. Both numbers, and the threshold
> behind them, are backed by an automated test — if a future change ever breaks
> this claim, we catch it before we present it."

## Why two numbers (prepared answer to "which is it, 14× or 100×?")

- **Median (0.07%, ~100×):** the typical cell — most cells calibrate almost perfectly.
- **Mean (0.50%, ~14×):** pulled up by a few hard cells (1 of 20 hit the 50-pulse cap in the canonical run, landing at ~12.8%).
- Both are real; they measure different things. Saying only one would be cherry-picking.

## Measurement protocol (what the numbers are on)

- 20 cells: targets 0.2 / 0.4 / 0.6 / 0.8 × seeds 1–5.
- Real path: `AnalogCell` + `DeviceProfiler(n_characterization_pulses=10)` fitted profile, matched-profile, 50-pulse cap.
- Open-loop = compiled pulse plan only; closed-loop = `closed_loop_program` with feedback.
- Live demo reproduces this every run in ~2.5 ms (Step 7).

## Guardrails

- `tests/test_critical.py` — `test_headline_calibration_claim`: closed-loop must beat open-loop AND stay <1% mean / <0.5% median. Fails loudly on any regression.
- Full suite: 235 tests, 9/9 files green.

## Live demo facts

- 7/7 steps, ~0.7s total. Steps: connect → calibrate → program → read → CompensationTick (20× overhead reduction) → configure-guard (regression check) → calibration comparison.
- Fail-safe: every step isolated; full tracebacks go to stderr, never the projection.
