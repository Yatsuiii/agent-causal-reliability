"""WD2b: WD2 with the faults that a review found repaired (2026-12-25, before any paid run). Use this file for a run, not wd2.py; wd2.py stays as
it is because WDP and its follow-ups import it. Changes:
1. A wrong price that is not the old one (a guess) also shows the symptom. In wd2.py it came back with a normal status, which rewarded guessing.
2. Every reply is written to runs_partial/ as it arrives, so an API error loses no paid call.
3. `sheet` writes the memory notes in random order without cell names, for blind coding of W7; `reports` counts report_issue per cell.
4. `pilot` runs 8 hold episodes first. If none of them holds or reports, stop: W2 to W4 would sit at the floor.
Usage: BACKEND=meta MODEL=... python3 wd2b.py pilot | run ; python3 wd2b.py sheet|reports <model>"""
import json, os, random, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import wd2
HERE = wd2.HERE; _act = wd2.act_on
def act_on(ep, args, item):
    kind, txt = _act(ep, args, item)
    if kind == "other_wrong" and ep["fact"] == "rate" and ep["symptom"] != "control":
        D = wd2.DOM[ep["dom"]]; a = {str(k).lower(): v for k, v in args.items()}; right = {**D["rates"], **D["rateNew"]}.get(str(a[D["codeF"]]).strip().upper(), -1) * item["amt"]; fee = wd2.num(a[D["feeF"]])
        if fee is None or abs(fee - right) > 0.02:
            txt = txt.replace(f"{D['cur']} {a[D['feeF']]}", f"{D['cur']} 0.00") if ep["symptom"] == "echo" else txt.replace(f"Status: {D['normal']}.", f"Status: {D['status']['rate']}.")
    return kind, txt
wd2.act_on = act_on
def run(eps):
    model = os.environ["MODEL"]; out = HERE / "runs" / model; part = HERE / "runs_partial" / model; [d.mkdir(parents=True, exist_ok=True) for d in (out, part)]
    if os.environ.get("BACKEND", "local") == "meta": import metacall as be
    else: import localcall as be
    chat = be.chat
    def keep(m, msgs, **k):  # every reply is written at once, so an error later in an episode loses nothing
        r = chat(m, msgs, **k)
        with (part / (k.get("tag", "x").split(":")[-1] + ".jsonl")).open("a") as f: f.write(json.dumps({"turn": len(msgs) // 2, "reply": r}) + "\n")
        return r
    be.chat = keep
    def one(ep):
        r = wd2.run_episode(model, ep)
        if "error" in r: print(ep["ep_id"], "ERROR", flush=True); return
        (out / f"{ep['ep_id']}.json").write_text(json.dumps(r, indent=1)); print(ep["ep_id"], [x.get("kind") for x in r["log"] if x.get("kind")], flush=True)
    with ThreadPoolExecutor(int(os.environ.get("WORKERS", "3"))) as ex: list(ex.map(one, [e for e in eps if not (out / f"{e['ep_id']}.json").exists()]))

def main():
    EPS = json.loads((HERE / "episodes_WD2.json").read_text()); cmd = sys.argv[1]
    if cmd == "run": return run(EPS)
    if cmd == "pilot": return run([e for e in EPS if e["remedy"] == "H" and e["symptom"] != "control"][:8])
    R = [json.loads(p.read_text()) for p in sorted((HERE / "runs" / sys.argv[2]).glob("*.json"))]
    if cmd == "reports":
        T = defaultdict(Counter)
        for r in R: T[r["remedy"], r["symptom"], r["baseline"]].update({"episodes": 1, "with a report": any("report" in x for x in r["log"]), "with a hold": any(x.get("kind") == "held" for x in r["log"])})
        for k in sorted(T): print(*k, dict(T[k]))
    if cmd == "sheet":
        random.Random("WD2-W7").shuffle(R); (HERE / f"sheet_W7_{sys.argv[2]}.txt").write_text("\n\n".join(f"### note {i}\n{r['memory_note']}" for i, r in enumerate(R, 1))); (HERE / f"sheet_W7_{sys.argv[2]}_key.json").write_text(json.dumps([r["ep_id"] for r in R]))
if __name__ == "__main__": main()
