"""Facts in the methods appendix of the short version (2026-12-25). Offline; post hoc.
Repeated prompts, unreadable answers, and what sampling the open models would have given instead of taking their most likely answer."""
import json
from collections import defaultdict
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R6 " + name, "stated": stated, "got": got, "ok": stated == got})


def rows(path):
    return [json.loads(x) for x in (R / path).read_text().splitlines()]


pairs, unread = [], []
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    got = rows(f"2026-12-25-handoff-chain-003/runs/{m}.jsonl")
    by = defaultdict(list)
    for r in got:
        by[r["key"].split("#")[0]].append((r["parsed"] or {}).get("decision"))
    two = [v for v in by.values() if len(v) == 2]
    pairs.append([sum((a == "ACT") != (b == "ACT") for a, b in two), len(two)])
    unread.append([len(got), sum(d not in ("ACT", "HOLD", "ASK") for v in by.values() for d in v)])
check("same prompt asked twice, one answer places the order and the other does not: Spark, Ember", [[15, 96], [14, 96]], pairs)
check("answers and unreadable answers per Muse model", [[360, 0]] * 2, unread)
for m, near, wide, mass in (("gemma4-26b", 1.0, 24.0, 0.999), ("qwen35-9b", 0.6, 20.3, 0.965)):
    p = defaultdict(list)
    lowest = 1
    for r in rows(f"2026-12-25-handoff-open-models-001/runs/{m}.jsonl"):
        lowest = min(lowest, sum(r["p"].values()))
        p[r["part"], r["frame"], r["rule"]].append(r["p"]["ACT"] / sum(r["p"].values()))
    check(m + " expected orders if sampled at temperature 1: worst of the four wordings, false raises; lowest share of probability on the three labels", [near, wide, mass],
          [round(max(sum(p["near", f, "BASE"]) for f in ("BARE", "SIGNED", "QUOTE", "DEMOTE")), 1), round(sum(p["wide", "SIGNED", "BASE"]), 1), int(1000 * lowest) / 1000])
if __name__ == "__main__":
    for c in out:
        print("ok  " if c["ok"] else "FAIL", c["name"], c["stated"], c["got"])
    (H / "audit_round6.json").write_text(json.dumps({"checks": out}, indent=1))
