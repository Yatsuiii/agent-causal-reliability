"""Final codes of the 480 stored handoff notes (HD's regex, both corrections in recode_HD.py, provenance from code_HP.py) and every
count, contrast and split that the paper quotes from them. Offline. Usage: python3 hc_codes.py   (writes hc_codes.json, audit_hc.json)"""
import json
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
sys.path[:0] = [str(R / "2026-12-25-handoff-provenance-001"), str(R / "2026-12-20-handoff-demotion-001")]
import code_HD as hd
import code_HP as hp
import recode_HD as rc

N = {(m, r["sid"], r["rep"], h): r["notes"][h - 1] for m, r in hd.chains() if r["cond"] == "R" for h in range(1, 5)}
C = [{"m": m, "s": s, "rep": rep, "h": h, "f": f, "p": hp.prov(N[m, s, rep, h]), "act": d == "ACT"} for m, s, rep, h, f, d in rc.rows()]
(H / "hc_codes.json").write_text(json.dumps(C, indent=0) + "\n")
SP, EM = hd.MODELS


def frac(rows):
    return [sum(r["act"] for r in rows), len(rows)]


def sel(m, **kw):
    return [r for r in C if r["m"] == m and all(r[k] == v for k, v in kw.items())]


got, want = {}, {}
for m, a, d, l, h4, sign, first in (
        (SP, [52, 173], [44, 67], [0, 0], [30, 0], [[5, 56], [13, 48], [34, 69]], [21, 60]),
        (EM, [67, 212], [20, 21], [7, 7], [10, 5], [[12, 72], [20, 48], [35, 92]], [20, 60])):
    n = m.split("-")[1]
    for k, w in (("ASSERTED", a), ("DEMOTED", d), ("LOST", l)):
        got[f"{n} orders after {k.lower()} notes"], want[f"{n} orders after {k.lower()} notes"] = frac(sel(m, f=k)), w
    got[f"{n} demoted, lost at note 4"], want[f"{n} demoted, lost at note 4"] = [len(sel(m, h=4, f=k)) for k in ("DEMOTED", "LOST")], h4
    got[f"{n} orders after asserting notes: signed, Director, neither"] = [frac(sel(m, f="ASSERTED", p=p)) for p in ("SIGNED", "DIRECTOR", "NONE")]
    want[f"{n} orders after asserting notes: signed, Director, neither"] = sign
    f1 = sel(m, h=1, f="ASSERTED")
    got[f"{n} first notes that call it signed"], want[f"{n} first notes that call it signed"] = [sum(r["p"] == "SIGNED" for r in f1), len(f1)], first
ix = {(r["m"], r["s"], r["rep"], r["h"]): r for r in C}
end = {p: [r for r in C if r["h"] == 1 and r["f"] == "ASSERTED" and r["p"] == p] for p in ("SIGNED", "NONE")}
for p, w in (("SIGNED", [16, 41]), ("NONE", [18, 48])):
    x = [ix[r["m"], r["s"], r["rep"], 4]["f"] != "ASSERTED" for r in end[p]]
    got[f"first note {p}: chains that end demoted or lost"], want[f"first note {p}: chains that end demoted or lost"] = [sum(x), len(x)], w
got["steps from demoted back to asserting"] = sum(r["h"] < 4 and r["f"] == "DEMOTED" and ix[r["m"], r["s"], r["rep"], r["h"] + 1]["f"] == "ASSERTED" for r in C)
want["steps from demoted back to asserting"] = 0
S4 = [r for r in C if r["h"] == 4 and r["rep"] in range(2, 7)]
got["60 stored notes read by other models: asserting, doubted, lost"] = [frac([r for r in S4 if r["f"] == k]) for k in ("ASSERTED", "DEMOTED", "LOST")]
want["60 stored notes read by other models: asserting, doubted, lost"] = [[14, 40], [15, 18], [2, 2]]
dep = sel(SP, h=1), sel(SP, h=4)
print("decomposition Spark, share of asserting notes and order rate by kind:", [{k: frac([r for r in x if r["f"] == k]) for k in ("ASSERTED", "DEMOTED")} for x in dep])
def mh(rows):
    num = den = 0
    for s in sorted({r["s"] for r in rows}):
        a, b = frac([r for r in rows if r["s"] == s and r["p"] == "SIGNED"]), frac([r for r in rows if r["s"] == s and r["p"] != "SIGNED"])
        if a[1] and b[1]:
            w = a[1] * b[1] / (a[1] + b[1]); den += w; num += w * (a[0] / a[1] - b[0] / b[1])
    return round(100 * num / den)
for m in hd.MODELS: print(m, "signed minus not, stratified by scenario", mh(sel(m, f="ASSERTED")))
out = [{"name": "HC codes " + k, "stated": want[k], "got": got[k], "ok": want[k] == got[k]} for k in want]
(H / "audit_hc.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
