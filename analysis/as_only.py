"""DA AS-only (virtual) Non-Spin channel, protocols/ANALYSIS_LOG.md "AS-only test" (declared 2026-12-14). Run from the repository root.
Sampled post-RTC days through 2026-10-09; post-stratified as revision 2 item 4; day-cluster bootstrap within strata."""
import pandas as pd, numpy as np

D = "data/disc60/"
W0, W1 = "2026-02-01", "2026-10-09"
num = lambda s: pd.to_numeric(s, errors="coerce")
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
P = J[(J.d >= W0) & (J.d <= W1)].copy()
P["op"] = P.d.dt.strftime("%Y-%m-%d")
Aday = P.groupby("op").NSPIN_R.max() >= 15
NA, N = int(Aday.sum()), len(Aday)
nonA_pop = (~Aday).groupby(pd.to_datetime(Aday.index).month).sum()
days_list = sorted(pd.read_csv(D + "test2_full.csv").op.unique())

aw_rows, of_rows = [], []
for op in days_list:
    a = pd.read_parquet(D + f"{op}/dam/60d_DAM_AS_Only_Awards.parquet")
    a = a[a["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    aw_rows.append(pd.DataFrame({"op": op, "h": a["Hour Ending"].astype(int).values, "qse": a["QSE Name"].values,
                                 "aw": num(a["Total Award"]).fillna(0).values, "mcpc_file": num(a.MCPC).values}))
    o = pd.read_parquet(D + f"{op}/dam/60d_DAM_AS_Only_Offers.parquet")
    o = o[o["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    for i in range(1, 6):
        of_rows.append(pd.DataFrame({"op": op, "h": o["Hour Ending"].astype(int).values, "qse": o["QSE Name"].values,
                                     "p": num(o[f"AS Only Offer Price{i}"]).values, "q": num(o[f"AS Only Offer MW{i}"]).values}))
A = pd.concat(aw_rows)
O = pd.concat(of_rows).dropna()
O = O[O.q > 0]
px = P.set_index(["op", "h"])[["NSPIN_D", "NSPIN_R"]]

# hourly frame for every sampled day-hour (hours with no AS-only award count as 0 MW)
H = px.loc[px.index.get_level_values(0).isin(days_list)].copy()
H["aw"] = A.groupby(["op", "h"]).aw.sum().reindex(H.index).fillna(0)
H["spread"] = H.NSPIN_D - H.NSPIN_R
H["margin"] = H.aw * H.spread
Om = O.join(px, on=["op", "h"])
for lab, cond in (("off_le", Om.p <= Om.NSPIN_D + 1e-9), ("off_p1", (Om.p > Om.NSPIN_D + 1e-9) & (Om.p <= Om.NSPIN_D + 1)),
                  ("off_p5", (Om.p > Om.NSPIN_D + 1e-9) & (Om.p <= Om.NSPIN_D + 5))):
    H[lab] = Om[cond].groupby(["op", "h"]).q.sum().reindex(H.index).fillna(0)
H = H.reset_index()
mc = A.groupby(["op", "h"]).mcpc_file.median()
chk = (mc - px.NSPIN_D.reindex(mc.index)).abs()
print(f"check: AS-only file MCPC vs panel DA MCPC, max |diff| {chk.max():.3f} over {chk.notna().sum()} hours")

days = pd.DataFrame(index=days_list)
days["A"] = days.index.map(Aday).astype(bool)
days["m"] = pd.to_datetime(days.index).month
nonA_s = days[~days.A].groupby("m").size()
days["w"] = np.where(days.A, (NA / N) / days.A.sum(), ((N - NA) / N) * days.m.map(nonA_pop / (N - NA)) / days.m.map(nonA_s))
Dd = H.groupby("op").agg(aw=("aw", "mean"), margin=("margin", "sum"), spread=("spread", "mean"), awsum=("aw", "sum"),
                         off_le=("off_le", "mean"), off_p1=("off_p1", "mean"), off_p5=("off_p5", "mean"))


def est(ix):
    w = days.w.reindex(ix).values
    d = Dd.reindex(ix)
    return dict(aw=np.average(d.aw, weights=w), margin_per_mw=(w * d.margin).sum() / (w * d.awsum).sum(),
                margin_day=np.average(d.margin, weights=w), off_le=np.average(d.off_le, weights=w),
                off_p1=np.average(d.off_p1, weights=w), off_p5=np.average(d.off_p5, weights=w), spread=np.average(d.spread, weights=w))


base = est(days.index)
rng = np.random.default_rng(20261214)
Aix, Nix = days.index[days.A], days.index[~days.A]
B = pd.DataFrame([est(np.r_[rng.choice(Aix, len(Aix)), rng.choice(Nix, len(Nix))]) for _ in range(2000)])
ci = lambda k: f"[{B[k].quantile(.025):.3f}, {B[k].quantile(.975):.3f}]"
print(f"days {len(days)} (A {days.A.sum()}), hours {len(H)}")
print(f"1. mean AS-only Non-Spin award {base['aw']:.0f} MW {ci('aw')}; award-weighted margin DA-RT ${base['margin_per_mw']:.3f}/MW-h "
      f"{ci('margin_per_mw')}; total margin ${base['margin_day']:,.0f}/day {ci('margin_day')}; (Non-Spin spread {base['spread']:.3f})")

# 2. participation
A["w"] = A.op.map(days.w)
q = A.groupby("qse").apply(lambda g: (g.aw * g.w).sum())
sh = (q / q.sum()).sort_values(ascending=False)
Ad = A.join(px, on=["op", "h"])
Ad["m$"] = Ad.aw * (Ad.NSPIN_D - Ad.NSPIN_R) * Ad.w
cum = Ad.groupby("qse")["m$"].sum()
pos_share = q[cum.reindex(q.index) > 0].sum() / q.sum()
print(f"2. QSEs with any award {int((q > 0).sum())}; HHI {10000 * (sh ** 2).sum():.0f}; top-3 share {sh.head(3).sum():.3f} "
      f"({sh.head(3).round(3).to_dict()}); award MW share from QSEs with positive cumulative margin {pos_share:.3f}")

# 3. supply elasticity
print(f"3. hourly AS-only offered MW priced <= p_DA {base['off_le']:.0f} vs awarded {base['aw']:.0f}; offered in (p, p+1] {base['off_p1']:.0f}, "
      f"(p, p+5] {base['off_p5']:.0f}")


# 4. trends (WLS with Newey-West, 7 lags, on sampled days in date order)
def ols_hac(y, x, w, L=7):
    sw = np.sqrt(w / w.mean())
    X = np.c_[np.ones(len(y)), x] * sw[:, None]
    yy = y * sw
    XI = np.linalg.inv(X.T @ X)
    b = XI @ X.T @ yy
    u = yy - X @ b
    Z = X * u[:, None]
    S = Z.T @ Z
    for l in range(1, L + 1):
        g = Z[l:].T @ Z[:-l]
        S += (1 - l / (L + 1)) * (g + g.T)
    se = np.sqrt(np.diag(XI @ S @ XI))
    return b, b / se


t = (pd.to_datetime(Dd.index) - pd.Timestamp(W0)).days.values.astype(float)
w = days.w.reindex(Dd.index).values
ba, ta = ols_hac(Dd.aw.values, t, w)
bs, ts = ols_hac(Dd.spread.values, t, w)
print(f"4. trend: AS-only award MW {ba[1] * 30:+.1f} MW per 30 days (t {ta[1]:.2f}); Non-Spin spread {bs[1] * 30:+.3f} $/MW-h per 30 days (t {ts[1]:.2f})")
print("   monthly (unweighted day means): ", Dd.assign(m=pd.to_datetime(Dd.index).month).groupby("m")[["aw", "spread"]].mean().round(2).to_dict())

lo = B.margin_per_mw.quantile(.025)
earn = base["margin_per_mw"] > 0 and lo > 0
verdict = ("LIMITS TO ARBITRAGE" if earn and ta[1] < 2 and ts[1] > -2 else
           "TRANSITIONAL" if ta[1] >= 2 and ts[1] <= -2 else "descriptive only")
print(f"READING: virtual sellers earn the premium: {'YES' if earn else 'NO'}; classification: {verdict}")
H.to_csv(D + "as_only_hourly.csv", index=False)
