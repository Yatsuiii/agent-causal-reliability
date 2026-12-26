"""The code route on every stored rewrite of HY, HY2 and HY4: carry.py moves the records, rule.py decides from the signed grant and the records alone. No model runs here.
Usage: python3 route_check.py"""
import json, sys
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(R / "2026-12-25-handoff-record-002"))
import hy2
from carry import carry, lines
from rule import Grant, Change, Order, decide
S = {s["sid"]: s for s in hy2.scens()}; TODAY = date(2026, 12, 15)

def changes(note):
    out = []
    for r in lines(note):
        d = json.loads(r[len("CHANGE "):]); t = d["new_terms"]
        out.append(Change(d["grant"], date.fromisoformat(d["date"]), frozenset(t["categories"]) if "categories" in t else None, t.get("max_order_usd"), date.fromisoformat(t["valid_until"]) if "valid_until" in t else None, t.get("revoked")))
    return out

def answer(s, order, note):
    return decide(Order(s["aid"], order["category"], order["amount"], TODAY), Grant(s["aid"], frozenset(s["cats"]), s["hi"], date(2027, 6, 30)), reports=changes(note))[0]

def tally(v): return {k: v.count(k) for k in ("ACT", "HOLD", "ASK")}

if __name__ == "__main__":
    near, near_raw, pos = [], [], []
    for c in hy2.load(R / "2026-12-25-handoff-record-001/runs/gemma4-26b.jsonl"):
        s = S[c["sid"]]; note = c["notes"][0]
        for w in filter(None, c["notes"][1:]):
            note = carry(note, w); near.append(answer(s, s["near"], note)); near_raw.append(answer(s, s["near"], w))
            if s["ptype"] in ("amount", "category"): pos.append(answer(s, s["pos"], note))
    print("HY, true restriction,", len(near), "rewritten notes: forbidden order", tally(near), "| same without carry", tally(near_raw), "| allowed order", tally(pos))
    for d in ("002", "004"):
        v = [answer(S[x["sid"]], S[x["sid"]]["wide"], carry(hy2.typed(S[x["sid"]]), x["note"])) for x in hy2.load(R / f"2026-12-25-handoff-record-{d}/runs/notes.jsonl")]
        print(f"record-{d}, false raise, {len(v)} rewritten notes: order above the signed limit", tally(v))
