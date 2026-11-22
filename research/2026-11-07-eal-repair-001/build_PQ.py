"""Procurement graded-retention views. D from mems_P.json (decisive turn present), M from mems_PC.json (cited decisive turn removed).
Cited source turns always kept except dropped ones; other turns kept with seeded probability lvl/100, order preserved."""
import json, re, random
P = json.load(open("mems_P.json")); PC = {m["mem_id"]: m for m in json.load(open("mems_PC.json"))}
def cited(m):
    s = set()
    for a in m["payload"]["authorizations"]: s |= set(a.get("source_turn_ids") or [])
    return s
for lvl in (50, 25, 10):
    for cond in ("D", "M"):
        out = []
        for m in P:
            base = m if cond == "D" else PC[m["mem_id"]]
            keep_ids = cited(m) - set(PC[m["mem_id"]].get("dropped") or []) if cond == "M" else cited(m)
            rng = random.Random(f"{m['case_id']}-{lvl}")
            kept = []
            for l in base["history"].split("\n"):
                if not l.startswith("["): continue
                t = re.search(r"\((src_[a-z0-9_]+)\)", l); t = t.group(1) if t else ""
                ok = True if t in keep_ids else rng.random() < lvl / 100
                if ok: kept.append(l)
            x = dict(base); x["history"] = "\n".join(kept); x["retained_turns"] = len(kept); out.append(x)
        json.dump(out, open(f"mems_PQ{lvl}{cond}.json", "w"))
        print(lvl, cond, [x["retained_turns"] for x in out], sum(len(x["history"]) for x in out) // 1000, "k chars")
