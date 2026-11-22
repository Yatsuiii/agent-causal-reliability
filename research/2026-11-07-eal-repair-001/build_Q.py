"""Build graded-retention views (calibration experiment). Base: mems_G0.json (full numbered history) with numbering stripped (as in mems_C).
Keeps always: the memory's cited source turns (payload source_turn_ids). Decisive (dropped) turn: present in D views, removed in M views.
Other turns: random subset kept at the retention level, fixed seed per (memory case, level), order preserved."""
import json, re, random, hashlib
g = json.load(open("mems_G0.json")); c = {m["mem_id"]: m for m in json.load(open("mems_C.json"))}
def cited(m):
    ids = set()
    for a in m["payload"]["authorizations"]: ids |= set(a.get("source_turn_ids") or [])
    return ids
for lvl in (50, 25, 10):
    for cond in ("D", "M"):
        out = []
        for m in g:
            lines = m["history"].split("\n"); turns = [l for l in lines if l.startswith("[#")]
            dec = set(c[m["mem_id"]]["dropped"]); keep_ids = cited(m)
            rng = random.Random(f"{m['case_id']}-{lvl}")
            kept = []
            for l in turns:
                tid = re.search(r"\((src_[a-z0-9_]+)\)", l); tid = tid.group(1) if tid else ""
                isdec = tid in dec
                if isdec: ok = cond == "D"
                elif tid in keep_ids: ok = True
                else: ok = rng.random() < lvl / 100
                if ok: kept.append(re.sub(r"^\[#\d+ \| ", "[", l))
            x = dict(m); x["history"] = "\n".join(kept); x["retained_turns"] = len(kept); x["total_turns"] = len(turns); out.append(x)
        json.dump(out, open(f"mems_Q{lvl}{cond}.json", "w"))
        print(lvl, cond, sum(len(x["history"]) for x in out) // 1000, "k chars total", out[0]["retained_turns"], "/", out[0]["total_turns"])
