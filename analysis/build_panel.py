"""Hourly DA/RT ancillary price panel and 15-min RT MCPC series, 2025-12-05 to 2026-12-05, from ERCOT's annual files. Run
from the repository root after hub_build.py.
Inputs: data/mcpc/ (DAM MCPC, report 13091; RTM 15-min MCPC, NP6-796-ER = report 25570), data/hub/hubavg_hourly.pkl.
Outputs: data/rtcb_as_panel.csv (hourly; RT = mean of the 15-min intervals), data/rt15_mcpc.pkl. Repeated (DST) hours dropped."""
import glob
import openpyxl
import pandas as pd

END = pd.Timestamp("2026-12-05")
K = ["REGUP", "REGDN", "RRS", "ECRS", "NSPIN"]


def sheets(path):
    """One frame per sheet. Preamble rows vary, so the header is the first row that names a delivery field."""
    wb = openpyxl.load_workbook(path, read_only=True)
    for ws in wb.worksheets:
        if ws.title == "Report Info":
            continue
        ws.reset_dimensions()
        hdr, rows = None, []
        for r in ws.iter_rows(values_only=True):
            if hdr is None:
                if any(isinstance(c, str) and "elivery" in c for c in r):
                    hdr = [str(c).strip() for c in r if c is not None]
            elif r and r[0] is not None:
                rows.append(r[:len(hdr)])
        if rows:
            yield pd.DataFrame(rows, columns=hdr)


rt = pd.concat([d for f in sorted(glob.glob("data/mcpc/*HIST_15Min_RTM_MCPC_*.xlsx")) for d in sheets(f)], ignore_index=True)
rt = rt[pd.to_datetime(rt["Delivery Date"]) <= END]
rt.to_pickle("data/rt15_mcpc.pkl")
da = [pd.read_csv(f).rename(columns=str.strip) for f in sorted(glob.glob("data/mcpc/*DAMASMCPC_*.csv"))]
da = pd.concat(da + [d for f in sorted(glob.glob("data/mcpc/*DAMASMCPC_*.xlsx")) for d in sheets(f)], ignore_index=True)

da, r = da[da["Repeated Hour Flag"] == "N"], rt[rt["Repeated Hour Flag"] == "N"]
da = da.assign(d=pd.to_datetime(da["Delivery Date"]), h=da["Hour Ending"].astype(str).str[:2].astype(int)).set_index(["d", "h"])[K].astype(float)
r = r.assign(d=pd.to_datetime(r["Delivery Date"]), h=r["Delivery Hour"].astype(int))
r = r.pivot_table(index=["d", "h"], columns="AS Type", values="MCPC", aggfunc="mean")[K].astype(float)
J = da.add_suffix("_D").join(r.add_suffix("_R"), how="inner").join(pd.read_pickle("data/hub/hubavg_hourly.pkl")).dropna()
J.to_csv("data/rtcb_as_panel.csv")
print(f"15-min rows {len(rt)}; hourly panel {len(J)} hours, {J.index.get_level_values(0).nunique()} days, "
      f"{J.index[0][0].date()} to {J.index[-1][0].date()}")
