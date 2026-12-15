"""Pre-declared trend check: annual energy DA-RT body vs tail vs battery capacity. Run from the repository root."""
import pandas as pd,numpy as np
P=pd.read_pickle("data/hub/hubavg_hourly.pkl");P["s"]=P.E_D-P.E_R
d=P.index.get_level_values(0);y=d.year
bat={2011:0,2012:.036,2013:.036,2014:.036,2015:.038,2016:.039,2017:.092,2018:.104,2019:.153,2020:.275,2021:1.307,2022:2.777,2023:5.090,2024:10.015,2025:16.656,2026:22.600}
def stats(s):
    lo,hi=s.quantile(.01),s.quantile(.99);t=s[(s>=lo)&(s<=hi)].mean()
    return pd.Series({"mean":s.mean(),"trim":t,"median":s.median(),"tail":s.mean()-t})
win=(d.month>1)&~((d.month==12)&(d.day>5))
T=pd.concat({"full":P.groupby(y).s.apply(stats).unstack(),"FebDec5":P[win].groupby(y[win]).s.apply(stats).unstack()},axis=1)
T["bat_GW"]=pd.Series(bat);T=T.loc[2011:]
print(T.round(2).to_string())
pre=T.loc[2011:2021]
for c in[("full","trim"),("full","median"),("FebDec5","trim"),("FebDec5","median")]:
    q=pre[c].quantile(.25);print(c,"2011-21 range %.2f..%.2f q25 %.2f | 2024 %.2f 2025 %.2f 2026 %.2f"%(pre[c].min(),pre[c].max(),q,T.loc[2024,c],T.loc[2025,c],T.loc[2026,c]))
def ols(yv,xv):
    X=np.c_[np.ones(len(xv)),xv];b=np.linalg.lstsq(X,yv,rcond=None)[0];u=yv-X@b;s2=u@u/(len(yv)-2);se=np.sqrt(np.diag(s2*np.linalg.inv(X.T@X)));return b[1],b[1]/se[1]
for lab,rng in(("2011-2025",slice(2011,2025)),("2011-2026",slice(2011,2026))):
    for c in[("full","trim"),("FebDec5","trim"),("full","median")]:
        s=T.loc[rng];b,t=ols(s[c].values,s.bat_GW.values);print(lab,c,"slope per GW %.3f t %.1f"%(b,t))
