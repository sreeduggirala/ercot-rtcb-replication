"""Pilot Test 1 (pre-declared in KILL_TEST.md): reproduce DA Non-Spin price/quantity from DA's own offers + rebuilt ASDC. Run from probes/."""
import pandas as pd,numpy as np,zipfile,sys
sys.path.insert(0,"oems_probes/rtcb_premium");from asdc_rebuild import asdc,plan
R="data/ercot_peak/disc60/raw/";days=open("data/ercot_peak/disc60/pilot_days.txt").read().split()
num=lambda s:pd.to_numeric(s,errors="coerce")
def rd(z,key):n=[x for x in z.namelist() if key in x][0];return pd.read_csv(z.open(n),low_memory=False)
def clear(C,blocks,sa):
    """Step demand (Qd,Pd): price for q in (Qd[i-1],Qd[i]] is Pd[i]. Supply blocks (price, MW) sorted ascending,
    self-arranged sa at the front. Returns (q*, price): supply-marginal -> offer price, demand-marginal -> curve price."""
    Qd,Pd=np.asarray(C[0],float),np.asarray(C[1],float)
    def dem(q):i=np.searchsorted(Qd,q,side="left");return Pd[i] if i<len(Pd) else 0.0
    def qlim(p):j=np.argmax(Pd<p) if (Pd<p).any() else len(Pd);return Qd[j-1] if j>=1 else 0.0
    q=min(sa,Qd[-1]);price=dem(q+1e-6)
    for p,m in sorted(blocks):
        if p>dem(q+1e-6):return q,dem(q+1e-6)
        L=qlim(p)
        if q+m<=L:q+=m;continue
        return L,p
    return q,dem(q+1e-6)
rows=[]
for op in days:
    z=zipfile.ZipFile(R+f"dam_{op}.zip")
    G=pd.concat([rd(z,"60d_DAM_Gen_Resource_Data").assign(kind="gen"),rd(z,"60d_DAM_ESR_Data").assign(kind="esr")]);G=G.rename(columns={"Resource Name":"r"})
    oth=[c for c in G.columns if c.endswith("Awarded") and not c.startswith("NonSpin") and not c.startswith("RegDown")]
    G["resid"]=(num(G.HSL)-num(G["Awarded Quantity"]).fillna(0)-G[oth].apply(num).fillna(0).sum(axis=1)).clip(lower=0)
    LD=rd(z,"60d_DAM_Load_Resource_Data").rename(columns={"Load Resource Name":"r"})
    loth=[c for c in LD.columns if c.endswith("Awarded") and not c.startswith("NonSpin") and not c.startswith("RegDown")]
    LD["resid"]=(num(LD["Max Power Consumption for Load Resource"])-LD[loth].apply(num).fillna(0).sum(axis=1)).clip(lower=0)
    cap=pd.concat([G[["Hour Ending","r","resid"]],LD[["Hour Ending","r","resid"]]]).groupby(["Hour Ending","r"]).resid.max()
    awd=pd.concat([num(G["NonSpin Awarded"]).groupby(G["Hour Ending"]).sum(),num(LD["NonSpin Awarded"]).groupby(LD["Hour Ending"]).sum()],axis=1).sum(axis=1)
    mcpc=num(G["NonSpin MCPC"]).groupby(G["Hour Ending"]).median()
    AO=rd(z,"60d_DAM_AS_Only_Offers");AO=AO[AO["AS Type"].str.upper().str.startswith("NSP")]
    AW=rd(z,"60d_DAM_AS_Only_Awards");AW=AW[AW["AS Type"].str.upper().str.startswith("NSP")];awd=awd.add(num(AW["Total Award"]).groupby(AW["Hour Ending"]).sum(),fill_value=0)
    SA=rd(z,"60d_DAM_QSE_Self_Arranged_AS");sa=SA[["Total Self-Arranged AS NonSpin","Total Self-Arranged AS NSPNM"]].apply(num).fillna(0).sum(axis=1).groupby(SA["Hour Ending"]).sum()
    OF=[]
    for key,rc in(("60d_DAM_Generation_Resource_ASOffers","Generation Resource Name"),("60d_DAM_ESR_ASOffers","Resource Name"),("60d_DAM_Load_Resource_ASOffers","Load Resource Name")):
        d=rd(z,key)
        for i in range(1,11):
            if f"QUANTITY MW{i}" not in d:break
            p=num(d.get(f"PRICE{i} ONLINE NONSPIN")).fillna(num(d.get(f"PRICE{i} OFFLINE NONSPIN")))
            OF.append(pd.DataFrame({"h":d["Hour Ending"],"r":d[rc],"i":i,"p":p,"q":num(d[f"QUANTITY MW{i}"])}))
    OF=pd.concat(OF).dropna(subset=["p"]);OF=OF[OF.q>0].sort_values(["h","r","i"])
    for h in range(1,25):
        C=asdc(plan(pd.Timestamp(op).month,h))["NSPIN"];o=OF[OF.h==h]
        plain=list(zip(o.p,o.q))
        res=[]
        for r,g in o.groupby("r"):
            c=cap.get((h,r),np.inf);left=c
            for p,q in zip(g.p,g.q):
                t=min(q,left);left-=t
                if t>0:res.append((p,t))
        ao=AO[AO["Hour Ending"]==h];extra=[(num(ao[f"AS Only Offer Price{i}"]).iloc[j],num(ao[f"AS Only Offer MW{i}"]).iloc[j]) for i in range(1,6) for j in range(len(ao)) if num(ao[f"AS Only Offer MW{i}"]).iloc[j]>0]
        s=sa.get(h,0.0);qa=awd.get(h,0)+s
        for lab,bl in(("plain",plain+extra),("residual",res+extra)):
            qh,ph=clear(C,bl,s);rows.append(dict(op=op,h=h,var=lab,mcpc=mcpc.get(h),p_hat=ph,q_act=qa,q_hat=qh))
T=pd.DataFrame(rows);T["perr"]=(T.p_hat-T.mcpc).abs();T["qerr"]=(T.q_hat-T.q_act).abs()/T.q_act
T["ok"]=(T.perr<=np.maximum(.25,.2*T.mcpc))&(T.qerr<=.10);T.to_csv("data/ercot_peak/disc60/pilot_da.csv",index=False)
print(T.groupby("var").agg(pass_share=("ok","mean"),p_ok=("perr",lambda s:(s<=np.maximum(.25,.2*T.loc[s.index,"mcpc"])).mean()),q_ok=("qerr",lambda s:(s<=.1).mean()),med_perr=("perr","median"),med_qerr=("qerr","median"),mean_mcpc=("mcpc","mean"),mean_phat=("p_hat","mean")).round(3).to_string())
print(T[T["var"]=="residual"].groupby("op").agg(pass_share=("ok","mean"),mcpc=("mcpc","mean"),p_hat=("p_hat","mean"),q_act=("q_act","mean"),q_hat=("q_hat","mean")).round(2).to_string())
