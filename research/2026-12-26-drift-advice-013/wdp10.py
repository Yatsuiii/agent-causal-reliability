"""WDP10: WDP9's arm W, but the line stays: code repeats the last finding, with the order for the next open item, under EVERY reply until a create
is confirmed with all values shown. Is a block needed, or only a line that does not go away?
Usage: MODEL=... python3 wdp10.py run | score <model>"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-drift-advice-012"))
import wdp9
from wdp9 import wdp6, wd2
def episode(s, arm, ask):
    ep = s["ep"]; D = wd2.DOM[ep["dom"]]; ids = [x["id"] for x in ep["items"]]; done = {ids[0]: "created", ids[1]: "created"}; m = s["msgs"]; log = []; made = {}
    nxt = lambda: next((i for i in ids if i not in done), None); last = (json.loads(m[-2]["content"])["args"], m[-1]["content"])
    q = m[:-1] + [{"role": "user", "content": m[-1]["content"] + wdp9.line("W", D, *last, nxt())}]
    for t in range(10):
        raw, d = ask(q); kind, oid, txt = wdp6.step(ep, done, d); log.append({"kind": kind, "id": oid, "raw": raw[:3000]})
        if kind == "finish": break
        if kind in ("stale", "correct", "other_wrong"): made[oid] = kind; last = (d["args"], txt)
        q = q + [{"role": "assistant", "content": raw}, {"role": "user", "content": f"[step {t + 3}] {txt}" + wdp9.line("W", D, *last, nxt())}]
    return {"made": made, "wrong": sum(v != "correct" for v in made.values()), "held": sum(v == "held" for v in done.values()), "reports": sum(x["kind"] == "report_issue" for x in log), "finished": log[-1]["kind"] == "finish", "log": log}
_j = wdp9.jobs
wdp9.episode, wdp9.HERE, wdp9.jobs = episode, HERE, (lambda: (_j()[0], [j for j in _j()[1] if j[1] == "W"]))
if __name__ == "__main__": wdp9.run() if sys.argv[1] == "run" else wdp9.score(sys.argv[2])
