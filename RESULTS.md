# Results-to-code map

Result numbers (R1 to R14) refer to the canonical section of [`protocols/ANALYSIS_LOG.md`](protocols/ANALYSIS_LOG.md). R2, R3 and R4 are superseded. Each stage's output is saved to `results/<stage>_out.txt` and compared with `reference/logs/`.

| Result | Stage | Sample |
|---|---|---|
| R1. Day-ahead minus real-time spread by product | `premium` | Feb 1 to Dec 5, 2026 |
| R1. Scarcity payouts and their concentration; R5. Floor and above-floor intervals | `tail_split` | Feb 1 to Dec 5, 2026 |
| R6. 2026 baselines for the 2027 floor-binding prediction | `r6_baseline` | Feb to Oct 2026 |
| R8. Energy pass-through, with the Reg-Down placebo | `energy_passthrough` | Feb 1 to Dec 5, 2026 |
| R9. Historical hub spread, implied Non-Spin spread, trend | `hub_build`, `hub_spread`, `hub_trend` | 2011 to 2026 |
| R10. Demand curves rebuilt from Protocol 4.4.12(7), checked against posted curves | `asdc_rebuild` | Nov 7 to Dec 9, 2026 |
| R10. One curve, two quantities (Test 2) | `test2_full` | 162 sampled days |
| R11. Who supplies the quantity gap | `item1_agg` | 162 sampled days |
| R12. Decomposition of the gap, with and without the day-ahead capability proxy | `decomp_v5`, `decomp_v5_nocap`, `agg_v5` | 162 sampled days |
| R13. Virtual (AS-only) sellers | `as_only` | 162 sampled days |
| R14. Market power; which sellers drive the offer gap | `market_power_build`, `market_power` | 162 sampled days |
| R14. Diagnostics, **not declared in advance** | `market_power_posthoc` | 162 sampled days |

R7 is a list of caveats and has no code. The sampled days run from Feb 1 to Oct 9, 2026 and are post-stratified: every day with an hourly real-time Non-Spin price of $15 or more is included (90 days), plus 72 of the other 161 days, weighted by month.

Two results carry conditions that must travel with them:
- **R12** passes its rule only with the day-ahead capability proxy, a maintained assumption. Without it the result is inconclusive.
- **R14** is "no evidence of market power", not "market power excluded". The sensitivity that counts only deliverable MW is too imprecise to rule out an effect.
