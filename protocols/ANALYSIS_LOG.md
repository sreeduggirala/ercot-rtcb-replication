# RTC+B ancillary premium: kill test (2026-12-08)

> **Current state (2026-12-14). Read this first.** The paper is in preparation.
>
> **Thesis.** After RTC+B, ERCOT's day-ahead Non-Spin price carries a premium over real time. History rules out a
> missing scarcity tail. Energy pass-through explains the day-to-day variation, not the level. The level is a quantity
> gap on one demand curve: DA and RT clear on the same ASDC, and RT clears ~560 MW further out. The gap is supplied by
> generation (+1.1 GW) and batteries (+0.4 GW) against ~1 GW of DA-only AS-only offers.
>
> **Key numbers** (canonical section only; through 2026-10-09 for R10–R12, Feb 1 – Dec 5 for R1/R8/R9):
> 1. Non-Spin DA−RT spread **$0.88/MW-h** [0.34, 1.37]; Reg-Down non-scarcity baseline $0.18 (R1).
> 2. Energy pass-through slope **0.37** (HAC t 5.1); intercept **$0.89**; Reg-Down placebo 0.00 (R8).
> 3. History-implied expected Non-Spin spread **$1.43–1.65** (≥ $0.89 if the energy premium is fully compressed),
>    at or above the realized $0.88 (R9).
> 4. RT sits on the curve at RT's cleared quantity in **88.1%** of hours (full sample, rule ≥ 80%); curve-implied vs
>    actual spread **rank corr 0.70** (Pearson 0.98 is spike-driven; do not quote it) (R10).
> 5. Quantity gap **+559 MW** [526, 592], positive in 93% of hours (R10). By supplier: generation **+1,086**, ESR
>    **+414**, load +46, DA AS-only **−986** (R11).
> 6. Decomposition (revision 5, gate passed): ~12 GW more nominal cheap RT offers, ~96% non-deliverable; unexplained
>    10% of the gap (Rule 1 passes) **under the maintained DA-capability-proxy assumption**; inconclusive without it (R12).
> 7. DA AS-only offers are **virtual AS** (IMM 2025 SOM; ERCOT RTC+B slides). Virtual sellers earn **$0.58/MW-h**
>    [0.17, 0.97], ~$14k/day, 27 QSEs, ~1 GW with no significant growth and no closing spread → limits to arbitrage (R13).
> 8. Market power: declared rule **not met**. Nominal DA offers: HHI 636, no pivotal hour. On deliverable MW, 37% of hours
>    are pivotal but the effect is insignificant (+0.49, 95% CI [−0.70, 1.68]) → "no evidence", not "excluded". Who drives
>    the offer gap: **mixed** (top-3 31%, HHI 506, batteries 69%) (R14).
>
> **Prior coverage.** The IMM's 2025 SOM (June 2026) reports DA−RT AS premia for Dec 2025 – Feb 2026, attributes most
> to Dec 5 and Winter Storm Fern, and expects the premium to be "significantly lower in the 2026 annual average". R1
> excludes both events and finds it persists; the mechanism (R10–R13) is ours.
>
> **Pending (plan of 2026-12-14).** Full-window rerun when the 38 deferred days publish (~2027-02-03);
> Uri appendix; R6 posted to OSF by the user by 2026-12-31 (report ID filled); paper.
>
> **Superseded:** R2, R3, R4 (by R12) and the pilot numbers in R10 (by the full sample). Follow-ups 1–3 are working
> notes only.

**Question:** do ERCOT's day-ahead AS prices carry a premium over expected real-time AS prices, once you count the scarcity
tail that the first post-RTC year never delivered?

**Kill rule (set before running):** (1) the old-curve → per-product ASDC mapping must be rebuildable from ERCOT's
documents; (2) the reweighted expected RT scarcity price must be within 10× of the post-February DA−RT spread
($0.3–0.9) in both directions. Otherwise the result fits in one line and isn't worth a paper.

## Result: passes both

**1. The mapping is rebuildable.**
- AORDC(X) = 5000 for X < 3000 MW, otherwise 5000·Φᶜ((X−3000−675)/1524). This reproduces ERCOT's posted 1-MW table
  (`ordc/aordc.xlsx`, M-B092325-01) to the cent. LCAP/ECAP variant: μ* 532, σ* 1634, VOLL 2000.
- X = RTOLCAP + RTOFFCAP for each SCED interval. Fit window Jun 2014–Aug 2025, using intervals with X < 10 GW
  (Protocol 4.4.12(6), NPRR1268 PUCT report).
- The disaggregation is fully specified in 4.4.12(7): within-MCL quantities (RUPCT 90%, RRSPCTMAX 90%, ECRSPCTMAX
  30%, ECRSMWMIN 40, NSMWMIN 10); max prices of VOLL+4052 (Reg-Up), +2051 (RRS), +50 (ECRS) and VOLL (Non-Spin);
  segments past the MCL go to Reg-Up down to $250, then RRS down to $100, then alternate ECRS/Non-Spin, with the
  remainder above $0.01 going to Non-Spin; the $15 floor comes from NPRR1269. The only input still needed is the
  hourly AS Plan, which is public.
- The union of the product curves is the AORDC. If any MW of reserve can serve any product, each product's marginal
  scarcity value is therefore ≈ AORDC(X). That is the aggregate counterfactual used here; the per-product split is
  paper work.

**2. The expected tail is the same order of magnitude as the premium.** All figures are E[AORDC(X)] in $/MW-h,
weighted by interval duration.

| Variant | E[RT scarcity] |
|---|---|
| Today's curve on Jun 2015–Sep 2024 reserves, no reweighting | 12.27 |
| Today's curve on the final ORDC period's reserves (Oct 2024–Dec 4 2025) | 0.13 (block-bootstrap p5–p95: 0.04–0.25) |
| Frequency × severity, using the 6/7/8 GW frequency ratio measured in these data | 0.12 / 0.21 / 0.34 |
| Frequency × severity, using the report's 1.38/13.31 ratio | 1.09–1.27 |
| Each shock-year re-centred on today's month-hour median, additive (ex-Uri / all) | 0.10 / 0.12 |
| Same, multiplicative (ex-Uri / all) | 0.21 / 1.13 |
| Additive, 2023 shock-year alone | 0.45 |

Post-February DA−RT spread (daily means, HAC t with 14-day lags): Reg-Up 0.02 (t 0.2), Reg-Down 0.18 (2.7), RRS 0.39
(3.1), ECRS 0.34 (2.1), Non-Spin 0.88 (2.8).

Most variants fall between $0.10 and $0.35, and the high variants (Uri included, or the report's ratio) reach about
$1.1–1.3. That is within 1–9× of the premium, so it is not a one-liner. Taken at face value, Reg-Up DA looks
underpriced relative to its tail, Non-Spin overpriced, and RRS/ECRS roughly fair. The verdict depends on how much
weight Uri gets and on which reweighting is used. Making that choice defensible is the method contribution, and the
expected-loss side has to come with a tail-weight sensitivity rather than a single number.

## Findings worth keeping

- Today's AORDC sits 2–10× above the realized RTORPA at the same X, even in 2022–24 (for X of 5–6 GW: $553 vs $314).
  The curve was fit to outcomes recomputed with Summer-2026 μ/σ, VOLL $5000 and MCL 3000, so the ASDCs price a given
  reserve level more aggressively than the old ORDC did. Realized ORDC history therefore understates today's tail;
  use AORDC(X), not historical RTORPA.
- The 15-min RTRDP (reliability deployment adder) was $64.5 in 2021, all from Uri. It is not ORDC and is excluded.

## Open caveats

1. It assumes the AS supply SCED sees after RTC ≈ the ORDC-era X. ERCOT stopped publishing RTOLCAP/RTOFFCAP after
   RTC (HIST_RT_SCED_PRC_ADDR_2026 has no reserve fields), so this cannot be checked directly.
2. It assumes a uniform marginal value across products. The real per-product ASDCs plus the $15 floor (Non-Spin short
   in 2.03% of intervals) shift value toward Non-Spin in mild shortages and toward Reg-Up in deep ones.
3. The "today" window had mild weather (22–24 summer days above 80 GW vs 49 in 2023).
4. Competition: the biennial report does not compare DA with RT, but the IMM's State of the Market for 2026
   (expected around mid-2027) will cover the first full RTC year. That was the original reason for parking this idea.
5. Regime risk: the PUCT ruled on 2026-08-20 that ASDCs need not be derived from the AORDC; ERCOT recommendations are
   expected in 2027 (Project 59550).

Scripts: `convert.py` (xlsx → pkl), `hist_adders.py`, `counterfactual.py`, `reweight.py`. Data:
`probes/data/ercot_peak/ordc/` (NP6-792-ER SCED-level 2015–2025, NP6-793-ER 15-min 2014–2026, AORDC xlsx,
NPRR1268 PUCT report, 2026 biennial report).

## Follow-up (2026-12-08): Non-Spin mechanism check and uncertainty bands

**Question:** is the Non-Spin spread mechanical, i.e. does DA procure near the AS Plan while RT clears past it at
near-zero prices? (The biennial report's Table 23: RT Non-Spin above plan in 91.3% of intervals, median 148.29%.)

**Answer: no in that form, but the spread is a quantity gap on one curve.** Window 2026-11-08 → 12-05 (28 days,
672 hours; MIS keeps only ~30 days of the curve and quantity reports). `nspin_quantity.py`.
- DAM and SCED use **the same ASDC** (report 24893 `DAMSCEDASDC`). Inverting the curve at the DA MCPC reproduces the
  DA-sold quantity (ONNS+OFFNS, report 24888) to within about 3%, the rest likely self-arranged.
- **DA also clears past plan:** above plan in 76% of hours, implied quantity/plan p25 1.06, median 1.31, p75 1.72.
  RT: above plan in 86% of 15-min intervals, median 1.49 (matching the report's 148%), p75 2.00.
- Shape of the Non-Spin curve: priced (above $15) up to roughly the aggregate-shortage point, a $15 floor up to the
  plan, then the residual of the aggregate curve past plan. That residual is not always near zero: in low-plan hours
  it carries $1–12 well beyond the plan (e.g. 2026-11-08 HE24, $11.19 at 1.55× plan).
- So DA > RT happens because RT clears further out on the same demand curve, i.e. more Non-Spin supply in RT than
  DA. That is a supply gap (offline capacity unwilling to commit a day ahead), which is what a forward premium looks
  like, not a demand-side artifact. The design does matter: the steep past-plan residual turns a modest quantity gap
  into a price gap. The paper's mechanism section should model DA vs RT Non-Spin supply.

**Where the post-Feb Non-Spin spread comes from** (hourly, 2026-02-01 → 12-05, total $0.877):

| RT Non-Spin price | share of hours | mean DA | mean RT | spread contribution |
|---|---|---|---|---|
| ≤ $0.2 | 44% | 0.87 | 0.07 | +0.35 |
| $0.2–1 | 30% | 2.37 | 0.50 | +0.56 |
| $1–5 | 16% | 5.33 | 2.08 | +0.52 |
| $5–15 | 6.5% | 12.72 | 9.90 | +0.18 |
| ≥ $15 | 3.4% | 23.43 | 45.00 | −0.74 |

Insurance shape: DA sellers collect steadily (median day +$1.19, 83% of days positive, top 10 days = 32% of the
total) and pay back in RT shortage hours. Two months were negative (March −0.80, August −0.91).

**Uncertainty bands** (`bands.py`; shock-years resampled for V2, years × weeks for V1, 14-day moving-block bootstrap for
spreads). E[RT scarcity] p5/p50/p95: V2 additive 0.05/0.12/0.21 (ex-2021 0.03/0.09/0.18); V2 multiplicative
0.12/1.10/2.94 (ex-2021 0.08/0.20/0.36); V1 6k/7k/8k 0.11/0.19/0.32 median, p95 up to 0.60; today only
0.04/0.13/0.25. The multiplicative scheme with Uri is the outlier (Uri shock-year alone = 9.43).

P(spread − E > 0), premium draws by scheme:

| Product (spread, block-bs 90%) | V2 add | V2 add ex-21 | V2 mult ex-21 | V2 mult all | V1 6k | V1 7k | V1 8k |
|---|---|---|---|---|---|---|---|
| Non-Spin 0.88 [0.34, 1.37] | 0.99 | 0.99 | 0.98 | **0.42** | 0.99 | 0.97 | 0.94 |
| RRS 0.39 [0.19, 0.60] | 0.97 | 0.99 | 0.88 | 0.31 | 0.97 | 0.84 | 0.60 |
| ECRS 0.34 [0.05, 0.60] | 0.89 | 0.92 | 0.75 | 0.27 | 0.88 | 0.74 | 0.51 |
| Reg-Up 0.02 [−0.21, 0.24] | 0.21 | 0.26 | 0.11 | 0.03 | 0.23 | 0.14 | 0.04 |

- Non-Spin is the only product with a premium under every scheme except multiplicative-with-Uri. RRS and ECRS
  depend on the scheme. Reg-Up shows no premium (if anything DA is cheap relative to the tail).
- Subtracting the full E is conservative (the sample already contains some realized scarcity, e.g. the −0.74 above).
- The paper has to defend excluding the multiplicative Uri scaling: Uri was a supply collapse, not a reserve-margin draw
  that scales with today's X.

**New caveats**
6. The uniform-marginal-value counterfactual (AORDC(X) for every product) is weakest for Non-Spin, which sits at the
   bottom of the hierarchy and goes short first (2% of intervals, ≥ $15). The paper needs a Non-Spin-specific tail:
   per-product ASDC reweighted, not AORDC(X).
7. ERCOT found errors in the 2026 ECRS/Non-Spin quantity model in July 2026: posted quantities were too low (biennial
   footnotes 1 and 19). The whole post-RTC sample runs on plans ERCOT calls understated; treat 2027 as a separate
   regime.
8. MIS keeps only ~30 days of curves and quantities. The full-year quantity comparison needs the ERCOT public API
   archive (requires registration) or curves rebuilt from the AS Plan via 4.4.12(7).

**New data:** report 25568 `HistTotASResCapability_2026` (NP6-328, weekly, per SCED interval) gives total capability
by AS combination; CapREGUP_RRS_ECRS_NSPIN is a candidate post-RTC X, which would address caveat 1.

## Follow-up 2 (2026-12-08): realized-scarcity correction, Non-Spin calibration, report 25568

`calib.py`. The bands above subtract the full E. The correct quantity is spread − (E[tail] − tail realized in the
sample). There are two ways to express the realized tail in the same units, and they disagree:
- **A, aggregate additive:** spread − (E_scheme − E_sample), where E_sample is the aggregate model on the mild window
  (median 0.125) standing in for 2026.
- **B, product ratio:** spread − R_k·(E_scheme/E_sample − 1), where R_k is product k's realized RT price mass at or
  above $15 in the sample. This assumes each product's tail scales with how often the system is tight.

**Calibration (Feb 1 – Dec 5 2026, 15-min RT MCPC):** realized price mass at or above $15, $/MW-h: Non-Spin 1.70
(4.4% of intervals, of a $2.70 mean), ECRS 0.40, Reg-Up 0.24, RRS 0.19, Reg-Down 0.02. That is 13.6×, 3.2×, 2.0×,
1.5× and 0.1× the aggregate model's mild-window 0.125. **The aggregate model misses Non-Spin's tail by an order of
magnitude.** Caveats: some prices at or above $15 are energy opportunity cost rather than shortage (the report has
Non-Spin short in 2% of intervals); and 2026 may not have been as mild as the Oct 2024 – Dec 2025 window.

P(premium > 0):

| Scheme (median E/E_sample) | Reg-Up A/B | Reg-Down A/B | RRS A/B | ECRS A/B | Non-Spin A/B |
|---|---|---|---|---|---|
| V2 add all (0.97) | .55/.50 | .95/.99 | 1.00/.91 | .96/.79 | .99/.73 |
| V2 add ex-21 (0.75) | .61/.62 | .98/.99 | 1.00/.95 | .97/.87 | .99/.83 |
| V2 mult ex-21 (1.60) | .35/.28 | .76/.96 | .97/.80 | .90/.58 | .99/.47 |
| V2 mult all (8.0) | .13/.11 | .27/.60 | .34/.29 | .32/.20 | .49/.16 |
| V1 6k (0.94) | .57/.60 | .99/1.00 | 1.00/1.00 | .98/.96 | .99/.96 |
| V1 7k (1.60) | .35/.28 | .80/.99 | .97/.90 | .91/.63 | .99/.46 |
| V1 8k (2.58) | .14/.08 | .40/.94 | .86/.60 | .75/.26 | .97/.11 |

- Under A, RRS and ECRS become robust and Non-Spin stays robust, as expected.
- Under B the ranking flips: **Non-Spin becomes the most fragile.** Its realized tail is large, so any scheme where
  2026 is milder than normal (ratio > 1) inflates its expected tail: median B premium −0.12 (V1 7k), −0.15 (V2 mult
  ex-21), −1.91 (V1 8k).
- Under both corrections, **Reg-Down** stays positive (B ≥ 0.94 except with Uri) and **RRS** is the most robust tail
  product.
- So the Non-Spin result hinges on two things: (i) how Non-Spin's own tail scales with system tightness, which needs
  the Non-Spin-specific tail model and is now the decisive method piece, not just open work; and (ii) how tight 2026
  actually was relative to history, i.e. E_sample measured, not proxied.

**Report 25568 does not fix caveat 1 as is.** CapREGUP_RRS_ECRS_NSPINTotal (Dec 5 2025 – Jan 7 2026): median 37.5 GW,
min 24.1 GW, against X = RTOLCAP+RTOFFCAP median 23.8 GW / min 11.9 GW (Dec 2024) and 24.8 / 12.0 (late Nov 2025). It
is telemetry capability capped by resource limits (ESRs by SOC and duration), not headroom net of energy dispatch, and
it starts at RTC go-live, so there is no overlap to calibrate a mapping. At best it gives a rank or quantile index of
2026 tightness.

**Snapshot:** `data/ercot_peak/rtcb_q/` (867 MB, gitignored), compressed copy
`~/Rust/oems-archive/ercot-rtcb-snapshot-2026-12-08.tar.gz` (169 MB).

## Follow-up 3 (2026-12-08): 2026 tightness, Reg-Down baseline, DA vs RT Non-Spin offer stacks, headroom proxy

> **Status (2026-12-09): working notes; R1–R7 supersede them, so quote numbers only from R1–R7.** Still standing:
> 2026 was a heavy-load year; the sample already paid out a lot of tail, mostly Non-Spin; Reg-Down baseline (only 6
> payout hours); the ≈3× cheap-offer gap (dollar value still needs the disclosure pull); the headroom proxy is
> buildable (now mainly for the floor part and the other products). Superseded: "Non-Spin's verdict depends on floor
> mechanics vs tightness". The floor is about 10% of Non-Spin's tail and about 90% tracks the RT energy price (R5).
> Downgraded to suggestive: "Reg-Up cheap, RRS rich per dollar of payout" (R1). Not started: the Uri-type collapse
> component.

`missing_tail.py`, `nspin_stacks.py`. Sample: post-Feb hourly panel (2026-02-01 → 12-05); offer stacks from 60-day
DAM/SCED disclosures for the 15th of each month, Feb–Sep 2026.

**The sample was not mild.** By load it was the tightest year on record: 94 summer days above 80 GW (2023: 48;
Oct 2024–Dec 2025: 24); p99 hourly load 88.3 GW. That is load growth, not weather-normalized, but it means the
sample's realized tail is not obviously small. Realized scarcity payout in the sample (RT ≥ $15 hours, measured above
the normal-hour mean RT):

| Product | DA | RT | Spread | RT ≥ $15 share | Realized payout | Spread + payout | Spread / DA |
|---|---|---|---|---|---|---|---|
| Reg-Up | 1.45 | 1.43 | 0.02 | 0.6% | 0.22 | 0.25 | 2% |
| Reg-Down | 1.20 | 1.03 | 0.18 | 0.1% | 0.01 | 0.19 | 15% |
| RRS | 0.90 | 0.51 | 0.39 | 0.4% | 0.18 | 0.57 | 43% |
| ECRS | 1.21 | 0.87 | 0.34 | 0.8% | 0.39 | 0.73 | 28% |
| Non-Spin | 3.57 | 2.69 | 0.88 | 4.0% | 1.59 | 2.46 | 25% |

**(1) Spread vs missing tail.** `missing_tail.py` reproduces Follow-up 2's A/B split with point estimates (hourly
panel; realized payout measured above the normal-hour mean, so slightly below calib.py's ≥ $15 mass). Same conclusion:
under A Non-Spin's premium is 0.56–0.91 except Uri-multiplicative/report-ratio; under B it is gone once the aggregate
missing tail is ≥ about +0.08. New here: by load, 2026 was tighter than the Oct 2024–Dec 2025 window, not milder.
That pushes E/E_sample below 1, which favours the A-side reading, but load is not reserves (see point 3 below).

**(2) Reg-Down baseline and product ranking.** Reg-Down's spread is $0.18 (15% of DA) with almost no tail (payout
$0.01), so it works as the non-scarcity baseline. Spread net of baseline: Reg-Up −0.16/−0.19 (absolute/relative), RRS
+0.21/+0.26, ECRS +0.16/+0.16, Non-Spin +0.70/+0.35.
- Realized tail exposure does not follow ASDC priority. Non-Spin goes short first, so it pays out the most
  (1.59 > ECRS 0.39 > Reg-Up 0.22 > RRS 0.18). The spread ranking therefore is not the reverse of tail exposure: Non-Spin
  has both the largest tail and the largest spread. Premium per unit of realized payout: RRS 2.2×, ECRS 0.9×,
  Non-Spin 0.55×, Reg-Up 0.1×. RRS is the most richly priced relative to its tail, and Reg-Up is cheap.

**Offer stacks (Non-Spin MW offered at ≤ price, mean of sampled hours):**

| | ≤ $0.01 | ≤ $1 | ≤ $5 | ≤ $15 |
|---|---|---|---|---|
| DA (gen + ESR + load + AS-only offers) | 1.2 GW | 5.4 GW | 9.8 GW | 11.3 GW |
| RT (SCED offers, mean over runs in hour) | 11.6 GW | 17.9 GW | 22.6 GW | (proxy-inflated) |

- After de-duplication (max over ONRES/OFFNS per resource; 8–10% of resource-runs carry both), RT ≤ $1 is still
  16–19 GW, about 3× DA, and stable across months (DA 4.3–6.5 GW, RT 15–21 GW). Batteries dominate the cheap RT offers.
- SCED disclosures include ERCOT proxy blocks (block 6, Non-Spin median $107, about 190 GW of nominal MW). They sit
  above $100 and do not touch the cheap stack, but they make RT "≤ $15" and "all" meaningless.
- Offered MW is not netted for capability (headroom, SOC), so RT overstates feasible supply. Even so, RT clearly
  has much more cheap Non-Spin than DA. With the parallel session's finding that both markets clear on the same ASDC
  (DA median 1.31× plan, RT 1.49×), this supports a structural-supply component in Non-Spin's spread. Quantifying it
  needs the DA price at RT's supply on the same curve: curves via 4.4.12(7) + AS Plan history, stacks capped by capability.

**Point 3 is feasible.** `60d_SCED_Gen_Resource_Data` and `60d_ESR_Data_in_SCED` carry HDL, HSL, Base Point, status and
(ESR) State of Charge / Min / Max SOC per resource per SCED run. Disclosure history starts with operating days in
January 2024, so HDL−GTBD can be calibrated against RTOLCAP+RTOFFCAP over Oct 2024–Dec 2025. Full history is ~55 MB/day
(~55 GB in total), so sample it.

## Canonical results (2026-12-08, R8–R10 added 2026-12-09; supersedes the numbers in Follow-ups 1–3, which stay as working notes)

Quote numbers from this section only. R2 and R3 are superseded and kept for the record. Sample: post-RTC, 2026-02-01 → 12-05 (308 days). Scripts: `bands.py`,
`calib.py`, `missing_tail.py`, `nspin_quantity.py`, `nspin_stacks.py`, `tail_split.py`.

**Definitions (fixed).**
- **Spread:** DA − RT MCPC, daily means; 14-day moving-block bootstrap.
- **Realized payout:** hourly; in hours with RT ≥ $15, RT minus the normal-hour mean, clipped at 0 (`missing_tail.py`).
  The RT ≥ $15 price mass (`calib.py`) is the upper-bound variant.
- **Expected tail:** E[AORDC(X)] on reweighted ORDC-era reserves. Its sample analog is the Oct 2024 – Dec 2025 window
  (0.125–0.131), until a measured 2026 headroom replaces it.

**R1. Spreads and payouts.**

| Product | Spread (90%) | Payout (90%) | Payout hours / days | Top 20 h share | Spread/payout (90%) |
|---|---|---|---|---|---|
| Reg-Up | 0.02 [−0.21, 0.24] | 0.22 [0.12, 0.34] | 46 / 20 | 70% | 0.11 [−0.40, 1.01] |
| Reg-Down | 0.18 (HAC t 2.7) | 0.01 | 6 / 6 | 100% | — |
| RRS | 0.39 [0.19, 0.60] | 0.18 [0.09, 0.29] | 32 / 16 | 83% | 2.16 [1.00, 4.96] |
| ECRS | 0.34 [0.05, 0.60] | 0.39 [0.23, 0.60] | 60 / 28 | 67% | 0.87 [0.24, 2.13] |
| Non-Spin | 0.88 [0.34, 1.37] | 1.59 [1.17, 2.06] | 298 / 108 | 36% | 0.55 [0.23, 1.03] |

- **Reg-Down** is the clean baseline: a significant spread with essentially no tail.
- **"Reg-Up cheap, RRS rich" is not established.** Their payouts come from 16–20 days, with 70–83% in the top 20 hours.
  The two ratio intervals only touch at 1.0. Report it as suggestive.

**R2. [SUPERSEDED 2026-12-09 by R9.]** Under pass-through, the missing tail is measured through the energy DA−RT
spread, and history puts it on the wrong side to erase the Non-Spin premium. The product-ratio fragility below
reflected a reserve-tail scaling that R5 and R8 show is mostly energy-price risk. Original text: **Missing-tail correction.** The sign depends on how the realized tail scales. Under aggregate units (A), Non-Spin,
RRS and ECRS are all robust. Under product-ratio scaling (B), Non-Spin is the most fragile (P > 0 = 0.11–0.47 once
E/E_sample ≥ 1.6), while RRS and Reg-Down hold up. Full table: Follow-up 2.

**R3. [SUPERSEDED 2026-12-09 by R9 and the decomposition section.]** The headroom proxy is no longer on the
critical path. It was needed to scale the reserve tail, and R9 settles the tail question. It survives only as an
optional tightness control in the decomposition. The load facts below still stand. Original text: **2026 tightness is unmeasured.** By load it was the heaviest year on record: 94 summer days above 80 GW (2023: 48).
But load does not track AS scarcity: above-floor Non-Spin payouts fall with load (R5). The headroom proxy (60-day SCED
HDL − base point, calibrated to RTOLCAP+RTOFFCAP over Oct 2024 – Dec 2025) is on the critical path. Report 25568
cannot substitute for it (Follow-up 2).

**R4. [SUPERSEDED 2026-12-14 by R12.]** Supply gap.
- Both markets clear on one posted ASDC. Non-Spin cleared at a median of 1.31× plan in DA and 1.49× in RT (28 days,
  Nov 2026).
- Cheap Non-Spin offers at ≤ $1: DA about 5.4 GW vs RT about 17.9 GW (≈ 3×, de-duplicated 16–19 GW), mostly batteries
  (8 sampled days, Feb–Sep).
- RT offers are not yet capped by capability. The dollar value of the gap (RT stack capped at HDL − base point and
  SOC, proxy blocks dropped, crossed with the DA curve) is not yet computed.

**R5. Non-Spin's tail splits into two parts with different drivers** (15-min, `tail_split.py`).
- **Floor ($15) intervals:** 1.1% of intervals, worth $0.17/MW-h, or about 10% of the tail. They concentrate in May
  (6.1%) and June (3.3%). They scale with the posted requirement: top requirement quintile 5.4% vs ≤ 0.3% elsewhere;
  LPM +0.035 per GW, t 7.3, with month and hour fixed effects.
- **Above-floor intervals:** 3.3% of intervals, worth $1.53/MW-h, or about 90% of the tail. They scale with the RT
  energy price (top price quintile 15.8%, LPM t 6.6) and fall with requirement (t −3.0) and with load (t −2.4).
  ERCOT's report has Non-Spin short in only 2% of intervals, mostly floor-priced. So most above-floor payout is energy
  opportunity cost under co-optimization, not ASDC shortage.
- Consequence for the tail model: the missing tail for Non-Spin is mostly an energy-price-tail problem, not a
  reserve-shortage one, so it should be modeled from RT energy scarcity.

**R6. 2027 prediction (to pre-register): floor binding rises; the sign of the total does not follow.** ERCOT's July 2026
notice (M-C072726-01) estimates the corrected model would have set combined ECRS + Non-Spin about 3,700 MW/h higher.
In-sample, a higher requirement raises floor payouts (+$0.52/MW-h per GW) but lowers above-floor payouts (−$0.96 per GW,
t −2.5). Pre-register "the floor share of Non-Spin payout and floor-interval frequency rise in 2027", not "total
payout rises".

**R7. Regime and data caveats.**
- The 2026 requirements are known to be understated, so treat 2027 as a separate regime.
- The quantity snapshot is only 28 days.
- The proposed data-archive registration has not been done.

**R8. Energy pass-through** (`energy_passthrough.py`; declared before running; full table in "Energy pass-through
test").
- Daily Non-Spin spread on the hub energy DA−RT spread (winsorized 1/99%), 308 days: slope **0.37** (HAC t 5.1),
  R² 0.46, intercept **$0.89** (t 3.1). Hourly slope 0.43 (t 6.1).
- ECRS 0.15 (t 3.4), RRS 0.08 (t 3.2), Reg-Up 0.10 (t 3.9). **Reg-Down placebo 0.00 (t 0.3).**
- Pass-through explains day-to-day variation, not the level. The sample's energy spread averaged −$0.16, so the
  intercept ≈ the mean spread.
- Extreme days (8, outside the trim): slope 0.49. Moderately steeper, not explosive.

**R9. Historical energy spread and trend; the missing tail drops out** (`hub_build.py`, `hub_spread.py`,
`hub_trend.py`).
- HB_HUBAVG DA−RT, 2011–2025: DA above RT in 14 of 15 years. Expected spread m = 1.75 (equal-year) to 2.06 (ex-2021).
- Implied Non-Spin spread a + b·m = **$1.43–1.65**, above the realized $0.88. Break-even m\* = −2.42, cleared only by
  2021 (−2.57). A linear Uri component (1-in-15) moves Non-Spin by −0.11 to −0.30.
- **Trend: not clearly falling** (pre-declared rule). The 2024–26 trimmed body (1.22 / 1.51 / 1.02) sits below the
  2011–21 lower quartile, but the 2025 median is inside the range and the battery-GW slope is flat (t −0.3; −0.8
  with 2026).
- Abstract wording: expected Non-Spin spread $1.43–1.65 against history, or $0.89 if the energy premium is fully
  compressed. Either way it is ≥ the realized $0.88.
- Caveat: history is pre-RTC, and "expected" means history's DA−RT, not a risk-neutral E[RT].

**R10. One curve, two quantities.** Full sample (`test2_full.py`, 162 days, 3,888 hours, through 2026-10-09):
on-curve **0.881** post-stratified (0.879 without pilot days; rule ≥ 0.80 holds); median miss $0.059; misses
concentrate in the top RT-price tercile (30.9%) and in May (0.68). Gap Q_RT − Q_DA **+559 MW** (median +596), positive
in 93.3% of hours. Curve-implied vs actual spread: means $1.03 vs $0.82; **Spearman 0.70**, non-spike Pearson 0.71
(Pearson 0.98 is driven by spike hours). *Pilot numbers below (95%, corr 0.96, +684 MW) are superseded:*
- The rebuilt 4.4.12(7) Non-Spin ASDC matches ERCOT's posted curves (Nov 7 – Dec 9: median gap $0.03). The 2026 AS
  Plan table equals posted report 12316 exactly.
- **DA** price sits on the curve at DA's actual cleared quantity in 91% of hours (median gap $0.01; post-hoc in Test
  1). **RT** sits on the curve at RT's cleared quantity in **95%** of hours (pre-declared Test 2, rule ≥ 80%). The
  misses are all in the top RT-price tercile.
- curve(Q_DA) − curve(Q_RT) vs actual hourly DA−RT spread: corr **0.96**, means $0.79 vs $0.57.
- Q_RT − Q_DA = **+684 MW** mean (median +749), positive in 93% of hours.
- Supply-side re-clearing of DA from its own offers fails pre-declared rules (Test 1: 67.5% < 70%; Test 1b: mean
  bias 20.8% > 15%, error in thermal-marginal hours). So the paper uses actual cleared quantities, not re-cleared
  ones.

**R11. Who supplies the gap** (revision 4 item 1, `item1_agg.py`; 162 days, 95% day-cluster CIs). Q_RT − Q_DA by
supplier class: generation **+1,086** [1,028, 1,145]; ESR **+414** [351, 471]; load +46 [38, 55]; DA AS-only offers
**−986** [−1,013, −959]; self-arranged 0; total **+559** [526, 592]. QSE concentration of the positive award gap: HHI
1,023, top-3 0.474, 132 QSEs → "mixed" under the revision 3 rule (offer-based version: R14, also mixed).

**R12. Decomposition of the gap** (revision 5, `decomp_v5.py`/`agg_v5.py`; decisive gate passed: DA 0.2%, RT 0.5%).
MW lines (95% CIs in the revision 5 results section): offer shift +12,180; supply-curve movement −3,740; CC sibling
exclusion +367; other-AS absorption −1,696; commitment −449; energy displacement −4,961; capability −1,757; proxy +626;
partial blocks +24; remainder −34. Rule 1: unexplained 0.104 (upper 0.119) → passes **given the DA capability proxy**
(a maintained assumption); without it 0.466 (upper 0.515) → inconclusive. Report MW, not the proportional dollars.

**R13. The DA AS-only channel** (`as_only.py`; declared and run 2026-12-14). AS-only offers are virtual AS: no
resource link, no qualification, settled against the RT MCPC (IMM 2025 SOM App. §B; ERCOT RTC+B DAM slide 6,
Settlement Overview slide 19). Virtual Non-Spin awards average 986 MW and earn $0.582/MW-h [0.165, 0.967] before fees
(~$13.8k/day); 27 QSEs, HHI 909; 99.5% of award MW from QSEs with positive cumulative margin. No significant trend in
award MW (t 1.41) or spread (t 0.00). Declared reading: **limits to arbitrage**. Mechanism for the paper: a physical RT
surplus (R11, R12) priced against capped, profitable virtual DA supply.

**R14. Market power and who drives the offer gap** (`market_power.py`; specs 12-09, choices fixed and run 2026-12-14).
DA Non-Spin offers ≤ $15: HHI 636, top-3 0.356; minimum-QSE RSI median 2.00, pivotal in 0 of 3,888 hours. Declared rule
not met → robustness section. Deliverable-MW sensitivity: pivotal in 36.8% of hours, coefficient +0.49 (t 0.81, 95% CI
[−0.70, 1.68]); doesn't meet the rule, but too imprecise to exclude an effect. RT − DA offer gap at $1: 140 QSEs, HHI 506,
top-3 0.308, battery share 0.687 → **mixed** (same at $15). R11's award-based HHI (1,023) has the same reading.

### Proposed sampling plan for the 60-day disclosures (not pulled; about 55 MB/day)

- **Purpose:** (a) calibrate headroom H = Σ(HDL − base point) [+ offline quick-start] against RTOLCAP+RTOFFCAP over
  Oct 2024 – Dec 2025; (b) measure H for Feb – Dec 2026; (c) build capped RT Non-Spin supply stacks.
- **Days:**
  - Every day with any RT Non-Spin interval ≥ $15 in 2026 (108 days).
  - Every day with RTORPA > $1 in the calibration window.
  - 4 random days per month in both windows (seed 20261208), for the body of the distribution.
  - Estimated about 250–300 days, about 15 GB raw.
- **Storage:** parse on download, keep only resource ID, type, status, HDL, HSL, base point, SOC and AS offer blocks,
  then delete the zips.
- **Rule:** the day list is fixed and written down before any pull. No additions after looking at results.

## Energy pass-through test (declared 2026-12-09, before running)

**Question:** does Non-Spin's DA−RT spread track the energy DA−RT spread? (R5 says about 90% of Non-Spin's tail
tracks the RT energy price.)

**Design (fixed before looking):** post-RTC sample 2026-02-01 → 12-05, from `rtcb_as_panel.csv`. The energy spread
is E_D − E_R, the panel's hub DA vs RT settlement price.
1. Daily means: Non-Spin spread on energy spread, OLS slope with HAC (14-day) t. Primary spec: energy spread
   winsorized at 1/99%. Also report the raw version and Spearman.
2. The same for Reg-Up, RRS, ECRS and Reg-Down. Reg-Down is the placebo: no scarcity tail, so it should not track.
3. Hourly version (HAC with 24×14 lags) as a check.
4. Intercept = Non-Spin spread on days when the energy spread is 0 = premium not explained by energy pass-through.

**Reading rule:** Non-Spin "tracks" if the primary slope has HAC t ≥ 2 and Reg-Down's does not. If Reg-Down also
tracks at t ≥ 2, the co-movement is generic DA/RT level noise, not tail pass-through.

**Result (2026-12-09, `energy_passthrough.py`).** 308 days; energy spread daily mean −$0.16/MWh (sd 9.1, p1 −34.8,
p99 +15.8).

| Product | Spread | Slope per $/MWh (HAC t) | R² | Intercept (t) | Hourly slope (t) | Spearman |
|---|---|---|---|---|---|---|
| Non-Spin | 0.88 | 0.37 (5.1) | 0.46 | 0.89 (3.1) | 0.43 (6.1) | 0.66 |
| ECRS | 0.34 | 0.15 (3.4) | 0.33 | 0.35 (2.3) | 0.19 (4.5) | 0.54 |
| RRS | 0.39 | 0.08 (3.2) | 0.24 | 0.39 (3.2) | 0.11 (4.8) | 0.52 |
| Reg-Up | 0.02 | 0.10 (3.9) | 0.32 | 0.03 (0.2) | 0.13 (5.6) | 0.51 |
| Reg-Down (placebo) | 0.18 | 0.00 (0.3) | 0.00 | 0.18 (2.7) | −0.00 (−1.3) | −0.06 |

- **Passes the reading rule.** Non-Spin tracks (t 5.1, R² 0.46) and the placebo does not, so energy price risk passes
  through into reserve prices. All four upward products track, Non-Spin most steeply.
- **Pass-through explains the day-to-day variation, not the mean.** The sample's energy spread averaged about zero, so
  the intercepts equal the mean spreads: the Non-Spin premium is $0.89 on days with no energy DA−RT gap.
- **Bridge to the missing tail.** If the sample under-delivered the energy tail by Δ $/MWh, Non-Spin's missing tail is
  about slope × Δ. The break-even Δ that would make each premium fair (intercept/slope): Non-Spin ≈ 2.4, ECRS ≈ 2.3,
  RRS ≈ 4.8, Reg-Up ≈ 0.3 $/MWh. The method question becomes "what is the expected energy DA−RT spread in a normal
  year?", and 2011–2025 hub DA/RT history can answer it without the reserve reweighting. Caveat: the slope is linear
  and fitted on winsorized days, and pass-through in true scarcity (energy at the cap) may be nonlinear.

## Hub-spread estimate and extreme-day pass-through (declared 2026-12-09, before running)

1. **Expected energy spread m.** Use HB_HUBAVG hourly DA − RT (RT is the mean of 15-min SPPs), calendar years
   2011–2025, built from ERCOT's annual DAMLZHBSPP/RTMLZHBSPP files (`hub_build.py`). Report the annual means and m
   under four weightings: equal-year, equal-year ex-2021, equal-year ex-2011 and 2021, and all-hours pooled. Check
   first that the build reproduces the panel's 2026 E_D/E_R.
2. **Implied Non-Spin spread** = a + b·m (a, b from the pass-through fit). Compare with the break-even m* = −a/b ≈ −2.4.
3. **Extreme days.** Using the 2026 sample's days outside the 1/99% energy-spread trim, report Non-Spin spread vs energy
   spread for each such day, plus the slope through the origin relative to the core fit. This is descriptive only (≤ 8 days).

**Result (2026-12-09, `hub_spread.py`).** The build matches the panel's 2026 E_D/E_R exactly (8,783 hours, max diff 0.000).
- **Annual HB_HUBAVG DA − RT, $/MWh:** 2011 3.11, 2012 2.60, 2013 1.40, 2014 1.76, 2015 1.46, 2016 0.78, 2017 0.04,
  2018 3.41, 2019 1.85, 2020 0.60, **2021 −2.57**, 2022 2.01, 2023 7.59, 2024 1.27, 2025 1.00 (2026 YTD 2.35; the
  post-Feb sample's daily mean is −0.16). DA sits above RT in 14 of 15 years.
- **m by weighting:** equal-year 1.75, ex-2021 2.06, ex-2011&2021 1.98, pooled hours 1.75, median year 1.46.
- **Implied spread a + b·m:** Non-Spin 1.43–1.65, ECRS 0.56–0.65, RRS 0.51–0.56, Reg-Up 0.17–0.24. All are *above*
  the realized post-Feb spreads. Relative to history, the sample was a bad energy year for DA sellers, not a lucky one.
- **Break-even m\*:** Non-Spin −2.42, ECRS −2.34, RRS −4.84, Reg-Up −0.27. Only 2021 (−2.57) clears Non-Spin's. Even
  every year being a Uri year would barely reach it.
- **Extreme days (8 outside the 1/99% trim):** implied slopes 0.10–0.80; slope through the intercept 0.49 (RT-spike
  days alone 0.49) vs 0.37 in the core fit. That is moderately steeper, not explosive, and only one day has b ≈ 0.8
  (2026-03-23, energy −$55, Non-Spin −$44).
- **Uri bound (linear):** a Uri year sits about −4.5 $/MWh below a typical year. At 1/15 frequency that is −0.3 on m,
  or −0.11 to −0.30 on Non-Spin with b from 0.37 up to 1.0. A Uri-type component cannot close a ~$1.5 gap unless such
  years recur far more often than once in 15, or pass-through at the cap is far above 1.
- **Reading:** under pass-through, the missing tail runs the wrong way to explain the Non-Spin premium. The $0.89
  zero-gap intercept, less Reg-Down's $0.18 baseline, leaves about $0.70 for the supply gap or a residual. Caveat:
  2011–2025 is pre-RTC, and the persistent positive energy DA−RT is itself a premium, so "expected m" here means
  "history's DA−RT", not E[RT] − DA under risk neutrality.

## 60-day disclosure pull: day list fixed 2026-12-09 (before any download)

`disc60_daylist.py` → `data/ercot_peak/disc60/daylist.csv`. A = 108 post-RTC days (2026-02-01 on) with any **hourly**
RT Non-Spin MCPC ≥ $15. Hourly is used because 15-min history isn't kept; it matches the plan's 108. B = 38
calibration-window days (2024-10-01 → 2025-12-04) with any SCED RTORPA > $1. C = 104 random days, 4 per month in both
windows (seed 20261208). The union is 226 days: 93 calibration days and 133 post-RTC days. Of the post-RTC days, 109
are published now; 24 (opday > 2026-10-09) are deferred until the 60-day lag passes. This list is frozen and will not
be added to after looking at results. *(Amended 2026-12-09: the non-A random stratum was extended by 67 days, written
down before any decomposition result. The only results seen by then were the 5-day pilot Tests 1/1b/2, which do not
use the day list. See "Decomposition spec, revision 1".)*

Kept per day: SCED Gen/ESR/Load resource data with curve/TPO/start-up columns dropped (keeps status, HSL/HDL/LSL/LDL,
base point, net output, ramp rates, AS capability, AS awards, SOC); SCED resource AS offers (rows with any price);
DAM AS offers, AS-only offers/awards, self-arranged AS, and DAM gen/ESR/load resource data without curves. DAM files
are added to the plan for the DA side of the supply stack. Parquet per file per day; zips are deleted after parsing.

## Trend check: was the energy DA premium shrinking before RTC? (declared 2026-12-09, before running)

Annual HB_HUBAVG DA−RT for 2011–2026 against ERCOT end-of-year operational battery MW (Capacity Changes by Fuel Type,
Nov 2026: 2021 1.3 GW, 2022 2.8, 2023 5.1, 2024 10.0, 2025 16.7, 2026 22.6). For each year, compute the mean, the
1/99%-trimmed mean ("body"), the median and the tail contribution (mean − trimmed), plus the same statistics on the
Feb 1–Dec 5 window to match the sample. Fit OLS of the yearly trimmed mean on battery GW, with and without 2026.
**Reading rule:** "already falling" if the 2024–2025 trimmed/median spreads both sit below the 2011–2021 range's lower
quartile and the battery slope is negative with |t| ≥ 2; otherwise "not clearly falling", and the $1.43–1.65 estimate
stands as an upper reading.

**Trend result (2026-12-09, `hub_trend.py`): not clearly falling.** The trimmed (1/99%) annual body was 1.22 in 2024,
1.51 in 2025 and 1.02 in 2026, all below the 2011–21 lower quartile (1.83). But the 2025 median (2.11) sits inside
the historical range, and the battery slope is flat (−0.03 $/MWh per GW, t −0.3; −0.06, t −0.8 with 2026). Year to
year the tail term dominates (2022 −4.40, 2023 +1.37). The same-season (Feb–Dec 5) 2026 body of 0.64 is the lowest
outside 2021, which is suggestive but not established. Abstract wording: with history as the benchmark, the expected
Non-Spin spread is $1.43–1.65. If instead the energy DA premium has been fully compressed, it is the $0.89 intercept.
Either way it is at or above the realized $0.88, so the missing tail drops out.

## Pilot (declared 2026-12-09, before running)

**Step 0, curve rebuild (`asdc_rebuild.py`), done:** the 2026 AS Plan table (ERCOT AS Quantities 2026 Effective
09012026, NP3-783-M) equals posted report 12316 exactly (4,560 hours). Per-product ASDCs rebuilt from 4.4.12(7) match
the posted report 24893 curves (Nov 7 – Dec 9, 792 hours per product): p95 relative error ≤ 0.5% median, ≤ 3.5% max
(Reg-Up); Non-Spin median absolute gap $0.03, with its $0.01 tail ending 2–3% early. DA curves can therefore be rebuilt
for any 2026 day.

**Pilot days** (seed 20261209; 2 from A, 3 from C-only): 2026-03-04, 03-07, 03-28, 07-29, 08-30. Raw zips are kept in
`data/ercot_peak/disc60/raw/`.

**Test 1, DA reproduction (`pilot_da.py`):** for each pilot hour, build the DA Non-Spin supply stack from DAM AS offers
(gen, ESR, load, AS-only; online or offline Non-Spin price; incremental block MW), with self-arranged Non-Spin as $0
supply. Intersect it with the rebuilt Non-Spin ASDC. Price p̂ = max(marginal offer, next curve step), capped at the
curve price. Compare with the actual DA Non-Spin MCPC and with the total quantity actually procured (awards +
self-arranged). Two variants: **plain** (all offered MW) and **residual** (primary: each gen/ESR's Non-Spin blocks
capped at HSL − energy award − Reg-Up/RRS/ECRS awards; load at max consumption − other AS awards; AS-only uncapped).
**Pass:** in ≥ 70% of hours, |p̂ − MCPC| ≤ max($0.25, 20% of MCPC) and |q̂ − q| ≤ 10% of q. If the test fails, the
RT-supply counterfactual is not built on this approach.

**Test 1 result (2026-12-09): FAIL, narrowly. Residual variant: 67.5% of hours pass (rule ≥ 70%); plain: 58%.**
- Quantity reproduces: median error 0.9%, 96% of hours within 10% (plain 1.6%, 82%).
- Price is too low on average: p̂ $1.48 vs MCPC $2.35 (median absolute error $0.05; plain p̂ $1.08).
- By day, pass shares are 0.79, 0.79, 0.58, 0.54 and 0.67 (03-04, 03-07, 03-28, 07-29, 08-30).

**Post-hoc diagnostic (`pilot_da_diag.py`, not pre-declared).** The rebuilt curve evaluated at the *actual* quantity
matches the MCPC in 91% of hours (median gap $0.01), so the demand side is right. Failing hours (39 of 120) have a mean
MCPC of $5.32 vs p̂ $2.73, with the stack over-supplying by about 243 MW (passing hours: 17 MW). Failure share by DA
energy price tercile is 8% / 25% / 65%, and corr(over-supply, DA energy price) = 0.50. This is co-optimization: cheap
Non-Spin MW are withheld when the energy opportunity cost exceeds the AS offer. A plain or award-capped reserve
intersection misses it. **Per the rule, the RT-supply counterfactual is not built on this approach.** The full pull
stays paused.

**Next, Test 1b (to declare before running):** add an energy opportunity cost to each online resource's Non-Spin MW.
Effective price = AS offer + max(0, DA LMP at its settlement point − the resource's energy offer price at that MW),
using the DAM energy offer curves in the kept raw zips. Same pass rule, same 5 days.

## Test 1b and Test 2 (declared 2026-12-09, before running)

**Test 1b, DA reproduction with energy opportunity cost (`pilot_da_1b.py`).** Same 5 days, same rebuilt curve, same
residual caps and self-arranged treatment as Test 1. Changes:
- **Online Non-Spin blocks** (priced in the ONLINE NONSPIN column; gen, and ESR): effective price = AS offer +
  max(0, the resource's nodal DA SPP − its energy offer price at the first MW above its energy award). The energy offer
  price is linearly interpolated on the QSE-submitted curve. If the award is at or beyond the curve's last point, or
  there is no curve, the cost is 0.
- **Offline Non-Spin blocks** (OFFLINE NONSPIN column), load resources and AS-only offers: unadjusted.
- **Pass requires both:** (a) ≥ 70% of hours with |p̂ − MCPC| ≤ max($0.25, 20%) and |q̂ − q| ≤ 10%; and (b) mean p̂
  within 15% of mean MCPC.
- **Report pass rates by the marginal block's type:** battery (ESR) / thermal (gen) / load / AS-only / curve
  (demand-marginal), and online vs offline.
- **If 1b fails:** restart the pull anyway, and take the decomposition route (one curve, two quantities).

**Test 2, does RT also sit on the curve (`pilot_rt_curve.py`).** On the same 5 days, Q_RT(t) per SCED run = Σ "AS
Awards NSPIN" over SCED gen, ESR and load resources + SCED self-arranged NSPIN/NSPNM. Compute the hourly mean of
curve(Q_RT(t)) over SCED runs and compare it with the hourly RT Non-Spin MCPC (panel). Also check quantity against the
curve inverted at the RT price. **"Holds"** if ≥ 80% of hours satisfy |mean curve(Q_RT) − RT MCPC| ≤ max($0.25, 20%).
If it holds, the hourly spread ≈ curve(Q_DA) − curve(Q_RT), and the quantity-gap decomposition is the main approach.

**Test 1b result (2026-12-09): FAIL on the mean-price criterion.** Hourly pass is 79.2% (meets ≥ 70%), but mean p̂ is
$1.86 vs MCPC $2.35, a 20.8% bias (rule ≤ 15%). Quantity: median error 0.3%, 98% of hours within 10%; median |p
error| $0.03. By marginal block: battery 84% (n 37), thermal 69% (n 48, MCPC 2.92 vs p̂ 2.19), AS-only 83%, load 100%,
demand-marginal 92%. Online 79%, offline 71%. By day: 0.88, 1.00, 0.75, 0.58, 0.75. Contrary to the prior, the
remaining error is in **thermal**-marginal hours, not battery hours. Likely causes are commitment and start-up
economics and the mitigated (not submitted) energy curve. Not pursued: per the rule, take the decomposition route.

**Test 2 result (2026-12-09): HOLDS.** RT Non-Spin sits on the curve at the RT cleared quantity in 95.0% of hours (rule
≥ 80%). Median |curve(Q_RT) − RT MCPC| is $0.04; misses are all in the top RT-price tercile (15% there, 0% below). The
hourly mean of curve(Q_RT) is $1.47 vs RT $1.78, because averaging over SCED runs smooths spikes.
Descriptive (not a test): curve(Q_DA) − curve(Q_RT) tracks the actual DA−RT spread hour by hour (corr 0.96, 120 hours;
means 0.79 vs 0.57). Q_RT − Q_DA averages +684 MW (median +749), positive in 93% of hours.
→ **Main approach: one curve, two quantities.** Decompose the hourly quantity gap Q_RT − Q_DA into (i) cheap offered
capacity, (ii) energy opportunity cost, (iii) proxy capacity, then map each part through the curve.

**Pull change before restart:** the decomposition's energy-opportunity-cost component needs energy offer curves, so
the parser now keeps the SCED1/SCED2 and QSE-submitted energy curve columns (drops only TPO, start-up and min-gen
cost). The 7 calibration days pulled under the old parser are re-pulled. The day list is unchanged.

## Quantity-gap decomposition (declared 2026-12-09, before the pull finished and before any decomposition run)

**Framing: accounting, not causation.** RT offers respond to RT prices, so this shows *where* the 684 MW gap sits,
not *why* it exists. The causal question (why batteries offer cheaply in RT but not DA) goes in the mechanism
section. The headroom proxy (HDL − GTBD) is **demoted**: the tail question is settled, so it is built only as an
optional tightness control (system Σ(HDL − base point) over online SCED resources) in the regression in output 4.

**Population and weights.** Post-RTC days in the frozen day list (2026-02-02 → 2026-12-05; 133 days: 108 in stratum A
= days with any hourly RT Non-Spin ≥ $15, and 25 random C-only days outside A). The estimator is post-stratified:
mean = (N_A/N)·mean(A days) + (N_notA/N)·mean(C days not in A). N_A and N are counted from the full panel over the same
window. SEs come from a day-cluster bootstrap within strata (2,000 draws). The 24 days after 2026-10-09 enter when ERCOT
publishes them, and the declared numbers are rerun then. Until then results are labelled "through 2026-10-09". The
non-A stratum has only 25 days, so its SE is reported on its own.

**Quantities (per market m ∈ {DA, RT}, per hour for DA and per SCED run for RT).** Q_m = self-arranged + Σ Non-Spin
awards (gen, ESR, load, AS-only).
- **O_m(p): non-proxy offered capacity.** Self-arranged MW + Non-Spin offer MW (online + offline blocks, incremental
  block MW, ONRES/OFFNS de-duplicated by max per resource) priced at or below p.
- **W_m: capacity displaced, from awards and not from rebuilt costs.** For each resource, the cheap but unawarded MW
  are u = max(0, O_r(p_m) − NS_r). The displaced part is w = min(u, max(0, u − headroom_r)), where headroom = HSL
  (RT: HDL) − energy award (RT: base point) − other upward AS awards − NS award. So W counts Non-Spin MW offered at or
  below the clearing price that could not be awarded because energy (or another AS) occupied the capacity. The energy
  share of W is reported by recomputing with other-AS awards left out of headroom.
- **X_m: proxy awards.** Non-Spin awards beyond the resource's non-proxy offered MW at p_m, i.e. MW cleared from the
  ERCOT proxy block. If DA has no proxy blocks (to be checked), X_DA = 0.
- **R_m: residual.** R_m = O_m(p_m) − W_m + X_m − Q_m. It holds marginal-block partial awards, ramp/SOC/duration limits
  and data gaps. Q_m = O_m(p_m) − W_m + X_m − R_m holds by construction.

**Players (the gap ΔQ = Q_RT − Q_DA splits additively into four players).**
1. **Offer shift:** O_RT(p_DA) − O_DA(p_DA), i.e. more cheap capacity offered in RT at the same price.
2. **Energy (and other-AS) displacement:** −(W_RT − W_DA).
3. **Proxy:** X_RT − X_DA.
4. **Other:** [O_RT(p_RT) − O_RT(p_DA)] − (R_RT − R_DA), i.e. movement along the RT supply curve plus residual
   limits. Its two parts are also reported separately, in MW.

**Mapping to dollars: Shapley over the 24 orderings.** Each run starts at Q_DA and moves along the path. Each player's
contribution is curve(Q before its step) − curve(Q after its step), using actual curve differences, not slope × ΔQ.
A player's φ is its average over all 24 orderings. Per SCED run: Σφ = curve(Q_DA) − curve(Q_RT(t)) exactly. Hourly φ =
mean over the hour's SCED runs, which avoids Jensen's inequality on the convex curve. The curve is the rebuilt
4.4.12(7) Non-Spin ASDC for that month and hour (same for DA and RT).

**On-curve vs off-curve hours.** An hour is on-curve if both |curve(Q_DA) − DA MCPC| and |mean curve(Q_RT) − RT MCPC|
are ≤ max($0.25, 20%), the Test 2 rule. The decomposition is reported for on-curve hours. Off-curve hours are reported
as an explicit residual: their share of hours, and their share of premium dollars, where premium dollars = Σ (DA MCPC
− RT MCPC) × Q_DA. Also reported: actual spread − Σφ on on-curve hours.

**Outputs (all post-stratified):**
1. Mean ΔQ split by player, in MW.
2. Mean spread split by φ, in $/MWh, plus the off-curve residual line.
3. The same split by marginal-resource type (battery / thermal) and by RT price tercile.
4. Optional: regression of hourly ΔQ on its components, with the tightness control.

**Reading rules (fixed now):**
- If player 4 (other) accounts for > 1/3 of on-curve |Σφ|, the decomposition is reported as "mostly unexplained by
  offers, displacement and proxy". The paper then leads with one curve, two quantities and does not attribute.
- If off-curve hours carry > 1/3 of premium dollars, the abstract's "premium is a quantity gap" claim is restricted
  to on-curve hours, with that share stated.
- The sign of each φ is reported as found. There is no pass/fail, because this is accounting.

**Validation before the full run (pilot days only):**
- Q_m from awards reproduces the Test 1 and Test 2 totals.
- O_DA(p_DA) − W_DA − R_DA + X_DA ≡ Q_DA (identity check, to catch code errors).
- Σφ equals curve(Q_DA) − curve(Q_RT) to within $0.001 for every run.

### Decomposition spec, revision 1 (2026-12-09, before any decomposition code or result exists)

No decomposition code had been written when this revision was made, so nothing below responds to results. It
replaces the matching parts of the section above.

**Players: five named players, each a measured MW step, plus a remainder outside the Shapley split.** Each resource's
cheap unawarded MW, u_r = max(0, O_r(p_m) − NS_r), is allocated in a fixed order. Each piece is computed for **both**
markets, and the player is the RT − DA difference.
1. **Offer shift:** O_RT(p_DA) − O_DA(p_DA).
2. **Displacement:** −(W_RT − W_DA), measured in both markets. w_r = min(u_r, max(0, u_r − headroom_r)). DA headroom =
   HSL − DA energy award − other upward AS awards − NS award. RT headroom = HDL − base point − other upward AS awards
   − NS award.
3. **Proxy:** X_RT − X_DA.
4. **Supply-curve movement:** O_RT(p_RT) − O_RT(p_DA). This is the named economic response to the lower RT price.
5. **Limits:** −(Λ_RT − Λ_DA). Λ_m = the rest of u_r after displacement, capped by:
   - RT: MW above the resource's SCED "AS Capability NSPIN" (ramp, SOC, duration);
   - both markets: the unawarded part of a block priced exactly at the clearing price (partial marginal block).
   - DA has no capability column, so Λ_DA is partial blocks only.
6. **Remainder** (outside the Shapley): Q_RT − Q_DA − Σ(players 1–5), i.e. data gaps and anything unmodeled. Its
   dollar value is curve(Q_DA + Σ players) − curve(Q_RT), applied last and reported as its own line.

**Shapley over the five players** (120 orderings): v(S) = curve(Q_DA) − curve(Q_DA + Σ_{k∈S} Δ_k), per SCED run, then
averaged to the hour. Sensitivity check: rerun the resource-level allocation with limits before displacement, and
report how far φ₂ and φ₅ move.

**Rule 1, revised.** The unexplained part is φ₅ (limits) + the remainder line. Supply-curve movement (φ₄) is named and
is *not* counted as unexplained. Trigger: if the **upper end of the 95% bootstrap CI** of (φ₅ + remainder) / |on-curve
mean spread| exceeds 1/3, the decomposition is reported as "mostly unexplained" and the paper does not attribute. All
five φ and the remainder are reported separately regardless.

**Rule 2, revised.** Hourly premium dollars D_h = (DA MCPC − RT MCPC) × Q_DA.
- Off-curve share = Σ_off |D_h| / Σ_all |D_h| (gross).
- Always report next to it the off-curve hours' own mean spread (DA − RT, $/MWh), its sign, and their net Σ D_h.
- Trigger (> 1/3 gross share → restrict the claim to on-curve hours) uses the point estimate, because this is a
  scope statement, not an inference.

**Sampling extension.**
- The non-A stratum has 200 days (Feb 1 – Dec 5) and the list holds 25 of them (19 published so far). It is extended
  to **90 days**: 65 new days in stratum D, allocated to calendar months in proportion to each month's non-A day count,
  minus that month's existing C ∩ non-A days. Realized (`disc60_daylist_ext.py`): 67 new days, so 92 non-A days in total. In two months the existing C days
  exceed the allocation, and all are kept. 53 of the new days are published now. The pre-extension list is saved as
  `daylist_v1.csv`.
- Within each month the draw is simple random from the not-yet-sampled non-A days, rng = default_rng(20261208) over
  days sorted by date.
- Non-A estimates are post-stratified by month: month weight = that month's non-A days / 200.
- The A stratum is a census and is unchanged.
- Fixed before any decomposition result. Days after 2026-10-09 are deferred until published, as before.

**Pilot checks, added (run before the full run alongside the earlier three):**
- **Null player:** in any run with X_RT = X_DA = 0, φ₃ = 0 exactly. Also forced by zeroing proxy inputs on a pilot day.
- **Symmetry and order invariance:** permuting the player input order leaves every φ unchanged. Two players given
  identical Δ get identical φ.

### Decomposition spec, revision 2 (2026-12-09, still before any decomposition code or result)

Replaces the matching parts of revision 1.

1. **Displacement headroom uses HSL in both markets.**
   - DA: HSL − DA energy award − other upward AS awards − NS award.
   - RT: HSL − base point − other upward AS awards − NS award.
   - HDL carries five-minute ramp limits. Using it in RT only would push ramp effects into the RT−DA displacement
     difference. Ramp, SOC and duration now enter only through the capability-limits player.
2. **Six players, 720 orderings.** Allocation order for each resource's cheap unawarded MW u_r: displacement (w_r) →
   capability limits → partial block → remainder.
   1. Offer shift: O_RT(p_DA) − O_DA(p_DA).
   2. Displacement: −(W_RT − W_DA).
   3. Proxy: X_RT − X_DA.
   4. Supply-curve movement: O_RT(p_RT) − O_RT(p_DA).
   - **5a. Capability limits:** −(Λᶜᵃᵖ_RT − Λᶜᵃᵖ_DA). Λᶜᵃᵖ_RT = min(u_r − w_r, max(0, NS_r + u_r − w_r − "AS
     Capability NSPIN"_r)), using SCED's capability, which reflects ramp, SOC and duration. Λᶜᵃᵖ_DA = 0, because DA
     publishes no capability. This asymmetry is stated in the paper; the battery story is told through 5a.
   - **5b. Partial blocks:** −(Λᵖᵇ_RT − Λᵖᵇ_DA). Λᵖᵇ_m = the unawarded part, after w and Λᶜᵃᵖ, of any block priced
     at the clearing price p_m (within $0.005).
   - **Remainder,** outside the Shapley, applied last. rem_m = O_m(p_m) − W_m − Λᶜᵃᵖ_m − Λᵖᵇ_m + X_m − Q_m. Its MW step
     is −(rem_RT − rem_DA), and its dollar line is curve(Q_DA + Σ players) − curve(Q_RT).
   - Sensitivity: swap the allocation order of displacement and capability limits, and report how far φ₂ and φ₅ₐ move.
3. **Rule 1 again.** Unexplained = φ₅ᵦ + the remainder line. Capability limits (5a) are named and can carry the
   mechanism, so they do *not* count. The trigger is unchanged: upper end of the 95% day-cluster bootstrap CI of
   (φ₅ᵦ + remainder) / |on-curve mean spread| > 1/3.
4. **Population window matched to the published days.** Until the deferred days arrive, every count and weight uses
   **2026-02-01 → 2026-10-09**: N = 251 days, A = 90 (all sampled: census), non-A = 161, of which 72 are sampled. The
   A/non-A weights (90/251, 161/251) and the non-A month weights (month non-A days / 161) all cover that window.
   Results are labelled "through 2026-10-09". When the deferred days are published, everything is recomputed over
   02-01 → 12-05 (N 308, A 108, non-A 200).
5. **Pilot identity check, rewritten.**
   - Arithmetic check: Q_m = O_m(p_m) − W_m − Λᶜᵃᵖ_m − Λᵖᵇ_m + X_m − rem_m in both markets.
   - Since rem_m is defined as a residual, that check only catches bookkeeping errors. The substantive check: on the
     pilot days, the median |rem_m| / Q_m must be ≤ 5% in each market. Otherwise stop and debug before the full run
     (a code-validation threshold, not a result).
6. **X_DA = 0 is documented, not assumed.**
   - DAM AS-offer disclosures (gen, ESR, load; pilot days 03-04 and 07-29) carry at most **5 offer blocks** (block
     indicator "V" or blank). They have no 6th block, which is where SCED carries ERCOT's proxy offer (median Non-Spin
     ~$107).
   - DA therefore has no proxy capacity, and X_DA = 0.
   - The decomposition code asserts no DA block index > 5 on every pulled day and fails loudly otherwise.

**Correction (2026-12-09).** The per-day failure logging in `disc60_pull.py` claimed in commit 759639b0 was never
applied (an idempotence guard matched an existing `try:`). It is applied now. No failures occurred in the meantime:
the log shows every day "ok". The pull also now keeps QSE columns (DAM files re-fetched as schema v2) for the
market-power check below.

## Planned: market-power check (declared 2026-12-09; robustness, run after the decomposition)

Alternative explanation for a DA premium: strategic withholding in the forward market, limited by arbitrage (Ito and
Reguant 2016, AER, "Sequential Markets, Market Power, and Arbitrage").
- **Concentration.** Per DA hour: HHI and top-3 share, by QSE, of non-proxy DA Non-Spin offer MW priced ≤ $15 (the
  Non-Spin floor; a fixed reference avoids conditioning on the clearing price).
- **Pivotality.** For each hour, RSI_h = min over QSEs i of [O_DA(15) − O_i(15)] / Q_DA. The hour is pivotal if
  RSI_h < 1.
- **Test.** OLS of the hourly Non-Spin DA−RT spread on 1{pivotal}, with month×hour FE and the hourly energy DA−RT
  spread as a control. Day-clustered SE, post-stratified weights as in the decomposition. Repeated with RSI as a
  continuous variable.
- **Reading rule.**
  - Market power is a competing explanation, and goes in the abstract, if the pivotal coefficient is > 0 with t ≥ 2
    **and** pivotal hours carry > 1/3 of on-curve spread dollars.
  - Otherwise it is a robustness section reporting the coefficient, the HHI distribution and the pivotal share.

## Planned: R6 pre-registration

R6 is timestamped only in private git history. A standalone pre-registration text is in `PREREG_R6.md`, to be posted
to OSF (by the author, under their own account) before any 2027 RT data exist, i.e. by 2026-12-31.

### Revision 3 additions (2026-12-09, still before any decomposition or market-power result)

**Pull failure path verified.** In a scratch directory (`DISC60_OUT`), a forced exception (`DISC60_FORCE_FAIL`
hook) on one day's SCED file was logged as `FAILED RuntimeError(...)`. The run continued to that day's DAM file and
to a no-document day ("NO DOC"), and ended with "ALL DONE", exit code 0. A plain rerun fetched only the failed SCED
file.

**QSE mapping coverage (`qse_coverage.py`, 5 pilot days, raw zips).**
- SCED resource files (gen, ESR, load) carry a QSE column; the SCED AS-offer file does not. The pull had been
  dropping the QSE column and now keeps it.
- **0%** of cheap RT Non-Spin offer MW (≤ $1 and ≤ $15) comes from a resource absent from every DA file. DA resource
  data lists every resource, offering or not, with its QSE.
- 16–29% of that MW comes from resources with **no DA AS offer**. This is the population the reviewer worried
  about; it is covered.
- No resource maps to more than one QSE within a day.
- **Mapping:** same-day DA resource data (QSE kept from DAM schema v2). SCED QSE is also kept for days pulled from
  now on. The already-pulled SCED files are not re-fetched.

**Market power vs risk: QSE concentration of the supply gap** (added to the planned market-power check). Per DA
hour and per QSE q:
- ΔO_q = O_RT,q(p) − O_DA,q(p), where O_RT,q is the hourly mean over SCED runs of non-proxy, de-duplicated Non-Spin
  offer MW priced ≤ p. Primary p = $1; also p = $15.
- Pooled over sampled hours (post-stratified), report:
  - each QSE's share of the total positive gap Σ max(0, ΔO_q);
  - HHI of those shares (0–10,000 scale) and the top-3 share;
  - for the top-3 QSEs: portfolio size (Σ HSL), DA pivotal frequency (share of DA hours with RSI_q < 1, as defined
    above), and the battery share of their gap MW.
- **Reading rule:**
  - **Points to market power** if the top-3 share > 50% and each top-3 QSE is DA-pivotal in ≥ 10% of hours.
  - **Points to option value / SOC risk** if HHI < 1,000 and the battery share of the total positive gap > 70%.
  - **Mixed** otherwise, with all statistics reported.

**Interpreting 5a.** With Λᶜᵃᵖ_DA = 0 by construction, φ₅ₐ reads as *nominal RT offers that exceed RT
capability*. DA awards are firm financial commitments, so DA offers are plausibly already self-limited to
deliverable MW. RT offers need not be, because SCED enforces capability itself. This asymmetry is part of the
supply-gap story, not a measurement flaw. Reported that way in the mechanism section.

**Remainder gate, dollar version (pilot).** In addition to the median |rem_m| / Q_m ≤ 5% in each market:
- the remainder's dollar share on the pilot days, Σ_h |rem$_h| / Σ_h (Σ_k |φ_k,h| + |rem$_h|), must be < 10%.
- If either gate fails, stop and debug before the full run.

**R6 window fixed** (`PREREG_R6.md`, `r6_baseline.py`). Truncate, don't void:
- 2027-02-01 through the earlier of 10-31 or the day before any floor or ASDC change, with a minimum of 4 full
  months. Below that it is reported as "not testable".
- Floor = 15-min RT Non-Spin MCPC = $15.00 (|p − 15| ≤ 0.005). The 2026 baseline uses the same calendar window.
- Feb–Oct 2026 baseline: floor frequency 1.26%, floor share 10.5%. Shorter windows are tabled in the file.
- Inference: a one-sided 7-day block bootstrap.
- ~~To fill before posting: the ERCOT report ID of the 15-min MCPC series.~~ Filled 2026-12-14 as NP6-331-CD; **corrected the same day to NP6-796-ER** (type 25570), the
  annual historical file the series was actually downloaded from. NP6-331-CD is the per-interval feed with the same columns.

## Decomposition pilot (2026-12-09, `decomp.py`; 5 pilot days, 1,457 SCED runs). FULL RUN NOT STARTED

**Implementation details not fixed by the spec.**
- p_DA = DA MCPC. p_RT(t) = curve(Q_RT(t)): SCED-run MCPCs are not disclosed, and Test 2 supports this.
- RT blocks 1–5 are non-proxy and block 6 is the proxy (median $155, ~95 GW/run).
- DA block price = online, else offline Non-Spin price.

**Mechanical checks: all pass.**
- MW identity: max error 1e-3 MW.
- Shapley efficiency: 2e-12.
- Null player (Δ_proxy = 0 → φ = 0): exact.
- Order invariance and symmetry: 5e-13.
- Q_DA equals Test 1's quantity exactly; hourly Q_RT equals Test 2's exactly.
- No DA offer block index > 5 (assert passed on all 5 days).

**Gates.**
- RT remainder: median |rem_RT|/Q_RT = 1.7%, **passes**.
- Remainder dollar share: 1.0%, passes nominally, but it is meaningless given the next point.
- **DA remainder: median |rem_DA|/Q_DA = 7.5%, FAILS (≤ 5%).** By day: 1.8%, 4.6%, 14.4%, 17.0%, 9.4%.
- Debug on 2026-07-29 (~1,030 MW/h of cheap, unawarded, not capacity-displaced DA MW):
  - 55% from thermal units DA left **uncommitted** (status OFF, energy award 0);
  - 27% from committed thermal units with spare HSL headroom;
  - 17% from batteries.
- So DA offers are **not** self-limited to deliverable MW, contrary to the 5a assumption: DA applies unpublished
  commitment, ramp and duration limits.

**Structural problem: discrete Shapley on gross, offsetting steps.**
- Mean MW steps: offer shift +12,241, displacement −7,047, movement −3,062, capability −2,417, proxy +388, partial
  +108, remainder +476. Net gap: +687 MW.
- Every run has some ordering whose path drops below 1,000 MW, where the curve is near $5,000. The orderings
  therefore average over prices the market never sees.
- Mean φ: offer +$2,995, displacement −$1,928, movement −$715, capability −$465 per MW-h, against a mean curve gap of
  $0.77. Efficient and order-invariant, but not interpretable.
- The large gross steps come mostly from linked multi-product RT offers. The same battery MW is offered for every
  product, then awarded to RRS/ECRS and counted as "displaced".

**Decision needed (revision 4, before any full-sample run).** The mapping to dollars and the DA-side limits must
change. Options are in the chat message of 2026-12-09.

## Test 2, full sample (declared 2026-12-14, before running)

The pilot Test 2 (5 days) is the core evidence for "one curve, two quantities". This reruns it on every pulled post-RTC
day, before any decomposition redesign (revision 4), because nothing downstream matters if it fails at scale.

- **Days.** Rev 2 population window 2026-02-01 → 2026-10-09: all 90 stratum-A days (census) + the 72 sampled non-A
  days (of 161). Pilot days are included; the rule is also checked with them excluded.
- **Weights.** Rev 2 post-stratification: A weight 90/251; non-A weight 161/251, spread over sampled days by the
  non-A month weights (month non-A days / 161 ÷ sampled non-A days in that month).
- **Q_RT, curve, price: unchanged from the pilot** (`test2_full.py` re-implements `pilot_rt_curve.py` on the slim
  parquet files). Q_RT(t) per SCED run = Σ "AS Awards NSPIN" over SCED gen, ESR and load + SCED self-arranged
  NSPIN/NSPNM. Hour ending = SCED timestamp hour + 1. curve = rebuilt NSPIN ASDC for (month, HE). RT price = hourly RT
  Non-Spin MCPC from the panel. (The 09/01/2026 AS Plan table's Jan–Aug NSRS columns equal the in-effect historical
  values exactly, checked 2026-12-14.)
- **Q_DA, as in Test 1:** Σ DAM "NonSpin Awarded" (gen, ESR, load) + DAM AS-only Non-Spin awards + DAM self-arranged
  NonSpin/NSPNM, per HE.
- **Rule (unchanged).** An hour is on-curve if |mean_t curve(Q_RT(t)) − RT MCPC| ≤ max($0.25, 20% of RT MCPC).
  **Holds** if the post-stratified on-curve share ≥ 0.80 **and** the share with the pilot days excluded ≥ 0.80.
  Otherwise the "one curve, two quantities" framing is dropped as the main approach; no revision 4 is written until
  this is reported.
- **Reported, not tested:** share by stratum, by month and by RT price tercile; median |curve(Q_RT) − RT|;
  post-stratified mean Q_RT − Q_DA (hourly mean of Q_RT) and share of hours with Q_RT > Q_DA; correlation and means of
  curve(Q_DA) − mean_t curve(Q_RT) against the actual DA − RT Non-Spin spread; days with missing files are listed,
  not imputed.

**Result (2026-12-14, `test2_full.py`): HOLDS.** 162 days (A 90, non-A 72), 3,888 hours, no missing files.
- On-curve share: **0.881** post-stratified (0.879 without the pilot days; 0.870 unweighted). Rule ≥ 0.80 met on both.
  Lower than the pilot's 0.950.
- Median |curve(Q_RT) − RT MCPC| $0.059. By stratum: non-A 0.903, A 0.844. By month: Feb 0.87, Mar 0.91, Apr 0.89,
  **May 0.68**, Jun 0.81, Jul 0.94, Aug 0.92, Sep 0.97, Oct (to 10-09) 0.90. May's misses are mostly not spike hours
  (6% have RT ≥ $15).
- Miss rate by RT price tercile: 0.5% / 7.6% / 30.9%. Misses concentrate where prices are high, as in the pilot.
- Q_RT − Q_DA: post-stratified mean **+559 MW** (pilot +684), median +596, positive in 93.3% of hours.
- curve(Q_DA) − curve(Q_RT) vs the actual DA − RT spread: means $1.03 vs $0.82; hourly Pearson 0.983 (0.983 without
  pilot days; non-A 0.946, A 0.987).

**Undeclared robustness check (added after seeing the result; reported, not part of the rule).** The Pearson 0.98 is
driven by spike hours:
- Spearman **0.698**; Pearson on hours with DA and RT both < $15: **0.710** (n 3,504).
- By |spread|: < $1 (n 2,277) corr 0.08, on-curve 0.92; $1–5 (n 1,135) corr 0.54, on-curve 0.84; $5–15 (n 324)
  corr 0.86, on-curve 0.63.
- **Use ~0.70 (rank / non-spike), not 0.96 or 0.98, in any pitch or draft.** The curve-implied spread also overshoots
  the realized mean ($1.03 vs $0.82): hourly averaging of RT runs smooths spikes, as noted in the pilot.

**Status.** The "one curve, two quantities" framing survives at scale. The quantity gap is ~560 MW, not ~684. Next:
revision 4 of the decomposition, declared before any rerun.

### Decomposition spec, revision 4 (declared 2026-12-14 after user approval, before any revision-4 code or result)

Replaces revision 2 items 2–3 and the Shapley mapping. Revision 2 items 1, 4, 6 and revision 3 stay. The pilot showed
(a) the discrete Shapley averages over orderings whose paths reach the ~$5,000 part of the curve, so its dollar
shares are uninterpretable, and (b) DA offers are not self-limited to deliverable MW (median |rem_DA|/Q_DA 7.5%).

1. **Headline result: who supplies the extra RT MW (no players, no residual).** Per hour, the award gap
   Q_RT − Q_DA (RT = hourly mean over SCED runs) split exactly by supplier class: ESR / thermal gen / load resource /
   AS-only offers (DA only) / self-arranged. Post-stratified means with day-cluster bootstrap CIs. Same cut by QSE:
   top-3 share and HHI of the positive gap (the revision 3 market-power cut, now on awards as well as offers).
2. **Net linked offers.** A resource's cheap Non-Spin offer counts only the MW not awarded to another upward AS
   product in the same market and interval: O_net,r(p) = max(0, O_r(p) − other upward AS awards_r). The MW removed
   is reported as its own line, **other-AS absorption** (A_RT − A_DA), not hidden inside displacement.
3. **MW accounting is the primary decomposition.** ΔQ = offer shift (net) + energy displacement + other-AS absorption
   + proxy + supply-curve movement + RT capability limits + DA commitment (item 4) + DA capability proxy (item 5) +
   partial blocks + remainder, an exact identity per hour. Gross lines are reported as they are, with no ordering.
4. **DA commitment line (new).** Cheap, unawarded DA Non-Spin MW in ONLINE NONSPIN-priced blocks on resources with
   DAM energy award = 0. Allocated before displacement for those resources. RT analogue: online-priced blocks on
   resources whose SCED telemetered status is not ON/ONTEST/ONOS. Expected to name ~55% of the pilot's DA remainder.
5. **DA capability proxy (new).** After item 4, cap each resource's remaining cheap DA MW at that resource's mean
   "AS Capability NSPIN" over the hour's SCED runs: Λᶜᵃᵖ_DA = min(rest, max(0, NS + rest − RTcap_r,h)). Stated as a
   proxy (DA limits are unpublished; battery SOC differs across markets). Sensitivity: all results without item 5.
6. **Dollars: proportional conversion only.** Line k's dollars = post-stratified mean MW_k ÷ post-stratified mean ΔQ
   × post-stratified mean curve gap. This equals Aumann–Shapley on a single curve. Stated as a conversion that adds
   no information beyond the MW shares. The 720-ordering Shapley is dropped.
7. **Gates (unchanged thresholds, not loosened).** Median |rem_m|/Q_m ≤ 5% in each market. Checked on the 5 pilot
   days plus 5 fresh days drawn from the sampled post-RTC days excluding the pilot (numpy default_rng seed 20261214,
   drawn once, listed in `pilot2_days.txt` before running). Both sets must pass. **If either fails:** the line-item
   decomposition is reported as a limitation, and the paper's mechanism section rests on item 1 only.
8. **Rule 1, on MW.** Unexplained = |partial blocks| + |remainder| MW. Trigger: upper end of the 95% day-cluster
   bootstrap CI of unexplained / |mean ΔQ| > 1/3 → decomposition "inconclusive" (item 1 still reported).
9. **Population and weights:** revision 2 item 4 (through 2026-10-09; A census 90, non-A 72 of 161). Rerun over
   02-01 → 12-05 when the deferred days are published.

**Revision 4 declared (2026-12-14).** Fresh gate days, drawn once with numpy default_rng(20261214).choice over the 157
sampled post-RTC days excluding the pilot (sorted, without replacement): 2026-06-04 (A), 2026-06-15 (A), 2026-06-26,
2026-09-18, 2026-09-19. Written to `data/ercot_peak/disc60/pilot2_days.txt`.

**Revision 4 gate result (2026-12-14, `decomp_v4.py`): FAILS on the fresh days. Full run NOT started.**
- Mechanics: MW identity holds on all 10 days (max error 2.2e-3 MW; float32 source columns).
- Pilot days: median |rem_DA|/Q_DA **0.002**, |rem_RT|/Q_RT 0.007. **Pass.** (03-04 0.000, 03-07 0.000,
  03-28 0.019, 07-29 0.005, 08-30 0.002; 07-29 was 0.170 under revision 2.)
- Fresh days: median |rem_DA|/Q_DA **0.128**, |rem_RT|/Q_RT 0.010. **Fail** (≤ 0.05). By day: 06-04 0.004,
  06-15 0.143, 06-26 0.022, 09-18 0.128, 09-19 0.129. RT passes everywhere.
- Implementation choices made where the declaration was silent (decided before the gate run): absorption only nets MW
  not awarded to Non-Spin; the identity uses gross shift/movement + absorption, with net shift/movement as memo lines
  (counting both would double-count); allocation order commitment → displacement → capability → partial; RT
  commitment = all cheap MW on resources with SCED status OFF/OFFQS/OUT/EMR/EMRSWGR/SHUTDOWN (RT has no online/offline
  price split); DA capability proxy = no cap for resources absent from SCED in the hour.
- **Diagnosis (after the gate, for the record).** On 09-18 and 06-15 the DA remainder (~370–410 MW/h) is ~all
  generation resources with zero DA energy award, absent from SCED (93–96%). 75–90% of it is one plant's
  **combined-cycle configurations**: BOSQUESW_CC1_1, CC2_1 and CC2_2 (status OFF) offer cheap *offline* Non-Spin
  (153–303 MW at $2.14–2.41) while sibling configurations CC1_2 and CC2_4 are ON. Configurations of a train are
  mutually exclusive, so these offers cannot be awarded. O_DA counts them as additive offered MW: a definitional
  double count of mutually exclusive offers, of the same kind as the ONRES/OFFNS de-duplication the spec already
  applies per resource. 301 CC-configuration resources appear in DA; 222 are absent from SCED that day.
- **Per revision 4 item 7, as declared:** the line-item decomposition is a limitation unless a further revision is
  approved. Item 1 (award gap by supplier class / QSE) is unaffected by the gate. Any fix (e.g. counting a CC train's
  offers once) must be declared as revision 5 and validated on a new fresh draw, since these 5 days have now
  informed the design.

**Revision 4 item 1 result (2026-12-14, `item1_agg.py`; gate-independent; 162 days, 3,888 hours).**
Post-stratified mean MW of Q_RT − Q_DA by supplier class [95% day-cluster bootstrap CI, 2,000 draws]:

| Class | MW |
|---|---|
| Generation resources | **+1,086** [+1,028, +1,145] |
| Batteries (ESR) | **+414** [+351, +471] |
| Load resources | +46 [+38, +55] |
| DA AS-only offers (no RT counterpart) | **−986** [−1,013, −959] |
| Self-arranged | 0 |
| **Total gap** | **+559** [+526, +592] |

- The extra RT MW is mostly **generation**, not batteries: ESR is ~27% of the gross resource increase (+1,546 MW).
- About 1 GW of DA Non-Spin clears on AS-only offers, which exist only in the DAM. In RT that obligation sits on
  physical resources, so part of the resource increase is relabelling of DA AS-only awards. The net gap is +559 MW.
- QSE concentration of the positive award gap (resource awards; RT self-arranged has no QSE): HHI **1,023**, top-3
  share **0.474** (QLUMN 0.243, QAEN 0.179, QEDF21 0.051), top-10 0.664, 132 QSEs. Under the revision 3 reading rule
  (which is defined on offers; the offer version is not yet run) this is **mixed**: top-3 < 50%, HHI just above
  1,000, battery share well below 70%.
- **Consequence for the story:** "batteries offer cheaply in RT" is not the main supplier of the quantity gap.
  Generation is, plus the DA-only AS-only channel. The mechanism section must be rewritten around this.

### Decomposition spec, revision 5 (declared 2026-12-14 after user approval, before any revision-5 code or result)

**The last revision.** If its gate fails, the line-item decomposition is reported as a limitation and there is no
revision 6. Changes revision 4 only as follows.

1. **Combined-cycle sibling exclusion.** Structure, checked 2026-12-14 on 09-18 before writing this:
   - All 301 DA combined-cycle resource names match SITE_CCn_cfg, which is 68 trains, median 4 configurations each.
   - DA COP status never has more than one ON configuration per train-hour (0 of 1,027).
   - SCED also lists idle sibling configurations, with status OFF/OUT.

   Rule, in each market and interval (DA hour; RT SCED run): within a train (name prefix up to `_CCn`), offered
   Non-Spin MW counts only for the **active configuration**. Active means DA COP `Resource Status` starting with "ON";
   in RT, telemetered status starting with "ON" or equal to "STARTUP". If no configuration of the train is active,
   only the configuration with the largest cheap offered MW at that market's price counts.
   - The excluded MW is its own line, **CC sibling exclusion** (CCx_m), applied first, before absorption.
   - Identity: Q_m = O_m − CCx_m − Abs_m − Com_m − W_m − Cap_m − PB_m + X_m − rem_m.
   - Gap line ccx = −(CCx_RT − CCx_DA).
   - Awards, headroom and capability are unchanged (awards fall only on the active configuration).
2. **Everything else as revision 4**, including the implementation choices recorded with its gate result. Item 1
   (the supplier-class split) is unaffected.
3. **Gate: same thresholds** (median |rem_m|/Q_m ≤ 5% in each market).
   - **Decisive set:** 5 new days drawn with numpy default_rng(20261215).choice from the 162 sampled post-RTC days,
     excluding the 5 pilot and 5 revision-4 fresh days (pool 152), sorted, without replacement. They are drawn once
     at declaration and written to `pilot3_days.txt`.
   - The pilot and revision-4 fresh sets are reported but not decisive, since both have informed the design.
4. **If the gate passes:** full run on all 162 days. Rule 1 (revision 4 item 8) and the reporting in revision 4
   items 3 and 6, with ccx as an additional line.

**Revision 5 declared (2026-12-14).** Decisive gate days (default_rng(20261215), pool 152): 2026-03-09 2026-05-04 2026-05-05 2026-06-08 2026-09-07. Written to
`data/ercot_peak/disc60/pilot3_days.txt`.

**Revision 5 results (2026-12-14, `decomp_v5.py`, `agg_v5.py`).**

*Gate: PASSES on the decisive set.* Median |rem_DA|/Q_DA **0.002**, |rem_RT|/Q_RT **0.005** (03-09, 05-04, 05-05,
06-08, 09-07; every day ≤ 0.009). Report-only sets: pilot 0.001 / 0.007; revision-4 fresh 0.003 / 0.010 (09-18 was
0.128 under revision 4). The MW identity holds on all 162 days (max error < 1e-3 MW).

*Full sample (162 days, post-stratified, 95% day-cluster bootstrap CIs).* Gap +560 MW [526, 592]; curve gap
$1.03/MW-h [0.48, 1.59].

| Line | MW | 95% CI |
|---|---|---|
| Offer shift (gross, RT offers at p_DA − DA offers at p_DA) | +12,180 | [11,743, 12,869] |
| Supply-curve movement (RT offers at p_RT vs p_DA) | −3,740 | [−3,966, −3,521] |
| CC sibling exclusion | +367 | [339, 396] |
| Other-AS absorption | −1,696 | [−1,782, −1,633] |
| Commitment | −449 | [−572, −367] |
| Energy displacement | −4,961 | [−5,241, −4,733] |
| Capability limits (RT SCED capability; DA proxy) | −1,757 | [−1,991, −1,617] |
| Proxy awards | +626 | [554, 702] |
| Partial blocks | +24 | [16, 30] |
| Remainder | −34 | [−44, −28] |
| Memo: net offer shift / net movement | +10,146 / −3,402 | |

- **Rule 1 passes:** unexplained (|pb| + |rem|)/|gap| = 0.104, bootstrap upper 95% 0.119 (≤ 1/3).
- **Sensitivity without the DA capability proxy (revision 4 item 5): Rule 1 is INCONCLUSIVE** (0.466, upper 0.515).
  Only the capability, partial-block and remainder lines move (−272, +34, +238 MW). The passing result depends on the
  proxy assumption that a resource's DA Non-Spin is limited by its RT SCED capability. State this as a maintained
  assumption.
- Proportional dollars (revision 4 item 6) are computed in `agg_v5.py`. They are not informative for gross lines
  (e.g. shift +$22.5 against a $1.03 gap), so MW is the result.
- **Reading.** At the same price, RT carries ~12 GW more nominal cheap Non-Spin offers than DA. About 96% of that
  cannot be awarded. It is mostly capacity already dispatched for energy (−5.0 GW), the lower RT price (−3.7 GW),
  other AS (−1.7 GW) and SCED capability (−1.8 GW). What survives is the +560 MW gap that moves RT down the shared
  curve. By supplier (item 1) that is generation +1,086 and ESR +414, against DA AS-only offers −986.

## DA AS-only channel: institutional check (2026-12-14, read-only) and test declaration

**Institutional check: AS-only offers are virtual (financial) AS.**
- IMM, *2025 State of the Market Report for ERCOT* (Potomac Economics, June 2026), Appendix "Real-Time
  Co-Optimization", §B (p. A-4): "With the implementation of RTC, AS awards in the day-ahead market now function as
  financial positions, like energy awards. Since December 6, 2025, the day-ahead market has also allowed transactions
  in virtual AS, i.e., strictly financial positions that are not associated with any physical resources."
- ERCOT, "RTC+B Day-Ahead Market (DAM)" (Moreno, 2025-03-25), slide 6: AS-only offers "will not require a Resource
  link. AS qualifications will not be required for either Resource or QSE"; procured against the ASDCs; up to 5
  blocks; products include Online NSPIN; $0 to DAM SWCAP; "New Credit Exposure calculation".
- ERCOT, "RTC+B Settlement Overview" (Shanks, RTCBTF 2024-08-14), slide 19: Real-Time AS settlement adds a "New charge
  for AS Only Offers purchased in DAM" (Protocol §6.7.5). The formula slide is an image, so the exact charge formula is
  not quoted; read §6.7.5 before the paper states it.
- → Declared reading (c) of the plan applies: the −986 MW in R11 is **virtual DA supply**, not relabelling of a
  physical obligation.

**Prior coverage (priority risk), same IMM report, §B and Table A2.** The IMM reports DA−RT premia for energy and each AS
product over Dec 5, 2025 – Feb 2026. It attributes 57–75% of the premium (ex Reg-Down) to Dec 5, 2025 and Winter Storm
Fern (Jan 21–27, 2026), and states: "We expect this premium to diminish over the year and to be significantly lower in
the 2026 annual average." Our sample (Feb 1 – Dec 5, 2026) excludes both events and finds a persistent Non-Spin premium
(R1). The IMM also flags Non-Spin's 4-hour duration requirement for ESRs, enforced in RT-SCED after NPRR 1282 (main
text, p. 40–41): relevant to the capability line in R12. The 2026 SOM will report the 2026 annual premium; the
mechanism (R10–R12, this test) is what it is unlikely to cover.

**AS-only test (declared 2026-12-14, before running; `as_only.py`).**
- **Data.** The 162 sampled days through 2026-10-09: DAM AS-only Non-Spin awards (`60d_DAM_AS_Only_Awards`, AS Type
  NSP*, "Total Award", QSE Name, HE) and offers (`60d_DAM_AS_Only_Offers`); hourly DA and RT Non-Spin MCPC from the panel.
  Post-stratified weights and day-cluster bootstrap (2,000 draws, seed 20261214) as in R10–R12.
- **Statistics.**
  1. Mean hourly AS-only award MW; award-weighted mean DA − RT per MW (= virtual sellers' mean margin before fees);
     total margin $/day.
  2. Participation: QSEs with any award; HHI and top-3 share of award MW; share of award MW from QSEs with positive
     cumulative margin.
  3. Supply elasticity: per hour, AS-only offered MW priced ≤ p_DA vs awarded MW, and offered MW priced above p_DA
     within +$1 and +$5 of p_DA.
  4. Trends, daily OLS on day index (HAC, 7 lags), sampled days with post-stratified weights: AS-only award MW; the
     Non-Spin DA − RT spread.
- **Reading rule.**
  - **Virtual sellers earn the premium** if the award-weighted margin is > 0 and its 95% CI excludes 0.
  - **Limits to arbitrage** (persistent premium with capped virtual supply) if, in addition, the award-MW trend is not
    significantly positive (t < 2) **and** the spread trend is not significantly negative (t > −2).
  - **Transitional** (arbitrage entering, premium closing, consistent with the IMM's expectation) if award MW trends
    up (t ≥ 2) **and** the spread trends down (t ≤ −2).
  - Otherwise descriptive only.

### AS-only test: results (2026-12-14, `as_only.py`, run once as declared)

Check: the AS-only award file's MCPC equals the panel's DA Non-Spin MCPC in all 3,888 hours (max |diff| 0.000).

| Statistic | Value |
|---|---|
| Mean AS-only (virtual) Non-Spin award | **986 MW** [959, 1,013] |
| Award-weighted margin, DA − RT, before fees | **$0.582/MW-h** [0.165, 0.967] |
| Total virtual-seller margin | **$13,769/day** [3,966, 22,873] |
| Non-Spin spread, same days | $0.824 |
| QSEs with any award; HHI; top-3 share | 27; 909; 0.422 (QTOTL8 0.161, QFRACP 0.152, QTOTL5 0.109) |
| Award MW from QSEs with positive cumulative margin | 0.995 |
| Hourly AS-only offers priced ≤ p_DA vs awarded | 988 vs 986 MW |
| AS-only offers priced in (p_DA, p_DA + $1] / (p_DA, p_DA + $5] | 186 / 255 MW |
| Trend, award MW | +14.9 MW per 30 days (t 1.41) |
| Trend, Non-Spin spread | −$0.001 per 30 days (t −0.00) |

**Reading (declared rule): virtual sellers earn the premium (CI excludes 0) → LIMITS TO ARBITRAGE.** Virtual supply
doesn't grow significantly and the spread doesn't close. Virtual offers just above the clearing price are thin: 186 MW
within $1. Not tested (and not claimed): why supply is capped. Candidates: the RTC+B AS-only credit exposure
calculation, fees, or tail risk of RT scarcity (R9). The award-weighted margin ($0.58) is below the mean spread ($0.82),
so virtual sellers are awarded less in the highest-spread hours.

## Market-power check + offer-based QSE cut: implementation choices (2026-12-14, committed before running)

The specs ("Planned: market-power check", 12-09, and "Revision 3 additions") and both reading rules are unchanged.
Choices they left open, fixed here before any statistic is computed (`market_power.py`):
- **Sample.** The 162 sampled days through 2026-10-09, revision 2 weights.
- **O_DA(15), O_i(15).** DA blocks 1–5 on gen, ESR and load resources plus AS-only offers, by the offering QSE, plus that
  QSE's self-arranged MW (Q_DA contains them too). Inactive combined-cycle siblings are excluded as in revision 5
  (this is the "de-duplicated" of revision 3). HHI and top-3 use the same MW.
- **Regression.** Post-stratified WLS, month×hour cells absorbed, hub energy DA − RT as control, CR1 day-clustered SE.
  If 1{pivotal} has no within-cell variation it is "not identified", and the rule is not met.
- **On-curve spread dollars.** Revision 2 definitions: both markets pass the Test 2 tolerance; dollars = (DA − RT MCPC)
  × Q_DA. Signed, post-stratified.
- **Battery share of the positive gap.** Each positive ΔO_q is allocated over the QSE's classes pro rata to their
  positive ΔO. ΔO_q includes the QSE's DA AS-only offers.
- **Portfolio size.** Σ of daily max HSL in the DA resource data, one configuration per combined-cycle train, averaged
  over days.
- **Two RSI sensitivities, which cannot change the verdict.** (i) Raw offers, no combined-cycle exclusion. (ii) Deliverable
  offers: resource MW capped at max(Non-Spin award, min(HSL − energy award − other AS awards, RT Non-Spin capability)).
  Reason for (ii), stated in advance: R12 shows most nominal offers can't be awarded, so the declared RSI on nominal
  offers is biased toward "not pivotal". If (ii) meets the rule and the primary doesn't, the paper reports the primary
  verdict and says market power is **not excluded**.
- **Loader check.** Offers at p_DA must reproduce `decomp_v5` gross offers on every day, or the build fails.

### Market-power check + offer-based QSE cut: results (2026-12-14, `market_power.py report`, run once as committed in c00d7983)

162 days, 3,888 hours, none dropped. The loader reproduced `decomp_v5` gross offers on every day.

**Concentration** (DA Non-Spin offers ≤ $15): HHI mean **636** (5–95%: 423–1,046); top-3 share mean **0.356** (0.259–0.491).

| Offers used | RSI 5 / 50 / 95% | Pivotal hours | Pivotal share of on-curve $ | 1{pivotal} coef (t) | RSI coef (t) |
|---|---|---|---|---|---|
| **Primary** (CC siblings excluded) | 1.51 / 2.00 / 2.82 | **0** | 0 | not identified | −2.34 (−1.65) |
| Sensitivity: raw | 1.59 / 2.13 / 3.06 | 0 | 0 | not identified | −2.50 (−1.87) |
| Sensitivity: deliverable | 0.81 / 1.03 / 1.29 | 0.368 | 0.586 | +0.49 (0.81) | −3.94 (−0.63) |

**Declared verdict: rule not met → robustness section only.** Neither sensitivity meets it either.

**Offer-based QSE cut.**

| | p = $1 (primary) | p = $15 |
|---|---|---|
| Net / positive offer gap, MW | +11,974 / 13,298 | +12,567 / 14,742 |
| HHI; top-3; QSEs | 506; 0.308; 140 | 455; 0.302; 144 |
| Battery share of the positive gap | 0.687 | 0.600 |
| Top 3 (share; portfolio HSL; battery share) | QLUMN (0.147; 18.4 GW; 0.03), QHEI1 (0.102; 0.7 GW; 1.00), QSHEL2 (0.060; 0.4 GW; 1.00) | QLUMN (0.115), QCALP (0.095; 9.1 GW; 0), QHEI1 (0.091) |
| DA-pivotal hours of each top-3 QSE | 0 | 0 |

**Declared verdict: MIXED at both prices.** Not market power (top-3 < 50%, none pivotal). Not "option value / SOC risk":
HHI < 1,000 holds, but the battery share at $1 (0.687) is just under the 0.70 cutoff. The cutoff stands.

**Post-hoc diagnostics (not declared, `market_power_posthoc.py`; no effect on the verdicts).**
- Batteries offer up to their full charge-to-discharge swing, and some offer more than that. Capping every resource at
  HSL − min(LSL, 0) removes 573 MW in RT and 98 MW in DA at $1. Capped: battery share 0.676, HHI 527, top-3 0.318 (still mixed).
- Primary RSI minimum over all hours: 1.05, so "never pivotal" isn't a knife-edge at the median but is close in the
  tightest hour.
- Deliverable offers are only 1.17 × Q_DA at the median (5–95%: 1.01–1.43). QLUMN is pivotal in 35% of hours on that
  measure, the next QSE in 19%.
- The deliverable pivotal coefficient is +0.49 with 95% CI [−0.70, +1.68], against a mean spread of $0.82.

**How to word it.** No evidence that market power drives the premium: nominal offers are unconcentrated and nobody is
pivotal. This is **not** proof of absence. On deliverable MW, pivotal hours are common and the CI includes an effect as
large as the whole premium. The deliverable measure also overstates pivotality, because it treats DA energy and other-AS
awards as fixed. Neither regression is causal.
