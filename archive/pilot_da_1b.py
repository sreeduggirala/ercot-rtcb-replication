"""Pilot Test 1b (pre-declared in KILL_TEST.md): DA Non-Spin reproduction with energy opportunity cost on online blocks. Run from probes/."""
import pandas as pd,numpy as np,zipfile,sys
sys.path.insert(0,"oems_probes/rtcb_premium");from asdc_rebuild import asdc,plan
R="data/ercot_peak/disc60/raw/";days=open("data/ercot_peak/disc60/pilot_days.txt").read().split()
num=lambda s:pd.to_numeric(s,errors="coerce")
def rd(z,key):n=[x for x in z.namelist() if key in x][0];return pd.read_csv(z.open(n),low_memory=False)
def clear(C,blocks,sa):
    Qd,Pd=np.asarray(C[0],float),np.asarray(C[1],float)
    def dem(q):i=np.searchsorted(Qd,q,side="left");return Pd[i] if i<len(Pd) else 0.0
    def qlim(p):j=np.argmax(Pd<p) if (Pd<p).any() else len(Pd);return Qd[j-1] if j>=1 else 0.0
    q=min(sa,Qd[-1])
    for p,m,tag in sorted(blocks,key=lambda x:x[0]):
        if p>dem(q+1e-6):return q,dem(q+1e-6),"curve"
        L=qlim(p)
        if q+m<=L:q+=m;continue
        return L,p,tag
    return q,dem(q+1e-6),"curve"
def e_price(row,award,mwc,pc):
    mw=row[mwc].values.astype(float);pr=row[pc].values.astype(float);ok=~np.isnan(mw)&~np.isnan(pr)
    mw,pr=mw[ok],pr[ok]
    if len(mw)==0 or np.isnan(award) or award>=mw.max()-1e-6:return np.nan
    x=award+1e-3;return float(np.interp(x,mw,pr))
rows=[]
for op in days:
    z=zipfile.ZipFile(R+f"dam_{op}.zip")
    G=pd.concat([rd(z,"60d_DAM_Gen_Resource_Data").assign(kind="thermal"),rd(z,"60d_DAM_ESR_Data").assign(kind="battery")]).rename(columns={"Resource Name":"r"})
    mwc=[c for c in G.columns if c.startswith("QSE submitted Curve-MW")];pc=[c.replace("MW","Price") for c in mwc]
    G[mwc+pc]=G[mwc+pc].apply(num)
    G["award"]=num(G["Awarded Quantity"]).fillna(0);G["lmp"]=num(G["Energy Settlement Point Price"])
    G["eprice"]=[e_price(G.loc[i],a,mwc,pc) for i,a in zip(G.index,G.award)] if False else [e_price(r_,a,mwc,pc) for (_,r_),a in zip(G[mwc+pc].iterrows(),G.award)]
    G["oc"]=(G.lmp-G.eprice).clip(lower=0).fillna(0)
    oth=[c for c in G.columns if c.endswith("Awarded") and not c.startswith("NonSpin") and not c.startswith("RegDown")]
    G["resid"]=(num(G.HSL)-G.award-G[oth].apply(num).fillna(0).sum(axis=1)).clip(lower=0)
    LD=rd(z,"60d_DAM_Load_Resource_Data").rename(columns={"Load Resource Name":"r"})
    loth=[c for c in LD.columns if c.endswith("Awarded") and not c.startswith("NonSpin") and not c.startswith("RegDown")]
    LD["resid"]=(num(LD["Max Power Consumption for Load Resource"])-LD[loth].apply(num).fillna(0).sum(axis=1)).clip(lower=0)
    cap=pd.concat([G[["Hour Ending","r","resid"]],LD[["Hour Ending","r","resid"]]]).groupby(["Hour Ending","r"]).resid.max()
    ocm=G.groupby(["Hour Ending","r"]).oc.max();kind=G.groupby("r").kind.first()
    awd=pd.concat([num(G["NonSpin Awarded"]).groupby(G["Hour Ending"]).sum(),num(LD["NonSpin Awarded"]).groupby(LD["Hour Ending"]).sum()],axis=1).sum(axis=1)
    mcpc=num(G["NonSpin MCPC"]).groupby(G["Hour Ending"]).median()
    AO=rd(z,"60d_DAM_AS_Only_Offers");AO=AO[AO["AS Type"].str.upper().str.startswith("NSP")]
    AW=rd(z,"60d_DAM_AS_Only_Awards");AW=AW[AW["AS Type"].str.upper().str.startswith("NSP")];awd=awd.add(num(AW["Total Award"]).groupby(AW["Hour Ending"]).sum(),fill_value=0)
    SA=rd(z,"60d_DAM_QSE_Self_Arranged_AS");sa=SA[["Total Self-Arranged AS NonSpin","Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(SA["Hour Ending"]).sum()
    OF=[]
    for key,rc,kd in(("60d_DAM_Generation_Resource_ASOffers","Generation Resource Name",None),("60d_DAM_ESR_ASOffers","Resource Name",None),("60d_DAM_Load_Resource_ASOffers","Load Resource Name","load")):
        d=rd(z,key)
        for i in range(1,11):
            if f"QUANTITY MW{i}" not in d:break
            on,off=num(d.get(f"PRICE{i} ONLINE NONSPIN")),num(d.get(f"PRICE{i} OFFLINE NONSPIN"))
            OF.append(pd.DataFrame({"h":d["Hour Ending"],"r":d[rc],"i":i,"p":on.fillna(off),"online":on.notna(),"q":num(d[f"QUANTITY MW{i}"]),"kd":kd}))
    OF=pd.concat(OF).dropna(subset=["p"]);OF=OF[OF.q>0].sort_values(["h","r","i"])
    for h in range(1,25):
        C=asdc(plan(pd.Timestamp(op).month,h))["NSPIN"];o=OF[OF.h==h];bl=[]
        for r,g in o.groupby("r"):
            left=cap.get((h,r),np.inf);oc=ocm.get((h,r),0.0);k=g.kd.iloc[0] or kind.get(r,"thermal")
            for p,q,onl in zip(g.p,g.q,g.online):
                t=min(q,left);left-=t
                if t>0:
                    adj=oc if (onl and k in("thermal","battery")) else 0.0
                    bl.append((p+adj,t,f"{k}|{'on' if onl else 'off'}"))
        ao=AO[AO["Hour Ending"]==h]
        for i in range(1,6):
            for pp,mm in zip(num(ao[f"AS Only Offer Price{i}"]),num(ao[f"AS Only Offer MW{i}"])):
                if mm>0:bl.append((pp,mm,"as_only|na"))
        s=sa.get(h,0.0);qh,ph,tag=clear(C,bl,s)
        rows.append(dict(op=op,h=h,mcpc=mcpc.get(h),p_hat=ph,q_act=awd.get(h,0)+s,q_hat=qh,marg=tag))
T=pd.DataFrame(rows);T["perr"]=(T.p_hat-T.mcpc).abs();T["qerr"]=(T.q_hat-T.q_act).abs()/T.q_act
T["ok"]=(T.perr<=np.maximum(.25,.2*T.mcpc))&(T.qerr<=.10);T.to_csv("data/ercot_peak/disc60/pilot_da_1b.csv",index=False)
mb=abs(T.p_hat.mean()-T.mcpc.mean())/T.mcpc.mean()
print("pass share %.3f (rule >=0.70) | mean p_hat %.2f vs MCPC %.2f, bias %.1f%% (rule <=15%%) | VERDICT %s"%(T.ok.mean(),T.p_hat.mean(),T.mcpc.mean(),100*mb,"PASS" if (T.ok.mean()>=.7 and mb<=.15) else "FAIL"))
print("median |p err| %.3f, median q err %.3f, q within 10%% %.2f"%(T.perr.median(),T.qerr.median(),(T.qerr<=.1).mean()))
T["mk"]=T.marg.str.split("|").str[0];T["mo"]=T.marg.str.split("|").str[1]
print(T.groupby("mk").agg(n=("ok","size"),pass_share=("ok","mean"),mcpc=("mcpc","mean"),p_hat=("p_hat","mean")).round(2).to_string())
print(T.groupby("mo").agg(n=("ok","size"),pass_share=("ok","mean"),mcpc=("mcpc","mean"),p_hat=("p_hat","mean")).round(2).to_string())
print(T.groupby("op").agg(pass_share=("ok","mean"),mcpc=("mcpc","mean"),p_hat=("p_hat","mean")).round(2).to_string())
