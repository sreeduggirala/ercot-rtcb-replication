# Validation history

## Initial extraction, December 14, 2026

Run with Python 3.14.3 and the locked packages on macOS ARM64. Nothing is imported from the research repository.

- **Full run.** All 18 stages ran from the raw inputs in about 15 minutes. All 205 input fingerprints matched.
- **Independent baseline.** The original research scripts were run separately, in their original layout, on a copy of the same data. Their 15 logs are the reference logs. This repository's logs match them after whitespace normalization, apart from one pandas storage label (`ArrowStringArray` for `StringArray`) that the verifier ignores.
- **Row-level outputs.** All 1,134 per-day parquet files (decomposition, its sensitivity, market power) are exactly equal to the baseline's, and the four hourly CSVs are byte-identical.
- **Price panel.** `analysis/build_panel.py` is new. The study's hourly panel had been built by two scratch scripts from raw files that were not kept. Rebuilt from ERCOT's annual files downloaded again on December 14, it is byte-identical to the panel the study used, and the 15-minute series is equal in every field.
- **Downloader.** `scripts/fetch_ercot.py` was tested on one sampled day (July 29, 2026) against the original download: the same 17 files, with identical values in every shared column. Four real-time files gain a `QSE` column that the original download dropped; no analysis script reads it. The `prices`, `hub`, `plan` and `load` commands were only tested with `--dry-run`.
- **Verifier.** It fails when one digit of one log is changed.

Two reference logs, `premium` and `build_panel`, come from this repository, since those scripts are new. `premium` re-estimates the R1 intervals with its own random stream. The Non-Spin 90% interval is [0.33, 1.38]; the analysis log quotes [0.34, 1.37].

This shows that the extraction reproduces the existing analysis. It is not an independent review of the design or the source data. Not checked by any script: the gate calculations for decomposition revisions 4 and 5, which were run by hand and are recorded in the analysis log, and the numbers in prose.
