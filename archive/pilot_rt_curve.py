"""Pilot Test 2 (pre-declared): does RT Non-Spin price sit on the posted/rebuilt curve at the RT cleared quantity? Run from probes/."""
import pandas as pd,numpy as np,zipfile,sys
sys.path.insert(0,"oems_probes/rtcb_premium");from asdc_rebuild import asdc,plan
R="data/ercot_peak/disc60/raw/";days=open("data/ercot_peak/disc60/pilot_days.txt").read().split()
num=lambda s:pd.to_numeric(s,errors="coerce")
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]);J["op"]=J.d.dt.strftime("%Y-%m-%d")
def dem(C,q):Qd,Pd=C;i=np.searchsorted(Qd,q,side="left");return Pd[i] if i<len(Pd) else 0.0
def inv(C,p):Qd,Pd=C;m=np.where(np.asarray(Pd)>=p-1e-9)[0];return Qd[m[-1]] if len(m) else 0.0
rows=[]
for op in days:
    z=zipfile.ZipFile(R+f"sced_{op}.zip");parts=[]
    for key in("60d_SCED_Gen_Resource_Data","60d_ESR_Data_in_SCED","60d_Load_Resource_Data_in_SCED"):
        n=[x for x in z.namelist() if key in x][0]
        for d in pd.read_csv(z.open(n),usecols=["SCED Time Stamp","AS Awards NSPIN"],chunksize=1_000_000):
            parts.append(d.assign(a=num(d["AS Awards NSPIN"])).groupby("SCED Time Stamp").a.sum())
    Q=pd.concat(parts).groupby(level=0).sum()
    n=[x for x in z.namelist() if "SCED_QSE_Self_Arranged" in x][0];S=pd.read_csv(z.open(n))
    sa=S[["NSPIN","NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(S["SCED Time Stamp"]).sum()
    D=pd.DataFrame({"aw":Q}).join(sa.rename("sa"),how="left").fillna(0);D["q"]=D.aw+D.sa
    t=pd.to_datetime(D.index,format="%m/%d/%Y %H:%M:%S");D["h"]=t.hour+1
    D["curve_q"]=[dem(asdc(plan(pd.Timestamp(op).month,h))["NSPIN"],q) for h,q in zip(D.h,D.q)]
    H=D.groupby("h").agg(q=("q","mean"),curve_q=("curve_q","mean"),aw=("aw","mean"),sa=("sa","mean"),runs=("q","size"))
    rt=J[J.op==op].set_index("h").NSPIN_R;da=J[J.op==op].set_index("h").NSPIN_D
    H["rt"]=rt;H["da"]=da;H["q_inv_rt"]=[inv(asdc(plan(pd.Timestamp(op).month,h))["NSPIN"],p) for h,p in zip(H.index,H.rt)]
    H["op"]=op;rows.append(H.reset_index())
T=pd.concat(rows);T["ok"]=(T.curve_q-T.rt).abs()<=np.maximum(.25,.2*T.rt)
T.to_csv("data/ercot_peak/disc60/pilot_rt_curve.csv",index=False)
print("share of hours on curve: %.3f (rule >=0.80) -> %s"%(T.ok.mean(),"HOLDS" if T.ok.mean()>=.8 else "DOES NOT HOLD"))
print("median |curve(Q_RT) - RT MCPC| %.3f; mean curve(Q_RT) %.2f vs mean RT %.2f; median Q_RT/Q_inv(RT) %.3f"%((T.curve_q-T.rt).abs().median(),T.curve_q.mean(),T.rt.mean(),(T.q/T.q_inv_rt).median()))
print(T.groupby("op").agg(on_curve=("ok","mean"),rt=("rt","mean"),curve_q=("curve_q","mean"),q=("q","mean"),sa=("sa","mean"),runs=("runs","mean")).round(2).to_string())
print("fail hours by RT price tercile:",T.groupby(pd.qcut(T.rt,3,duplicates="drop")).ok.apply(lambda s:1-s.mean()).round(2).to_dict())
