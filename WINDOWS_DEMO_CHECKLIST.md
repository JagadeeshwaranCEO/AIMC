# Windows Demo-Machine Checklist (SIH Internal Round)

> Run this ONCE on the presentation laptop BEFORE round day, then again at the
> venue. Everything is local — no network needed after `pip install`.

## Prerequisites (install once, day before)

1. **Python 3.10–3.12** from https://www.python.org/downloads/windows/
   - Check "Add python.exe to PATH" during install.
   - Do NOT use the Microsoft Store Python (path/PEP 668 issues).
   - Verify: open PowerShell (not cmd) and run `python --version`.
2. **Git** (optional — only needed to clone): https://git-scm.com/download/win

## Clone + install (day before)

```powershell
cd C:\
git clone https://github.com/JagadeeshwaranCEO/AIMC.git acr
cd acr

python -m venv venv
venv\Scripts\activate
pip install -e ".[torch,dashboard,dev]"
```

## Verification (the acceptance gate — every line must pass)

```powershell
# 1. Full suite: expect "Results: 9 passed" (235 tests)
python tests\run_all.py

# 2. Live demo: expect "Result: 7/7 steps clean" in ~0.7 s, including:
#    - closed-loop mean ~0.5%, median ~0.07%
#    - improvement ~14x mean / ~100x median
#    - CompensationTick ~20.0x overhead reduction
python live_demo.py

# 3. Dashboard: opens in browser, 5 tabs, no errors
streamlit run dashboard\app.py
#    Tab 5 "Live Drift Demo": Program -> Inject Drift -> Run Tick
#    expect raw ~5% -> corrected ~2% (2.5x) after one tick
```

## If a number looks wrong on demo day

- Run `python tests\run_all.py` first — the suite enforces the headline claims.
- Small run-to-run variance is expected (stochastic cells): median ~0.05–0.10%,
  mean ~0.4–0.7%, improvement ~12–16× mean / ~80–120× median.
- If the demo itself errors, exit to PowerShell: the demo prints short reasons
  to console and full tracebacks to stderr only — never show a traceback to the panel.

## Presentation-day quick check (5 minutes)

```powershell
venv\Scripts\activate
cd C:\acr
python live_demo.py          # 7/7 steps
```

- Keep this window OPEN and scrolled to the final result before the round starts.
- Dashboard is backup engagement (visitors clicking Inject Drift), not a requirement.

## Known cross-platform notes

- Tests run identically on Windows/macOS/Linux (numpy + optional torch).
- `streamlit` and `torch` wheels: Python 3.12 recommended for Windows.
- Anything above produces a different result than expected — record the exact
  output and message it before the round; do not improvise new numbers on stage.
