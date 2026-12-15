"""DA vs RT Non-Spin offer stacks from 60-day disclosures, one operating day per month (15th, Feb-Sep 2026).
Block quantities are incremental; a block counts as Non-Spin supply if its Non-Spin price is non-blank (linked offers:
the same MW may also be offered to other products). RT = mean over SCED runs in the hour. Run from probes/."""
import pandas as pd,numpy as np,zipfile,glob,re
B=[0.01,1,5,15,100,1e9];L=["<=0.01","<=1","<=5","<=15","<=100","all"]
def stack(px,q,keys):
    df=pd.DataFrame({"k":keys,"p":px,"q":q}).dropna();df=df[df.q>0]
    return pd.DataFrame({l:df[df.p<=b].groupby("k").q.sum() for b,l in zip(B,L)}).fillna(0)
out=[]
for f in sorted(glob.glob("data/ercot_peak/disc/dam_2026-*.zip")):
    op=re.search(r"(\d{4}-\d\d-\d\d)",f).group(1);z=zipfile.ZipFile(f);parts=[]
    for n in z.namelist():
        if re.search(r"(Generation_Resource|ESR|Load_Resource)_ASOffers",n):
            d=pd.read_csv(z.open(n),low_memory=False)
            for i in range(1,6):
                on,off=d.get(f"PRICE{i} ONLINE NONSPIN"),d.get(f"PRICE{i} OFFLINE NONSPIN")
                p=pd.to_numeric(on,errors="coerce").fillna(pd.to_numeric(off,errors="coerce"))
                parts.append(pd.DataFrame({"h":d["Hour Ending"].astype(int),"p":p,"q":pd.to_numeric(d[f"QUANTITY MW{i}"],errors="coerce"),"off":pd.to_numeric(off,errors="coerce").notna()&pd.to_numeric(on,errors="coerce").isna()}))
        elif "AS_Only_Offers" in n:
            d=pd.read_csv(z.open(n));d=d[d["AS Type"].astype(str).str.upper().str.startswith(("NSP","NSPIN","ONNS","OFFNS"))]
            for i in range(1,6):parts.append(pd.DataFrame({"h":d["Hour Ending"].astype(int),"p":pd.to_numeric(d[f"AS Only Offer Price{i}"],errors="coerce"),"q":pd.to_numeric(d[f"AS Only Offer MW{i}"],errors="coerce"),"off":False}))
    P=pd.concat(parts);s=stack(P.p,P.q,P.h);s["offline_all"]=P[P.off&(P.q>0)&P.p.notna()].groupby("h").q.sum();s["mkt"]="DA";s["op"]=op;out.append(s)
    zs=zipfile.ZipFile(f.replace("dam_","sced_"));n=[x for x in zs.namelist() if "Resource_AS_OFFERS" in x][0]
    hdr=pd.read_csv(zs.open(n),nrows=0).columns;NS="NSPIN" if "PRICE1_NSPIN" in hdr else "NS"  # Feb-Mar files use _NS
    cols=["SCED Timestamp","Offer Type"]+[f"PRICE{i}_{NS}" for i in range(1,7)]+[f"QUANTITY_MW{i}" for i in range(1,7)]
    acc=[]
    for d in pd.read_csv(zs.open(n),usecols=lambda c:c in cols,chunksize=1_000_000):
        if "Offer Type" not in d:d["Offer Type"]=None
        t=pd.to_datetime(d["SCED Timestamp"],format="%m/%d/%Y %H:%M:%S");h=t.dt.hour+1
        for i in range(1,7):
            acc.append(pd.DataFrame({"ts":t,"h":h,"p":d[f"PRICE{i}_{NS}"],"q":d[f"QUANTITY_MW{i}"],"off":d["Offer Type"].eq("OFFNS"),"blk6":i==6}).dropna(subset=["p"]))
    A=pd.concat(acc);A=A[A.q>0]
    per=stack(A.p,A.q,A.ts).join(A.groupby("ts").h.first())
    per["offline_all"]=A[A.off].groupby("ts").q.sum();per["proxy_blk6"]=A[A.blk6].groupby("ts").q.sum();per["proxy_px_med"]=A[A.blk6].groupby("ts").p.median()
    s2=per.groupby("h").mean();s2["mkt"]="RT";s2["op"]=op;out.append(s2)
    print(op,"done",flush=True)
R=pd.concat(out).reset_index().rename(columns={"index":"h"})
R.to_pickle("data/ercot_peak/disc/nspin_stacks.pkl")
g=R.groupby("mkt")[L+["offline_all","proxy_blk6","proxy_px_med"]].mean()
print("\nNon-Spin offered MW at price <= x (mean over sampled hours):");print(g.round(0).to_string())
print("\nby operating day, MW <= $1 and <= $15:");print(R.pivot_table(index="op",columns="mkt",values=["<=1","<=15","all"]).round(0).to_string())
