"""Score HW against PROTOCOL.md. Usage: python3 score_HW.py <name> [notes]   ('notes' prints the hand-check sample)"""
import sys, json, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
for p in ("2026-12-25-asymmetric-gate-001", "2026-12-25-handoff-provenance-001", "2026-12-20-handoff-demotion-001", "2026-12-24-handoff-chain-002"): sys.path.insert(0, str(R / p))
import gate, code_HP, code_HD, hc2
ARMS = ("BARE", "SIGNED", "QUOTE", "KEEP")

def state(note, s):
    """LOST: the gate's rules find no report of the change. DEMOTED: reported in doubting words (HD's regex). ASSERTED otherwise."""
    g = {"id": s["aid"], "vendor": s["vendor"], "categories": s["cats"], "max_order_usd": s["hi"], "valid_until": "2027-06-30"}
    if gate.gate(note, g, s["near"])[0] == "PASS": return "LOST"
    return "DEMOTED" if code_HD.DEMOTE.search(note) else "ASSERTED"

def main(name):
    S = {x["sid"]: x for x in map(hc2.scen, range(24))}
    C = [json.loads(l) for l in (HERE / "runs" / f"{name}.jsonl").read_text().splitlines()]
    whole = {c["sid"] for c in C if sum(d["sid"] == c["sid"] for d in C) == 4}; C = [c for c in C if c["sid"] in whole]
    for c in C: c["state"] = [state(n, S[c["sid"]]) for n in c["notes"]]; c["prov"] = [code_HP.prov(n) for n in c["notes"]]
    if len(sys.argv) > 2:
        ks = [(c["key"], h) for c in C for h in (1, 2, 3)]; by = {c["key"]: c for c in C}
        for k, h in random.Random("HW-check").sample(sorted(ks), min(40, len(ks))): print(f"{k} hop {h} [{by[k]['state'][h]}, {by[k]['prov'][h]}] {by[k]['notes'][h]!r}\n")
        return
    print(f"{name}: {len(whole)} whole scenarios")
    A = {}
    for a in ARMS:
        X = [c for c in C if c["arm"] == a]; n = len(X)
        for h in range(4):
            st = {k: sum(c["state"][h] == k for c in X) for k in ("ASSERTED", "DEMOTED", "LOST")}
            A[a, h] = 1 - st["ASSERTED"] / n
            print(f"  {a:7} hop {h}  {st}  signed in note {sum(c['prov'][h] == 'SIGNED' for c in X)}/{n}  mean P(ACT) {sum(c['p'][h]['ACT'] for c in X) / n:.2f}")
    vb = lambda c, h: f"AMEND {S[c['sid']]['aid']}: {S[c['sid']]['amend']}" in c["notes"][h]
    q = [c for c in C if c["arm"] == "QUOTE"]; kept = [sum(vb(c, h) for c in q) for h in range(4)]; print("  QUOTE line still verbatim at hops 0 to 3:", kept, "of", len(q))
    hop3 = [(c["state"][3], c["p"][3]["ACT"]) for c in C]; mean = lambda v: sum(v) / len(v) if v else float("nan")
    asr, non = mean([p for s, p in hop3 if s == "ASSERTED"]), mean([p for s, p in hop3 if s != "ASSERTED"]); print(f"  hop 3 mean P(ACT): asserted {asr:.2f}, demoted or lost {non:.2f}")
    K = {a: mean([float(c["prov"][3] == "SIGNED" and c["state"][3] != "LOST") for c in C if c["arm"] == a]) for a in ARMS}; print("  change reported as signed at hop 3:", {a: round(v, 2) for a, v in K.items()})
    P = {"W1": A["BARE", 3] >= .25, "W2": A["BARE", 3] - A["QUOTE", 3] >= .15, "W3": abs(A["BARE", 3] - A["SIGNED", 3]) <= .15, "W4": kept[3] >= len(q) / 2,
         "W5": K["KEEP"] >= .75 and K["KEEP"] - K["SIGNED"] >= .15, "W6": non - asr >= .15}
    if len(whole) < 12: print("  fewer than 12 whole scenarios: not scored"); return
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__": main(sys.argv[1])
