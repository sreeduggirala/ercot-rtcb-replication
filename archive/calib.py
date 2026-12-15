"""Realized-scarcity correction and calibration (2026-12-08). Run from probes/ after bands.py inputs exist.

premium = DA - E[RT] = spread - (E[tail] - realized tail in sample). Two ways to put the tail in the same units:
  A (aggregate, additive):  spread - (E_scheme - E_sample), with E_sample = the aggregate model on a mild window
                            ("today only", Oct 2024-Dec 2025) as a stand-in for the post-RTC sample year.
  B (product, ratio):       spread - R_k * (E_scheme / E_sample - 1), R_k = product k's realized RT price mass at or above
                            $15 in the sample. Assumes each product's tail scales with the aggregate tail frequency.
Spread and R_k are drawn with the same 14-day moving blocks (they are negatively correlated by construction).
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

A = lambda x: np.where(x < 3000, 5000.0, 5000 * norm.sf((x - 3675) / 1524))
rng = np.random.default_rng(1)
B = 4000
TH = 15.0

# ---- aggregate-model E draws (same constructions as bands.py, kept short)
d = pd.read_pickle("data/ercot_peak/ordc/sced_X.pkl")
d = d[d.index < "2025-12-05"].copy()
d["mh"] = d.index.month * 100 + d.index.hour
H = d[(d.index >= "2015-01-01") & (d.index < "2024-10-01")]
T = d[d.index >= "2024-10-01"]
wm = lambda a, w: float((a * w).sum() / w.sum())
ref = T.groupby("mh").X.median()
v2 = {}
for yr, x in H.groupby(H.index.year):
    m = x.groupby("mh").X.median().reindex(x.mh).values
    r = ref.reindex(x.mh).values
    v2[yr] = (wm(A(x.X.values + r - m), x.w.values), wm(A(x.X.values * r / m), x.w.values))
v2 = pd.DataFrame(v2, index=["add", "mult"]).T
Tw = [x for _, x in T.groupby(T.index.to_period("W"))]
tw = np.array([((x.a * x.w).sum(), x.w.sum()) for x in Tw])
idx = rng.integers(0, len(tw), (B, len(tw)))
E_today = tw[idx, 0].sum(1) / tw[idx, 1].sum(1)
draws = {}
for kind in ("add", "mult"):
    for lab, s in (("all", v2[kind]), ("ex-2021", v2[kind].drop(2021))):
        a = s.values
        draws[f"V2 {kind} {lab}"] = a[rng.integers(0, len(a), (B, len(a)))].mean(1)
Hy = [x for _, x in H.groupby(H.index.year)]
for thr in (6000, 7000, 8000):
    hv = np.array([((x.w * (x.X < thr)).sum(), (x.a * x.w * (x.X < thr)).sum()) for x in Hy])
    tv = np.array([((x.w * (x.X < thr)).sum(), x.w.sum(), (x.a * x.w * (x.X >= thr)).sum()) for x in Tw])
    out = np.empty(B)
    for b in range(B):
        h = hv[rng.integers(0, len(hv), len(hv))].sum(0)
        t = tv[idx[b]].sum(0)  # same week draw as E_today, so the ratio is coherent
        out[b] = t[0] / t[1] * (h[1] / h[0]) + t[2] / t[1]
    draws[f"V1 thr{thr // 1000}k"] = out

# ---- realized product tails and spreads, daily
r = pd.read_pickle("data/ercot_peak/rtcb_q/rt15_mcpc.pkl")
r["d"] = pd.to_datetime(r["Delivery Date"])
r = r[r.d >= "2026-02-01"]
r["p"] = r.MCPC.astype(float)
r["tail"] = r.p * (r.p >= TH)
R = r.pivot_table(index="d", columns="AS Type", values="tail", aggfunc="mean")
J = pd.read_csv("data/ercot_peak/rtcb_as_panel.csv", parse_dates=["d"])
J = J[J.d >= "2026-02-01"]
K = ["REGUP", "REGDN", "RRS", "ECRS", "NSPIN"]
S = pd.DataFrame({k: (J[k + "_D"] - J[k + "_R"]).groupby(J.d).mean() for k in K})
R = R.reindex(S.index)[K]
print("days", len(S), "| realized tail mass (RT price >= $15), $/MW-h:", R.mean().round(3).to_dict())
print("aggregate model, mild window (E_today) p5/p50/p95:", np.percentile(E_today, [5, 50, 95]).round(3))
print("calibration ratio realized/E_today(median):", (R.mean() / np.median(E_today)).round(1).to_dict())

n, L = len(S), 14
nb = int(np.ceil(n / L))
blk = [np.concatenate([np.arange(i, i + L) for i in rng.integers(0, n - L + 1, nb)])[:n] for _ in range(B)]
Sv, Rv = S.values, R.values
Sb = np.array([Sv[i].mean(0) for i in blk])
Rb = np.array([Rv[i].mean(0) for i in blk])

rows = {}
for e, ev in draws.items():
    ratio = ev / E_today
    for j, k in enumerate(K):
        pa = Sb[:, j] - (ev - E_today)
        pb = Sb[:, j] - Rb[:, j] * (ratio - 1)
        rows[(e, k)] = ((pa > 0).mean(), np.median(pa), (pb > 0).mean(), np.median(pb))
P = pd.DataFrame(rows, index=["A P>0", "A med", "B P>0", "B med"]).T
print("\nmedian E_scheme/E_today:", {e: round(float(np.median(v / E_today)), 2) for e, v in draws.items()})
for col in ["A P>0", "B P>0", "B med"]:
    print(f"\n{col}")
    print(P[col].unstack(1)[K].round(2).to_string())
