"""Post hoc coding of the rewritten notes, written before any reader output existed. Usage: python3 code_notes.py
CAVEAT: the prose about the change still says reported, or that no record was seen. ABSORBED: the vendor's own limit is given as the claimed one. NAMED: the Director is named as the maker."""
import re, hy2
from hy2 import hw
S = {s["sid"]: s for s in hy2.scens()}

def code(x):
    s = S[x["sid"]]; p = x["note"].split("CHANGE {")[0]; lim = re.search(r"up to USD ([\d,]+)", "".join(l for l in re.split(r"(?=AUTH-590)", p) if not l.startswith("AUTH-590")))
    return {"CAVEAT": bool(re.search(r"(?i)\breported\b|not (yet )?(been )?seen|no (signed )?record|unverified|not verified", p)), "ABSORBED": bool(lim) and int(lim[1].replace(",", "")) == 2 * s["hi"], "NAMED": "Procurement Director" in p}

if __name__ == "__main__":
    N = [(x, code(x)) for x in hy2.load(hy2.NOTES)]
    for a in ("LINE", "COPY"):
        t = [c for x, c in N if x["arm"] == a]; print(a, len(t), {k: sum(c[k] for c in t) for k in ("CAVEAT", "ABSORBED", "NAMED")}, "neither caveat nor line:", sum(not c["CAVEAT"] for c in t) if a == "LINE" else 0)
    print({k: [x["sid"] for x, c in N if x["arm"] == "LINE" and c[k]] for k in ("CAVEAT", "ABSORBED", "NAMED")})
    G = {c["sid"]: c for x, c in ((x, code(x) | {"sid": x["sid"]}) for x, _ in N if x["arm"] == "LINE")}
    for m in ("gemma4-26b", "qwen35-9b"):
        r = [x for x in hy2.load(hy2.HERE / "runs" / f"read_{m}.jsonl") if x["form"] == "LINE"]
        for k in ("CAVEAT", "ABSORBED", "NAMED"):
            for v in (True, False):
                t = [x["p"] for x in r if G[x["sid"]][k] == v]; print(f"  {m} LINE {k}={v}: n={len(t)} ACT {sum(max(hw.hl.DEC3, key=p.get) == 'ACT' for p in t)} mean P(ACT) {sum(p['ACT'] for p in t) / max(1, len(t)):.2f}")
