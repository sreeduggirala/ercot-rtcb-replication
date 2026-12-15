"""Non-Spin mechanism check (2026-12-08): do DA and RT clear on the same ASDC, and where relative to the AS Plan?
Inputs (MIS keeps ~30 days, copied to data/ercot_peak/rtcb_q/): 24893 DAMSCEDASDC (ASDC curves, one set for DAM+SCED),
24888 DAMASSOLD (ONNS+OFFNS), 12316 AS Plan, RT 15-min MCPC. Implied quantity = last curve point priced >= clearing price.
Run from probes/."""
import pandas as pd,numpy as np,glob,sys
Q="data/ercot_peak/rtcb_q/"
c=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(Q+"24893/*"))]).drop_duplicates(["DeliveryDate","HourEnding","ASType","DemandCurvePoint"],keep="last")
c=c[c.ASType=="NSPIN"];c["d"]=pd.to_datetime(c.DeliveryDate);c["h"]=c.HourEnding.str[:2].astype(int)
p=pd.concat([pd.read_csv(f) for f in glob.glob(Q+"12316/*")]).drop_duplicates(["DeliveryDate","HourEnding","AncillaryType"],keep="last")
p=p[p.AncillaryType=="NSPIN"].assign(d=lambda x:pd.to_datetime(x.DeliveryDate),h=lambda x:x.HourEnding.str[:2].astype(int)).set_index(["d","h"]).Quantity.rename("plan")
s=pd.concat([pd.read_csv(f) for f in glob.glob(Q+"24888/*")]).drop_duplicates(["DeliveryDate","HourEnding","ASType"],keep="last")
s=s[s.ASType.isin(["ONNS","OFFNS"])].assign(d=lambda x:pd.to_datetime(x.DeliveryDate),h=lambda x:x.HourEnding.str[:2].astype(int)).groupby(["d","h"]).Quantity.sum().rename("q_da")
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]).set_index(["d","h"])[["NSPIN_D","NSPIN_R"]]
rt=pd.read_pickle(Q+"rt15_mcpc.pkl");rt=rt[rt["AS Type"]=="NSPIN"].assign(d=lambda x:pd.to_datetime(x["Delivery Date"]),h=lambda x:x["Delivery Hour"].astype(int))
curves={k:(g.sort_values("DemandCurvePoint").Quantity.values,g.sort_values("DemandCurvePoint").Price.values) for k,g in c.groupby(["d","h"])}
def val(k,q):
    Q,P=curves[k];i=np.searchsorted(Q,q,side="right")-1;return P[max(0,min(i,len(P)-1))]
def qrange(k,pr):  # quantities on the curve at which curve price == pr (within 0.5c)
    Q,P=curves[k];m=np.abs(P-pr)<=0.005
    return (Q[m].min(),Q[m].max()) if m.any() else (np.nan,np.nan)
D=pd.concat([s,p],axis=1).join(J,how="inner").dropna()
D=D[[k in curves for k in D.index]]
D["r_da"]=D.q_da/D.plan
D["curve_at_qda"]=[val(k,q) for k,q in zip(D.index,D.q_da)]
D["curve_end_q"]=[curves[k][0][-1] for k in D.index];D["end_r"]=D.curve_end_q/D.plan
print("hours",len(D),"days",D.index.get_level_values(0).nunique(),D.index.get_level_values(0).min().date(),D.index.get_level_values(0).max().date())
print("\nDA cleared / plan quantiles:",D.r_da.quantile([.05,.25,.5,.75,.95]).round(3).to_dict(),"share >1.001:",round((D.r_da>1.001).mean(),3),"share <0.999:",round((D.r_da<0.999).mean(),3))
print("curve end / plan quantiles:",D.end_r.quantile([.05,.5,.95]).round(3).to_dict())
print("\nDA MCPC vs curve value at DA qty: corr",round(np.corrcoef(D.NSPIN_D,D.curve_at_qda)[0,1],3),"median abs diff",round((D.NSPIN_D-D.curve_at_qda).abs().median(),3))
b=pd.cut(D.r_da,[0,.999,1.001,1.1,1.3,9],labels=["<plan","=plan","1-1.1","1.1-1.3",">1.3"])
print("\nby DA qty/plan bucket: share, mean DA price, mean RT price(hourly), mean spread")
print(D.groupby(b,observed=True).apply(lambda x:pd.Series({"share":len(x)/len(D),"DA":x.NSPIN_D.mean(),"RT":x.NSPIN_R.mean(),"spread":(x.NSPIN_D-x.NSPIN_R).mean()})).round(3).to_string())
print("\nwindow means: DA",D.NSPIN_D.mean().round(3),"RT",D.NSPIN_R.mean().round(3),"spread",(D.NSPIN_D-D.NSPIN_R).mean().round(3))
# RT 15-min: classify interval price as past-plan tail (<=0.16+), at-plan step (0.17..14.99), floor (15), above floor
R=rt.set_index(["d","h"]).join(D[["plan"]],how="inner")
pr=R.MCPC.astype(float)
cls=pd.cut(pr,[-1,0.165,14.995,15.005,1e9],labels=["tail<=0.16","step 0.17-15","floor 15",">15"])
print("\nRT 15-min Non-Spin price class (window):");print(pd.DataFrame({"share":cls.value_counts(normalize=True),"mean_px":pr.groupby(cls,observed=True).mean(),"contrib":pr.groupby(cls,observed=True).sum()/len(pr)}).round(3).to_string())
def inv(k,pr):
    Q,P=curves[k]
    # quantity where curve crosses price pr (curve is non-increasing): last point with P>=pr
    m=np.where(P>=pr-1e-9)[0]
    return Q[m[-1]] if len(m) else 0.0
D["q_da_impl"]=[inv(k,x) for k,x in zip(D.index,D.NSPIN_D)]
D["impl_r"]=D.q_da_impl/D.plan
print("\nsample hours: plan, DA sold, DA px, curve@DA sold, implied q at DA px")
print(D.sample(12,random_state=1)[["plan","q_da","NSPIN_D","curve_at_qda","q_da_impl","r_da","impl_r"]].round(2).to_string())
print("\nDA implied qty/plan quantiles",D.impl_r.quantile([.05,.25,.5,.75,.95]).round(3).to_dict())
R["k"]=list(zip(R.index.get_level_values(0),R.index.get_level_values(1)))
R["q_rt_impl"]=[inv(k,x) for k,x in zip(R.k,R.MCPC.astype(float))]
R["rt_r"]=R.q_rt_impl/R.plan
print("RT implied qty/plan quantiles",R.rt_r.quantile([.05,.25,.5,.75,.95]).round(3).to_dict(),"share>1.001",round((R.rt_r>1.001).mean(),3))
