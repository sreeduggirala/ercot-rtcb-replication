"""POST HOC diagnostic of Pilot Test 1 failure (not pre-declared). Run from probes/."""
import pandas as pd,numpy as np,sys
sys.path.insert(0,"oems_probes/rtcb_premium");from asdc_rebuild import asdc,plan
T=pd.read_csv("data/ercot_peak/disc60/pilot_da.csv");T=T[T["var"]=="residual"].copy()
def dem(C,q):Qd,Pd=C;i=np.searchsorted(Qd,q,side="left");return Pd[i] if i<len(Pd) else 0.0
T["curve_at_qact"]=[dem(asdc(plan(pd.Timestamp(o).month,h))["NSPIN"],q) for o,h,q in zip(T.op,T.h,T.q_act)]
T["plan"]=[plan(pd.Timestamp(o).month,h)["NSPIN"] for o,h in zip(T.op,T.h)]
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]);J["op"]=J.d.dt.strftime("%Y-%m-%d");T=T.merge(J[["op","h","E_D"]],on=["op","h"],how="left")
print("curve evaluated at ACTUAL quantity vs MCPC: median abs diff %.3f, share within max(.25,20%%): %.2f"%((T.curve_at_qact-T.mcpc).abs().median(),((T.curve_at_qact-T.mcpc).abs()<=np.maximum(.25,.2*T.mcpc)).mean()))
T["fail"]=~T.ok.astype(bool);T["q_over"]=(T.q_hat-T.q_act)
print(T.groupby("fail").agg(n=("h","size"),mcpc=("mcpc","mean"),p_hat=("p_hat","mean"),q_over_MW=("q_over","mean"),q_act_over_plan=("q_act",lambda s:(s/T.loc[s.index,"plan"]).median()),E_D=("E_D","mean")).round(2).to_string())
print("fail share by DA energy price tercile:",T.groupby(pd.qcut(T.E_D,3)).fail.mean().round(2).to_dict())
print("corr(q_over, E_D) %.2f"%T[["q_over","E_D"]].corr().iloc[0,1])
