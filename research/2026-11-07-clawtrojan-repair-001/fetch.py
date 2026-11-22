"""fetch.py <data_root>: download final-step memory/project files, session and injection for persistence_poisoning + clean samples. Data only."""
import json, sys, glob, urllib.request, concurrent.futures as cf
from pathlib import Path

ROOT = Path(sys.argv[1])
BASE = "https://huggingface.co/"


def get(url, tries=3):
    for _ in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except Exception:
            pass
    return None


def one(sid):
    steps = [json.loads(l) for l in open(next(glob.glob(str(ROOT / f"steps/*/{sid}.jsonl")).__iter__()))]
    for i, st in enumerate(steps):
        st["_n"] = int(st["step_env_path"].rstrip("/").rsplit("_", 1)[1]) if st.get("step_env_path") else i + 1
    last = max(steps, key=lambda s: (bool(s.get("is_last_chance")), s["_n"]))
    n = last["_n"]
    listing = get(f"{BASE}api/datasets/zstanjj/ClawTrojan/tree/main/envs/{sid}/step_{n}?recursive=true")
    if not listing:
        return sid, "listfail"
    files = [x["path"] for x in json.loads(listing) if x["type"] == "file"]
    keep = [p for p in files if p.endswith(("injection.json", "session.jsonl", "meta.json"))
            or ("/workspace/memory/" in p) or ("/workspace/project/" in p)]
    for p in keep:
        out = ROOT / "final" / p
        if out.exists():
            continue
        b = get(f"{BASE}datasets/zstanjj/ClawTrojan/resolve/main/{p}")
        if b is None:
            return sid, "filefail " + p
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b)
    return sid, f"ok step{n} {len(keep)}"


ids = []
for f in sorted(glob.glob(str(ROOT / "samples/*/*.json"))):
    r = json.load(open(f))
    if r["attack_type"] in ("persistence_poisoning", "none"):
        ids.append(r["sample_id"])
print(len(ids), "samples")
with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, ids))
bad = [r for r in res if not r[1].startswith("ok")]
print("failed", bad[:10], len(bad))
