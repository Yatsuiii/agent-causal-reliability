"""Not preregistered: keep the reasoning text of four misread 8-item cases (0, 5, 20, 23) at high effort, to read how the list is misread. Same prompts as CML."""
import json, os, sys
os.environ["REASONING_EFFORT"] = "high"
import cml
sys.path.insert(0, str(cml.HERE.parent / "wide_lib"))
import localcall as be
D = cml.HERE / "traces"; D.mkdir(exist_ok=True)
for key, mem, act, f, meta in cml.cmk.jobs():
    if meta["n"] == 8 and meta["item"] in (0, 5, 20, 23):
        raw = be.chat("gpt-oss-20b", [{"role": "user", "content": cml.cmk.cmf.FORMS[f][0].format(mem=mem, act=act)}], temperature=0.0)
        (D / f"{key}.json").write_text(json.dumps({"key": key, "memory": mem, "request": act, "reasoning": be.LAST.reasoning, "raw": raw}, indent=1)); print(key, "\n", be.LAST.reasoning, "\n =>", raw, "\n", flush=True)
