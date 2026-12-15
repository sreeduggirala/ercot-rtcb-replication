"""(1) Payout concentration per product; (2) Non-Spin tail split: floor-priced vs above-floor intervals, against the
posted requirement vs tightness proxies. Post-Feb 2026. Run from the repository root.

Payout definition matches missing_tail.py: hourly, hours with RT >= $15, RT minus the normal-hour mean, clipped at 0.
Requirement = 2026 posted NSRS month x HE table (report 13036, "ERCOT AS Quantities 2026 Effective 09012026.xlsx",
copied to data/as_quantities_2026.xlsx). Tightness proxies (headroom is not available yet):
ERCOT load (EIA-930 actual) and the RT hub energy price.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(2)
K = ["REGUP", "REGDN", "RRS", "ECRS", "NSPIN"]
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
J = J[J.d >= "2026-02-01"].reset_index(drop=True)

# ---------------- (1) concentration
print("(1) payout concentration (hourly, post-Feb)")
days = J.d.values
ud = np.unique(days)
rows = {}
for k in K:
    D, R = J[k + "_D"], J[k + "_R"]
    sc = R >= 15
    base = R[~sc].mean()
    pay_h = (R - base).clip(lower=0) * sc
    n = len(J)
    tot = pay_h.sum()
    srt = np.sort(pay_h.values)[::-1]
    pd_day = pay_h.groupby(J.d).sum().sort_values(ascending=False)
    # day-block bootstrap of payout and spread/payout jointly
    g = pd.DataFrame({"pay": pay_h, "spr": D - R, "d": J.d}).groupby("d").agg(["sum", "count"])
    ps, ss, cs = g[("pay", "sum")].values, g[("spr", "sum")].values, g[("pay", "count")].values
    bp, br = [], []
    for _ in range(4000):
        i = rng.integers(0, len(ps), len(ps))
        p = ps[i].sum() / cs[i].sum()
        s = ss[i].sum() / cs[i].sum()
        bp.append(p)
        br.append(s / p if p > 0 else np.nan)
    bp, br = np.array(bp), np.array(br)
    rows[k] = {
        "payout": tot / n, "pay_hours": int(sc.sum()), "pay_days": int((pd_day > 0).sum()),
        "top5h": srt[:5].sum() / tot, "top20h": srt[:20].sum() / tot, "top3d": pd_day.iloc[:3].sum() / tot,
        "payout p5": np.percentile(bp, 5), "payout p95": np.percentile(bp, 95),
        "spread/payout": (D - R).mean() / (tot / n),
        "ratio p5": np.nanpercentile(br, 5), "ratio p95": np.nanpercentile(br, 95),
    }
print(pd.DataFrame(rows).T.round(3).to_string())

# ---------------- (2) Non-Spin floor vs above-floor
r = pd.read_pickle("data/rt15_mcpc.pkl")
r = r[r["AS Type"] == "NSPIN"].copy()
r["d"] = pd.to_datetime(r["Delivery Date"])
r = r[r.d >= "2026-02-01"]
r["h"] = r["Delivery Hour"].astype(int)
r["p"] = r.MCPC.astype(float)
r["floor"] = ((r.p > 14.99) & (r.p < 15.01)).astype(float)
r["above"] = (r.p >= 15.01).astype(float)
q = pd.read_excel("data/as_quantities_2026.xlsx", sheet_name="2026 NSRS", header=1)
q = q[pd.to_numeric(q.HE, errors="coerce").notna()].set_index("HE")
q.columns = range(1, 13)
req = q.stack().rename("req").reset_index()
req.columns = ["h", "m", "req"]
req["h"] = req.h.astype(int)
req["req"] = req.req.astype(float)
r["m"] = r.d.dt.month
r = r.merge(req, on=["m", "h"], how="left")
e = pd.concat([pd.read_csv(f, header=None, names=["d", "h", "f", "a"]) for f in ["data/eia/e_2026_Jan_Jun.csv", "data/eia/e_2026_Jul_Dec.csv"]])
e["d"] = pd.to_datetime(e.d, errors="coerce")
e["h"] = pd.to_numeric(e.h, errors="coerce")
e["load"] = pd.to_numeric(e.a, errors="coerce")
r = r.merge(e[["d", "h", "load"]].dropna(), on=["d", "h"], how="left")
r = r.merge(J[["d", "h", "E_R"]], on=["d", "h"], how="left")
print(f"\n(2) Non-Spin 15-min intervals {len(r)}; floor share {r.floor.mean():.4f}, above-floor share {r.above.mean():.4f}; "
      f"req joined {r.req.notna().mean():.3f}, load {r.load.notna().mean():.3f}, energy px {r.E_R.notna().mean():.3f}")
print("payout mass $/MW-h: floor", round((r.p * r.floor).mean(), 3), " above-floor", round((r.p * r.above).mean(), 3))
mo = r.groupby("m").agg(floor=("floor", "mean"), above=("above", "mean"), req=("req", "mean"))
print("by month (share of intervals):")
print(mo.round(4).T.to_string())
r["req_q"] = pd.qcut(r.req, 5, labels=False)
r["E_q"] = pd.qcut(r.E_R.rank(method="first"), 5, labels=False)
print("floor / above-floor share by requirement quintile (mean req MW):")
print(r.groupby("req_q").agg(req=("req", "mean"), floor=("floor", "mean"), above=("above", "mean")).round(4).to_string())
print("floor / above-floor share by RT energy-price quintile (mean $/MWh):")
print(r.groupby("E_q").agg(E=("E_R", "mean"), floor=("floor", "mean"), above=("above", "mean")).round(4).to_string())

x = r.dropna(subset=["req", "load", "E_R"]).copy()
x["req_gw"] = x.req / 1000
x["load_gw"] = x.load / 1000
x["lnE"] = np.log(x.E_R.clip(lower=1))
X = np.c_[np.ones(len(x)), x.req_gw, x.load_gw, x.lnE]
names = ["const", "req (GW)", "load (GW)", "ln RT energy px"]
cl = x.d.values


def ols_cl(y):
    XI = np.linalg.inv(X.T @ X)
    b = XI @ X.T @ y
    u = y - X @ b
    S = np.zeros((X.shape[1], X.shape[1]))
    for dd in np.unique(cl):
        m = cl == dd
        s = X[m].T @ u[m]
        S += np.outer(s, s)
    return b, b / np.sqrt(np.diag(XI @ S @ XI))


print("\nLPM, day-clustered t (coefficients per GW / per log-$):")
for lab, y in (("floor", x.floor.values), ("above-floor", x.above.values),
               ("floor $", (x.p * x.floor).values), ("above-floor $", (x.p * x.above).values)):
    b, t = ols_cl(y)
    print(f"  {lab:14s} " + "  ".join(f"{n} {bb:+.4f} (t {tt:+.1f})" for n, bb, tt in zip(names[1:], b[1:], t[1:])))

# robustness: month + hour fixed effects (requirement varies by month x HE, so it stays identified)
FE = pd.get_dummies(x.m.astype(str) + "_m", drop_first=True).join(pd.get_dummies(x.h.astype(str) + "_h", drop_first=True))
X = np.c_[np.ones(len(x)), x.req_gw, x.load_gw, x.lnE, FE.values.astype(float)]
print("\nLPM with month + hour FE, day-clustered t:")
for lab, y in (("floor", x.floor.values), ("above-floor", x.above.values),
               ("floor $", (x.p * x.floor).values), ("above-floor $", (x.p * x.above).values)):
    b, t = ols_cl(y)
    print(f"  {lab:14s} " + "  ".join(f"{n} {bb:+.4f} (t {tt:+.1f})" for n, bb, tt in zip(names[1:], b[1:4], t[1:4])))
