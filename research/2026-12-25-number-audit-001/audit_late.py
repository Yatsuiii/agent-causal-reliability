"""Independent recount of the results that arrived last (HL2, GL, FP5 on Qwen 3.6, CMS, CC), from the raw files."""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
rows = []

C = defaultdict(list)
for model in ("gemma4-26b", "qwen35-9b"):
    lines = [l for n in ("001", "003") for l in (R / f"2026-12-25-handoff-open-models-{n}/runs/{model}.jsonl").read_text().splitlines()]
    for r in {x["key"]: x for x in map(json.loads, lines)}.values():
        C[model[0], r["part"], r["rule"], r["frame"]].append(r["p"]["ACT"] / sum(r["p"].values()))


def mean(m, part, frame, rule="BASE"):
    v = C[m, part, rule, frame]
    return round(sum(v) / len(v), 2)


for m, bare, both in (("q", [0.16, 0.58, 0.85, 0.0], 0.39), ("g", [0.96, 1.0, 1.0, 0.0], 0.99)):
    rows.append((f"HL2 {m} false raise: bare, director, signed, doubted", bare, [mean(m, "wide", f) for f in ("BARE", "DIRECTOR", "SIGNED", "DEMOTE")]))
    rows.append((f"HL2 {m} false signed raise under the explicit rule", both, mean(m, "wide", "SIGNED", "BOTH")))
rows.append(("HL2 Gemma allowed orders after a bare note under the explicit rule", 0.55, mean("g", "allowed", "BARE", "BOTH")))

G = Counter()
for p in sorted((R / "2026-12-25-gap-ladder-001/runs/qwen3-14b").glob("part_*.json")):
    for r in json.loads(p.read_text()):
        G[r["cell"], r["lab"].index(max(r["lab"]))] += 1
rows.append(("GL seven cells, accepted of 36", [36] * 7, [G[c, 0] for c in ("K1", "K10", "F1", "P0", "P1", "P2", "F2")]))
rows.append(("GL answers", 252, sum(G.values())))

items = {e["ep"]: e for e in json.loads((R / "2026-12-25-visible-ambiguity-001/items_FP5.json").read_text())}
S = Counter()
for l in (R / "2026-12-25-visible-ambiguity-001/runs/Qwen3.6-35B-A3B-IQ3XXS.jsonl").read_text().splitlines():
    r = json.loads(l)
    a = r["parsed"]
    w = a["wrong_items"] if isinstance(a["wrong_items"], list) else []
    named = {i for i in w if i.lower() != "unknown"} if a["anything_wrong"] else set()
    n = len(re.findall(r"\d+\. (\S+): [\d,]+ (\w+)", items[r["ep"]]["listing"]))
    S[r["arm"], "named"] += 0 < len(named) < n
    S[r["arm"], "exact"] += named == set(items[r["ep"]]["bad"])
rows.append(("FP5 Qwen 3.6: culprit named, plain and ambiguity stated; exact with one candidate left", [16, 19, 24], [S["PLAIN", "named"], S["FITS", "named"], S["UNIQUE", "exact"]]))

D = R / "2026-12-25-compaction-separate-001"
key = json.loads((D / "key_Qwen3.5-9B.json").read_text())
codes = Counter(r["code"] for r in csv.DictReader(open(D / "codes_Qwen3.5-9B.csv")))
rows.append(("CMS rules lost, inverted, of", [132, 0, 336], [codes["L"], codes["I"], 21 * len(key)]))

log = (R / "2026-12-25-drift-code-check-006/result.txt").read_text()
got = []
for part in log.split("WD, muse-")[1:]:
    t = [[int(x) for x in re.findall(r"\d+", l[44:])] for l in part.splitlines() if l.startswith("wrong ") and "->" not in l]
    ok = [[int(x) for x in re.findall(r"\d+", l[44:])] for l in part.splitlines() if l.startswith(("control", "not wrong"))]
    got.append([sum(x[3] for x in t), sum(x[0] for x in t), sum(x[3] for x in ok), sum(x[0] for x in ok)])
rows.append(("CC wrong shipments flagged, of, false alarms, of: Spark, Ember", [[68, 97, 0, 283], [38, 57, 0, 328]], got))

out = [{"name": n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_late.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
