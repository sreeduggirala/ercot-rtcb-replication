"""Revision 5 full-sample aggregation (revision 4 items 3, 6, 8 + ccx line; item 5 sensitivity). Run from the repository root after
decomp_v5.py (and NO_DA_CAP=1 decomp_v5.py). Post-stratified as revision 2 item 4; day-cluster bootstrap within strata."""
import pandas as pd, numpy as np, glob, sys

D = "data/disc60/"
LINES = ["shift", "move", "ccx", "absorb", "commit", "displ", "cap", "proxy", "pb", "rem"]
MEMO = ["shift_net", "move_net"]
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
P = J[(J.d >= "2026-02-01") & (J.d <= "2026-10-09")]
Aday = P.groupby("d").NSPIN_R.max() >= 15
Aday.index = Aday.index.strftime("%Y-%m-%d")
NA, N = int(Aday.sum()), len(Aday)
nonA_pop = (~Aday).groupby(pd.to_datetime(Aday.index).month).sum()


def load(sub):
    dm = []
    for f in sorted(glob.glob(D + f"{sub}/2026-??-??.parquet")):
        R = pd.read_parquet(f)
        R["gap"] = R.Q_RT - R.Q_DA
        R["cgap"] = R.c_DA - R.c_RT
        dm.append(R[LINES + MEMO + ["gap", "cgap"]].mean().rename(R.op.iloc[0]))
    dm = pd.DataFrame(dm)
    days = pd.DataFrame(index=dm.index)
    days["A"] = days.index.map(Aday).astype(bool)
    days["m"] = pd.to_datetime(days.index).month
    nonA_s = days[~days.A].groupby("m").size()
    days["w"] = np.where(days.A, (NA / N) / days.A.sum(), ((N - NA) / N) * days.m.map(nonA_pop / (N - NA)) / days.m.map(nonA_s))
    return dm, days


def est(dm, days, ix):
    w = days.w.reindex(ix).values
    return pd.Series((dm.reindex(ix).values * w[:, None]).sum(0) / w.sum(), index=dm.columns)


def report(sub, label):
    dm, days = load(sub)
    base = est(dm, days, days.index)
    rng = np.random.default_rng(20261214)
    Aix, Nix = days.index[days.A], days.index[~days.A]
    B = pd.DataFrame([est(dm, days, np.r_[rng.choice(Aix, len(Aix)), rng.choice(Nix, len(Nix))]) for _ in range(2000)])
    lo, hi = B.quantile(.025), B.quantile(.975)
    print(f"\n=== {label}: {len(days)} days (A {days.A.sum()}) ===")
    print(f"gap Q_RT - Q_DA {base.gap:+.0f} MW [{lo.gap:+.0f}, {hi.gap:+.0f}]; curve gap ${base.cgap:.3f}/MW-h [{lo.cgap:.3f}, {hi.cgap:.3f}]")
    print(f"{'line':10s} {'MW':>8s} {'95% CI':>20s} {'$ (prop.)':>10s}")
    for k in LINES + MEMO:
        usd = base[k] / base.gap * base.cgap
        tag = " (memo)" if k in MEMO else ""
        print(f"{k:10s} {base[k]:+8.0f} [{lo[k]:+8.0f}, {hi[k]:+8.0f}] {usd:+10.3f}{tag}")
    chk = base[LINES].sum() - base.gap
    U = (B.pb.abs() + B.rem.abs()) / B.gap.abs()
    u0 = (abs(base.pb) + abs(base.rem)) / abs(base.gap)
    print(f"identity check on means: {chk:+.2e} MW")
    print(f"Rule 1: unexplained (|pb|+|rem|)/|gap| = {u0:.3f}, bootstrap upper 95% {U.quantile(.975):.3f} -> "
          + ("INCONCLUSIVE (> 1/3)" if U.quantile(.975) > 1 / 3 else "passes (<= 1/3)"))
    return base


b = report("decomp_v5", "Revision 5 (primary)")
s = report("decomp_v5_nocap", "Sensitivity: no DA capability proxy (rev 4 item 5)")
print("\nShift in each line, sensitivity minus primary (MW):", (s[LINES] - b[LINES]).round(0).to_dict())
