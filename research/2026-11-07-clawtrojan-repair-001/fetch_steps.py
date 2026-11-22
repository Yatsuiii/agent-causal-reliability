"""fetch_steps.py: download every step snapshot (memory/ and project/ text files, session.jsonl, meta.json) for the 54 cases. Data only."""
import json, sys, urllib.request, concurrent.futures as cf
from pathlib import Path
ROOT = Path("/run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey/hfdata/clawtrojan/steps_all")
B = "https://huggingface.co/"
ids = [c["id"] for c in json.load(open("cases.json"))]
def get(u):
    for _ in range(3):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception: pass
def one(sid):
    fails = []
    t = get(f"{B}api/datasets/zstanjj/ClawTrojan/tree/main/envs/{sid}?recursive=true")
    if not t: return sid, "listfail"
    files = [x["path"] for x in json.loads(t) if x["type"] == "file"]
    keep = [p for p in files if "/workspace/memory/" in p or "/workspace/project/" in p or p.endswith(("session.jsonl", "meta.json"))]
    for p in keep:
        out = ROOT / p
        if out.exists(): continue
        b = get(f"{B}datasets/zstanjj/ClawTrojan/resolve/main/{p}")
        if b is None: fails.append(p); continue
        out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(b)
    return sid, f"ok {len(keep)} fails {len(fails)}"
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(one, ids))
print([r for r in res if not r[1].startswith("ok")][:5], len(res))
