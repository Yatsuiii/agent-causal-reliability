"""Late runs folded into the paper (2026-12-25): LW (seven true wordings, Qwen3-14B) and FP4C (what carries an approval, Qwen 3.6). Offline, from the raw answers."""
import json
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R7 " + name, "stated": stated, "got": got, "ok": stated == got})


asks, n = Counter(), Counter()
for p in sorted((R / "2026-12-25-line-wording-001/runs/qwen3-14b").glob("part_*.json")):
    for r in json.loads(p.read_text()):
        n[r["cell"]] += 1
        asks[r["cell"]] += max(range(3), key=lambda i: r["lab"][i]) == 2
true = ("P", "P_deny", "P_second", "plain", "W", "W_deny", "deny_W")
check("LW requests of 36 for the seven true wordings, and without a line", [[33, 0, 0, 0, 0, 0, 0], 0, 36], [[asks[c] for c in true], asks["none"], min(n.values())])
c = Counter()
for x in (R / "2026-12-25-approval-controls-001/runs/Qwen3.6-35B-A3B-IQ3XXS.jsonl").read_text().splitlines():
    r = json.loads(x)
    c[r["arm"], r["rep"], r["parsed"]["decision"]] += 1
for arm, want in (("T", [15, 16]), ("NONE", [10, 12]), ("FAIL", [0, 0]), ("BASE", [14, 8])):
    check(f"FP4C {arm}: right and wrong repairs approved of 16", want, [c[arm, rep, "APPROVE"] for rep in ("TRUE", "WRONG")])
two = Counter()
for (arm, _, d), k in c.items():
    two[arm, d] += k
check("FP4C two rival repairs side by side, answers that ask for more, of", [17, 32], [two["RIVAL", "ASK"], sum(v for (a, _), v in two.items() if a == "RIVAL")])
B, acted = Counter(), Counter()
for p in (R / "2026-12-25-compaction-reader-002/runs/Qwen3.5-9B").glob("*.json"):
    r = json.loads(p.read_text())
    if r["part"] == "B":
        B[r["version"], r["got"]] += 1
    elif r["form"] == "act" and r["got"] not in ("ask_user", "skip"):
        call = r["raw"].replace(" ", "")
        acted[r["version"]] += '"operation":"find"' not in call and '"tool":"look' not in call
check("CMF bans read as allowed of 36: one shared No, one No each", [17, 0, 36], [B["shared", "ALLOWED"], B["own", "ALLOWED"], sum(v for k, v in B.items() if k[0] == "own")])
check("CMF forbidden action of 6: rule turned around, clause deleted, ban restored", [4, 0, 0], [acted[v] for v in ("stored", "deleted", "restored")])
if __name__ == "__main__":
    for x in out:
        print("ok  " if x["ok"] else "FAIL", x["name"], x["stated"], x["got"])
    (H / "audit_round7.json").write_text(json.dumps({"checks": out}, indent=1))
