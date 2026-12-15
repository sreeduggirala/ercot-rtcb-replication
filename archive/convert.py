"""Convert ERCOT ORDC history xlsx (dimension ref=A1 breaks pandas) into one pickle per file."""
import openpyxl,pandas as pd,sys,os
K={"scedtimestamp","deliverydate"}
for f in sys.argv[1:]:
    out=f.rsplit(".",1)[0]+".pkl"
    if os.path.exists(out):continue
    wb=openpyxl.load_workbook(f,read_only=True);frames=[]
    for s in wb.sheetnames:
        ws=wb[s];ws.reset_dimensions();hdr=None;rows=[]
        for r in ws.iter_rows(values_only=True):
            if hdr is None:
                if r and any(isinstance(c,str) and c.strip().replace(" ","").replace("_","").lower() in K for c in r):
                    hdr=[str(c).strip() if c is not None else f"c{i}" for i,c in enumerate(r)]
                continue
            if r and any(c is not None for c in r):rows.append(tuple(r[:len(hdr)])+(None,)*(len(hdr)-len(r)))
        if hdr and rows:frames.append(pd.DataFrame(rows,columns=hdr).assign(sheet=s))
    d=pd.concat(frames,ignore_index=True);d.to_pickle(out);print(f.split("/")[-1],len(d),list(d.columns)[:12],flush=True)
