# Superseded scripts

Kept unchanged for the audit trail in [`protocols/ANALYSIS_LOG.md`](../protocols/ANALYSIS_LOG.md). `scripts/reproduce.py` does not run them. They use the original research layout (`data/ercot_peak/...`, `oems_probes/rtcb_premium/...`) and some need inputs that are not part of this study, so they will not run here as they are.

| Scripts | What they did | Status |
|---|---|---|
| `convert.py`, `counterfactual.py`, `reweight.py`, `bands.py`, `calib.py`, `missing_tail.py`, `hist_adders.py` | Expected scarcity price from ORDC-era reserves; the first missing-tail tests | Replaced by the energy pass-through and hub history (R8, R9) |
| `nspin_quantity.py`, `nspin_stacks.py` | First look at cleared quantities and offer stacks (28 and 8 days) | Replaced by the full-sample tests (R10 to R12) |
| `pilot_rt_curve.py`, `pilot_da.py`, `pilot_da_1b.py`, `pilot_da_diag.py`, `qse_coverage.py` | Five-day pilots. Tests 1 and 1b (re-clearing day-ahead from its own offers) **failed** their rules | Test 2 extended to the full sample in `analysis/test2_full.py` |
| `decomp.py` | Revision 2 Shapley decomposition pilot; day-ahead remainder gate **failed** | Replaced |
| `decomp_v4.py` | Revision 4; gate **failed** on fresh days because combined-cycle configurations were counted twice | Replaced by `analysis/decomp_v5.py` |
| `disc60_daylist.py`, `disc60_daylist_ext.py` | Drew the sampled days before any disclosure was downloaded | Output frozen in `reference/daylist.csv` |
| `disc60_pull.py` | Original disclosure download | Replaced by `scripts/fetch_ercot.py` |
