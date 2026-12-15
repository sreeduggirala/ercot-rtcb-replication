"""Coverage of RT->QSE mapping (pilot days, raw zips): share of cheap RT Non-Spin offer MW whose resource (a) is absent from
every DA file, (b) has no QSE in SCED resource data. Run from probes/."""
import pandas as pd,numpy as np,zipfile
R="data/ercot_peak/disc60/raw/";days=open("data/ercot_peak/disc60/pilot_days.txt").read().split()
num=lambda s:pd.to_numeric(s,errors="coerce")
def rd(z,key,**k):n=[x for x in z.namelist() if key in x][0];return pd.read_csv(z.open(n),low_memory=False,**k)
out=[]
for op in days:
    zs,zd=zipfile.ZipFile(R+f"sced_{op}.zip"),zipfile.ZipFile(R+f"dam_{op}.zip")
    qse=pd.concat([rd(zs,k,usecols=["QSE","Resource Name"]).drop_duplicates() for k in("60d_SCED_Gen_Resource_Data","60d_ESR_Data_in_SCED","60d_Load_Resource_Data_in_SCED")])
    da=set()
    for k,c in(("60d_DAM_Gen_Resource_Data","Resource Name"),("60d_DAM_ESR_Data","Resource Name"),("60d_DAM_Load_Resource_Data","Load Resource Name"),("60d_DAM_Generation_Resource_ASOffers","Generation Resource Name"),("60d_DAM_ESR_ASOffers","Resource Name"),("60d_DAM_Load_Resource_ASOffers","Load Resource Name")):
        da|=set(rd(zd,k,usecols=[c])[c])
    daoff=set()
    for k,c in(("60d_DAM_Generation_Resource_ASOffers","Generation Resource Name"),("60d_DAM_ESR_ASOffers","Resource Name"),("60d_DAM_Load_Resource_ASOffers","Load Resource Name")):daoff|=set(rd(zd,k,usecols=[c])[c])
    h=rd(zs,"60d_SCED_Resource_AS_OFFERS",nrows=0).columns;ns="NSPIN" if any(c.endswith("_NSPIN") for c in h) else "NS"
    cols=["SCED Timestamp","Resource Name","Offer Type"]+[c for i in range(1,6) for c in(f"PRICE{i}_{ns}",f"QUANTITY_MW{i}")]
    o=rd(zs,"60d_SCED_Resource_AS_OFFERS",usecols=lambda c:c in cols)
    for thr in(1,15):
        mw=sum(np.where(num(o[f"PRICE{i}_{ns}"])<=thr,num(o[f"QUANTITY_MW{i}"]).fillna(0),0) for i in range(1,6))
        g=pd.DataFrame({"t":o["SCED Timestamp"],"r":o["Resource Name"],"mw":mw}).groupby(["t","r"]).mw.max().groupby("r").mean()
        out.append(dict(op=op,thr=thr,cheap_mw=g.sum(),no_da_file=g[~g.index.isin(da)].sum()/g.sum(),no_da_offer=g[~g.index.isin(daoff)].sum()/g.sum(),no_sced_qse=g[~g.index.isin(set(qse["Resource Name"]))].sum()/g.sum(),multi_qse=(qse.groupby("Resource Name").QSE.nunique()>1).mean()))
T=pd.DataFrame(out);print(T.round(3).to_string(index=False))
