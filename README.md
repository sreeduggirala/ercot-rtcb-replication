# The ERCOT Non-Spin day-ahead premium

Analysis code for Sreevanth Duggirala's study of ancillary service prices in the first year of ERCOT's real-time co-optimization market (RTC+B, live December 5, 2025). The paper is in preparation and its title is not final.

**Question.** From February 1 to December 5, 2026, day-ahead Non-Spinning Reserve cleared about $0.88/MW-h above real time. Why?

**Findings so far**
- **Not a missing scarcity tail.** Fifteen years of hub prices imply an expected spread at or above the realized one. Energy prices explain the day-to-day variation, not the level.
- **One curve, two quantities.** Both markets price Non-Spin on the same demand curve. Real time clears about 560 MW further out, and its price sits on the curve in 88% of hours.
- **Who fills the gap.** Generation (+1.1 GW) and batteries (+0.4 GW), against about 1 GW of purely financial day-ahead offers with no real-time counterpart.
- **Limits to arbitrage.** Those financial sellers earn about $0.58/MW-h before fees, yet their volume does not grow significantly and the spread does not close.
- **Market power.** No evidence for it, but it is not ruled out.

[RESULTS.md](RESULTS.md) maps each result to its code and states the conditions attached to it.

## Reproduce

Install [uv](https://docs.astral.sh/uv/) and obtain the inputs described in [data/README.md](data/README.md). All are public and need no account.

```sh
uv sync --frozen
uv run --frozen python scripts/reproduce.py --check-inputs
uv run --frozen python scripts/reproduce.py
```

The runner checks input fingerprints, runs the stages in dependency order, stops on failure, and then compares every log with `reference/logs/`. Logs and timings go to `results/`. Python and package versions are fixed in `.python-version` and `uv.lock`; seeds are fixed in the code.

ERCOT republishes current-year files weekly, so newly downloaded inputs will not match the frozen fingerprints. `--allow-input-drift` runs them anyway, and any changed number then shows up as a diff. Do not replace the reference logs just to make a changed result pass.

## Contents

- `analysis/`: price panel, demand curves, tests and decomposition.
- `scripts/`: data download, reproduction and verification.
- `protocols/`: the analysis log with every declared test and its result, the commit history behind it, and the 2027 pre-registration.
- `reference/`: the frozen day list, gate days, input fingerprints and reference logs.
- `archive/`: superseded scripts, including the ones behind failed gates. Not run.
- `paper/`: the manuscript goes here and is ignored by Git.

## Status of the declarations

Tests were declared in a private Git repository before they ran; [protocols/HISTORY.md](protocols/HISTORY.md) lists the commits. That is not an external registration. The one exception is the 2027 floor-binding prediction in [protocols/PREREG_R6.md](protocols/PREREG_R6.md), which is a draft to be posted to OSF before any 2027 data exist.

38 sampled days were not yet published when the sample was frozen. The declared full-window rerun will add them.

## License

Code and documentation are released under the [MIT License](LICENSE). The manuscript is not covered by it. ERCOT and EIA data remain subject to their providers' terms.
