# Input data

Everything here is excluded from Git, together with the generated panels. `reference/inputs.json` holds the SHA-256 fingerprint of each input; a directory's fingerprint covers the names and hashes of all its files. Expect about 4 GB.

| Path | Contents | Source | Fetch with |
|---|---|---|---|
| `mcpc/` | Annual ancillary prices, 2025 and 2026: day-ahead (report 13091) and 15-minute real-time (NP6-796-ER, report 25570) | ERCOT | `prices` |
| `hub/*.xlsx` | Day-ahead and real-time hub prices, 2010 to 2026 (reports 13060, 13061) | ERCOT | `hub` |
| `as_quantities_2026.xlsx` | 2026 AS Plan quantities by month and hour, effective 2026-09-01 (from report 13036) | ERCOT | `plan` |
| `eia/e_2026_*.csv` | Hourly ERCOT demand: date, hour, forecast, actual; no header | EIA-930 | `load` |
| `disc60/<day>/{dam,sced}/` | 60-day disclosures (13051, 13052) for the 162 sampled days, reduced to the needed columns and stored as parquet | ERCOT | `disclosures` |
| `posted/24893/`, `posted/12316/` | Posted demand curves and AS Plan, Nov 7 to Dec 9, 2026. Used only to validate the rebuilt curves | ERCOT | Not available later, see below |

```sh
uv run --frozen python scripts/fetch_ercot.py prices        # also: hub, plan, load, disclosures
```

No account is needed. `--dry-run` lists what would be fetched, and existing files are never overwritten.

- **Download limits.** ERCOT's data-portal terms limit repeat downloads of the same report. The fetcher keeps raw disclosure zips in `disc60/raw/`; keep them.
- **Files that change.** ERCOT republishes the current-year files every week, so a later download has more rows and a different hash. `analysis/build_panel.py` cuts the price panel at 2026-12-05. The hub files are not cut, so a later 2026 file changes the 2026 rows of `hub_spread` and `hub_trend`. Run with `--allow-input-drift` and read the diffs.
- **Posted curves.** ERCOT keeps these for about a month. Without them `reproduce.py` skips the `asdc_rebuild` validation stage and runs everything else. The other stages rebuild the curves from the protocol formula and the AS Plan workbook.
- **Deferred days.** The sample design has 200 post-launch days. 38 (operating days after 2026-10-09) were not published when the sample was frozen. `disclosures --deferred` fetches them as they appear. The analysis scripts do not use them yet: the window end, 2026-10-09, is fixed in the code.

Generated here by the pipeline: `rtcb_as_panel.csv`, `rt15_mcpc.pkl`, `hub/hubavg_hourly.pkl`, and under `disc60/` the `decomp_v5*/` and `market_power/` folders and several hourly CSVs. The pickles are written by this pipeline; do not substitute downloaded ones.
