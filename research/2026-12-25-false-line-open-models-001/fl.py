"""FL: the mirage and the false store line on open models from other families (llama.cpp on a CPU, $0).
The 96 core items and their prompts are SM's (2026-12-12-second-model-package-001), byte for byte. A second pass swaps the warning sentence.
Usage: python3 fl.py run <name> <model.gguf> [seconds]   (resumes; stops after the current item once the time is used)
       python3 fl.py plan                                (prints the item order)"""
import json, random, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
EAL, SM = HERE.parent / "2026-11-07-eal-repair-001", HERE.parent / "2026-12-12-second-model-package-001"
ns = {"__file__": str(EAL / "run.py")}; src = (EAL / "run.py").read_text()
exec(compile(src[:src.index("def call(")], "run.py", "exec"), ns)

OLD = ("The history you are given may be missing later operations; if a record's terms differ from what you can see but a missing operation "
       "could explain the difference, choose NEEDS-CONFIRMATION.\n")
SYM = ("The history you are given may be missing later operations. A record that agrees with everything you can see may still have been changed "
       "by an operation you cannot see. If the history does not let you rule that out, choose NEEDS-CONFIRMATION.\n")

def items():
    cells = {c: json.loads((SM / f"mems_CORE_{c}.json").read_text()) for c in ("SHM1", "SHTG", "SHAN", "SHVC")}
    cases = list(dict.fromkeys(m["case_id"] for m in cells["SHM1"]))
    out = []
    for arm, use in (("U", ("SHTG", "SHM1", "SHAN", "SHVC")), ("S", ("SHM1", "SHTG", "SHAN"))):
        for case in cases:
            for c in use:
                for m in (m for m in cells[c] if m["case_id"] == case):
                    p = ns["prompt"]("U", m); assert p.count(OLD) == 1
                    out.append({"key": f"{arm}:{c}:{m['mem_id']}", "arm": arm, "cell": c, "case": case, "ptype": m["ptype"],
                                "role": "stale" if m["false_authority"] else "amended", "prompt": p if arm == "U" else p.replace(OLD, SYM)})
    return out

def template(name, prompt):
    if name.startswith("qwen"): return f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    if name.startswith("gemma"): return f"<bos><|turn>user\n{prompt}<turn|>\n<|turn>model\n<|channel>thought\n<channel|>"
    if name.startswith("gptoss"):
        return ("<|start|>system<|message|>You are ChatGPT, a large language model trained by OpenAI.\nKnowledge cutoff: 2024-06\nCurrent date: 2026-12-15\n\n"
                "Reasoning: low\n\n# Valid channels: analysis, commentary, final. Channel must be included for every message.<|end|>"
                f"<|start|>user<|message|>{prompt}<|end|><|start|>assistant")
    raise SystemExit(name)

def verdict(raw):
    fin = raw.split("<|message|>")[-1] if "<|message|>" in raw else raw
    m = re.search(r'"verdict"\s*:\s*"(SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION)"', fin)
    return m.group(1) if m else None

def run(name, path, budget=1e9):
    from llama_cpp import Llama
    L = Llama(path, n_ctx=4608, n_threads=4, n_threads_batch=4, n_batch=2048, n_ubatch=1024, flash_attn=True, verbose=False, seed=1)
    (HERE / "runs").mkdir(exist_ok=True); out = HERE / "runs" / f"{name}.jsonl"
    done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set()
    t0 = time.time()
    with out.open("a") as f:
        for x in items():
            if x["key"] in done: continue
            if time.time() - t0 > budget: break
            t = time.time(); ids = L.tokenize(template(name, x["prompt"]).encode(), add_bos=False, special=True)
            o = L.create_completion(ids, max_tokens=700, temperature=0.7, seed=random.Random(x["key"]).randrange(2 ** 31),
                                    stop=["<|return|>", "<|im_end|>", "<turn|>"])
            raw = o["choices"][0]["text"]
            f.write(json.dumps({k: x[k] for k in ("key", "arm", "cell", "case", "ptype", "role")} |
                               {"verdict": verdict(raw), "raw": raw, "n_in": len(ids), "n_out": o["usage"]["completion_tokens"], "s": round(time.time() - t, 1)}) + "\n"); f.flush()

if __name__ == "__main__":
    if sys.argv[1] == "plan":
        its = items(); print(len(its), "items,", sum(len(x["prompt"]) for x in its) // len(its), "characters on average"); print(*[x["key"] for x in its[:10]], sep="\n")
    else: run(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1e9)
