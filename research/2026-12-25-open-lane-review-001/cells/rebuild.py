"""Rebuild every prompt of OC, LP, GL, HO with the runners' own item builders (no model, no tokenizer). Heavy imports are stubbed.
Usage: python3 rebuild.py <out_dir>   writes OC.json LP.json GL.json HO.json"""
import sys, types, json
from pathlib import Path
R = Path(__file__).resolve().parents[2]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); sys.dont_write_bytecode = True
for name, attrs in {"torch": (), "numpy": (), "layerstream": ("Runner", "share_prefixes"), "huggingface_hub": ("snapshot_download",), "transformers": ("AutoTokenizer",)}.items():
    m = types.ModuleType(name)
    for a in attrs: setattr(m, a, None)
    sys.modules[name] = m
for d in ("ig-local-001", "core-cells-open-001", "line-placement-001", "gap-ladder-001", "handoff-open-models-002"): sys.path.insert(0, str(R / f"2026-12-25-{d}"))
import oc_run, lp_run, gl_run, ho_run, ig2_run as I, build_items as B
w = lambda n, x: (out / n).write_text(json.dumps(x))
w("OC.json", oc_run.items()); w("LP.json", lp_run.items())
cs = I.load_cases("clean:frozen36"); w("CASES.json", cs)
gl = [dict(case=c["case"], cell=x, ptype=c["ptype"], prompt=gl_run.text(c, x)) for c in cs for x in gl_run.CELLS]
for c in cs:
    for n, m, v, t in (("yG", "s", "G", I.typed(c, "G")), ("yC", "s", "C", I.typed(c, "C")), ("xG", "s", "G", I.notice(c, "G")), ("sV", "s", "V", "")): gl.append(dict(case=c["case"], cell="IG2:" + n, ptype=c["ptype"], prompt=B.prompt(c, m, v, t)))
w("GL.json", gl); w("HO.json", ho_run.all_items()); print("ok")
