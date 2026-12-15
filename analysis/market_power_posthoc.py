"""POST-HOC diagnostics for market_power.py (not declared; cannot change its verdicts). Run from the repository root.
1. QSE offer cut with each resource's cheap offers capped at physical swing (daily max HSL - min(LSL, 0)), both markets.
2. Who is pivotal when offers are restricted to deliverable MW; 95% CI of the pivotal coefficient."""
import pandas as pd, numpy as np, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "analysis")
from market_power import da_side, rt_side, wls_fe, num, D, OUT, REF

H = pd.read_csv(D + "market_power_hourly.csv")
w = H.groupby("op").w.first()


def swing(op):
    d, p = D + op + "/sced/", []
    for n, hi, lo in (("60d_SCED_Gen_Resource_Data", "HSL", None), ("60d_ESR_Data_in_SCED", "HSL", "LSL"),
                      ("60d_Load_Resource_Data_in_SCED", "Max Power Consumption", None)):
        x = pd.read_parquet(d + n + ".parquet", columns=["Resource Name", hi] + ([lo] if lo else []))
        g = num(x[hi]).groupby(x["Resource Name"]).max()
        if lo:
            g = g - num(x[lo]).groupby(x["Resource Name"]).min().clip(upper=0)
        p.append(g)
    return pd.concat(p).groupby(level=0).max()


rows, ex = [], []
for op in w.index:
    X, sa, port, qmap, _, pda, _ = da_side(op)
    Y, hr, _ = rt_side(op, pda)
    c = swing(op)
    X, Y = X.reset_index(), Y.reset_index()
    cx, cy = X.r.map(c).fillna(np.inf).values, Y.r.map(c).fillna(np.inf).values
    Y["h"], Y["qse"] = Y.t.map(hr), Y.r.map(qmap).fillna("?unmapped")
    n = Y.h.map(hr.value_counts()).values
    ex.append(dict(op=op, **{f"da{k}": np.maximum(0, X[k] - cx).sum() / 24 for k in REF}, **{f"rt{k}": (np.maximum(0, Y[k] - cy) / n).sum() / 24 for k in REF}))
    for k in REF:
        X["da" + k], Y["rt" + k] = np.minimum(X[k], cx), np.minimum(Y[k], cy) / n
    g = ["h", "qse", "cls"]
    rows.append(X.groupby(g)[["da1", "da15"]].sum().join(Y.groupby(g)[["rt1", "rt15"]].sum(), how="outer").fillna(0).reset_index().assign(op=op))
G = pd.concat(rows)
G["w"] = G.op.map(w) / 24 / w.sum()
E = pd.DataFrame(ex).set_index("op")
print("MW of cheap offers above physical swing (post-strat mean):", {k: round(np.average(E[k], weights=w.reindex(E.index))) for k in E})
for p in ("1", "15"):
    G["d"] = G["rt" + p] - G["da" + p]
    dq = G.groupby(["op", "h", "qse"]).d.transform("sum")
    pos = G.d.clip(lower=0)
    sp = pos.groupby([G.op, G.h, G.qse]).transform("sum")
    G["a"] = np.where(dq > 0, dq * pos / sp.where(sp > 0, 1), 0) * G.w
    sh = G.groupby("qse").a.sum().sort_values(ascending=False)
    T = sh.sum()
    sh = sh / T
    print(f"capped, p=${p}: net gap {(G.d * G.w).sum():+.0f}, positive {T:.0f} MW; HHI {1e4 * (sh ** 2).sum():.0f}; top-3 {sh.head(3).sum():.3f} "
          f"{sh.head(3).round(3).to_dict()}; battery share {G[G.cls == 'esr'].a.sum() / T:.3f}")

S = pd.concat([pd.read_parquet(OUT + f"{op}_rsi.parquet") for op in w.index])
S["o"] = S.net15 + S.sa
tot = S.groupby(["op", "h"]).o.transform("sum")
S["r"] = (tot - S.o) / S.Q_DA
S["w"] = S.op.map(w) / 24 / w.sum()
print("deliverable offers / Q_DA quantiles:", (tot / S.Q_DA).groupby([S.op, S.h]).first().quantile([.05, .25, .5, .75, .95]).round(2).tolist())
print("QSE pivotal frequency (deliverable):", ((S.r < 1) * S.w).groupby(S.qse).sum().nlargest(5).round(3).to_dict())
cell = (pd.to_datetime(H.op).dt.month * 100 + H.h).values
b, se = wls_fe(H.spread.values, np.c_[(H.rsi_net < 1).astype(float), H.E], cell, H.w.values, H.op.values)
print(f"deliverable 1{{pivotal}}: {b[0]:+.2f} 95% CI [{b[0] - 1.96 * se[0]:+.2f}, {b[0] + 1.96 * se[0]:+.2f}]; mean spread {np.average(H.spread, weights=H.w):.2f}")
on = H.on.fillna(False).astype(bool)
print(f"on-curve (both markets) share of hours {np.average(on, weights=H.w):.3f}; primary RSI min {H.rsi.min():.2f}")
