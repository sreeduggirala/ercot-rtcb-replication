"""Rebuild per-product ASDCs from Protocol 4.4.12(7) + the 2026 AS Plan table, validate against ERCOT's posted DAM/SCED
ASDCs (report 24893, Nov-Dec 2026). Run from the repository root."""
import pandas as pd,numpy as np,glob,warnings;warnings.filterwarnings("ignore")
from scipy.stats import norm
VOLL,MCL=5000.,3000
def plan_table():
    x=pd.read_excel("data/as_quantities_2026.xlsx",sheet_name=None,header=None)
    out={}
    for k,s in{"REGUP":"2026 Regulation Up","REGDN":"2026 Regulation Down","RRS":"2026 RRS","NSPIN":"2026 NSRS","ECRS":"2026 ECRS"}.items():
        d=x[s];r=d.index[d[0].astype(str).str.strip()=="HE"][0];t=d.iloc[r+1:r+25,:13].copy();t.columns=["h"]+list(range(1,13))
        out[k]=t.set_index("h").astype(float)
    return out
PT=plan_table()
def plan(m,h):return {k:PT[k].loc[h,m] for k in PT}
A=lambda x:VOLL*norm.sf((x-3675)/1524)
SEG=np.arange(MCL+1,20000);SP=np.round(A(SEG),2);SEG=SEG[SP>0.01];SP=SP[SP>0.01]   # 1-MW AORDC segments past MCL
def asdc(p):
    RU,RR,EC,NS=p["REGUP"],p["RRS"],p["ECRS"],p["NSPIN"]
    a=.9*RU+.9*RR+.3*EC+10
    if a<MCL:ru,ec,rr=.9*RU,.3*EC,.9*RR;ns=MCL-ru-rr-ec
    elif .9*RU+.9*RR+40+10>MCL:ru,ec,ns=.9*RU,40,10;rr=.9*RR-(.9*RR+.9*RU-(MCL-40-10))
    else:ru=.9*RU;ex=.9*RU+.9*RR+.3*EC-(MCL-10);rr=.9*RR-.5*ex;ec=.3*EC-.5*ex;ns=10
    free=np.ones(len(SEG),bool);take={}
    for k,need,pmin in(("REGUP",RU-ru,250),("RRS",RR-rr,100)):
        cand=np.where(free&(SP>=pmin))[0];n=int(round(max(need,0)))
        idx=cand[np.round(np.linspace(0,len(cand)-1,min(n,len(cand)))).astype(int)] if n>0 else np.array([],int)
        free[idx]=False;take[k]=idx
    rest=np.where(free)[0];ne,nn=int(round(max(EC-ec,0))),int(round(max(NS-ns,0)));e=[];s=[];i=0
    while i<len(rest) and (len(e)<ne or len(s)<nn):
        if len(e)<ne:e.append(rest[i]);i+=1
        if i<len(rest) and len(s)<nn:s.append(rest[i]);i+=1
    take["ECRS"]=np.array(e,int);take["NSPIN"]=np.array(s+list(rest[i:]),int)
    cap={"REGUP":(ru,VOLL+4052),"RRS":(rr,VOLL+2051),"ECRS":(ec,VOLL+50),"NSPIN":(ns,VOLL)}
    C={}
    for k,(q0,p0) in cap.items():
        pr=np.sort(SP[take[k]])[::-1];q=q0+np.arange(1,len(pr)+1)
        if k in("ECRS","NSPIN"):pr=np.where(q<=p[k],np.maximum(pr,15),pr)
        C[k]=(np.r_[0,q0,q],np.r_[p0,p0,pr])
    return C
def price_at(C,q):Q,P=C;i=np.searchsorted(Q,q,side="left");return P[min(i,len(P)-1)]
if __name__=="__main__":
    c=pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/posted/24893/*"))]).drop_duplicates(["DeliveryDate","HourEnding","ASType","DemandCurvePoint"],keep="last")
    c["d"]=pd.to_datetime(c.DeliveryDate);c["h"]=c.HourEnding.str[:2].astype(int)
    # plan check vs posted 12316
    p=pd.concat([pd.read_csv(f) for f in glob.glob("data/posted/12316/*")]).drop_duplicates(["DeliveryDate","HourEnding","AncillaryType"],keep="last")
    p["d"]=pd.to_datetime(p.DeliveryDate);p["h"]=p.HourEnding.str[:2].astype(int)
    p["tab"]=[PT[a].loc[h,d.month] for a,h,d in zip(p.AncillaryType,p.h,p.d)];print("AS Plan table vs posted 12316: max abs diff",(p.tab-p.Quantity).abs().max(),"rows",len(p))
    rows=[]
    for (d,h),g in c.groupby(["d","h"]):
        C=asdc(plan(d.month,h))
        for k in("NSPIN","ECRS","RRS","REGUP"):
            gg=g[g.ASType==k].sort_values("DemandCurvePoint");Q,P=gg.Quantity.values,gg.Price.values
            grid=np.linspace(1,Q.max(),200)
            post=np.array([P[min(np.searchsorted(Q,q,side="left"),len(P)-1)] for q in grid]);mine=np.array([price_at(C[k],q) for q in grid])
            rows.append(dict(d=d,h=h,k=k,Qend_post=Q.max(),Qend_mine=C[k][0][-1],mad=np.median(np.abs(post-mine)),p95=np.quantile(np.abs(post-mine),.95),rel_p95=np.quantile(np.abs(post-mine)/np.maximum(post,1),.95)))
    R=pd.DataFrame(rows);print(R.groupby("k")[["mad","p95","rel_p95"]].describe(percentiles=[.5,.9]).round(3).T.to_string())
    print("curve-end quantity ratio mine/posted:",R.assign(r=R.Qend_mine/R.Qend_post).groupby("k").r.describe()[["min","50%","max"]].round(3).to_dict())
