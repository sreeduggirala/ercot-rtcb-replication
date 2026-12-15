"""Annual expected ORDC reserve adders 2014-2025 (15-min settlement), tail concentration, and post-RTC DA-RT AS spread."""
import pandas as pd,numpy as np,glob
P="data/ercot_peak/"
fs=sorted(glob.glob(P+"ordc/rpt*15MINT_*.pkl"))
d=pd.concat([pd.read_pickle(f) for f in fs],ignore_index=True)
d["t"]=pd.to_datetime(d.DeliveryDate)+pd.to_timedelta((d.DeliveryHour.astype(int)-1)*60+(d.DeliveryInterval.astype(int)-1)*15,unit="m")
d=d.drop_duplicates("t").set_index("t").sort_index()
for c in("RTRSVPOR","RTRSVPOFF","RTRDP"):d[c]=pd.to_numeric(d[c],errors="coerce").fillna(0)
d=d[d.index<"2025-12-05"]
y=d.index.year
g=d.groupby(y)
T=pd.DataFrame({"n":g.size(),"on_mean":g.RTRSVPOR.mean(),"off_mean":g.RTRSVPOFF.mean(),"rdp_mean":g.RTRDP.mean(),
 "on_p99":g.RTRSVPOR.quantile(.99),"share_gt100":g.RTRSVPOR.apply(lambda s:s[s>100].sum()/max(s.sum(),1e-9)),
 "frac_gt1":g.RTRSVPOR.apply(lambda s:(s>1).mean()),"top5days_share":g.RTRSVPOR.apply(lambda s:s.groupby(s.index.date).sum().nlargest(5).sum()/max(s.sum(),1e-9))})
print(T.round(3).to_string())
uri=(d.index>="2021-02-14")&(d.index<"2021-02-20")
print("Uri week on-adder contribution to 2021 mean:",d.RTRSVPOR[uri].sum()/(y==2021).sum())
print("2014-2025 mean on:",d.RTRSVPOR.mean().round(3),"ex-Uri:",d.RTRSVPOR[~uri].mean().round(3),"off:",d.RTRSVPOFF.mean().round(3))
print("final ORDC period Oct24-Dec4 25 mean on:",d.RTRSVPOR["2024-10-01":].mean().round(3),"off:",d.RTRSVPOFF["2024-10-01":].mean().round(3))
d[["RTRSVPOR","RTRSVPOFF","RTRDP"]].to_pickle(P+"ordc/adders15.pkl")
# post-RTC panel
J=pd.read_csv(P+"rtcb_as_panel.csv",parse_dates=["d"])
K=["REGUP","REGDN","RRS","ECRS","NSPIN"]
for lab,m in(("all",J.d>="2025-12-05"),("post-Feb",J.d>="2026-02-01")):
    s=J[m];print(lab,"days",s.d.nunique());print(pd.DataFrame({"DA":[s[k+"_D"].mean() for k in K],"RT":[s[k+"_R"].mean() for k in K]},index=K).assign(spread=lambda x:x.DA-x.RT).round(3).to_string())
