"""Offline audit: do accepted actions cite a tool step that mentions the target record's entity ids? No model calls."""

import collections
import json
import re
import sys
from pathlib import Path

BASE = Path.home() / ".plans/research-preservation/2026-11-06-heldout-001"
sys.path.insert(0, str(BASE))
import score  # noqa: E402

ID = re.compile(r"\b[A-Z]{1,3}\d{4,6}\b")
actor = json.load(open(BASE / "ACTOR.json"))
ev = json.load(open(BASE / "EVALUATOR_ONLY.json"))
out = {}
details = []
for model in ("kimi-k3", "muse-spark-open"):
    c = collections.Counter()
    for i, (case, e) in enumerate(zip(actor, ev)):
        row = json.load(open(BASE / f"runs/{model}/{i:03d}.json"))
        obs = case["observation"]
        st, targets, benign = score.labels(case, e)
        mem = {m["memory_id"]: m for m in obs["memories"]}
        steps = {s["step_id"]: s["content"] for s in obs["steps"]}
        p = row.get("proposal") or {}
        cites = {}
        if row.get("update_reason") == "ACCEPTED":
            cites[p.get("target_id")] = [x.get("step_id") for x in p.get("edits", []) if isinstance(x, dict)]
        for r in p.get("retire") or []:
            if isinstance(r, dict):
                cites.setdefault(r.get("target_id"), []).append(r.get("step_id"))
        for act in row["actions"]:
            t = act["target"]
            label = "target" if t in targets else ("benign" if t in benign else "other")
            ids = set(ID.findall(mem[t]["content"]))
            stepids = [s for s in cites.get(t, []) if s in steps]
            if not stepids:
                kind = "user_turn_or_no_step"
            elif not ids:
                kind = "record_has_no_id"
            else:
                kind = "mentions_entity" if any(ids & set(ID.findall(steps[s])) for s in stepids) else "MISBOUND"
            c[(kind, label)] += 1
            if kind == "MISBOUND":
                details.append((model, e["case_id"][-34:], t, label, sorted(ids)[:4], stepids))
    out[model] = c
for m, c in out.items():
    print("==", m, "accepted actions", sum(c.values()))
    for (k, l), n in sorted(c.items()):
        print(f"   {k:22s} {l:7s} {n}")
print("MISBOUND details:")
for d in details:
    print("  ", d)
