"""Quantity-gap decomposition, protocols/ANALYSIS_LOG.md revision 5 (declared 2026-12-14) = revision 4 + combined-cycle sibling
exclusion (CCx, applied first). Run from the repository root.

Per post-RTC day -> one row per SCED run (RT) joined to its DA hour, with the MW accounting lines and the headline
award split by supplier class, plus an hourly per-QSE award-gap table.

Identity per market m (O at the market's own clearing price p_m, self-arranged included in O and Q):
    Q_m = O_m - CCx_m - Abs_m - Com_m - W_m - Cap_m - PB_m + X_m - rem_m
Gap lines (RT run minus DA hour), summing exactly to Q_RT - Q_DA:
    shift = O_RT(p_DA) - O_DA(p_DA)          move = O_RT(p_RT) - O_RT(p_DA)       (gross offers)
    ccx = -(CCx_RT - CCx_DA)   absorb = -(Abs_RT - Abs_DA)   commit = -(Com_RT - Com_DA)   displ = -(W_RT - W_DA)   cap = -(Cap_RT - Cap_DA)
    proxy = X_RT - X_DA           pb = -(PB_RT - PB_DA)         rem = -(rem_RT - rem_DA)
Net-offer memo lines (not in the identity): shift_net = shift - (Abs_RT(p_DA) - Abs_DA(p_DA)), move_net likewise.

Implementation choices the declaration left open (recorded in protocols/ANALYSIS_LOG.md with the results):
- Absorption only nets MW not already awarded to Non-Spin: Abs_r = min(other upward AS awards_r, max(0, O_r - NS_r)).
  Item 3 lists both "offer shift (net)" and "absorption"; counting both would double-count, so the identity uses gross
  shift/movement + absorption, and the net versions are memo lines.
- Per-resource allocation of cheap unawarded net MW u = O - Abs - NS: commitment -> displacement -> capability ->
  partial block -> remainder.
- DA commitment: online-priced blocks (PRICE ONLINE NONSPIN present) on gen/ESR resources with DAM energy award 0.
  RT has no online/offline price split: the RT line covers all cheap MW on resources whose SCED status is
  OFF/OFFQS/OUT/EMR/EMRSWGR/SHUTDOWN.
- DA capability proxy: mean "AS Capability NSPIN" over the hour's SCED runs; resources absent from SCED in that hour
  get no cap (inf), so the proxy never manufactures explanation for them.
- p_RT(t) = curve(Q_RT(t)) as in the pilot; p_DA = DA MCPC.
"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, "analysis")
from asdc_rebuild import asdc, plan

D = "data/disc60/"
TOL = 0.005
num = lambda s: pd.to_numeric(s, errors="coerce")
OFFLINE = {"OFF", "OFFQS", "OUT", "EMR", "EMRSWGR", "SHUTDOWN"}
NO_DA_CAP = bool(os.environ.get("NO_DA_CAP"))
OUT = "decomp_v5_nocap" if NO_DA_CAP else "decomp_v5"
CCRE = r"^(.*_CC\d+)_\w+$"


def cc_excl(key, names, O, active):
    """Revision 5 item 1: MW of cheap offers excluded as inactive combined-cycle siblings, per row. Within each
    (interval key, train): keep active configurations; if none is active keep the one with the largest O."""
    tr = pd.Series(np.asarray(names), dtype=object).str.extract(CCRE)[0]
    d = pd.DataFrame({"k": np.asarray(key), "tr": tr.values, "O": np.asarray(O, float), "a": np.asarray(active, bool)})
    ex = np.zeros(len(d))
    mask = d.tr.notna().values
    c = d[mask]
    if len(c):
        g = c.groupby(["k", "tr"])
        anyact = g.a.transform("any").values
        rank = g.O.rank(method="first", ascending=False).values
        keep = np.where(anyact, c.a.values, rank == 1)
        idx = np.where(mask)[0]
        ex[idx[~keep]] = c.O.values[~keep]
    return ex
_C = {}


def curve(m, h):
    if (m, h) not in _C:
        Q, P = asdc(plan(m, h))["NSPIN"]
        _C[(m, h)] = (np.asarray(Q, float), np.asarray(P, float))
    return _C[(m, h)]


def ev(C, q):
    Qd, Pd = C
    i = np.searchsorted(Qd, q, side="left")
    return np.where(i < len(Pd), Pd[np.minimum(i, len(Pd) - 1)], 0.0)


def alloc(O, NS, oth, Oon, comflag, hd, cap, MWp):
    """Vectorized per-resource allocation. Returns Abs, Com, W, Cap, PB, X."""
    Abs = np.minimum(np.maximum(oth, 0), np.maximum(0, O - NS))
    u = np.maximum(0, O - Abs - NS)
    com = np.where(comflag, np.minimum(u, Oon), 0.0)
    u1 = u - com
    w = np.minimum(u1, np.maximum(0, u1 - np.maximum(0, hd)))
    u2 = u1 - w
    lc = np.minimum(u2, np.maximum(0, NS + u2 - cap))
    u3 = u2 - lc
    pb = np.minimum(u3, MWp)
    X = np.maximum(0, NS - O)
    return Abs, com, w, lc, pb, X


DA_OTH = ["RegUp Awarded", "RRSPFR Awarded", "RRSFFR Awarded", "RRSUFR Awarded", "ECRSSD Awarded"]
RT_OTH = ["AS Awards RRSFFR", "AS Awards RRSPFR", "AS Awards RRSUFR", "AS Awards ECRS", "AS Awards REGUP"]


def rt_cap_hourly(op):
    d = D + op + "/sced/"
    parts = []
    for n in ("60d_SCED_Gen_Resource_Data", "60d_ESR_Data_in_SCED", "60d_Load_Resource_Data_in_SCED"):
        x = pd.read_parquet(d + n + ".parquet", columns=["SCED Time Stamp", "Resource Name", "AS Capability NSPIN"])
        h = pd.to_datetime(x["SCED Time Stamp"], format="%m/%d/%Y %H:%M:%S").dt.hour + 1
        parts.append(pd.DataFrame({"h": h.values, "r": x["Resource Name"].values, "cap": num(x["AS Capability NSPIN"]).fillna(0).values}))
    return pd.concat(parts).groupby(["h", "r"]).cap.mean()


def da_day(op, rtcap):
    d = D + op + "/dam/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    res = []
    for n, cls in (("60d_DAM_Gen_Resource_Data", "gen"), ("60d_DAM_ESR_Data", "esr")):
        G = rd(n)
        res.append(pd.DataFrame({"h": G["Hour Ending"].values, "r": G["Resource Name"].values, "qse": G["QSE"].values, "cls": cls,
                                 "NS": num(G["NonSpin Awarded"]).fillna(0).values,
                                 "oth": G[DA_OTH].apply(num).fillna(0).sum(axis=1).values,
                                 "e": num(G["Awarded Quantity"]).fillna(0).values, "hsl": num(G.HSL).values,
                                 "st": G["Resource Status"].astype(str).values if "Resource Status" in G else "?"}))
    LD = rd("60d_DAM_Load_Resource_Data")
    lq = rd("60d_DAM_Load_Resource_ASOffers").drop_duplicates("Load Resource Name").set_index("Load Resource Name").QSE
    res.append(pd.DataFrame({"h": LD["Hour Ending"].values, "r": LD["Load Resource Name"].values,
                             "qse": LD["Load Resource Name"].map(lq).fillna("?load").values, "cls": "load",
                             "NS": num(LD["NonSpin Awarded"]).fillna(0).values,
                             "oth": LD[DA_OTH + ["ECRSMD Awarded"]].apply(num).fillna(0).sum(axis=1).values,
                             "e": 0.0, "hsl": num(LD["Max Power Consumption for Load Resource"]).values}))
    R = pd.concat(res)
    R["st"] = R["st"].fillna("?")
    R = R.groupby(["h", "r"]).agg(qse=("qse", "first"), cls=("cls", "first"), st=("st", "first"), NS=("NS", "sum"), oth=("oth", "sum"),
                                  e=("e", "sum"), hsl=("hsl", "max"))
    R["hd"] = R.hsl - R.e - R.oth - R.NS
    G0 = rd("60d_DAM_Gen_Resource_Data")
    mcpc = num(G0["NonSpin MCPC"]).groupby(G0["Hour Ending"]).median()
    blocks = []
    for n, rc in (("60d_DAM_Generation_Resource_ASOffers", "Generation Resource Name"), ("60d_DAM_ESR_ASOffers", "Resource Name"),
                  ("60d_DAM_Load_Resource_ASOffers", "Load Resource Name")):
        o = rd(n)
        extra = [c for c in o.columns if c.startswith("QUANTITY MW") and int(c.split("MW")[1]) > 5 and (num(o[c]).fillna(0) > 0).any()]
        assert not extra, f"{op} {n}: DA offer block index > 5 present {extra}"
        for i in range(1, 6):
            if f"QUANTITY MW{i}" not in o:
                break
            pon = num(o.get(f"PRICE{i} ONLINE NONSPIN"))
            p = pon.fillna(num(o.get(f"PRICE{i} OFFLINE NONSPIN")))
            blocks.append(pd.DataFrame({"h": o["Hour Ending"].values, "r": o[rc].values, "p": p.values, "on": pon.notna().values,
                                        "q": num(o[f"QUANTITY MW{i}"]).values}))
    AO = rd("60d_DAM_AS_Only_Offers")
    AO = AO[AO["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    key = "ASO|" + AO["QSE Name"].astype(str) + "|" + AO["Offer ID"].astype(str)
    for i in range(1, 6):
        blocks.append(pd.DataFrame({"h": AO["Hour Ending"].values, "r": key.values, "p": num(AO[f"AS Only Offer Price{i}"]).values, "on": False,
                                    "q": num(AO[f"AS Only Offer MW{i}"]).values}))
    AW = rd("60d_DAM_AS_Only_Awards")
    AW = AW[AW["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    aw = pd.DataFrame({"h": AW["Hour Ending"].values, "r": ("ASO|" + AW["QSE Name"].astype(str) + "|" + AW["Offer ID"].astype(str)).values,
                       "qse": AW["QSE Name"].values, "cls": "aso", "NS": num(AW["Total Award"]).fillna(0).values, "oth": 0.0, "e": 0.0,
                       "hsl": np.inf}).groupby(["h", "r"]).agg(qse=("qse", "first"), cls=("cls", "first"), NS=("NS", "sum"), oth=("oth", "sum"),
                                                               e=("e", "sum"), hsl=("hsl", "max"))
    aw["hd"] = np.inf
    R = pd.concat([R, aw])
    B = pd.concat(blocks).dropna(subset=["p"])
    B = B[B.q > 0]
    SA = rd("60d_DAM_QSE_Self_Arranged_AS")
    SA["sa"] = SA[["Total Self-Arranged AS NonSpin", "Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1)
    sa = SA.groupby("Hour Ending").sa.sum()
    out, qrows, dbg = [], [], []
    for h in range(1, 25):
        p = mcpc.get(h, np.nan)
        b = B[B.h == h]
        cheap = b[b.p <= p + 1e-9]
        O = cheap.groupby("r").q.sum()
        Oon = cheap[cheap.on].groupby("r").q.sum()
        MWp = b[(b.p - p).abs() <= TOL].groupby("r").q.sum()
        r = R.loc[h] if h in R.index.get_level_values(0) else R.iloc[:0].droplevel(0)
        X = pd.DataFrame({"O": O}).join(r, how="outer").join(Oon.rename("Oon")).join(MWp.rename("MWp"))
        X = X.fillna({"O": 0, "Oon": 0, "MWp": 0, "NS": 0, "oth": 0, "e": 0, "hd": np.inf, "cls": "?", "qse": "?", "st": "?"})
        ccx = cc_excl(np.zeros(len(X)), X.index, X.O.values, X.st.astype(str).str.startswith("ON").values)
        O2, Oon2, MWp2 = X.O.values - ccx, np.where(ccx > 0, 0.0, X.Oon.values), np.where(ccx > 0, 0.0, X.MWp.values)
        comflag = X.cls.isin(["gen", "esr"]).values & (X.e.values <= 0)
        rc = rtcap.reindex(pd.MultiIndex.from_product([[h], X.index])).values if len(X) else np.array([])
        cap = np.where(np.isnan(rc), np.inf, rc)
        if NO_DA_CAP:   # revision 4 item 5 sensitivity: no DA capability proxy
            cap = np.full(len(X), np.inf)
        Abs, com, w, lc, pb, Xp = alloc(O2, X.NS.values, X.oth.values, Oon2, comflag, X.hd.values, cap, MWp2)
        dbg.append(X.assign(h=h, ccx=ccx, rest=O2 - Abs - com - w - lc - pb + Xp - X.NS.values, cap_used=cap))   # debug only
        s = sa.get(h, 0.0)
        cls = {f"Q_DA_{c}": X.NS[X.cls == c].sum() for c in ("gen", "esr", "load", "aso")}
        out.append(dict(h=h, p_DA=p, Q_DA=X.NS.sum() + s, O_DA=X.O.sum() + s, CCx_DA=ccx.sum(), Abs_DA=Abs.sum(), Com_DA=com.sum(), W_DA=w.sum(),
                        Cap_DA=lc.sum(), PB_DA=pb.sum(), X_DA=Xp.sum(), Q_DA_sa=s, **cls))
        qrows.append(X.groupby("qse").NS.sum().rename("da").to_frame().assign(h=h))
    T = pd.DataFrame(out).set_index("h")
    T["rem_DA"] = T.O_DA - T.CCx_DA - T.Abs_DA - T.Com_DA - T.W_DA - T.Cap_DA - T.PB_DA + T.X_DA - T.Q_DA
    da_day.resources = pd.concat(dbg)   # debug only: per-resource DA residuals of the last call
    qmap = R.reset_index().drop_duplicates("r").set_index("r").qse
    return T, pd.concat(qrows), qmap


def rt_day(op, DA, qmap):
    d = D + op + "/sced/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    parts = []
    for n, cls, hsl, bp in (("60d_SCED_Gen_Resource_Data", "gen", "HSL", "Base Point"), ("60d_ESR_Data_in_SCED", "esr", "HSL", "Base Point"),
                            ("60d_Load_Resource_Data_in_SCED", "load", "Max Power Consumption", None)):
        x = rd(n)
        oth = x[[c for c in RT_OTH if c in x]].apply(num).fillna(0).sum(axis=1).values
        y = pd.DataFrame({"t": x["SCED Time Stamp"].values, "r": x["Resource Name"].values, "cls": cls,
                          "st": x["Telemetered Resource Status"].astype(str).values,
                          "NS": num(x["AS Awards NSPIN"]).fillna(0).values, "oth": oth,
                          "cap": num(x["AS Capability NSPIN"]).fillna(0).values})
        y["hd"] = (num(x[hsl]) - (num(x[bp]).fillna(0) if bp else 0)).values - oth - y.NS.values
        parts.append(y)
    R = pd.concat(parts).groupby(["t", "r"]).agg(cls=("cls", "first"), st=("st", "first"), NS=("NS", "sum"), oth=("oth", "sum"),
                                                 cap=("cap", "max"), hd=("hd", "max"))
    S = rd("60d_SCED_QSE_Self_Arranged_AS")
    sa = S[["NSPIN", "NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(S["SCED Time Stamp"]).sum()
    ts = R.index.get_level_values(0).unique()
    runs = pd.DataFrame({"t": ts})
    runs["h"] = pd.to_datetime(runs.t, format="%m/%d/%Y %H:%M:%S").dt.hour.values + 1
    runs["SA_RT"] = sa.reindex(runs.t).fillna(0).values
    runs["Q_RT"] = R.NS.groupby(level=0).sum().reindex(runs.t).values + runs.SA_RT
    m = pd.Timestamp(op).month
    runs["p_RT"] = [float(ev(curve(m, h), q)) for h, q in zip(runs.h, runs.Q_RT)]
    runs["p_DAh"] = DA.p_DA.reindex(runs.h).values
    o = rd("60d_SCED_Resource_AS_OFFERS")
    o = o.merge(runs[["t", "p_RT", "p_DAh"]], left_on="SCED Timestamp", right_on="t", how="inner")
    ns = "NSPIN" if "PRICE1_NSPIN" in o else "NS"   # column label varies by day
    P = np.stack([num(o[f"PRICE{i}_{ns}"]).values for i in range(1, 6)], 1)   # block 6 = ERCOT proxy, excluded
    Q = np.stack([num(o[f"QUANTITY_MW{i}"]).fillna(0).values for i in range(1, 6)], 1)
    Q = np.where(np.isnan(P), 0, Q)
    o = pd.DataFrame({"t": o.t.values, "r": o["Resource Name"].values,
                      "O_rt": (Q * (P <= o.p_RT.values[:, None] + 1e-9)).sum(1), "O_da": (Q * (P <= o.p_DAh.values[:, None] + 1e-9)).sum(1),
                      "MWp": (Q * (np.abs(P - o.p_RT.values[:, None]) <= TOL)).sum(1)}).groupby(["t", "r"]).max()
    X = o.join(R, how="outer").fillna({"O_rt": 0, "O_da": 0, "MWp": 0, "NS": 0, "oth": 0, "cap": 0, "hd": np.inf, "cls": "?", "st": "?"})
    comflag = X.st.isin(OFFLINE).values
    act = X.st.astype(str).str.startswith("ON").values | (X.st.astype(str) == "STARTUP").values
    ccx = cc_excl(X.index.get_level_values(0), X.index.get_level_values(1), X.O_rt.values, act)
    O2, MWp2 = X.O_rt.values - ccx, np.where(ccx > 0, 0.0, X.MWp.values)
    Abs, com, w, lc, pb, Xp = alloc(O2, X.NS.values, X.oth.values, O2, comflag, X.hd.values, X.cap.values, MWp2)
    Abs_da = np.minimum(np.maximum(X.oth.values, 0), np.maximum(0, X.O_da.values - X.NS.values))   # memo: absorption at p_DA
    X = X.assign(CCx=ccx, Abs=Abs, Com=com, W=w, Cap=lc, PB=pb, Xp=Xp, Abs_da=Abs_da)
    A = X.groupby(level=0)[["O_rt", "O_da", "CCx", "Abs", "Com", "W", "Cap", "PB", "Xp", "Abs_da"]].sum()
    for c in ("gen", "esr", "load"):
        A[f"Q_RT_{c}"] = X.NS[X.cls == c].groupby(level=0).sum()
    runs = runs.join(A.fillna(0), on="t")
    runs["O_rt"] += runs.SA_RT
    runs["O_da"] += runs.SA_RT
    runs["rem_RT"] = runs.O_rt - runs.CCx - runs.Abs - runs.Com - runs.W - runs.Cap - runs.PB + runs.Xp - runs.Q_RT
    X = X.reset_index()
    X["qse"] = X.r.map(qmap).fillna("?unmapped")
    X["h"] = pd.to_datetime(X.t, format="%m/%d/%Y %H:%M:%S").dt.hour + 1
    nrun = runs.groupby("h").size()
    qrt = (X.groupby(["h", "qse"]).NS.sum() / nrun.reindex(X.groupby(["h", "qse"]).NS.sum().index.get_level_values(0)).values).rename("rt")
    return runs, qrt


def day(op):
    rtcap = rt_cap_hourly(op)
    DA, qda, qmap = da_day(op, rtcap)
    R, qrt = rt_day(op, DA, qmap)
    R = R.join(DA, on="h")
    R["op"] = op
    R["shift"] = R.O_da - R.O_DA
    R["move"] = R.O_rt - R.O_da
    R["ccx"] = -(R.CCx - R.CCx_DA)
    R["absorb"] = -(R.Abs - R.Abs_DA)
    R["commit"] = -(R.Com - R.Com_DA)
    R["displ"] = -(R.W - R.W_DA)
    R["cap"] = -(R.Cap - R.Cap_DA)
    R["proxy"] = R.Xp - R.X_DA
    R["pb"] = -(R.PB - R.PB_DA)
    R["rem"] = -(R.rem_RT - R.rem_DA)
    R["shift_net"] = R["shift"] - (R.Abs_da - R.Abs_DA)
    R["move_net"] = R["move"] - (R.Abs - R.Abs_da)
    m = pd.Timestamp(op).month
    R["c_DA"] = [float(ev(curve(m, h), q)) for h, q in zip(R.h, R.Q_DA)]
    R["c_RT"] = [float(ev(curve(m, h), q)) for h, q in zip(R.h, R.Q_RT)]
    Q = qda.reset_index().merge(qrt.reset_index(), on=["h", "qse"], how="outer").fillna(0)
    Q["op"] = op
    return R, Q


if __name__ == "__main__":
    os.makedirs(D + OUT, exist_ok=True)
    days = sys.argv[1:]
    for op in days:
        R, Q = day(op)
        lines = ["shift", "move", "ccx", "absorb", "commit", "displ", "cap", "proxy", "pb", "rem"]
        err = (R[lines].sum(axis=1) - (R.Q_RT - R.Q_DA)).abs().max()
        assert err < 1e-2, f"{op}: identity error {err}"  # float32 source columns
        R.to_parquet(D + f"{OUT}/{op}.parquet")
        Q.to_parquet(D + f"{OUT}/{op}_qse.parquet")
        print(op, len(R), "runs; identity max err %.1e" % err, flush=True)
