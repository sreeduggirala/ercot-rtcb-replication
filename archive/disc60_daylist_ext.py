"""Sampling extension D (KILL_TEST.md 'Decomposition spec, revision 1'): non-A post-RTC stratum to 90 days,
month-proportional, seed 20261208. Adds column D_random_ext to daylist.csv; existing rows untouched. Run from probes/."""
import pandas as pd,numpy as np
J=pd.read_csv("data/ercot_peak/rtcb_as_panel.csv",parse_dates=["d"]);P=J[(J.d>="2026-02-01")&(J.d<="2026-12-05")]
g=P.groupby("d").NSPIN_R.max();notA=pd.Series(sorted(g[g<15].index.date))
L=pd.read_csv("data/ercot_peak/disc60/daylist.csv");L["op"]=pd.to_datetime(L.op).dt.date
have=set(L[L.C_random&~L.A_nspin_ge15&(L.window=="post_rtc")].op)
mon=notA.map(lambda d:d.strftime("%Y-%m"));cnt=mon.value_counts().sort_index()
raw=cnt/cnt.sum()*90;alloc=np.floor(raw).astype(int);alloc[(raw-alloc).sort_values(ascending=False).index[:90-alloc.sum()]]+=1
rng=np.random.default_rng(20261208);D=[]
for m in cnt.index:
    pool=[d for d in notA[mon==m] if d not in have];k=max(0,alloc[m]-sum(1 for d in have if d.strftime("%Y-%m")==m))
    D+=list(rng.choice(np.array(pool,dtype=object),size=min(k,len(pool)),replace=False))
D=set(D);L["D_random_ext"]=L.op.isin(D)
new=pd.DataFrame({"op":sorted(D-set(L.op))});new[["A_nspin_ge15","B_rtorpa_gt1","C_random","D_random_ext"]]=[False,False,False,True]
new["window"]="post_rtc";new["available_now"]=pd.to_datetime(new.op)<=pd.Timestamp("2026-10-09")
L=pd.concat([L,new]).sort_values("op");L["op"]=L.op.astype(str);L.to_csv("data/ercot_peak/disc60/daylist.csv",index=False)
print("alloc",alloc.to_dict());print("D",len(D),"new rows",len(new),"available",int(new.available_now.sum()),"| non-A total",len(have|D))
