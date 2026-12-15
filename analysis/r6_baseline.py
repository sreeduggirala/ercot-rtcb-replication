"""R6 pre-registration baselines (PREREG_R6.md): 2026 RT Non-Spin 15-min floor frequency and floor share of >= $15 price
mass, Feb 1 -> end of month M, for M = May..Oct. Floor: |MCPC - 15| <= 0.005. Above floor: MCPC >= 15.005. Run from the repository root."""
import pandas as pd,numpy as np
r=pd.read_pickle("data/rt15_mcpc.pkl");r=r[r["AS Type"].astype(str).str.upper().str.startswith("NSP")].copy()
r["d"]=pd.to_datetime(r["Delivery Date"]);r["p"]=pd.to_numeric(r.MCPC)
print("AS types used:",r["AS Type"].unique(),"| distinct prices in [14.9,15.1]:",sorted(r.p[(r.p>14.9)&(r.p<15.1)].round(4).unique())[:10])
rows=[]
for m in range(5,11):
    x=r[(r.d>="2026-02-01")&(r.d<pd.Timestamp(2026,m,1)+pd.offsets.MonthBegin(1))]
    fl=(x.p-15).abs()<=0.005;ab=x.p>=15.005
    rows.append(dict(window=f"Feb 1 - {pd.Timestamp(2026,m,1).strftime('%b')} end",intervals=len(x),floor_freq=fl.mean(),floor_mass=(x.p*fl).sum()/len(x),above_mass=(x.p*ab).sum()/len(x),floor_share=(x.p*fl).sum()/(x.p*(fl|ab)).sum()))
T=pd.DataFrame(rows);print(T.to_string(index=False,float_format=lambda v:f"{v:.4f}"))
