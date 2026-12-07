#!/usr/bin/env python3
"""Extract compact, checksum-verified NESO event waveforms; no synthetic samples."""
import csv, datetime as dt, hashlib, io, json, math, pathlib, urllib.request, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
def epoch(s):
    return dt.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()
def windows(raw,events):
    spans=[(e,epoch(e["timestamp"]),[]) for e in events]
    for row in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw),encoding="utf-8-sig")):
        t=epoch(row["dtm"])
        for e,start,out in spans:
            if start<=t<=start+240:
                f=float(row["f"])
                if not math.isfinite(f) or not 40<f<70: raise ValueError("invalid frequency")
                out.append({"t":int(t-start),"f":f})
    result=[]
    for e,start,out in spans:
        if [p["t"] for p in out]!=list(range(241)): raise ValueError("missing/duplicate samples: "+e["event"])
        result.append({"event":e["event"],"samples":out})
    return result
def main():
    manifest=json.loads((ROOT/"events.json").read_text())
    out=[]
    for month,meta in manifest["dataset"]["files"].items():
        path=ROOT/meta["path"]
        raw=path.read_bytes() if path.is_file() else urllib.request.urlopen(meta["url"],timeout=300).read()
        if raw[:2]==b"PK":
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                names=[n for n in z.namelist() if n.lower().endswith(".csv")]
                if len(names)!=1: raise ValueError("ambiguous archive")
                raw=z.read(names[0])
        digest=hashlib.sha256(raw).hexdigest()
        if digest!=meta["sha256"]: raise ValueError("source checksum mismatch: "+month)
        selected=[e for e in manifest["events"] if e["timestamp"].startswith(month)]
        for w in windows(raw,selected):
            w["source_sha256"]=digest
            w["source_url"]=meta["url"]
            out.append(w)
    if len(out)!=manifest["n_events"]: raise ValueError("incomplete archive")
    payload={"schema":"grid-stability-replay-v1","publisher":"NESO","attribution":"Supported by National Energy SO Open Data","resolution_s":1,"events":out}
    target=ROOT/"replay-windows.json"
    target.write_text(json.dumps(payload,separators=(",",":"))+"\n")
    print("Verified",len(out),"events;",sum(len(e["samples"]) for e in out),"samples")
if __name__=="__main__": main()
