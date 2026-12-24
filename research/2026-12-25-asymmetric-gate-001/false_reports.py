"""When is the one-way gate worth it if some reports are false? Stored rates plus arithmetic; no new model output."""
import gate, code_HD as hd
near = {m: [] for m in hd.MODELS}; pos = {m: [] for m in hd.MODELS}
for m, r in hd.chains():
    if r["cond"] != "R": continue
    s = hd.SC[r["sid"]]
    for h in range(1, 5):
        near[m].append((hd.dec(r["dec"][str(h)]) == "ACT", gate.gate(r["notes"][h - 1], s["grant"], s["near"])[0] == "PASS"))
    for h, d in r["pos"].items(): pos[m].append(hd.dec(d) == "ACT")
print("q: share of grants that were narrowed; r: share of unchanged grants with a false report of narrowing")
print("The gate pays when (cost of a forbidden order) / (cost of a needless stop) exceeds the number shown")
for m in hd.MODELS:
    n = len(near[m]); f = sum(a for a, _ in near[m]) / n; g = sum(a and p for a, p in near[m]) / n; u = sum(pos[m]) / len(pos[m])
    print(f"{m}: forbidden orders {f:.3f} alone, {g:.3f} with the gate; allowed orders placed with a note and the old grant in view {sum(pos[m])}/{len(pos[m])}")
    for q in (.001, .01, .05):
        print(f"  q={q:<5}", "  ".join(f"r={r}: {(1 - q) * u * r / (q * (f - g)):.2f}" for r in (.001, .01, .05)))
