"""Pre-declared test (protocols/ANALYSIS_LOG.md 'Energy pass-through test'): do AS DA-RT spreads track the energy DA-RT spread?
Run from the repository root."""
import pandas as pd,numpy as np
from scipy.stats import spearmanr
K=["NSPIN","ECRS","RRS","REGUP","REGDN"]
J=pd.read_csv("data/rtcb_as_panel.csv",parse_dates=["d"]);J=J[(J.d>="2026-02-01")&(J.d<="2026-12-05")]
for k in K:J[k]=J[k+"_D"]-J[k+"_R"]
J["E"]=J.E_D-J.E_R
def ols(y,x,L):
    X=np.c_[np.ones(len(y)),x];XI=np.linalg.inv(X.T@X);b=XI@X.T@y;u=y-X@b;Z=X*u[:,None];S=Z.T@Z
    for l in range(1,L+1):g=Z[l:].T@Z[:-l];S+=(1-l/(L+1))*(g+g.T)
    se=np.sqrt(np.diag(XI@S@XI));return b,b/se,1-((u**2).sum()/((y-y.mean())**2).sum())
w=lambda x:x.clip(x.quantile(.01),x.quantile(.99))
D=J.groupby("d")[K+["E"]].mean()
print("days",len(D),"| energy spread daily mean %.2f sd %.2f, p1 %.1f p99 %.1f"%(D.E.mean(),D.E.std(),D.E.quantile(.01),D.E.quantile(.99)))
rows={}
for k in K:
    bw,tw,r2w=ols(D[k].values,w(D.E).values,14);br,tr,_=ols(D[k].values,D.E.values,14)
    Hh=J[[k,"E"]].dropna();bh,th,_=ols(Hh[k].values,w(Hh.E).values,24*14)
    rows[k]=dict(mean_spread=D[k].mean(),slope_w=bw[1],t_w=tw[1],R2_w=r2w,intercept_w=bw[0],t_int=tw[0],slope_raw=br[1],t_raw=tr[1],spearman=spearmanr(D[k],D.E)[0],slope_hourly=bh[1],t_hourly=th[1])
print(pd.DataFrame(rows).T.round(3).to_string())
