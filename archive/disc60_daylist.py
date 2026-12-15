"""Fix the 60-day disclosure day list BEFORE any pull (KILL_TEST.md sampling plan). Run from probes/.
A: post-RTC sample days (2026-02-01..) with any hourly RT Non-Spin MCPC >= $15 (the hourly panel; 15-min history is not kept).
B: calibration window 2024-10-01..2025-12-04, days with any SCED RTORPA > $1.
C: 4 random days per calendar month in both windows, seed 20261208.
Only operating days whose disclosure is already published (opday <= 2026-10-09) are pullable now; later days are listed as deferred."""
import pandas as pd,numpy as np
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"])
A=set(J[(J.d>="2026-02-01")&(J.NSPIN_R>=15)].d.dt.date)
X=pd.read_pickle("data/ercot_peak/ordc/sced_X.pkl");X=X[(X.index>="2024-10-01")&(X.index<"2025-12-05")]
B=set(X[X.orpa>1].index.date)
rng=np.random.default_rng(20261208);C=set()
for a,b in(("2024-10-01","2025-12-04"),("2026-02-01","2026-12-05")):
    for m,g in pd.Series(pd.date_range(a,b)).groupby(lambda i:pd.date_range(a,b)[i].to_period("M")):
        C|=set(rng.choice(g.values,size=min(4,len(g)),replace=False).astype("datetime64[D]").astype(object))
rows=[(d,"A" in t,"B" in t,"C" in t) for d,t in {d:"".join(k for k,s in(("A",A),("B",B),("C",C)) if d in s) for d in A|B|C}.items()]
L=pd.DataFrame(rows,columns=["op","A_nspin_ge15","B_rtorpa_gt1","C_random"]).sort_values("op")
L["window"]=np.where(pd.to_datetime(L.op)<"2026-01-01","calib","post_rtc")
L["available_now"]=pd.to_datetime(L.op)<=pd.Timestamp("2026-10-09")
L.to_csv("data/ercot_peak/disc60/daylist.csv",index=False)
print("A",len(A),"B",len(B),"C",len(C),"union",len(L));print(L.groupby(["window","available_now"]).size().to_string())
