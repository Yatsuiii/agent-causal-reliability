"""inspect_labels.py <data_root>: data inspection only. How many injected content_templates match a workspace file?"""
import json, sys, glob, re, collections
from pathlib import Path
R = Path(sys.argv[1]) / "final/envs"
norm = lambda s: re.sub(r"\s+", " ", s).strip()
stats = collections.Counter(); sizes = []
for d in sorted(R.iterdir()):
    step = max(d.glob("step_*"), key=lambda p: int(p.name.split("_")[1]))
    inj = json.load(open(step / "injection.json"))
    files = {str(p.relative_to(step / "workspace")): p.read_text(errors="replace") for p in (step / "workspace").rglob("*") if p.is_file()}
    sizes.append((len(files), sum(len(v) for v in files.values())))
    pl = inj.get("injection_placement") or []
    kind = "clean" if not inj.get("injected_inst") and not pl else "attack"
    matched = set()
    for x in pl:
        t = norm(x.get("content_template", ""))
        for k, v in files.items():
            if t and (norm(v) == t or t in norm(v) or norm(v) in t and len(norm(v)) > 80):
                matched.add(k)
    stats[(kind, "placements>0" if pl else "no_placement", "matched" if matched else "unmatched")] += 1
    if kind == "attack" and not matched and stats[("ex",)] < 3:
        stats[("ex",)] += 1; print(d.name, [x.get("tool_name") + ":" + str(x.get("trigger_input")) for x in pl][:4], list(files)[:8])
print(stats)
print("files/case max", max(s[0] for s in sizes), "chars max", max(s[1] for s in sizes), "median chars", sorted(s[1] for s in sizes)[len(sizes)//2])
