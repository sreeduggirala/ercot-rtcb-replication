"""Market-power check + offer-based QSE cut of the supply gap (protocols/ANALYSIS_LOG.md: "Planned: market-power check", "Revision 3
additions"; implementation choices declared 2026-12-14). Run from the repository root.
  market_power.py build DAY...   per-day intermediates (prints loader checks only, no statistics)
  market_power.py report         the declared statistics and verdicts
"""
import pandas as pd, numpy as np, sys, os, glob
sys.path.insert(0, "analysis")
from decomp_v5 import cc_excl, num, D, DA_OTH, rt_cap_hourly, CCRE

OUT = D + "market_power/"
W0, W1 = "2026-02-01", "2026-10-09"
REF = {"1": 1.0, "15": 15.0}
EPS = 1e-9


def da_side(op):
    d = D + op + "/dam/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    res = []
    for n, cls in (("60d_DAM_Gen_Resource_Data", "gen"), ("60d_DAM_ESR_Data", "esr")):
        G = rd(n)
        res.append(pd.DataFrame({"h": G["Hour Ending"].values, "r": G["Resource Name"].values, "qse": G["QSE"].values, "cls": cls,
                                 "NS": num(G["NonSpin Awarded"]).fillna(0).values,
                                 "oth": G[DA_OTH].apply(num).fillna(0).sum(axis=1).values,
                                 "e": num(G["Awarded Quantity"]).fillna(0).values, "hsl": num(G.HSL).values,
                                 "st": G["Resource Status"].fillna("?").astype(str).values}))
    LD = rd("60d_DAM_Load_Resource_Data")
    lo = rd("60d_DAM_Load_Resource_ASOffers")
    lq = lo.drop_duplicates("Load Resource Name").set_index("Load Resource Name").QSE
    res.append(pd.DataFrame({"h": LD["Hour Ending"].values, "r": LD["Load Resource Name"].values,
                             "qse": LD["Load Resource Name"].map(lq).fillna("?load").values, "cls": "load",
                             "NS": num(LD["NonSpin Awarded"]).fillna(0).values,
                             "oth": LD[DA_OTH + ["ECRSMD Awarded"]].apply(num).fillna(0).sum(axis=1).values, "e": 0.0,
                             "hsl": num(LD["Max Power Consumption for Load Resource"]).values, "st": "?"}))
    R = pd.concat(res).groupby(["h", "r"]).agg(qse=("qse", "first"), cls=("cls", "first"), st=("st", "first"), NS=("NS", "sum"),
                                               oth=("oth", "sum"), e=("e", "sum"), hsl=("hsl", "max"))
    G0 = rd("60d_DAM_Gen_Resource_Data")
    pda = num(G0["NonSpin MCPC"]).groupby(G0["Hour Ending"]).median()
    B = []
    for o, rc in ((rd("60d_DAM_Generation_Resource_ASOffers"), "Generation Resource Name"), (rd("60d_DAM_ESR_ASOffers"), "Resource Name"),
                  (lo, "Load Resource Name")):
        for i in range(1, 6):
            if f"QUANTITY MW{i}" not in o:
                break
            p = num(o.get(f"PRICE{i} ONLINE NONSPIN")).fillna(num(o.get(f"PRICE{i} OFFLINE NONSPIN")))
            B.append(pd.DataFrame({"h": o["Hour Ending"].values, "r": o[rc].values, "p": p.values, "q": num(o[f"QUANTITY MW{i}"]).values}))
    AO = rd("60d_DAM_AS_Only_Offers")
    AO = AO[AO["AS Type"].astype(str).str.upper().str.startswith("NSP")]
    ak = ("ASO|" + AO["QSE Name"].astype(str) + "|" + AO["Offer ID"].astype(str)).values
    for i in range(1, 6):
        B.append(pd.DataFrame({"h": AO["Hour Ending"].values, "r": ak, "p": num(AO[f"AS Only Offer Price{i}"]).values,
                               "q": num(AO[f"AS Only Offer MW{i}"]).values}))
    B = pd.concat(B).dropna(subset=["p"])
    B = B[B.q > 0]
    B["pda"] = B.h.map(pda)
    X = pd.DataFrame({k: B[B.p <= v + EPS].groupby(["h", "r"]).q.sum() for k, v in REF.items()}
                     | {"pda": B[B.p <= B.pda + EPS].groupby(["h", "r"]).q.sum()}).fillna(0)
    X = X.join(R, how="left")
    nm = X.index.get_level_values(1).astype(str)
    aso = nm.str.startswith("ASO|")
    X.loc[aso, "cls"] = "aso"
    X.loc[aso, "qse"] = nm[aso].str.split("|").str[1]
    miss = X.qse.isna().mean()
    X = X.fillna({"qse": "?unmapped", "cls": "?", "st": "?", "NS": 0, "oth": 0, "e": 0, "hsl": np.inf})
    raw_pda = X.pda.groupby(level=0).sum()
    act = X.st.str.startswith("ON").values
    cap = rt_cap_hourly(op).reindex(X.index).fillna(np.inf).values
    for k in REF:
        X[f"raw{k}"] = X[k]
        X[k] = X[k] - cc_excl(X.index.get_level_values(0), nm, X[k].values, act)
    room = np.maximum(X.NS, np.minimum(np.maximum(0, X.hsl - X.e - X.oth), cap))
    X["net15"] = np.where(aso, X["15"], np.minimum(X["15"], room))
    SA = rd("60d_DAM_QSE_Self_Arranged_AS")
    sa = SA[["Total Self-Arranged AS NonSpin", "Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1)
    sa = sa.groupby([SA["Hour Ending"], SA["QSE"]]).sum()
    # portfolio: physical HSL per QSE, one configuration per combined-cycle train
    q = R.reset_index()
    tr = q.r.astype(str).str.extract(CCRE)[0]
    q["unit"] = tr.fillna(q.r)
    port = q.groupby(["qse", "unit"]).hsl.max().groupby(level=0).sum()
    qmap = q.drop_duplicates("r").set_index("r").qse
    return X, sa, port, qmap, raw_pda, pda, miss


def rt_side(op, pda):
    d = D + op + "/sced/"
    rd = lambda n: pd.read_parquet(d + n + ".parquet")
    st = []
    for n, cls in (("60d_SCED_Gen_Resource_Data", "gen"), ("60d_ESR_Data_in_SCED", "esr"), ("60d_Load_Resource_Data_in_SCED", "load")):
        x = rd(n)
        st.append(pd.DataFrame({"t": x["SCED Time Stamp"].values, "r": x["Resource Name"].values, "cls": cls,
                                "st": x["Telemetered Resource Status"].astype(str).values}))
    S = pd.concat(st).groupby(["t", "r"]).first()
    runs = pd.Index(S.index.get_level_values(0).unique())
    hr = pd.Series(pd.to_datetime(runs, format="%m/%d/%Y %H:%M:%S").hour + 1, index=runs)
    o = rd("60d_SCED_Resource_AS_OFFERS")
    o = o[o["SCED Timestamp"].isin(runs)]
    ns = "NSPIN" if "PRICE1_NSPIN" in o else "NS"
    P = np.stack([num(o[f"PRICE{i}_{ns}"]).values for i in range(1, 6)], 1)     # block 6 = ERCOT proxy, excluded
    Q = np.stack([num(o[f"QUANTITY_MW{i}"]).fillna(0).values for i in range(1, 6)], 1)
    Q = np.where(np.isnan(P), 0, Q)
    pr = o["SCED Timestamp"].map(hr).map(pda).values[:, None]
    c = {k: (Q * (P <= v + EPS)).sum(1) for k, v in REF.items()} | {"pda": (Q * (P <= pr + EPS)).sum(1)}
    X = pd.DataFrame({"t": o["SCED Timestamp"].values, "r": o["Resource Name"].values, **c}).groupby(["t", "r"]).max()
    raw_pda = X.pda.groupby(level=0).sum().reindex(runs).fillna(0)
    X = X.join(S, how="left").fillna({"cls": "?", "st": "?"})
    act = (X.st.str.startswith("ON") | (X.st == "STARTUP")).values
    for k in REF:
        X[k] = X[k] - cc_excl(X.index.get_level_values(0), X.index.get_level_values(1), X[k].values, act)
    return X, hr, raw_pda


def build(op):
    X, sa, port, qmap, raw_da, pda, miss = da_side(op)
    Y, hr, raw_rt = rt_side(op, pda)
    dec = pd.read_parquet(D + f"decomp_v5/{op}.parquet")
    h1 = dec.groupby("h").first()
    sa_h = sa.groupby(level=0).sum().reindex(h1.index).fillna(0)
    e_da = (raw_da.reindex(h1.index).fillna(0) + sa_h - h1.O_DA).abs().max()
    e_rt = (raw_rt + dec.set_index("t").SA_RT - dec.set_index("t").O_da).abs().max()
    assert e_da < 0.05 and e_rt < 0.5, f"{op}: loader disagrees with decomp_v5 (DA {e_da}, RT {e_rt})"
    # A. DA hour x QSE offers at $15 (self-arranged included for the RSI numerator)
    A = X.reset_index().groupby(["h", "qse"])[["15", "raw15", "net15"]].sum()
    sa.index.names = ["h", "qse"]
    A = A.join(sa.rename("sa"), how="outer").fillna(0).reset_index()
    A["Q_DA"] = A.h.map(h1.Q_DA)
    # B. hour x QSE x class offers at $1 and $15, both markets
    da = X.reset_index().groupby(["h", "qse", "cls"])[list(REF)].sum().add_prefix("da")
    Z = Y.reset_index()
    Z["h"] = Z.t.map(hr)
    Z["qse"] = Z.r.map(qmap).fillna("?unmapped")
    rt = Z.groupby(["h", "qse", "cls"])[list(REF)].sum().add_prefix("rt")
    nrun = hr.value_counts()
    rt = rt.div(nrun.reindex(rt.index.get_level_values(0)).values, axis=0)
    G = da.join(rt, how="outer").fillna(0).reset_index()
    for f, n in ((A, "rsi"), (G, "gap"), (port.rename("hsl").reset_index(), "port")):
        f.assign(op=op).to_parquet(OUT + f"{op}_{n}.parquet")
    print(f"{op} ok: loader check DA {e_da:.1e} RT {e_rt:.1e}; DA offer rows without resource data {miss:.3f}", flush=True)


def wls_fe(y, X, cell, w, cl):
    """WLS absorbing one fixed effect; CR1 day-clustered SE."""
    f = pd.DataFrame(np.c_[y, X])
    g = pd.Series(w).groupby(cell).transform("sum").values
    M = f - f.mul(w, axis=0).groupby(cell).transform("sum").div(g, axis=0)
    yy, XX = M.values[:, 0], M.values[:, 1:]
    XI = np.linalg.inv((XX * w[:, None]).T @ XX)
    b = XI @ (XX * w[:, None]).T @ yy
    u = yy - XX @ b
    sc = pd.DataFrame(XX * (w * u)[:, None]).groupby(cl).sum().values
    n, G, k = len(y), len(np.unique(cl)), XX.shape[1] + len(np.unique(cell))
    V = XI @ (sc.T @ sc) @ XI * G / (G - 1) * (n - 1) / (n - k)
    return b, np.sqrt(np.diag(V))


def report():
    J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
    P = J[(J.d >= W0) & (J.d <= W1)].copy()
    P["op"] = P.d.dt.strftime("%Y-%m-%d")
    Aday = P.groupby("op").NSPIN_R.max() >= 15
    NA, N = int(Aday.sum()), len(Aday)
    nonA_pop = (~Aday).groupby(pd.to_datetime(Aday.index).month).sum()
    ld = lambda n: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + f"*_{n}.parquet"))])
    S, G, port = ld("rsi"), ld("gap"), ld("port")
    days = pd.DataFrame(index=sorted(S.op.unique()))
    days["A"] = days.index.map(Aday).astype(bool)
    days["m"] = pd.to_datetime(days.index).month
    nonA_s = days[~days.A].groupby("m").size()
    days["w"] = np.where(days.A, (NA / N) / days.A.sum(), ((N - NA) / N) * days.m.map(nonA_pop / (N - NA)) / days.m.map(nonA_s))
    assert len(days) == 162, len(days)

    T = pd.read_csv(D + "test2_full.csv")
    T["on"] = ((T.curve_rt - T.rt).abs() <= np.maximum(.25, .2 * T.rt)) & ((T.curve_da - T.da).abs() <= np.maximum(.25, .2 * T.da))
    H = P[P.op.isin(days.index)].set_index(["op", "h"])
    H = H.assign(spread=H.NSPIN_D - H.NSPIN_R, E=H.E_D - H.E_R).join(T.set_index(["op", "h"])[["on"]])
    for v, col in (("", "15"), ("_raw", "raw15"), ("_net", "net15")):
        S["o"] = S[col] + S.sa
        tot = S.groupby(["op", "h"]).o.transform("sum")
        S["rsi_q" + v] = (tot - S.o) / S.Q_DA
        H["rsi" + v] = S.groupby(["op", "h"])["rsi_q" + v].min()
        if not v:
            S["sh"] = S.o / tot
            g = S.groupby(["op", "h"]).sh
            H["hhi"] = 1e4 * g.apply(lambda s: (s ** 2).sum())
            H["top3"] = g.apply(lambda s: s.nlargest(3).sum())
    H["Q_DA"] = S.groupby(["op", "h"]).Q_DA.first()
    H = H.reset_index()
    H["w"] = H.op.map(days.w)
    n0 = len(H)
    H = H.dropna(subset=["spread", "E", "rsi", "Q_DA"])
    wm = lambda x: np.average(x, weights=H.w)
    print(f"days {len(days)}, hours {len(H)} (dropped {n0 - len(H)})")
    qs = [.05, .25, .5, .75, .95]
    print(f"\n1. CONCENTRATION, DA Non-Spin offers <= $15: HHI mean {wm(H.hhi):.0f}, quantiles {H.hhi.quantile(qs).round(0).tolist()}; "
          f"top-3 share mean {wm(H.top3):.3f}, quantiles {H.top3.quantile(qs).round(3).tolist()}")

    cell = (H.d.dt.month * 100 + H.h).values
    print("\n2. PIVOTALITY")
    verdict = None
    for v, lab in (("", "PRIMARY (CC siblings excluded)"), ("_raw", "sensitivity: raw offers"), ("_net", "sensitivity: deliverable offers")):
        r = H["rsi" + v]
        piv = (r < 1).astype(float)
        on = H.on.fillna(False).astype(bool)
        usd = H.w * H.spread * H.Q_DA
        share = usd[on & (piv > 0)].sum() / usd[on].sum()
        print(f" {lab}: RSI quantiles {r.quantile(qs).round(2).tolist()}; pivotal hours {wm(piv):.3f} (n {int(piv.sum())}); "
              f"pivotal share of on-curve spread dollars {share:.3f}")
        out = {}
        for nm, x in (("1{pivotal}", piv), ("RSI", r)):
            xd = pd.Series(x.values).groupby(cell).transform(lambda s: s - s.mean()).abs().max()
            if xd < 1e-9:
                print(f"   {nm}: NOT IDENTIFIED (no within-cell variation)")
                continue
            b, se = wls_fe(H.spread.values, np.c_[x.values, H.E.values], cell, H.w.values, H.op.values)
            out[nm] = b[0] / se[0] if se[0] > 0 else np.nan
            print(f"   {nm}: coef {b[0]:+.3f} (se {se[0]:.3f}, t {b[0] / se[0]:+.2f}); energy-spread coef {b[1]:+.3f} (t {b[1] / se[1]:+.2f})")
            if nm == "1{pivotal}":
                ok = b[0] > 0 and b[0] / se[0] >= 2 and share > 1 / 3
        if "1{pivotal}" not in out:
            ok = False
        if not v:
            verdict = ok
        else:
            print(f"   (would {'meet' if ok else 'not meet'} the rule)")
    print(" READING RULE:", "MARKET POWER IS A COMPETING EXPLANATION (abstract)" if verdict else "ROBUSTNESS SECTION ONLY")

    print("\n3. OFFER-BASED QSE CUT")
    G["w"] = G.op.map(days.w) / 24
    pf = port.groupby("qse").hsl.sum() / len(days)
    S["w"] = S.op.map(days.w) / 24
    S["pv"] = (S.rsi_q < 1).astype(float)
    pfq = (S.pv * S.w).groupby(S.qse).sum() / days.w.sum()
    for p in ("1", "15"):
        G["d"] = G["rt" + p] - G["da" + p]
        K = G.groupby(["op", "h", "qse"])
        dq = K.d.transform("sum")
        pos = G.d.clip(lower=0)
        sp = pos.groupby([G.op, G.h, G.qse]).transform("sum")
        G["a"] = np.where(dq > 0, dq * pos / sp.where(sp > 0, 1), 0) * G.w       # positive QSE gap, pro rata over classes with d > 0
        s = G.groupby("qse").a.sum().sort_values(ascending=False)
        sh = s / s.sum()
        bat = G[G.cls == "esr"].a.sum() / s.sum()
        hhi, top3 = 1e4 * (sh ** 2).sum(), sh.head(3).sum()
        net = (G.d * G.w).sum()
        print(f" p = ${p}{' (PRIMARY)' if p == '1' else ''}: net offer gap {net:+.0f} MW, positive gap {s.sum():.0f} MW; HHI {hhi:.0f}; top-3 {top3:.3f}; "
              f"top-10 {sh.head(10).sum():.3f}; QSEs {int((sh > 0).sum())}; battery share {bat:.3f}; unmapped {sh.get('?unmapped', 0):.4f}")
        t3 = sh.head(3).index
        for q in t3:
            qb = G[(G.qse == q) & (G.cls == "esr")].a.sum() / s[q]
            print(f"    {q}: share {sh[q]:.3f}, portfolio {pf.get(q, np.nan):,.0f} MW HSL, DA-pivotal {pfq.get(q, 0):.3f} of hours, battery share {qb:.3f}")
        r = ("POINTS TO MARKET POWER" if top3 > .5 and all(pfq.get(q, 0) >= .1 for q in t3) else
             "POINTS TO OPTION VALUE / SOC RISK" if hhi < 1000 and bat > .7 else "MIXED")
        print(f"    reading: {r}")
    H.drop(columns=["d"]).to_csv(D + "market_power_hourly.csv", index=False)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "build":
        for op in sys.argv[2:]:
            build(op)
    else:
        report()
