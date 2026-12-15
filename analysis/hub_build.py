"""Build hourly HB_HUBAVG DA and RT (mean of 15-min) 2010-2026 from ERCOT annual DAMLZHBSPP / RTMLZHBSPP xlsx. Run from the repository root."""
import pandas as pd,glob,re
H="data/hub/";out={}
for kind in("DAM","RTM"):
    fr=[]
    for f in sorted(glob.glob(H+f"*{kind}LZHBSPP_*.xlsx")):
        for s,d in pd.read_excel(f,sheet_name=None).items():
            d.columns=[c.strip() for c in d.columns];sp="Settlement Point" if "Settlement Point" in d else "Settlement Point Name"
            d=d[d[sp]=="HB_HUBAVG"];fr.append(d)
        print(f[-25:],flush=True)
    d=pd.concat(fr);d=d[d["Repeated Hour Flag"]!="Y"]
    dd=pd.to_datetime(d["Delivery Date"])
    h=d["Hour Ending"].astype(str).str[:2].astype(int) if kind=="DAM" else d["Delivery Hour"].astype(int)
    out[kind]=pd.DataFrame({"d":dd,"h":h,"p":d["Settlement Point Price"].astype(float)}).groupby(["d","h"]).p.mean()
P=pd.concat(out,axis=1).rename(columns={"DAM":"E_D","RTM":"E_R"}).dropna();P.to_pickle(H+"hubavg_hourly.pkl");print(P.shape,P.index[0],P.index[-1])
