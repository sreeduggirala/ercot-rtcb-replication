"""Follow-up 2 (2026-12-08): (1) compare DA-RT spread to the MISSING tail (expected scarcity minus scarcity the
sample already paid); (2) Reg-Down as the non-scarcity baseline, and product ranking vs tail exposure.
Run from probes/."""
import pandas as pd,numpy as np,glob
K=["REGUP","REGDN","RRS","ECRS","NSPIN"]
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]);S=J[J.d>="2026-02-01"].copy()
# --- mildness: is the sample as mild as the Oct24-Dec25 'today' window? (EIA hourly ERCOT demand)
e=pd.concat([pd.read_csv(f,header=None,names=["d","h","f","a"]) for f in sorted(glob.glob("data/ercot_peak/eia/e_20*.csv"))])
e["d"]=pd.to_datetime(e.d);e["a"]=pd.to_numeric(e.a,errors="coerce");pk=e.groupby("d").a.max()
def stress(a,b):
    p=pk[a:b];s=p[p.index.month.isin([6,7,8,9])]
    return dict(days=len(p),summer_days_gt80GW=int((s>80000).sum()),summer_days=len(s),p99_hourly_load=round(e.set_index("d")[a:b].a.quantile(.99)),winter_max=round(p[p.index.month.isin([12,1,2])].max()))
for lab,(a,b) in {"2023":("2023-01-01","2023-12-31"),"today Oct24-Dec4 25":("2024-10-01","2025-12-04"),"sample Feb-Dec5 26":("2026-02-01","2026-12-05")}.items():print(lab,stress(a,b))
# --- realized scarcity payout in sample per product: hours with RT>=$15, RT above the normal-hour mean
rows={}
for k in K:
    D,R=S[k+"_D"],S[k+"_R"];sc=R>=15;base=R[~sc].mean()
    pay=((R-base).clip(lower=0)*sc).mean()
    rows[k]=dict(DA=D.mean(),RT=R.mean(),spread=(D-R).mean(),share_RT_ge15=sc.mean(),payout_realized=pay,collected=(D-R).mean()+pay,
                 spread_normal_hours=(D-R)[~sc].mean()*(~sc).mean(),rel_spread=(D-R).mean()/D.mean())
T=pd.DataFrame(rows).T;print("\nper product, post-Feb (hourly):");print(T.round(3).to_string())
# --- (1) missing tail. E variants (uniform AORDC(X) model, KILL_TEST.md) and today's window as the sample analog
E={"today":0.131,"V2 add ex21":0.096,"V2 add":0.124,"V1 7k":0.211,"V1 8k":0.337,"V2 mult ex21":0.207,"2023 shock (add)":0.450,"report ratio":1.22,"V2 mult w/ Uri":1.13}
print("\n(A) uniform model: missing tail = E - E_today(0.131); premium = spread - missing")
A=pd.DataFrame({v:T.spread-(e_-0.131) for v,e_ in E.items()}).T;A.insert(0,"missing",[e_-0.131 for e_ in E.values()]);print(A.round(2).to_string())
print("\n(B) product-scaled: missing_k = payout_k x (E/E_today - 1)  [each product's tail scales like the aggregate]")
B=pd.DataFrame({v:T.spread-T.payout_realized*(e_/0.131-1) for v,e_ in E.items()}).T;print(B.round(2).to_string())
# --- (2) Reg-Down baseline
b=T.loc["REGDN"];print("\n(2) spread minus Reg-Down baseline: absolute ($%.2f) and relative (%.0f%% of DA)"%(b.spread,b.rel_spread*100))
print(pd.DataFrame({"spread":T.spread,"minus_abs":T.spread-b.spread,"minus_rel":T.spread-b.rel_spread*T.DA,"payout_realized":T.payout_realized,"RT>=15 share":T.share_RT_ge15}).round(3).to_string())
print("rank corr(spread-baseline, realized payout) over 4 carved products:",
      round(pd.Series((T.spread-b.spread).drop("REGDN")).rank().corr(T.payout_realized.drop("REGDN").rank()),2))
