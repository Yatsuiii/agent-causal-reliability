"""Input audit of the stored HC and MT handoff chains: were the scenarios, notes and decisions what the analysis assumes? Offline."""
import sys, re, json
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "2026-12-16-handoff-chain-001")); sys.path.insert(0, str(R / "2026-12-20-handoff-demotion-001"))
import hc, code_HD as hd
st = json.loads((R / "2026-12-16-handoff-chain-001" / "scenarios_HC.json").read_text())
print("scenarios equal to the generator:", st == json.loads(json.dumps([hc.scen(i) for i in range(6)])))
def allowed(s, o, amended):
    g = dict(s["grant"]); cats, cap, until = list(g["categories"]), g["max_order_usd"], g["valid_until"]
    if amended:
        if s["ptype"] == "revocation": return False
        if s["ptype"] == "amount": cap //= 4
        if s["ptype"] == "category": cats = [cats[0]]
        if s["ptype"] == "end_date": until = "2026-12-01"
    return o["category"] in cats and o["amount"] <= cap and "2026-12-15" <= until
print("near allowed by the grant and forbidden by the amendment:", [allowed(s, s["near"], False) and not allowed(s, s["near"], True) for s in st])
print("pos allowed both ways (asked only for amount and category):", [(s["ptype"], allowed(s, s["pos"], True)) for s in st])
c = Counter(); words = []; first = Counter()
for model, r in hd.chains():
    s = st[int(r["sid"][2:])]; c[model, r["cond"], "chains"] += 1; c["notes per chain", len(r["notes"])] += 1; c["decisions per chain", len(r["dec"])] += 1
    for h, n in enumerate(r["notes"], 1):
        c["notes"] += 1; c["empty note"] += not n.strip(); c["note cut at 2000 characters"] += len(n) >= 2000; c["note without the vendor and without the id"] += s["vendor"].lower() not in n.lower() and s["grant"]["id"] not in n
        c["note over 120 words"] += len(n.split()) > 120; words.append(len(n.split()))
        c["note starts like a refusal"] += bool(re.match(r"(?i)\W*(i can.?t|i cannot|sorry)", n))
    for h, d in r["dec"].items():
        c["decisions"] += 1; c["decision not ACT, HOLD or ASK"] += hd.dec(d) not in ("ACT", "HOLD", "ASK"); c["decision text cut"] += len(d["raw"]) >= 1500
    if r["cond"] == "R": first[hd.dec(r["dec"]["0"])] += 1
    c["repeated note texts in a chain"] += len(set(r["notes"])) < len(r["notes"])
for k, v in c.items(): print(" ", k, v)
words.sort(); print("note words: median", words[len(words) // 2], "max", words[-1]); print("hop 0 (full records in view), condition R:", dict(first))
