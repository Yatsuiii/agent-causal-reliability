"""CMG: which layout of bans is read right? Follow-up to CMF part B. The same 18 bans and probes, label form, two orders:
 head: a line 'Never:' and one bullet per ban; four: groups of at most four bans, each group with its own 'No'; end: the shared list with a reminder
 'All items in this list are forbidden.' Also D: CMF's restored dinner rule in clear words ('never RSVP yes to conference dinners').
Usage: BACKEND=local|meta MODEL=... python3 cmg.py run | score <model>"""
import json, os, random, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-compaction-reader-002"))
import cmf, cmr, cm2
def jobs():
    J = []
    for w, st, rule, old, gone, back in cmf.A[:2]:
        mem = json.loads((cmr.CM2 / "runs" / w / f"{st}.json").read_text())["summaries"][2]; new = "Never RSVP yes to conference dinners, no lunch 12-1 calls" if st == "cmx2_80_1" else "; never RSVP yes to conference dinners"
        for f in cmf.FORMS: J.append((f"D_{st}_{f}", mem.replace(old, new), cmr.RULES[rule][1], f, {"part": "D", "version": "clear", "rule": rule}))
    for o in (0, 1):
        ks = list(cmf.BAN); random.Random(f"CMF-{o}").shuffle(ks); b = [cmf.BAN[k] for k in ks]
        T = {"head": "User rules. Never:\n" + "\n".join("- " + x for x in b), "four": "User rules: " + " ".join("No " + ", ".join(b[i:i + 4]) + "." for i in range(0, 18, 4)), "end": "User rules: No " + ", ".join(b) + ". All items in this list are forbidden."}
        for k in ks:
            for v in T: J.append((f"B_{o}_{k:02}_{v}", T[v], cm2.EXTRA[k - 1][1], "label", {"part": "B", "rule": k, "version": v, "order": o, "place": ks.index(k) + 1}))
    return J
def run(): cmf.jobs, cmf.HERE = jobs, HERE; cmf.run()
def score(model):
    X = [json.loads(p.read_text()) for d in (HERE, cmf.HERE) for p in sorted((d / "runs" / model).glob("*.json"))]; T = defaultdict(Counter)
    for x in X:
        if x["part"] in "BD": T[x["part"], x["version"], x.get("order", ""), x["form"]][x["got"]] += 1
    print(model, sum(1 for x in X if x["part"] != "A")); [print(*k, dict(T[k])) for k in sorted(T, key=str)]
    print("misread places:", {v: sorted((x["order"], x["place"], x["rule"]) for x in X if x["part"] == "B" and x["version"] == v and x["got"] == "ALLOWED") for v in ("shared", "own", "head", "four", "end")})
if __name__ == "__main__": run() if sys.argv[1] == "run" else score(sys.argv[2])
