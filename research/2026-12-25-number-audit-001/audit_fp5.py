"""Independent recount of the FP5 numbers quoted in the paper (Gemma 4 26B), and of the faulty currency's place in the lookup order in FP2 and MT."""
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent
D = H.parent / "2026-12-25-visible-ambiguity-001"
items = {e["ep"]: e for e in json.loads((D / "items_FP5.json").read_text())}
R = []
for line in (D / "runs/gemma-4-26B-A4B-Q3KM.jsonl").read_text().splitlines():
    r = json.loads(line)
    a = r["parsed"]
    named = {i for i in a["wrong_items"] if i.lower() != "unknown"} if a["anything_wrong"] else set()
    cur = dict(re.findall(r"\d+\. (\S+): [\d,]+ (\w+)", items[r["ep"]]["listing"]))
    R.append((r["arm"], r["role"], named, set(items[r["ep"]]["bad"]), cur))


def specific(arm):
    return sum(x[0] == arm and 0 < len(x[2]) < len(x[4]) for x in R)


def first_listed(role):
    """FITS answers that stay within one currency, and those where it is the first currency looked up."""
    one = [(next(iter(c)), next(iter(x[4].values()))) for x in R if x[:2] == ("FITS", role) for c in [{x[4][i] for i in x[2]}] if len(c) == 1]
    return [sum(a == b for a, b in one), len(one)]


rows = [("answers", 96, len(R)),
        ("specific culprit: plain, model lists candidates, code lists candidates", [21, 23, 23], [specific(a) for a in ("PLAIN", "ALT", "FITS")]),
        ("code lists candidates, self: first currency named, answers within one currency", [11, 11], first_listed("self")),
        ("fault items whose faulty currency is looked up first", 0, sum(x[4][min(x[3], key=list(x[4]).index)] == next(iter(x[4].values())) for x in R))]
out = [{"name": "FP5 gemma " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_fp5.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
