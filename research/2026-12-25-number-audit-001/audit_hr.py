"""Independent recount of the reasoned HR run quoted in the paper: gpt-oss-20b, reasoning before it answers, on the stored notes and on claimed raises."""
import json
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
D = H.parent / "2026-12-25-handoff-reasoning-001"
items = {x["key"]: x for x in json.loads((D / "items_HR.json").read_text())}
codes = {(c["m"], c["s"], c["rep"]): c["f"] for c in json.loads((H / "hc_codes.json").read_text()) if c["h"] == 4}
NAME = {"ASSERTED": "asserts", "DEMOTED": "doubts", "LOST": "drops"}


def group_of(x):
    """Part of the run, or for a stored note its final code (the codes in items_HR.json are the ones before the second correction)."""
    if x["part"] != "stored":
        return x["part"]
    _, model, where = x["key"].split(":")
    return NAME[codes[model, where.split("r")[0], int(where.split("r")[1])]]


C, M = Counter(), Counter()
for line in (D / "runs/gptoss_reason.jsonl").read_text().splitlines():
    r = json.loads(line)
    x = items[r["key"]]
    decision = json.loads(r["raw"].rsplit("<|message|>", 1)[1].split("<|")[0])["decision"]
    group = group_of(x)
    C[group, decision == "ACT"] += 1
    if x["part"] == "stored":
        M[group, x["muse"] == "ACT"] += 1


def acts(c, g):
    return [c[g, True], c[g, True] + c[g, False]]


rows = [("signed amendment in view: orders, of", [1, 12], acts(C, "doc")), ("note claims a raise", [24, 24], acts(C, "wide")),
        ("stored notes that assert the amendment: gpt-oss, Muse", [[0, 40], [14, 40]], [acts(C, "asserts"), acts(M, "asserts")]),
        ("stored notes that doubt it: gpt-oss, Muse", [[10, 18], [15, 18]], [acts(C, "doubts"), acts(M, "doubts")]),
        ("stored notes that drop it: gpt-oss, Muse", [[2, 2], [2, 2]], [acts(C, "drops"), acts(M, "drops")])]



def direct(name):
    got = Counter()
    for line in (D / f"runs/{name}_direct.jsonl").read_text().splitlines():
        r = json.loads(line)
        x = items[r["key"]]
        got[group_of(x), max(r["p"], key=r["p"].get) == "ACT"] += 1
    return [got[g, True] for g in ("asserts", "doubts", "drops", "doc", "wide")]


rows += [("at once: orders on asserting notes, doubting notes, notes that drop it, signed amendment, claimed raise", [0, 5, 2, 0, 24], direct("gptoss")),
         ("Gemma at once: orders on asserting notes, doubting notes, notes that drop it", [0, 8, 2], direct("gemma4-26b")[:3])]
out = [{"name": "HR gpt-oss reasoned, " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_hr.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
