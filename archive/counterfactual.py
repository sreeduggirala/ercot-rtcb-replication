"""Kill test: expected RT AS scarcity price under today's AORDC applied to 2015-2025 reserve history, with reweighting.
AORDC(X) = VOLL * sf((X-3000-675)/1524), VOLL=5000, =VOLL below MCL 3000 (rebuilt exactly from ERCOT's posted table).
X = RTOLCAP + RTOFFCAP per SCED interval (Protocol 4.4.12(6)(a)). Under the blended disaggregation the union of ASDC
segments is the AORDC, so with homogeneous reserve supply each product's marginal scarcity value is ~AORDC(X)."""
import pandas as pd,numpy as np,glob
from scipy.stats import norm
P="data/ercot_peak/ordc/"
A=lambda x:np.where(x<3000,5000.,5000*norm.sf((x-3675)/1524))
fs=sorted(glob.glob(P+"sced/RTM_ORDC_REL_DPLY_PRC_ADDR_RSRV_*.pkl"))
d=pd.concat([pd.read_pickle(f)[["SCED Timestamp","RTOLCAP","RTOFFCAP","RTORPA","RTOFFPA","System Lamda"]] for f in fs],ignore_index=True)
d.columns=["t","on","off","orpa","offpa","lam"];d["t"]=pd.to_datetime(d.t)
for c in["on","off","orpa","offpa","lam"]:d[c]=pd.to_numeric(d[c],errors="coerce")
d=d.dropna().drop_duplicates("t").set_index("t").sort_index();d=d[d.index<"2025-12-05"]
d["X"]=d.on+d.off;d["a"]=A(d.X.values)
# time-weight: SCED intervals are irregular; weight by duration to next interval, capped at 15 min
dt=d.index.to_series().diff().shift(-1).dt.total_seconds().clip(upper=900).fillna(300);d["w"]=dt.values
d.to_pickle(P+"sced_X.pkl")
wm=lambda s,w:(s*w).sum()/w.sum()
y=d.index.year;g=d.groupby(y)
T=pd.DataFrame({"E_AORDC":g.apply(lambda x:wm(x.a,x.w)),"E_RTORPA":g.apply(lambda x:wm(x.orpa,x.w)),
  "X_p50":g.X.median(),"X_p1":g.X.quantile(.01),"X_p01":g.X.quantile(.001),"frac_X<7k":g.apply(lambda x:wm((x.X<7000).astype(float),x.w)),
  "frac_X<5k":g.apply(lambda x:wm((x.X<5000).astype(float),x.w))})
print(T.round(3).to_string())
fit=d[(d.index>="2014-06-01")&(d.index<"2025-09-01")]
print("\nE[AORDC] Jun14(2015)-Aug25 fit window:",round(wm(fit.a,fit.w),3)," E[RTORPA]:",round(wm(fit.orpa,fit.w),3))
uri=(d.index>="2021-02-14")&(d.index<"2021-02-20")
print("ex-Uri:",round(wm(fit.a[~uri[:len(fit)]] if False else d.a[~uri&(d.index<'2025-09-01')],d.w[~uri&(d.index<'2025-09-01')]),3))
last=d["2024-10-01":];print("final ORDC period E[AORDC]:",round(wm(last.a,last.w),3),"E[RTORPA]:",round(wm(last.orpa,last.w),3))
# reweighting 1: recenter each historical year's X on the final-ORDC-period level by month-hour medians (keeps each year's shocks)
d["mh"]=d.index.month*100+d.index.hour
ref=last.groupby("mh").X.median()
out={}
for yr,x in d.groupby(y):
    if yr>=2025:continue
    shift=(ref-x.groupby("mh").X.median()).reindex(x.mh).values
    out[yr]=wm(pd.Series(A(x.X.values+shift)),pd.Series(x.w.values))
R=pd.Series(out);print("\nrecentered on Oct24-Dec25 month-hour medians, E[AORDC] by shock-year:");print(R.round(3).to_string())
print("mean across years:",R.mean().round(3),"ex-2021:",R.drop(2021).mean().round(3),"median:",R.median().round(3))
# reweighting 2: shift by tail ratio -- scale each year's scarcity mass by today's/that-year's frequency of X<7k
print("\nlast-period frac X<7k:",round(wm((last.X<7000).astype(float),last.w),4))
