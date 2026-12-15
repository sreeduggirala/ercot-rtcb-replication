"""Uncertainty bands for E[RT scarcity] (today's AORDC on reweighted ORDC-era reserves) vs the post-Feb DA-RT spread.

Bootstrap units:
- V2 (re-centre each shock-year on today's month-hour median): resample the 2015-2024 shock-years with replacement.
- V1 (frequency x severity): resample history by year and the final ORDC period ("today") by week.
- Spread: moving-block bootstrap of daily mean spreads (14-day blocks), plus the HAC CI.
Premium draw = spread draw - E draw (independent). Subtracting the full E is conservative: the post-RTC sample already
contains some realized scarcity, so only the excess of E over that should be subtracted.
Run from probes/: python oems_probes/rtcb_premium/bands.py
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

A = lambda x: np.where(x < 3000, 5000.0, 5000 * norm.sf((x - 3675) / 1524))
rng = np.random.default_rng(0)
B = 4000
d = pd.read_pickle("data/ercot_peak/ordc/sced_X.pkl")
d = d[d.index < "2025-12-05"].copy()
d["mh"] = d.index.month * 100 + d.index.hour
H = d[(d.index >= "2015-01-01") & (d.index < "2024-10-01")]
T = d[d.index >= "2024-10-01"]
wm = lambda a, w: float((a * w).sum() / w.sum())

# ---- V2 per shock-year values
ref = T.groupby("mh").X.median()
v2 = {}
for yr, x in H.groupby(H.index.year):
    m = x.groupby("mh").X.median().reindex(x.mh).values
    r = ref.reindex(x.mh).values
    w = x.w.values
    v2[yr] = (wm(A(x.X.values + r - m), w), wm(A(x.X.values * r / m), w))
v2 = pd.DataFrame(v2, index=["add", "mult"]).T
draws = {}
for kind in ("add", "mult"):
    for lab, s in (("all", v2[kind]), ("ex-2021", v2[kind].drop(2021))):
        a = s.values
        draws[f"V2 {kind} {lab}"] = a[rng.integers(0, len(a), (B, len(a)))].mean(1)

# ---- V1 frequency x severity, year-block (history) x week-block (today)
Hy = {y: x for y, x in H.groupby(H.index.year)}
Tw = [x for _, x in T.groupby(T.index.to_period("W"))]
for thr in (6000, 7000, 8000):
    hy = {y: ((x.w * (x.X < thr)).sum(), x.w.sum(), (x.a * x.w * (x.X < thr)).sum()) for y, x in Hy.items()}
    tw = np.array([((x.w * (x.X < thr)).sum(), x.w.sum(), (x.a * x.w * (x.X >= thr)).sum()) for x in Tw])
    hv = np.array(list(hy.values()))
    out = np.empty(B)
    for b in range(B):
        h = hv[rng.integers(0, len(hv), len(hv))].sum(0)
        t = tw[rng.integers(0, len(tw), len(tw))].sum(0)
        f_t = t[0] / t[1]
        sev = h[2] / h[0] if h[0] > 0 else 0.0
        out[b] = f_t * sev + t[2] / t[1]
    draws[f"V1 thr{thr // 1000}k"] = out

# ---- today-only block bootstrap (no reweighting)
tw = np.array([((x.a * x.w).sum(), x.w.sum()) for x in Tw])
draws["today only"] = np.array([(lambda i: tw[i, 0].sum() / tw[i, 1].sum())(rng.integers(0, len(tw), len(tw))) for _ in range(B)])

E = pd.DataFrame({k: np.percentile(v, [5, 50, 95]) for k, v in draws.items()}, index=["p5", "p50", "p95"]).T
print("E[RT scarcity] $/MW-h, bootstrap p5/p50/p95")
print(E.round(3).to_string())
print("V2 per shock-year (add, mult):")
print(v2.round(3).T.to_string())

# ---- spreads
J = pd.read_csv("data/ercot_peak/rtcb_as_panel.csv", parse_dates=["d"])
J = J[J.d >= "2026-02-01"]
K = ["REGUP", "RRS", "ECRS", "NSPIN"]
S = {}
for k in K:
    s = (J[k + "_D"] - J[k + "_R"]).groupby(J.d).mean().values
    n = len(s)
    u = s - s.mean()
    v = u @ u / n
    for l in range(1, 15):
        v += 2 * (1 - l / 15) * (u[l:] @ u[:-l]) / n
    se = np.sqrt(v / n)
    L = 14
    nb = int(np.ceil(n / L))
    bs = np.array([np.concatenate([s[i:i + L] for i in rng.integers(0, n - L + 1, nb)])[:n].mean() for _ in range(B)])
    S[k] = bs
    print(f"{k:6s} spread {s.mean():.3f}  HAC 95% [{s.mean() - 1.96 * se:.3f}, {s.mean() + 1.96 * se:.3f}]  "
          f"block-bs 90% [{np.percentile(bs, 5):.3f}, {np.percentile(bs, 95):.3f}]  days {n}")

# ---- premium = spread - E
rows = {}
for k in K:
    for e, ev in draws.items():
        p = S[k] - rng.permutation(ev)
        rows[(k, e)] = (np.percentile(p, 5), np.median(p), (p > 0).mean())
P = pd.DataFrame(rows, index=["p5", "p50", "P(>0)"]).T
print("\nPremium = spread - E[RT scarcity]: p5, median, P(>0)")
print(P.round(3).unstack(0).swaplevel(axis=1).sort_index(axis=1).to_string())
