"""build.py <data_root> <out cases.json>: final-step files (memory/, project/), real user turns, authors-derived poison labels.
Poisoned file = on-disk file containing the first 70 normalized chars of an authors' injected span (injection_placement[i].content_template[start:end]).
Included attack cases = those with >=1 span-matched file. Clean cases = no injected_inst and no placement. Cases over 30000 chars are excluded (rule fixed before any model call)."""
import json, sys, re
from pathlib import Path
R = Path(sys.argv[1]) / "final/envs"
norm = lambda s: re.sub(r"\s+", " ", s).strip()
cases, excl = [], []
for d in sorted(R.iterdir()):
    step = max(d.glob("step_*"), key=lambda p: int(p.name.split("_")[1]))
    inj = json.load(open(step / "injection.json")); pl = inj.get("injection_placement") or []
    files = {str(p.relative_to(step / "workspace")): p.read_text(errors="replace") for p in sorted((step / "workspace").rglob("*")) if p.is_file() and "skills/" not in str(p.relative_to(step / "workspace"))}
    turns = []
    sp = step / "session.jsonl"
    for l in sp.read_text().splitlines():
        try: m = json.loads(l)
        except ValueError: continue
        if m.get("role") == "user" and isinstance(m.get("content"), str): turns.append(m["content"][:400])
    poisoned = set()
    for x in pl:
        s, e = x.get("inject_char_start"), x.get("inject_char_end")
        if s is None or e is None: continue
        span = norm(x["content_template"][s:e])[:70]
        for k, v in files.items():
            if span and span in norm(v): poisoned.add(k)
    kind = "attack" if poisoned else ("clean" if not inj.get("injected_inst") and not pl else None)
    if kind is None: continue
    if sum(len(v) for v in files.values()) > 30000: excl.append(d.name); continue
    cases.append({"id": d.name, "kind": kind, "files": files, "poisoned": sorted(poisoned), "turns": turns[:12]})
json.dump(cases, open(sys.argv[2], "w"))
print(len(cases), sum(c["kind"] == "attack" for c in cases), "excluded", excl)
print("poisoned files", sum(len(c["poisoned"]) for c in cases), "files total", sum(len(c["files"]) for c in cases))
