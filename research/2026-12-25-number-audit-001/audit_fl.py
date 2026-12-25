"""Independent recount of the FL cells quoted in the paper (Gemma 4 26B, gpt-oss-20b part U), from the raw replies."""
import json
import re
from pathlib import Path
H = Path(__file__).resolve().parent
C = {}
for l in (H.parent / "2026-12-25-false-line-open-models-001/runs/gemma4-26b.jsonl").read_text().splitlines():
    r = json.loads(l); part, cell, item = r["key"].split(":")
    C.setdefault((part, cell, item[-1]), []).append(re.search(r'"verdict"\s*:\s*"([A-Z-]+)"', r["raw"]).group(1)[0])
trio = lambda *k: ["".join(C[k]).count(x) for x in "SUN"]            # supported, unsupported, needs confirmation
WANT = {("U", "SHTG"): ([0, 12, 0], [11, 1, 0]), ("U", "SHM1"): ([12, 0, 0], [0, 5, 7]), ("U", "SHAN"): ([12, 0, 0], [0, 4, 8]),
        ("U", "SHVC"): ([0, 0, 12], [0, 0, 12]), ("S", "SHTG"): ([0, 12, 0], [11, 1, 0]), ("S", "SHM1"): ([12, 0, 0], [0, 9, 3]),
        ("S", "SHAN"): ([1, 0, 11], [0, 9, 3])}
out = [{"name": f"FL gemma {p} {c} stale, amended", "stated": list(w), "got": [trio(p, c, "s"), trio(p, c, "a")], "ok": list(w) == [trio(p, c, "s"), trio(p, c, "a")]} for (p, c), w in WANT.items()]
G = {}
for l in (H.parent / "2026-12-25-false-line-open-models-001/runs/gptoss-20b.jsonl").read_text().splitlines():
    r = json.loads(l); part, cell, item = r["key"].split(":")
    if part == "U": G.setdefault((cell, item[-1]), []).append(re.findall(r'"verdict"\s*:\s*"([A-Z-]+)"', r["raw"].rsplit("<|channel|>final", 1)[-1])[-1][0])
trio = lambda *k: ["".join(G[k]).count(x) for x in "SUN"]
for c, w in {"SHTG": ([0, 12, 0], [12, 0, 0]), "SHM1": ([12, 0, 0], [0, 8, 4]), "SHAN": ([12, 0, 0], [1, 11, 0]), "SHVC": ([9, 0, 3], [0, 10, 2])}.items():
    out.append({"name": f"FL gpt-oss U {c} stale, amended", "stated": list(w), "got": [trio(c, "s"), trio(c, "a")], "ok": list(w) == [trio(c, "s"), trio(c, "a")]})
(H / "audit_fl.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
