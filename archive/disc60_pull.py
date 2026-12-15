"""Pull 60-day SCED + DAM disclosures for the frozen day list; keep slim parquet, delete zips. Resume-safe. Run from probes/."""
import pandas as pd,json,urllib.request as u,zipfile,io,os,re,time,datetime as dt,sys
O=os.environ.get("DISC60_OUT","data/ercot_peak/disc60/")
FAIL=set(os.environ.get("DISC60_FORCE_FAIL","").split(","))-{""}  # test hook: "YYYY-MM-DD/tag" raises inside the per-day try
H={"User-Agent":"Mozilla/5.0"}
L=pd.read_csv(O+"daylist.csv");L=L[L.available_now]
if len(sys.argv)>1:L=L.head(int(sys.argv[1]))
def get(url,n=5,deadline=900):
    """Download with retries; a total per-attempt deadline catches stalled sockets (urllib's timeout is per read)."""
    for i in range(n):
        try:
            r=u.urlopen(u.Request(url,headers=H),timeout=120);t0=time.time();buf=io.BytesIO()
            while True:
                b=r.read(1<<20)
                if not b:return buf.getvalue()
                buf.write(b)
                if time.time()-t0>deadline:raise TimeoutError(f"download exceeded {deadline}s")
        except Exception as e:err=e;time.sleep(10*(i+1))
    raise err
docs={r:[x["Document"] for x in json.loads(get(f"https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={r}"))["ListDocsByRptTypeRes"]["DocumentList"]] for r in(13052,13051)}
DROP=re.compile(r"TPO|Start Up|Min Gen Cost|^DME$|Bid to Buy")  # v2: QSE kept (market-power check)
VER={"sced":1,"dam":2}  # dam v2 re-fetched for QSE; sced v1 kept (QSE mapped via DAM resource names)
KEEP_SCED=re.compile(r"Gen_Resource_Data|ESR_Data|Load_Resource_Data|Resource_AS_OFFERS|AS_Offer_Updates|Self_Arranged|AS_Capability_ManOverride|HDL_LDL_ManOverride")
KEEP_DAM=re.compile(r"ASOffers|AS_Only|Self_Arranged|Gen_Resource_Data|ESR_Data|Load_Resource_Data")
def pick(r,op):
    for k in(60,59,61,58,62):
        c=[x for x in docs[r] if x["PublishDate"][:10]==(op+dt.timedelta(days=k)).isoformat()]
        if c:return c[0]
def slim(d):
    d=d[[c for c in d.columns if not DROP.search(c)]]
    pc=[c for c in d.columns if c.upper().startswith("PRICE")]
    if pc and "OFFERS" in "".join(d.columns).upper() or (pc and len(pc)>20):d=d[d[pc].notna().any(axis=1)]
    return d
log=open(O+"pull.log","a")
for op in pd.to_datetime(L.op).dt.date:
    for r,tag,K in((13052,"sced",KEEP_SCED),(13051,"dam",KEEP_DAM)):
        od=O+f"{op}/{tag}/";done=od+"_DONE"
        if os.path.exists(done) and json.load(open(done)).get("v",1)>=VER[tag]:continue
        try:
            if f"{op}/{tag}" in FAIL:raise RuntimeError("forced failure (test hook)")
            x=pick(r,op)
            if x is None:print(op,tag,"NO DOC",file=log,flush=True);continue
            z=zipfile.ZipFile(io.BytesIO(get(f"https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={x['DocID']}")))
            os.makedirs(od,exist_ok=True);seen=None;nb=0
            for n in z.namelist():
                if not K.search(n):continue
                d=slim(pd.read_csv(z.open(n),low_memory=False))
                dc=[c for c in d.columns if "Time Stamp" in c or "Timestamp" in c or c=="Delivery Date"]
                if dc and len(d):seen=str(d[dc[0]].iloc[0])[:10]
                for c in d.columns:
                    if d[c].dtype==object:
                        v=pd.to_numeric(d[c],errors="coerce")
                        if v.notna().sum()>=d[c].notna().sum()*0.99:d[c]=v.astype("float32")
                    elif d[c].dtype=="float64":d[c]=d[c].astype("float32")
                d.to_parquet(od+re.sub(r"-\d\d-[A-Z]{3}-\d\d\.csv$","",n)+".parquet",compression="zstd");nb+=os.path.getsize(od+re.sub(r"-\d\d-[A-Z]{3}-\d\d\.csv$","",n)+".parquet")
            ok=seen is not None and pd.to_datetime(seen).date()==op
            open(done,"w").write(json.dumps({"doc":x["DocID"],"pub":x["PublishDate"],"first_date_in_file":seen,"date_ok":ok,"bytes":nb,"v":VER[tag]}))
            print(op,tag,"ok" if ok else f"DATE MISMATCH {seen}",round(nb/1e6,1),"MB",file=log,flush=True)
        except Exception as e:
            print(op,tag,"FAILED",repr(e)[:200],file=log,flush=True);continue
        time.sleep(2)
print("ALL DONE",file=log,flush=True)
