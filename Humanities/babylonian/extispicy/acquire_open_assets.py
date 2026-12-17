"""Acquire verified public-domain Met objects, unchanged images and SHA-256 receipts."""
import json,hashlib,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[3]/"website/interfaces/baru/data"
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"MathematicalCity/1.0 (scholarly open access corpus)"})
    with urllib.request.urlopen(req,timeout=90) as r: return r.read()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
receipts=[]
for id in (327384,329081):
    url=f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{id}"
    raw=get(url); record=json.loads(raw)
    if not record.get("isPublicDomain"): raise ValueError(f"Rights not open for {id}")
    image=record.get("primaryImage")
    if not image or not image.startswith("https://"): raise ValueError(f"No full-size image {id}")
    data=get(image)
    if not data.startswith(b"\xff\xd8"): raise ValueError("Expected JPEG")
    save(ROOT/f"images/met-{id}.jpg",data)
    save(ROOT/f"witnesses/met-{id}.json",raw)
    receipts.append({"objectID":id,"source":image,"metadata":url,"rights":"Public Domain / CC0","sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)})
save(ROOT/"images/met-receipts.json",json.dumps(receipts,indent=2).encode())
print(json.dumps(receipts,indent=2))
