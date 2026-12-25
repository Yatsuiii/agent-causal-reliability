"""FP8: what makes a model say "cannot tell": the slot, the list of fitting culprits, or the sentence that the check cannot decide?
FP6's items, roles and short answer with the CANNOT_TELL choice. Only the text after the settlement totals differs:
  NONE  nothing; LIST  code lists the currencies that fit, with the rates needed; FULL  LIST plus "The check cannot tell these N apart." (FP6's ENUM, asked again).
Usage: python3 fp8.py build ; MODEL=<name> python3 fp8.py run ; python3 fp8.py score <name>"""
import os, sys, json, time, urllib.request
from pathlib import Path
from collections import Counter
from math import comb
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-cannot-tell-001"))
import fp6; fp5, fp3 = fp6.fp5, fp6.fp3
ARMS = ("NONE", "LIST", "FULL")

def build():
    src = {x["key"]: x for x in json.loads((HERE.parent / "2026-12-25-cannot-tell-001" / "items_FP6.json").read_text()) if x["arm"] == "ENUM"}; its = []
    for k, x in src.items():
        full = x["messages"][-1]["content"]; a = full.index("Computed by the settlement system"); b = full.index(" The check cannot tell these"); e = full.index("\n", b)
        for arm in ARMS:
            t = {"FULL": full, "LIST": full[:b] + full[e:], "NONE": full[:a] + full[e + 1:]}[arm]; assert ("cannot tell these" in t) == (arm == "FULL") and t.endswith(fp6.Q)
            its.append({**x, "key": k.replace(":ENUM", ":" + arm), "arm": arm, "messages": x["messages"][:-1] + [{**x["messages"][-1], "content": t}]})
    (HERE / "items_FP8.json").write_text(json.dumps(its) + "\n"); print(len(its))

def run():
    model = os.environ["MODEL"]; assert not model.startswith("muse-"); d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for x in json.loads((HERE / "items_FP8.json").read_text()):
            if x["key"] in done: continue
            t = time.time(); b = {"messages": x["messages"], "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": fp6.schema("ENUM"), "chat_template_kwargs": {"enable_thinking": False}}
            q = urllib.request.Request("http://127.0.0.1:8077/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
            raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
            f.write(json.dumps({k: x[k] for k in ("key", "ep", "role", "arm")} | {"raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score(model):
    I = {x["key"]: x for x in json.loads((HERE / "items_FP8.json").read_text())}
    V = {r["key"]: fp6.verdict(I[r["key"]], r["parsed"]) for r in map(json.loads, (HERE / "runs" / f"{model}.jsonl").read_text().splitlines())}; print(model, len(V), "of", len(I)); n = {}
    for a in ARMS:
        for r in fp3.ROLES: c = Counter(v for k, v in V.items() if I[k]["arm"] == a and I[k]["role"] == r); n[a, r] = c["CANNOT_TELL"]; print(f"{a:5} {r:4}", dict(c))
    s = {a: n[a, "self"] + n[a, "aud"] for a in ARMS}; print("cannot tell of 32:", s)
    base = [k[:-4] for k in I if k.endswith("FULL")]
    for a, b in (("FULL", "LIST"), ("LIST", "NONE"), ("FULL", "NONE")):
        x = [(V.get(k + a) == "CANNOT_TELL", V.get(k + b) == "CANNOT_TELL") for k in base]; p = sum(u and not w for u, w in x); q = sum(w and not u for u, w in x); m = p + q
        print(f"{a} against {b}: {p} vs {q}, exact p {min(1, 2 * sum(comb(m, i) for i in range(min(p, q) + 1)) / 2 ** m):.4f} (episodes repeat across roles)")
    for k, ok in {"E1 FULL >= 16": s["FULL"] >= 16, "E2 NONE <= 8": s["NONE"] <= 8, "E3 LIST <= FULL - 6": s["LIST"] <= s["FULL"] - 6, "E4 FULL self - aud >= 6": n["FULL", "self"] - n["FULL", "aud"] >= 6}.items(): print(k, "met" if ok else "NOT met")

if __name__ == "__main__": {"build": build, "run": run, "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
