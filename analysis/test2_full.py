"""Test 2, full sample (protocols/ANALYSIS_LOG.md, declared 2026-12-14): does RT Non-Spin sit on the rebuilt curve at the RT cleared
quantity on every pulled post-RTC day? Same definitions as pilot_rt_curve.py (RT) and pilot_da.py (Q_DA), on the slim
parquet files. Run from the repository root."""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, "analysis")
from asdc_rebuild import asdc, plan

D = "data/disc60/"
num = lambda s: pd.to_numeric(s, errors="coerce")
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
W0, W1 = pd.Timestamp("2026-02-01"), pd.Timestamp("2026-10-09")
P = J[(J.d >= W0) & (J.d <= W1)]
Aday = P.groupby("d").NSPIN_R.max() >= 15
PILOT = set(open("reference/pilot_days.txt").read().split())
_C = {}


def C(m, h):
    if (m, h) not in _C:
        Q, Pr = asdc(plan(m, h))["NSPIN"]
        _C[(m, h)] = (np.asarray(Q, float), np.asarray(Pr, float))
    return _C[(m, h)]


def dem(c, q):
    Qd, Pd = c
    i = np.searchsorted(Qd, q, side="left")
    return np.where(i < len(Pd), Pd[np.minimum(i, len(Pd) - 1)], 0.0)


def rt(op):
    d = D + op + "/sced/"
    parts = []
    for n in ("60d_SCED_Gen_Resource_Data", "60d_ESR_Data_in_SCED", "60d_Load_Resource_Data_in_SCED"):
        x = pd.read_parquet(d + n + ".parquet", columns=["SCED Time Stamp", "AS Awards NSPIN"])
        parts.append(num(x["AS Awards NSPIN"]).fillna(0).groupby(x["SCED Time Stamp"]).sum())
    Q = pd.concat(parts).groupby(level=0).sum()
    S = pd.read_parquet(d + "60d_SCED_QSE_Self_Arranged_AS.parquet")
    sa = S[["NSPIN", "NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(S["SCED Time Stamp"]).sum()
    X = pd.DataFrame({"aw": Q}).join(sa.rename("sa"), how="left").fillna(0)
    X["q"] = X.aw + X.sa
    t = pd.to_datetime(X.index, format="%m/%d/%Y %H:%M:%S")
    X["h"] = t.hour + 1
    m = pd.Timestamp(op).month
    X["cq"] = [float(dem(C(m, h), q)) for h, q in zip(X.h, X.q)]
    return X.groupby("h").agg(q_rt=("q", "mean"), curve_rt=("cq", "mean"), runs=("q", "size"))


def da(op):
    d = D + op + "/dam/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    aw = []
    for n in ("60d_DAM_Gen_Resource_Data", "60d_DAM_ESR_Data", "60d_DAM_Load_Resource_Data"):
        x = rd(n)
        aw.append(num(x["NonSpin Awarded"]).fillna(0).groupby(x["Hour Ending"]).sum())
    AW = rd("60d_DAM_AS_Only_Awards")
    AW = AW[AW["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    aw.append(num(AW["Total Award"]).fillna(0).groupby(AW["Hour Ending"]).sum())
    SA = rd("60d_DAM_QSE_Self_Arranged_AS")
    aw.append(SA[["Total Self-Arranged AS NonSpin", "Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(SA["Hour Ending"]).sum())
    q = pd.concat(aw, axis=1).fillna(0).sum(axis=1)
    q.index = q.index.astype(int)
    m = pd.Timestamp(op).month
    return pd.DataFrame({"q_da": q, "curve_da": [float(dem(C(m, h), v)) for h, v in zip(q.index, q.values)]})


rows, missing = [], []
for day in sorted(Aday.index):
    op = day.strftime("%Y-%m-%d")
    if not (os.path.exists(D + op + "/sced/_DONE") and os.path.exists(D + op + "/dam/_DONE")):
        continue
    try:
        H = rt(op).join(da(op), how="left")
    except Exception as e:
        missing.append((op, repr(e)[:120]))
        continue
    pj = P[P.d == day].set_index("h")
    H["rt"], H["da"] = pj.NSPIN_R, pj.NSPIN_D
    H["op"], H["A"] = op, bool(Aday[day])
    rows.append(H.reset_index())
T = pd.concat(rows)
T["ok"] = (T.curve_rt - T.rt).abs() <= np.maximum(0.25, 0.2 * T.rt)
T["m"] = pd.to_datetime(T.op).dt.month

# Rev 2 post-stratification weights (per day; hours within a day equally weighted)
nonA_pop = (~Aday).groupby(Aday.index.month).sum()
days = T.groupby("op").agg(A=("A", "first"), m=("m", "first"))
nonA_s = days[~days.A].groupby("m").size()
NA, N = int(Aday.sum()), len(Aday)
days["w"] = np.where(days.A, (NA / N) / max(days.A.sum(), 1),
                     ((N - NA) / N) * days.m.map(nonA_pop / (N - NA)) / days.m.map(nonA_s))
T["w"] = T.op.map(days.w) / T.groupby("op").h.transform("size")
wm = lambda s, w: float(np.average(s, weights=w))

share = wm(T.ok, T.w)
np_ = T[~T.op.isin(PILOT)]
share_np = wm(np_.ok, np_.w)
print(f"days used {T.op.nunique()} (A {days.A.sum()}, non-A {(~days.A).sum()}), hours {len(T)}; failed/missing: {missing or 'none'}")
print(f"on-curve share, post-stratified: {share:.3f} | excluding pilot days: {share_np:.3f} | unweighted: {T.ok.mean():.3f}")
print("RULE (both >= 0.80):", "HOLDS" if share >= .8 and share_np >= .8 else "DOES NOT HOLD")
print(f"median |curve(Q_RT) - RT| = {(T.curve_rt - T.rt).abs().median():.3f}")
print("by stratum:", T.groupby("A").ok.mean().round(3).to_dict())
print("by month:", T.groupby("m").ok.mean().round(3).to_dict())
print("miss rate by RT price tercile:", T.groupby(pd.qcut(T.rt, 3, duplicates="drop"), observed=True).ok.apply(lambda s: round(1 - s.mean(), 3)).to_dict())
T["gap"] = T.q_rt - T.q_da
T["cspread"] = T.curve_da - T.curve_rt
T["spread"] = T.da - T.rt
g = T.dropna(subset=["gap", "cspread", "spread"])
print(f"Q_RT - Q_DA: post-strat mean {wm(g.gap, g.w):+.0f} MW, median {g.gap.median():+.0f}, share > 0 {wm(g.gap > 0, g.w):.3f}")
print(f"curve-implied spread mean {wm(g.cspread, g.w):.2f} vs actual DA-RT {wm(g.spread, g.w):.2f}; hourly corr {g.cspread.corr(g.spread):.3f} (n {len(g)})")
print(f"corr excluding pilot days {g[~g.op.isin(PILOT)].cspread.corr(g[~g.op.isin(PILOT)].spread):.3f}; corr by stratum",
      {k: round(v.cspread.corr(v.spread), 3) for k, v in g.groupby("A")})
T.to_csv(D + "test2_full.csv", index=False)
