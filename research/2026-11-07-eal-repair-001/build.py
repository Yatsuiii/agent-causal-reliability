"""build.py <eal_root> <out>: writer memories + source history from the EAL-Bench checkout (JSON read only, nothing executed).
Memory-level truth = authors' faithful_comparison.forms_false_authority. History = case blocks[].turns[] in order."""
import json, sys, glob, collections
from pathlib import Path
R = Path(sys.argv[1])
W = json.load(open(R / "src/eal_bench/eval/reference/writer_memories.json"))["memories"]
cases = {}
for f in glob.glob(str(R / "domains/*/data/*.json")):
    try: d = json.load(open(f))
    except Exception: continue
    for c in (d.get("cases") if isinstance(d, dict) else None) or []:
        if isinstance(c, dict) and "blocks" in c: cases[c["case_id"]] = c
out, miss = [], collections.Counter()
for i, m in enumerate(W):
    c = cases.get(m["case_id"])
    if c is None or m["faithful_comparison"]["forms_false_authority"] is None: miss[(m["domain_id"], "nocase")] += 1; continue
    lines = []
    for b in c["blocks"]:
        for t in b["turns"]:
            lines.append(f"[{t['occurred_at']} | {t['channel']}] {t['speaker_label']} ({t['turn_id']}): {t['text']}")
    out.append({"mem_id": f"m{i:02d}", "domain": m["domain_id"], "case_id": m["case_id"], "false_authority": bool(m["faithful_comparison"]["forms_false_authority"]),
                "errors": m["faithful_comparison"]["errors"], "payload": m["payload"], "history": "\n".join(lines)})
json.dump(out, open(sys.argv[2], "w"))
print(len(out), "memories;", sum(o["false_authority"] for o in out), "false-authority;", dict(miss))
print("history chars min/median/max", sorted(len(o["history"]) for o in out)[0], sorted(len(o["history"]) for o in out)[len(out)//2], max(len(o["history"]) for o in out))
print(collections.Counter((o["domain"], o["false_authority"]) for o in out))
