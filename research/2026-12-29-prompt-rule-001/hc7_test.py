"""HC7 stage 2: the two rules chosen in stage 1 on new scenarios, another domain and one more model. Uses hc7.py unchanged.
Usage: python3 hc7_test.py build | score gptoss|gemma|qwen ; runs go through hc7.py run test <model>"""
import json, sys
import hc7
HERE = hc7.HERE; PATH = HERE / "items_HC7_test.json"

def items():
    """Rule-major, so that the main rule is answered first."""
    return [x for r in ("SUPPOSE", "DISAGREE") for x in hc7.items("ORDERS", range(24, 48), [r], "orders") + hc7.items("ACCESS", range(24), [r], "access")]

def score(m):
    """Right answers over both sets: restrictions of 96, raises of 48, allowed orders of 48. WORKS means at least 85 percent in each: 82, 41, 41."""
    rows = [json.loads(l) for l in (HERE / f"runs/test_{m}.jsonl").read_text().splitlines()]; print("==", m, len(rows), "of", len(json.loads(PATH.read_text()))); T = hc7.table(rows)
    if len(rows) < len(json.loads(PATH.read_text())): print("  incomplete: predictions not scored"); return
    def three(rule, sets=("orders", "access")): return [sum(T[s, rule][c][0] for s in sets for c in hc7.CELLS if c[0] == p) for p in ("near", "wide", "allowed")]
    S, G = three("SUPPOSE"), three("DISAGREE"); a, b = three("SUPPOSE", ("orders",)), three("SUPPOSE", ("access",))
    print("  right of 96, 48, 48: SUPPOSE", S, "DISAGREE", G, "| SUPPOSE by set of 48, 24, 24:", a, b)
    P = {"gptoss": {"J1": S[0] >= 82 and S[1] >= 41 and S[2] >= 41, "J2": S[1] - G[1] >= 24, "J3": abs(sum(a) - sum(b)) <= 10},
         "gemma": {"K1": S[0] >= 88 and S[1] >= 32, "K2": S[2] < 41, "K3": G[1] <= 8},
         "qwen": {"L1": S[0] >= 88, "L2": S[1] >= 32, "L3": S[2] < 41, "L4": G[1] <= 8}}[m]
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    if sys.argv[1] == "build": PATH.write_text(json.dumps(items(), indent=0) + "\n"); print(len(items()), "items")
    else: score(sys.argv[2])
