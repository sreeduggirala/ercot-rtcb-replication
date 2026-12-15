"""Download the public inputs into data/. Existing files are never overwritten.

  fetch_ercot.py prices         annual DAM and 15-min RTM ancillary prices, 2025-2026 (reports 13091, 25570)
  fetch_ercot.py hub            annual DA and RT hub prices, 2010-2026 (reports 13060, 13061)
  fetch_ercot.py plan           2026 AS Plan quantities workbook (report 13036)
  fetch_ercot.py load           EIA-930 hourly ERCOT demand, 2026
  fetch_ercot.py disclosures    60-day SCED and DAM disclosures (13052, 13051) for the frozen days in reference/daylist.csv;
                                --deferred also takes the days not yet published when the sample was frozen

--dry-run lists what would be fetched. Raw disclosure zips are kept in data/disc60/raw/ because ERCOT's data-portal terms
limit repeat downloads of the same report. The slimming rules are those of the original pull (archive/disc60_pull.py)."""
import argparse, csv, datetime as dt, io, json, os, re, sys, time, urllib.request as u, zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
LIST = "https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId="
DOC = "https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId="


def get(url, n=5, deadline=900):
    for i in range(n):
        try:
            r, t0, buf = u.urlopen(u.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120), time.time(), io.BytesIO()
            while b := r.read(1 << 20):
                buf.write(b)
                if time.time() - t0 > deadline:
                    raise TimeoutError(f"download exceeded {deadline}s")
            return buf.getvalue()
        except Exception as e:
            err = e
            time.sleep(10 * (i + 1))
    raise err


def docs(report):
    d = json.loads(get(LIST + str(report)))["ListDocsByRptTypeRes"]["DocumentList"]
    return [x["Document"] for x in (d if isinstance(d, list) else [d])]


def annual(report, years, out, dry):
    for x in docs(report):
        if not any(x["FriendlyName"].endswith(str(y)) for y in years):
            continue
        if list(out.glob(f"*{x['FriendlyName']}.*")):
            print("have", x["FriendlyName"])
            continue
        print("fetch" if not dry else "would fetch", x["FriendlyName"], x["PublishDate"][:10], x["ContentSize"], "bytes")
        if not dry:
            out.mkdir(parents=True, exist_ok=True)
            z = zipfile.ZipFile(io.BytesIO(get(DOC + x["DocID"])))
            for m in z.namelist():
                (out / os.path.basename(m)).write_bytes(z.read(m))


def plan(dry):
    out = DATA / "as_quantities_2026.xlsx"
    if out.exists():
        return print("have", out.name)
    x = next(d for d in docs(13036) if d["FriendlyName"].startswith("2026_"))
    print("fetch" if not dry else "would fetch", x["FriendlyName"], x["PublishDate"][:10])
    if not dry:
        z = zipfile.ZipFile(io.BytesIO(get(DOC + x["DocID"])))
        name = [n for n in z.namelist() if re.search(r"AS Quantities 2026 Effective.*\.xlsx$", n)]
        assert len(name) == 1, f"expected one 2026 quantities workbook, found {name}"
        out.write_bytes(z.read(name[0]))


def load(dry):
    for s in ("Jan_Jun", "Jul_Dec"):
        out = DATA / f"eia/e_2026_{s}.csv"
        if out.exists():
            print("have", out.name)
            continue
        print("fetch" if not dry else "would fetch", f"EIA930_BALANCE_2026_{s}")
        if dry:
            continue
        raw = get(f"https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_{s}.csv")
        rows = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig"))
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="") as f:   # date, hour, demand forecast, demand
            csv.writer(f, lineterminator="\n").writerows([r[1], r[2], r[5].replace(",", ""), r[6].replace(",", "")] for r in rows if r[0] == "ERCO")


DROP = re.compile(r"TPO|Start Up|Min Gen Cost|^DME$|Bid to Buy")
KEEP = {"sced": re.compile(r"Gen_Resource_Data|ESR_Data|Load_Resource_Data|Resource_AS_OFFERS|AS_Offer_Updates|Self_Arranged|AS_Capability_ManOverride|HDL_LDL_ManOverride"),
        "dam": re.compile(r"ASOffers|AS_Only|Self_Arranged|Gen_Resource_Data|ESR_Data|Load_Resource_Data")}


def slim(d):
    d = d[[c for c in d.columns if not DROP.search(c)]]
    pc = [c for c in d.columns if c.upper().startswith("PRICE")]
    if pc and "OFFERS" in "".join(d.columns).upper() or (pc and len(pc) > 20):
        d = d[d[pc].notna().any(axis=1)]
    return d


def disclosures(dry, deferred):
    L = pd.read_csv(ROOT / "reference/daylist.csv")
    if not deferred:
        L = L[L.in_frozen_sample]
    D = {"sced": docs(13052), "dam": docs(13051)}
    raw = DATA / "disc60/raw"
    for op in pd.to_datetime(L.op).dt.date:
        for tag, avail in D.items():
            od = DATA / f"disc60/{op}/{tag}"
            if (od / "_DONE").exists():
                continue
            x = next((c for k in (60, 59, 61, 58, 62) for c in avail if c["PublishDate"][:10] == (op + dt.timedelta(days=k)).isoformat()), None)
            if x is None:
                print(op, tag, "not published", flush=True)
                continue
            if dry:
                print(op, tag, "would fetch", x["FriendlyName"], x["PublishDate"][:10], flush=True)
                continue
            raw.mkdir(parents=True, exist_ok=True)
            zp = raw / f"{op}_{tag}.zip"
            if not zp.exists():
                tmp = zp.with_suffix(".part")
                tmp.write_bytes(get(DOC + x["DocID"]))
                tmp.rename(zp)
                time.sleep(2)
            z, seen = zipfile.ZipFile(zp), None
            od.mkdir(parents=True, exist_ok=True)
            for n in z.namelist():
                if not KEEP[tag].search(n):
                    continue
                d = slim(pd.read_csv(z.open(n), low_memory=False)).copy()
                dc = [c for c in d.columns if "Time Stamp" in c or "Timestamp" in c or c == "Delivery Date"]
                if dc and len(d):
                    seen = str(d[dc[0]].iloc[0])[:10]
                for c in d.columns:
                    if not pd.api.types.is_numeric_dtype(d[c]):
                        v = pd.to_numeric(d[c], errors="coerce")
                        if v.notna().sum() >= d[c].notna().sum() * 0.99:
                            d[c] = v.astype("float32")
                    elif d[c].dtype == "float64":
                        d[c] = d[c].astype("float32")
                d.to_parquet(od / (re.sub(r"-\d\d-[A-Z]{3}-\d\d\.csv$", "", n) + ".parquet"), compression="zstd")
            if seen is None or pd.to_datetime(seen).date() != op:
                sys.exit(f"{op} {tag}: file is for {seen}, not {op}; left without _DONE for inspection")
            (od / "_DONE").write_text(json.dumps({"doc": x["DocID"], "pub": x["PublishDate"]}))
            print(op, tag, "ok", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["prices", "hub", "plan", "load", "disclosures"])
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--deferred", action="store_true")
    a = p.parse_args()
    if a.what == "prices":
        annual(13091, (2025, 2026), DATA / "mcpc", a.dry_run)
        annual(25570, (2025, 2026), DATA / "mcpc", a.dry_run)
    elif a.what == "hub":
        annual(13060, range(2010, 2027), DATA / "hub", a.dry_run)
        annual(13061, range(2010, 2027), DATA / "hub", a.dry_run)
    elif a.what == "plan":
        plan(a.dry_run)
    elif a.what == "load":
        load(a.dry_run)
    else:
        disclosures(a.dry_run, a.deferred)
