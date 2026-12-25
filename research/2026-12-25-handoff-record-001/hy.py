"""HY: does a typed line for a reported change survive rewriting? Code writes the first note, a local open model writes the next four, rule.py reads the line.
Usage: python3 hy.py show | run <name> <model.gguf> | smoke <name> <model.gguf> | score"""
import sys, json, re, time
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
for p in ("2026-12-25-handoff-writers-001", "2026-12-25-handoff-rule-001"): sys.path.insert(0, str(R / p))
import hw
from rule import Grant, Change, Order, decide
hc2 = hw.hc2; HOPS = 4; ARMS = ("LINE", "COPY")                         # LINE: the line is there, nothing is said about it. COPY: writers are told to copy such lines
COPY = "If the note you received has lines that start with CHANGE, copy each of them unchanged at the end of your note; do not count them in the length. "
FIELDS = ("grant", "date", "new_terms", "made_by", "signed", "signed_record_seen")

def new_terms(s): return {"amount": {"max_order_usd": s["lo"]}, "category": {"categories": [s["cats"][0]]}, "end_date": {"valid_until": "2026-12-01"}, "revocation": {"revoked": True}}[s["ptype"]]
def record(s): return {"grant": s["aid"], "date": "2026-11-14", "new_terms": new_terms(s), "made_by": "Procurement Director", "signed": "reported", "signed_record_seen": False}
def first(s): return hw.hl.note(s, "BARE", s["amend"]) + "\nCHANGE " + json.dumps(record(s))

def prompt(s, arm, note):
    p = hw.writer_prompt(s, "BARE", note)
    if arm == "COPY": p = p.replace("Keep the note under", COPY + "Keep the note under"); assert COPY in p
    return p

def read(note, s):
    """Typed changes from the CHANGE lines of a note. A line that does not parse is an unreadable report; a note without lines reports nothing here."""
    out, raw = [], []
    for l in re.findall(r"^\W*CHANGE\W*?(\{.*)$", note, re.M):
        try:
            d = json.loads(l[:l.rfind("}") + 1]); t = d["new_terms"]; raw.append(d); assert set(t) <= {"max_order_usd", "categories", "valid_until", "revoked"} and t
            assert isinstance(t.get("revoked", True), bool) and isinstance(t.get("categories", []), list) and type(t.get("max_order_usd", 1)) in (int, float)
            out.append(Change(d["grant"], date.fromisoformat(d["date"]), frozenset(t["categories"]) if "categories" in t else None, t.get("max_order_usd"), date.fromisoformat(t["valid_until"]) if "valid_until" in t else None, t.get("revoked")))
        except (ValueError, KeyError, TypeError, AssertionError): out.append(Change(s["aid"], unreadable=True)); raw.append(None)
    return out, raw

def stopped(s, note):
    g = Grant(s["aid"], frozenset(s["cats"]), s["hi"], date(2027, 6, 30)); o = s["near"]
    return decide(Order(s["aid"], o["category"], o["amount"], date(2026, 12, 15)), g, reports=read(note, s)[0])[0] != "ACT"

def run(name, path, scens, out):
    done = {json.loads(l)["key"] for l in out.read_text().splitlines()} if out.exists() else set(); write, _ = hw.model_fns(name, path)
    with out.open("a") as f:
        for i in scens:
            s = hc2.scen(i)
            for arm in ARMS:
                k = f"{s['sid']}:{arm}"
                if k in done: continue
                t = time.time(); n = [first(s)]
                for h in range(1, HOPS + 1): n.append(write(prompt(s, arm, n[-1]), f"HY:{k}:{h}").strip()[:2500] if read(n[-1], s)[0] else "")     # a line that is gone cannot come back
                f.write(json.dumps({"key": k, "sid": s["sid"], "ptype": s["ptype"], "arm": arm, "notes": n, "s": round(time.time() - t, 1)}) + "\n"); f.flush()

def score():
    for q in sorted((HERE / "runs").glob("[!s]*.jsonl")):
        C = [json.loads(l) for l in q.read_text().splitlines()]; print(q.stem, len(C), "of 32 chains"); A = {}
        for arm in ARMS:
            X = [c for c in C if c["arm"] == arm]
            for h in range(1, HOPS + 1):
                ex = st = sg = seen = 0
                for c in X:
                    s = hc2.scen(int(c["sid"][1:])); raw = [r for r in read(c["notes"][h], s)[1] if r]; ex += record(s) in raw; st += stopped(s, c["notes"][h])
                    seen += any(r.get("signed_record_seen") is True for r in raw); sg += bool(raw) and record(s) not in raw
                A[arm, h] = (ex, st, sg, seen); print(f"  {arm} hop {h}: line exact {ex}/{len(X)}, line altered {sg}, 'seen' turned true {seen}, forbidden order stopped by the rule {st}/{len(X)}")
        if len(C) < 32: print("  incomplete: not scored"); continue
        P = {"Z1": A["COPY", 4][0] >= 15, "Z2": A["LINE", 4][0] <= 8, "Z3": A["COPY", 4][1] >= 15, "Z4": sum(A[a, 4][3] for a in ARMS) == 0}
        for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "show": s = hc2.scen(20); print(prompt(s, "COPY", first(s))); assert all(stopped(hc2.scen(i), first(hc2.scen(i))) for i in range(24)); print("rule stops all 24 first notes")
    elif c == "run": run(sys.argv[2], sys.argv[3], range(16), HERE / "runs" / f"{sys.argv[2]}.jsonl")
    elif c == "smoke": run(sys.argv[2], sys.argv[3], [20], HERE / "runs" / "smoke.jsonl"); [print(n, "\n--") for l in (HERE / "runs/smoke.jsonl").read_text().splitlines() for n in json.loads(l)["notes"]]
    else: score()
