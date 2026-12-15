# Pre-registration: ERCOT Non-Spin floor binding in 2027 (draft for OSF, revised 2026-12-09)

**Background.** ERCOT's RTC+B market (live 2025-12-05) prices Non-Spinning Reserve (Non-Spin) on a per-product
ancillary service demand curve (ASDC). The curve has a $15/MW-h shortage floor (NPRR1269) that extends up to the AS
Plan quantity. ERCOT's July 2026 notice (M-C072726-01) states that the 2026 ECRS and Non-Spin quantity model
understated requirements, and that the corrected model would have set combined ECRS + Non-Spin about 3,700 MW/h
higher. In the 2026 data, a higher posted requirement raised floor payouts (+$0.52/MW-h per GW) and lowered
above-floor payouts (−$0.96/MW-h per GW, t −2.5).

**Prediction.** In 2027, Non-Spin's real-time price sits at the floor more often, and the floor's share of the
scarcity price mass rises. **No prediction is made about total Non-Spin payout or its sign:** the two channels offset.

## Measurement (exact)

- **Data.** ERCOT real-time Non-Spin MCPC by 15-minute settlement interval, AS Type `NSPIN`. Prices are on a $0.01
  grid. ERCOT report **NP6-796-ER** (report type ID 25570, "Historical RTM Clearing Prices for Capacity by 15-Minute
  Settlement Interval", annual file `HIST_15Min_RTM_MCPC_<year>`). Fields: Delivery Date, Delivery Hour, Delivery
  Interval, AS Type, MCPC, Repeated Hour Flag. The 2026 baseline uses the 2026 file; the test uses the 2027 file. The same
  prices are first published per interval in NP6-331-CD (type 24898), which keeps only recent days.
- **Floor interval:** |MCPC − 15.00| ≤ $0.005, i.e. MCPC = $15.00 exactly.
- **Above-floor interval:** MCPC ≥ $15.005.
- **H1 statistic, floor frequency:** floor intervals ÷ all intervals in the window.
- **H2 statistic, floor share:** Σ MCPC over floor intervals ÷ Σ MCPC over floor and above-floor intervals.
- **Code:** `r6_baseline.py`, run unchanged on 2027 data. Repeated-hour (DST) intervals are included as published.

## Test window: truncated, not voided

- **2027 window:** 2027-02-01 through the **earlier** of 2027-10-31 or the day before the effective date of any
  change to the Non-Spin floor price, the floor's quantity range, or the ASDC methodology (PUCT Project 59550). Any
  change counts, whether a protocol revision, an NPRR, or a PUCT rule.
- **Minimum:** the window must contain at least **4 full months** (February to May, which covers the spring peak in
  floor binding). Under that, the test is reported as "not testable", not as a result.
- **Baseline:** 2026 over the same calendar dates. Pre-computed 2026 baselines by window end:

| 2026 window | Intervals | H1 floor frequency | H2 floor share |
|---|---|---|---|
| Feb 1 – May 31 | 11,516 | 1.88% | 18.5% |
| Feb 1 – Jun 30 | 14,396 | 2.17% | 21.9% |
| Feb 1 – Jul 31 | 17,372 | 1.81% | 19.5% |
| Feb 1 – Aug 31 | 20,348 | 1.57% | 14.2% |
| Feb 1 – Sep 30 | 23,228 | 1.38% | 12.3% |
| Feb 1 – Oct 31 | 26,204 | 1.26% | 10.5% |

  A window ending mid-month uses a 2026 baseline recomputed to the same day with the same code.

## Hypotheses and decision rule

- **H1:** 2027 floor frequency > the 2026 baseline over the same window.
- **H2:** 2027 floor share > the 2026 baseline over the same window.
- **Inference:** a one-sided moving-block bootstrap (7-day blocks, 10,000 draws) of the 2027 − 2026 difference,
  resampling days within each year.
  - **Supported:** p < 0.05 and the sign is as predicted.
  - **Direction only:** the sign is right but p ≥ 0.05.
  - **Not supported:** otherwise.
- **Both hypotheses are reported** whatever the outcome. No other statistics are added to the test after 2027 data
  exist.
