"""Revision 4 item 1 (headline, gate-independent): who supplies the extra RT Non-Spin MW. Run from the repository root after
decomp_v5.py has written per-day outputs. Post-stratified as revision 2 item 4; day-cluster bootstrap within strata."""
import pandas as pd, numpy as np, glob

D = "data/disc60/"
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
P = J[(J.d >= "2026-02-01") & (J.d <= "2026-10-09")]
Aday = P.groupby("d").NSPIN_R.max() >= 15
Aday.index = Aday.index.strftime("%Y-%m-%d")
NA, N = int(Aday.sum()), len(Aday)
nonA_pop = (~Aday).groupby(pd.to_datetime(Aday.index).month).sum()

rows = []
for f in sorted(glob.glob(D + "decomp_v5/2026-??-??.parquet")):
    R = pd.read_parquet(f)
    H = R.groupby("h").agg(op=("op", "first"), **{c: (c, "mean") for c in ("Q_RT_gen", "Q_RT_esr", "Q_RT_load", "SA_RT", "Q_RT")},
                           **{c: (c, "first") for c in ("Q_DA_gen", "Q_DA_esr", "Q_DA_load", "Q_DA_aso", "Q_DA_sa", "Q_DA")})
    rows.append(H.reset_index())
T = pd.concat(rows)
T["gen"] = T.Q_RT_gen - T.Q_DA_gen
T["esr"] = T.Q_RT_esr - T.Q_DA_esr
T["load"] = T.Q_RT_load - T.Q_DA_load
T["aso"] = -T.Q_DA_aso
T["sa"] = T.SA_RT - T.Q_DA_sa
T["gap"] = T.Q_RT - T.Q_DA
CL = ["esr", "gen", "load", "aso", "sa"]
assert (T[CL].sum(axis=1) - T.gap).abs().max() < 1e-2

days = T.groupby("op").size().rename("n").to_frame()
days["A"] = days.index.map(Aday).astype(bool)
days["m"] = pd.to_datetime(days.index).month
nonA_s = days[~days.A].groupby("m").size()
days["w"] = np.where(days.A, (NA / N) / days.A.sum(), ((N - NA) / N) * days.m.map(nonA_pop / (N - NA)) / days.m.map(nonA_s))
dm = T.groupby("op")[CL + ["gap"]].mean()          # day means (hours equal within day)


def est(ix):
    w = days.w.reindex(ix).values
    return (dm.reindex(ix).values * w[:, None]).sum(0) / w.sum()


base = est(days.index)
rng = np.random.default_rng(20261214)
Aix, Nix = days.index[days.A], days.index[~days.A]
B = np.array([est(np.r_[rng.choice(Aix, len(Aix)), rng.choice(Nix, len(Nix))]) for _ in range(2000)])
lo, hi = np.percentile(B, [2.5, 97.5], axis=0)
print(f"days {len(days)} (A {days.A.sum()}), hours {len(T)}")
print("Post-stratified mean MW of Q_RT - Q_DA by supplier class [95% day-cluster CI]:")
for k, b, l, h in zip(CL + ["gap"], base, lo, hi):
    print(f"  {k:5s} {b:+7.0f}  [{l:+.0f}, {h:+.0f}]")

# QSE concentration of the positive award gap (resource awards only; RT self-arranged carries no QSE)
Q = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "decomp_v5/*_qse.parquet"))])
Q["pos"] = np.maximum(0, Q.rt - Q.da)
Q["w"] = Q.op.map(days.w / days.n)
s = Q.groupby("qse").apply(lambda g: (g.pos * g.w).sum()).sort_values(ascending=False)
sh = s / s.sum()
print(f"QSE positive-gap concentration: HHI {10000 * (sh ** 2).sum():.0f}, top-3 share {sh.head(3).sum():.3f}, top-10 {sh.head(10).sum():.3f}, QSEs {int((sh > 0).sum())}")
print("  top-3 shares:", sh.head(3).round(3).to_dict())
T.to_csv(D + "item1_hourly.csv", index=False)
