"""Quantity-gap Shapley decomposition, KILL_TEST.md spec revisions 1-3. Run from probes/.

Per post-RTC day -> one row per SCED run with: Q_DA (hour), Q_RT (run), the six player MW steps, their Shapley dollar
contributions on the rebuilt Non-Spin ASDC, and the remainder (MW and $, applied last, outside the Shapley).

Implementation choices not fixed in the spec (documented in KILL_TEST.md with the pilot):
- p_DA = the hour's DA Non-Spin MCPC (DAM disclosure). p_RT(t) = curve(Q_RT(t)): SCED-run MCPCs are not in the
  disclosures, and Test 2 shows RT sits on the curve (on/off-curve hours are classified with the published hourly
  RT MCPC, as declared).
- DA block price = ONLINE NONSPIN price, else OFFLINE NONSPIN (Test 1 convention). RT: blocks 1-5 non-proxy, block 6 =
  ERCOT proxy; ONRES/OFFNS rows de-duplicated by max per resource and run.
- Load resources: HSL analogue = max power consumption, no energy award.
"""
import pandas as pd, numpy as np, sys, os, itertools, math
sys.path.insert(0, "oems_probes/rtcb_premium")
from asdc_rebuild import asdc, plan

D = "data/ercot_peak/disc60/"
PLAYERS = ["offer", "displ", "proxy", "move", "cap", "pb"]
N = len(PLAYERS)
SUB = np.array(list(itertools.product([0, 1], repeat=N)))          # 64 x N, row index = binary code, player 0 = MSB
BIT = 2 ** (N - 1 - np.arange(N))
SW = np.array([math.factorial(s.sum()) * math.factorial(N - s.sum() - 1) / math.factorial(N) if s.sum() < N else 0.0 for s in SUB])
TOL = 0.005
num = lambda s: pd.to_numeric(s, errors="coerce")
_C = {}


def curve(m, h):
    if (m, h) not in _C:
        Q, P = asdc(plan(m, h))["NSPIN"]
        _C[(m, h)] = (np.asarray(Q, float), np.asarray(P, float))
    return _C[(m, h)]


def ev(C, q):
    """Step demand price at quantity q (vectorized); 0 past the curve's end."""
    Qd, Pd = C
    i = np.searchsorted(Qd, q, side="left")
    return np.where(i < len(Pd), Pd[np.minimum(i, len(Pd) - 1)], 0.0)


def shapley(C, q0, Dl):
    """Exact Shapley over N additive MW steps on the step curve. q0 (n,), Dl (n, N) -> phi (n, N), in $/MW-h.
    v(S) = curve(q0) - curve(q0 + sum_{k in S} Dl_k)."""
    V = ev(C, q0)[:, None] - ev(C, q0[:, None] + Dl @ SUB.T)
    phi = np.empty_like(Dl, dtype=float)
    for k in range(N):
        s = np.where(SUB[:, k] == 0)[0]
        phi[:, k] = (V[:, s + BIT[k]] - V[:, s]) @ SW[s]
    return phi


def _alloc(O, NS, MWp, hd, cap):
    """Resource-level allocation of cheap unawarded MW: displacement -> capability limit -> partial block."""
    u = np.maximum(0, O - NS)
    w = np.minimum(u, np.maximum(0, u - np.maximum(0, hd)))
    a1 = u - w
    lc = np.minimum(a1, np.maximum(0, NS + a1 - cap))
    pb = np.minimum(a1 - lc, MWp)
    return w, lc, pb


def da_day(op):
    d = D + op + "/dam/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    G = pd.concat([rd("60d_DAM_Gen_Resource_Data"), rd("60d_DAM_ESR_Data")]).rename(columns={"Resource Name": "r", "Hour Ending": "h"})
    oth = ["RegUp Awarded", "RRSPFR Awarded", "RRSFFR Awarded", "RRSUFR Awarded", "ECRSSD Awarded"]
    G["NS"] = num(G["NonSpin Awarded"]).fillna(0)
    G["hd"] = num(G.HSL) - num(G["Awarded Quantity"]).fillna(0) - G[oth].apply(num).fillna(0).sum(axis=1) - G.NS
    LD = rd("60d_DAM_Load_Resource_Data").rename(columns={"Load Resource Name": "r", "Hour Ending": "h"})
    loth = oth + ["ECRSMD Awarded"]
    LD["NS"] = num(LD["NonSpin Awarded"]).fillna(0)
    LD["hd"] = num(LD["Max Power Consumption for Load Resource"]) - LD[loth].apply(num).fillna(0).sum(axis=1) - LD.NS
    R = pd.concat([G[["h", "r", "NS", "hd"]], LD[["h", "r", "NS", "hd"]]]).groupby(["h", "r"]).agg(NS=("NS", "sum"), hd=("hd", "max"))
    mcpc = num(G["NonSpin MCPC"]).groupby(G.h).median()
    blocks = []
    for n, rc in (("60d_DAM_Generation_Resource_ASOffers", "Generation Resource Name"), ("60d_DAM_ESR_ASOffers", "Resource Name"),
                  ("60d_DAM_Load_Resource_ASOffers", "Load Resource Name")):
        o = rd(n)
        extra = [c for c in o.columns if c.startswith("QUANTITY MW") and int(c.split("MW")[1]) > 5 and (num(o[c]).fillna(0) > 0).any()]
        assert not extra, f"{op} {n}: DA offer block index > 5 present {extra} (proxy in DA?)"
        for i in range(1, 6):
            if f"QUANTITY MW{i}" not in o:
                break
            p = num(o.get(f"PRICE{i} ONLINE NONSPIN")).fillna(num(o.get(f"PRICE{i} OFFLINE NONSPIN")))
            blocks.append(pd.DataFrame({"h": o["Hour Ending"].values, "r": o[rc].values, "p": p.values, "q": num(o[f"QUANTITY MW{i}"]).values}))
    AO = rd("60d_DAM_AS_Only_Offers")
    AO = AO[AO["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    key = "ASO|" + AO["QSE Name"].astype(str) + "|" + AO["Offer ID"].astype(str)
    for i in range(1, 6):
        blocks.append(pd.DataFrame({"h": AO["Hour Ending"].values, "r": key.values, "p": num(AO[f"AS Only Offer Price{i}"]).values, "q": num(AO[f"AS Only Offer MW{i}"]).values}))
    AW = rd("60d_DAM_AS_Only_Awards")
    AW = AW[AW["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    aw = pd.DataFrame({"h": AW["Hour Ending"], "r": "ASO|" + AW["QSE Name"].astype(str) + "|" + AW["Offer ID"].astype(str), "NS": num(AW["Total Award"]).fillna(0), "hd": np.inf}).groupby(["h", "r"]).agg(NS=("NS", "sum"), hd=("hd", "max"))
    R = pd.concat([R, aw])
    B = pd.concat(blocks).dropna(subset=["p"])
    B = B[B.q > 0]
    SA = rd("60d_DAM_QSE_Self_Arranged_AS")
    sa = SA[["Total Self-Arranged AS NonSpin", "Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(SA["Hour Ending"]).sum()
    out = []
    for h in range(1, 25):
        p = mcpc.get(h, np.nan)
        b = B[B.h == h]
        O = b[b.p <= p + 1e-9].groupby("r").q.sum()
        MWp = b[(b.p - p).abs() <= TOL].groupby("r").q.sum()
        r = R.loc[h] if h in R.index.get_level_values(0) else pd.DataFrame(columns=["NS", "hd"])
        X = pd.DataFrame({"O": O}).join(r, how="outer").join(MWp.rename("MWp"), how="left").fillna({"O": 0, "NS": 0, "MWp": 0, "hd": np.inf})
        w, lc, pb = _alloc(X.O.values, X.NS.values, X.MWp.values, X.hd.values, np.inf)
        s = sa.get(h, 0.0)
        out.append(dict(h=h, p_DA=p, Q_DA=X.NS.sum() + s, O_DA=X.O.sum() + s, W_DA=w.sum(), PB_DA=pb.sum(), SA_DA=s))
    T = pd.DataFrame(out)
    T["rem_DA"] = T.O_DA - T.W_DA - T.PB_DA - T.Q_DA
    return T.set_index("h")


def rt_day(op, DA):
    d = D + op + "/sced/"
    rd = lambda n, **k: pd.read_parquet(d + n + ".parquet", **k)
    oth = ["AS Awards RRSFFR", "AS Awards RRSPFR", "AS Awards RRSUFR", "AS Awards ECRS", "AS Awards REGUP"]
    parts = []
    for n, hsl, bp in (("60d_SCED_Gen_Resource_Data", "HSL", "Base Point"), ("60d_ESR_Data_in_SCED", "HSL", "Base Point"),
                       ("60d_Load_Resource_Data_in_SCED", "Max Power Consumption", None)):
        x = rd(n)
        y = pd.DataFrame({"t": x["SCED Time Stamp"].values, "r": x["Resource Name"].values, "NS": num(x["AS Awards NSPIN"]).fillna(0).values,
                          "cap": num(x["AS Capability NSPIN"]).fillna(0).values})
        y["hd"] = (num(x[hsl]) - (num(x[bp]).fillna(0) if bp else 0) - x[[c for c in oth if c in x]].apply(num).fillna(0).sum(axis=1)).values - y.NS
        parts.append(y)
    R = pd.concat(parts).groupby(["t", "r"]).agg(NS=("NS", "sum"), cap=("cap", "max"), hd=("hd", "max"))
    S = rd("60d_SCED_QSE_Self_Arranged_AS")
    sa = S[["NSPIN", "NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(S["SCED Time Stamp"]).sum()
    o = rd("60d_SCED_Resource_AS_OFFERS")
    ns = "NSPIN" if "PRICE1_NSPIN" in o else "NS"
    tt = pd.to_datetime(pd.Series(R.index.get_level_values(0).unique()), format="%m/%d/%Y %H:%M:%S")
    runs = pd.DataFrame({"t": R.index.get_level_values(0).unique()})
    runs["h"] = tt.dt.hour.values + 1
    runs["Q_RT"] = R.NS.groupby(level=0).sum().reindex(runs.t).values + sa.reindex(runs.t).fillna(0).values
    runs["SA_RT"] = sa.reindex(runs.t).fillna(0).values
    m = pd.Timestamp(op).month
    runs["p_RT"] = [float(ev(curve(m, h), q)) for h, q in zip(runs.h, runs.Q_RT)]
    runs["p_DAh"] = DA.p_DA.reindex(runs.h).values
    o = o.merge(runs[["t", "p_RT", "p_DAh"]], left_on="SCED Timestamp", right_on="t", how="inner")
    P = np.stack([num(o[f"PRICE{i}_{ns}"]).values for i in range(1, 6)], 1)
    Q = np.stack([num(o[f"QUANTITY_MW{i}"]).fillna(0).values for i in range(1, 6)], 1)
    Q = np.where(np.isnan(P), 0, Q)
    o = pd.DataFrame({"t": o.t.values, "r": o["Resource Name"].values,
                      "O_rt": (Q * (P <= o.p_RT.values[:, None] + 1e-9)).sum(1), "O_da": (Q * (P <= o.p_DAh.values[:, None] + 1e-9)).sum(1),
                      "MWp": (Q * (np.abs(P - o.p_RT.values[:, None]) <= TOL)).sum(1)}).groupby(["t", "r"]).max()
    X = o.join(R, how="outer").fillna({"O_rt": 0, "O_da": 0, "MWp": 0, "NS": 0, "cap": 0, "hd": np.inf})
    w, lc, pb = _alloc(X.O_rt.values, X.NS.values, X.MWp.values, X.hd.values, X.cap.values)
    X["W"], X["LC"], X["PB"], X["X"] = w, lc, pb, np.maximum(0, X.NS.values - X.O_rt.values)
    A = X.groupby(level=0)[["O_rt", "O_da", "W", "LC", "PB", "X"]].sum()
    runs = runs.join(A, on="t")
    runs["O_rt"] += runs.SA_RT
    runs["O_da"] += runs.SA_RT
    runs["rem_RT"] = runs.O_rt - runs.W - runs.LC - runs.PB + runs.X - runs.Q_RT
    return runs


def day(op):
    DA = da_day(op)
    R = rt_day(op, DA).join(DA, on="h")
    R["op"] = op
    Dl = np.column_stack([R.O_da - R.O_DA, -(R.W - R.W_DA), R.X, R.O_rt - R.O_da, -R.LC, -(R.PB - R.PB_DA)])
    R[[f"d_{k}" for k in PLAYERS]] = Dl
    R["d_rem"] = -(R.rem_RT - R.rem_DA)
    m = pd.Timestamp(op).month
    phi = np.zeros_like(Dl)
    R["c_DA"] = 0.0
    R["c_RT"] = 0.0
    R["c_end"] = 0.0
    for h, ix in R.groupby("h").indices.items():
        C = curve(m, h)
        phi[ix] = shapley(C, R.Q_DA.values[ix], Dl[ix])
        R.iloc[ix, R.columns.get_loc("c_DA")] = ev(C, R.Q_DA.values[ix])
        R.iloc[ix, R.columns.get_loc("c_RT")] = ev(C, R.Q_RT.values[ix])
        R.iloc[ix, R.columns.get_loc("c_end")] = ev(C, R.Q_DA.values[ix] + Dl[ix].sum(1))
    R[[f"phi_{k}" for k in PLAYERS]] = phi
    R["phi_rem"] = R.c_end - R.c_RT
    return R


if __name__ == "__main__":
    os.makedirs(D + "decomp", exist_ok=True)
    days = sys.argv[1:] or open(D + "pilot_days.txt").read().split()
    for op in days:
        R = day(op)
        R.to_parquet(D + f"decomp/{op}.parquet")
        print(op, len(R), "runs", flush=True)
