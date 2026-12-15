# Declaration history

Tests in [ANALYSIS_LOG.md](ANALYSIS_LOG.md) were written down and committed before they ran. That history is in the private research repository where the work began; the commits are listed here so the order of declarations and results can be audited. **These are private Git timestamps, not an external registration.** Only the 2027 prediction ([PREREG_R6.md](PREREG_R6.md)) is meant for public pre-registration.

File names differ: `KILL_TEST.md` there is `ANALYSIS_LOG.md` here, and its scripts were in `probes/oems_probes/rtcb_premium/`.

| Commit | Time | Subject |
|---|---|---|
| `2b599524` | 2026-12-08T23:55:20-05:00 | probes: ERCOT RTC+B ancillary premium study + 4CP probes |
| `9b9aa340` | 2026-12-08T23:57:53-05:00 | probes: RTC+B canonical results, payout concentration, Non-Spin tail split |
| `097cf6dc` | 2026-12-09T00:38:20-05:00 | probes: RTC+B energy pass-through, hub-spread history, disclosure pull |
| `759639b0` | 2026-12-09T00:44:53-05:00 | probes: RTC+B trend check, ASDC rebuild, DA reproduction pilot |
| `070cd732` | 2026-12-09T00:52:00-05:00 | probes: RTC+B Test 1b (fails mean-bias rule), Test 2 (RT on curve, holds), pull keeps energy curves |
| `dfea4238` | 2026-12-09T01:14:03-05:00 | probes: pre-declare RTC+B quantity-gap Shapley decomposition |
| `cbcbad47` | 2026-12-09T01:19:55-05:00 | probes: RTC+B decomposition spec rev 1 (5 named players + remainder, revised rules), extend random sample to 92 non-A days |
| `ea07b689` | 2026-12-09T01:28:32-05:00 | probes: RTC+B current-state block, R8-R10, R2/R3 superseded, decomposition spec rev 2, market-power plan, R6 prereg draft |
| `8d1d6e1a` | 2026-12-09T01:49:40-05:00 | probes: RTC+B rev 3 - pull failure path verified, QSE coverage, market-power vs risk cut, R6 truncated window |
| `a521c180` | 2026-12-09T01:50:12-05:00 | probes: disc60_pull total per-download deadline (stalled socket hung the run) |
| `183e67d6` | 2026-12-09T03:25:19-05:00 | probes: RTC+B decomposition pilot - mechanics pass, DA remainder gate fails, discrete Shapley not interpretable |
| `b5181d01` | 2026-12-14T07:10:12-05:00 | probes: RTC+B full-sample Test 2 declared before running |
| `26e49fc0` | 2026-12-14T07:11:07-05:00 | probes: RTC+B Test 2 full sample holds (0.881 on-curve, gap +559 MW); spike-driven corr flagged |
| `65db4a97` | 2026-12-14T07:11:19-05:00 | probes: test2_full tidy (dead branch removed; output unchanged) |
| `d51b7036` | 2026-12-14T07:12:07-05:00 | probes: RTC+B decomposition revision 4 DRAFT (for review; not declared) |
| `9d092600` | 2026-12-14T07:20:29-05:00 | probes: RTC+B decomposition revision 4 declared (user-approved); fresh gate days drawn |
| `c996e05a` | 2026-12-14T07:24:28-05:00 | probes: RTC+B revision 4 gate FAILS on fresh days (DA rem 12.8%); cause = combined-cycle config double count |
| `8fb0fc1e` | 2026-12-14T07:27:23-05:00 | probes: RTC+B rev 4 item 1 - gap is mostly generation (+1,086) and ESR (+414) net of DA AS-only (-986); QSE mixed |
| `bfe6a23e` | 2026-12-14T07:41:55-05:00 | probes: RTC+B decomposition revision 5 DRAFT (CC sibling exclusion; last revision; for review) |
| `b9a07605` | 2026-12-14T07:42:24-05:00 | probes: RTC+B decomposition revision 5 declared (user-approved); decisive gate days drawn |
| `10b0434f` | 2026-12-14T07:48:03-05:00 | probes: RTC+B rev 5 - decisive gate passes, full decomposition done; Rule 1 passes (0.10) but inconclusive without DA capability proxy |
| `f87d02f8` | 2026-12-14T16:27:27-05:00 | probes: RTC+B canonical refresh (R10 full sample, R11 supplier split, R12 decomposition, R4 superseded); R6 report ID = NP6-331-CD |
| `478a168c` | 2026-12-14T16:29:33-05:00 | probes: RTC+B AS-only = virtual AS (IMM 2025 SOM, ERCOT slides); IMM prior coverage noted; AS-only test declared |
| `51d9c9df` | 2026-12-14T16:30:53-05:00 | probes: RTC+B AS-only test results (virtual sellers earn $0.58/MW-h, limits to arbitrage); R13 |
| `c00d7983` | 2026-12-14T21:57:13-05:00 | probes: RTC+B market-power check + offer-based QSE cut: implementation choices and script, before running |
| `a4ea71be` | 2026-12-14T22:04:09-05:00 | probes: RTC+B market-power check (rule not met) and offer-based QSE cut (mixed); R14 |
