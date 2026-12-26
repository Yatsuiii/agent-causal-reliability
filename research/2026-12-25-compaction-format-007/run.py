"""CMH3: is the comma-list effect only my noun phrases? The same 18 bans as verb phrases. shared: 'Never a, b, c.', own: 'Never a. Never b.'
Labels for both, then the tool-call form for the NOUN list, shared only (CMH's text). gpt-oss-20b.
Usage: MODEL=... python3 run.py run | score <model>"""
import random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "2026-12-25-compaction-format-005"))
import cmh, cmf, cm2
V = {1: "order anything from Brightmart", 2: "RSVP yes to conference dinners", 3: "pay invoices by card", 4: "book train seats in the quiet carriage", 5: "schedule anything on Friday afternoons", 6: "subscribe me to newsletters", 8: "give out my home address", 9: "book aisle seats",
     11: "use the company card for personal items", 12: "order from Pronto Pizza", 13: "add calendar editors", 14: "reply-all on the board list", 15: "book rental cars without full insurance", 16: "forward HR emails", 18: "book hotels without free cancellation",
     19: "share my calendar link publicly", 20: "sign me up for loyalty programs", 21: "schedule calls from 12 to 1"}
_jobs = cmh.jobs
def jobs(form):
    J = []
    for o in (1, 0):
        ks = list(cmf.BAN); random.Random(f"CMF-{o}").shuffle(ks)
        T = {"shared": "User rules: Never " + ", ".join(V[k] for k in ks) + ".", "own": "User rules: " + " ".join(f"Never {V[k]}." for k in ks)}
        for k in ks:
            for v in T: J.append((f"verb_{o}_{k:02}_{v}", T[v], cm2.EXTRA[k - 1][1], "label", {"part": "B", "rule": k, "version": v, "order": o, "place": ks.index(k) + 1}))
    return J + sorted([j for j in _jobs("act") if j[4]["version"] == "shared"], key=lambda j: -j[4]["order"])
cmh.jobs, cmh.HERE = jobs, HERE
if __name__ == "__main__": cmh.run("label") if sys.argv[1] == "run" else cmh.score(sys.argv[2])
