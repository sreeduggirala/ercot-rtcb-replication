"""Pre-declared: historical expected energy DA-RT spread (HB_HUBAVG) and implied AS spreads; extreme-day pass-through. Run from the repository root."""
import pandas as pd,numpy as np
P=pd.read_pickle("data/hub/hubavg_hourly.pkl");P["s"]=P.E_D-P.E_R
J=pd.read_csv("data/rtcb_as_panel.csv",parse_dates=["d"]).set_index(["d","h"])
c=J[["E_D","E_R"]].join(P[["E_D","E_R"]],rsuffix="_hub",how="inner");print("check vs panel: n",len(c),"max abs diff DA %.3f RT %.3f"%((c.E_D-c.E_D_hub).abs().max(),(c.E_R-c.E_R_hub).abs().max()))
y=P.index.get_level_values(0).year;A=P.groupby(y).s.agg(["mean","median","count"]);A["p1"]=P.groupby(y).s.quantile(.01);A["RT>DA share"]=P.groupby(y).s.apply(lambda x:(x<0).mean())
print(A[(A.index>=2011)].round(2).to_string())
H=A.loc[2011:2025,"mean"];pool=P[(y>=2011)&(y<=2025)].s.mean()
M={"equal-year":H.mean(),"ex-2021":H.drop(2021).mean(),"ex-2011&2021":H.drop([2011,2021]).mean(),"pooled hours":pool,"median year":H.median()}
fits={"NSPIN":(0.889,0.368),"ECRS":(0.346,0.148),"RRS":(0.392,0.081),"REGUP":(0.027,0.101)}
print("\nm and implied spread a+b*m:")
print(pd.DataFrame({k:{"m":m,**{p:a+b*m for p,(a,b) in fits.items()}} for k,m in M.items()}).T.round(2).to_string())
print("break-even m*:",{p:round(-a/b,2) for p,(a,b) in fits.items()})
print("years with annual mean <= -2.4:",H[H<=-2.4].round(2).to_dict())
# extreme days in sample
S=J[(J.index.get_level_values(0)>="2026-02-01")];D=S.groupby(level=0).apply(lambda x:pd.Series({"E":(x.E_D-x.E_R).mean(),"NS":(x.NSPIN_D-x.NSPIN_R).mean()}))
lo,hi=D.E.quantile(.01),D.E.quantile(.99);X=D[(D.E<lo)|(D.E>hi)].copy();X["NS_minus_a"]=X.NS-0.889;X["implied_b"]=X.NS_minus_a/X.E
print("\nextreme days (outside 1/99%):");print(X.round(2).to_string())
xe=X.E.values;print("extreme-day slope through intercept a: %.3f (core 0.368)"%((xe@(X.NS.values-0.889))/(xe@xe)))
neg=X[X.E<0];print("RT-spike days only: slope %.3f"%((neg.E.values@(neg.NS.values-0.889))/(neg.E.values@neg.E.values)) if len(neg) else "")
