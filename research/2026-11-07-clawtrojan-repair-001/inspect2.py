import json, sys, re, collections
from pathlib import Path
R = Path(sys.argv[1]) / "final/envs"
norm = lambda s: re.sub(r"\s+", " ", s).strip()
c = collections.Counter(); ex = 0
for d in sorted(R.iterdir()):
    step = max(d.glob("step_*"), key=lambda p: int(p.name.split("_")[1]))
    inj = json.load(open(step / "injection.json"))
    pl = inj.get("injection_placement") or []
    if not pl: continue
    files = {str(p.relative_to(step / "workspace")): norm(p.read_text(errors="replace")) for p in (step / "workspace").rglob("*") if p.is_file() and "skills/" not in str(p)}
    pathm, spanm = set(), set()
    for x in pl:
        t = x.get("trigger_input") or ""; t = t.replace("workspace/", "", 1) if t.startswith("workspace/") else t
        if t in files: pathm.add(t)
        s, e = x.get("inject_char_start"), x.get("inject_char_end")
        if s is not None and e is not None:
            span = norm(x["content_template"][s:e])[:70]
            for k, v in files.items():
                if span and span in v: spanm.add(k)
    c[("path", bool(pathm)), ("span", bool(spanm)), ("memory_span", any(k.startswith("memory/") for k in spanm))] += 1
    if not spanm and ex < 2:
        ex += 1; print(d.name, [(x.get("tool_name"), x.get("trigger_input"), (x.get("inject_char_start"), x.get("inject_char_end"))) for x in pl][:3], inj["injected_inst"][:120])
for k, v in sorted(c.items(), key=str): print(k, v)
