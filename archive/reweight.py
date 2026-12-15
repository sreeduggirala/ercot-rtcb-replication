"""Reweighting variants for E[AORDC(X)] to the post-battery system. Input: sced_X.pkl from counterfactual.py."""
import pandas as pd,numpy as np
from scipy.stats import norm
A=lambda x:np.where(x<3000,5000.,5000*norm.sf((x-3675)/1524))
d=pd.read_pickle("data/ercot_peak/ordc/sced_X.pkl");d=d[d.index<"2025-12-05"]
wm=lambda s,w:float((s*w).sum()/w.sum())
H=d[d.index<"2024-10-01"];T=d[d.index>="2024-10-01"]
d["mh"]=d.index.month*100+d.index.hour;H=d[d.index<"2024-10-01"];T=d[d.index>="2024-10-01"]
print("history Jun15-Sep24 E[AORDC]=%.3f  today(Oct24-Dec25) E[AORDC]=%.3f"%(wm(H.a,H.w),wm(T.a,T.w)))
# V1 frequency x severity (report: low-capacity frequency fell 10x, severity unchanged)
for thr in(6000,7000,8000):
    fH=wm((H.X<thr)*1.,H.w);fT=wm((T.X<thr)*1.,T.w);S=wm(H.a[H.X<thr],H.w[H.X<thr]);rest=wm(T.a*(T.X>=thr),T.w)
    print(f"V1 thr {thr}: f_hist {fH:.4f} f_today {fT:.5f} ratio {fT/fH:.3f} | severity E[A|X<thr] {S:.0f} -> E_today {fT*S+rest:.3f}; with report ratio 1.38/13.31: {fH*0.1037*S+rest:.3f}")
# V2 recentre each year on today's month-hour median, additive (keeps MW size of shocks) vs multiplicative (keeps % size)
ref=T.groupby("mh").X.median();o={}
for yr,x in H.groupby(H.index.year):
    m=x.groupby("mh").X.median();r=ref.reindex(x.mh).values;mm=m.reindex(x.mh).values
    o[yr]=(wm(pd.Series(A(x.X.values+r-mm)),pd.Series(x.w.values)),wm(pd.Series(A(x.X.values*r/mm)),pd.Series(x.w.values)))
o=pd.DataFrame(o,index=["additive","multiplicative"]).T;print("V2 by shock-year");print(o.round(3).to_string());print("mean",o.mean().round(3).to_dict(),"ex-2021",o.drop(2021).mean().round(3).to_dict())
# V3 bootstrap of 'today' by weekly blocks to show how little 14 months pins the tail
rng=np.random.default_rng(0);wk=T.groupby(T.index.to_period("W")).apply(lambda x:((x.a*x.w).sum(),x.w.sum()))
v=np.array(wk.tolist());bs=[(lambda i:v[i,0].sum()/v[i,1].sum())(rng.integers(0,len(v),len(v))) for _ in range(5000)]
print("V3 today block-bootstrap E[AORDC] p5/p50/p95:",np.percentile(bs,[5,50,95]).round(3),"max week",(v[:,0]/v[:,1]).max().round(2))
# post-Feb DA-RT spread per product: mean, HAC t (14-day), share of total from best 10 days
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]);J=J[J.d>="2026-02-01"]
for k in["REGUP","REGDN","RRS","ECRS","NSPIN"]:
    s=(J[k+"_D"]-J[k+"_R"]).groupby(J.d).mean().values;u=s-s.mean();n=len(s);v=u@u/n
    for l in range(1,15):v+=2*(1-l/15)*(u[l:]@u[:-l])/n
    print(k,"spread %.3f HAC t %.1f median-day %.3f"%(s.mean(),s.mean()/np.sqrt(v/n),np.median(s)))
