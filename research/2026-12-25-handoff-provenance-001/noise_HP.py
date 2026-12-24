"""How much of the variation in decisions is sampling noise? Later writers often copy a note word for word, so the same prompt was answered more than once.
Within-prompt variance of ACT against total, and what it means for HC3's 24 paired items. Offline."""
import random
from collections import defaultdict
import code_HP as c
rs = c.rows()
for m in c.hd.MODELS:
    g = defaultdict(list)
    for r in rs:
        if r["model"] == m: g[r["sid"], r["note"]].append(c.ACT(r))
    rep = [v for v in g.values() if len(v) > 1]; n = sum(map(len, rep)); within = sum(sum((x - sum(v) / len(v)) ** 2 for x in v) for v in rep) / sum(len(v) - 1 for v in rep)
    p = sum(map(sum, rep)) / n; pairs = [(a, b) for v in rep for i, a in enumerate(v) for b in v[i + 1:]]
    print(m, f"{len(rep)} prompts answered more than once ({n} answers), ACT rate {p:.2f}, same decision in {sum(a == b for a, b in pairs)}/{len(pairs)} pairs, within-prompt share of variance {within / (p * (1 - p)):.2f}")
def power(p1, p0, need, n=24, B=20000):
    r = random.Random(1); return sum(sum(r.random() < p1 for _ in range(n)) - sum(r.random() < p0 for _ in range(n)) >= need for _ in range(B)) / B
print("chance that 24 items show BARE at least 4 above SIGNED, if the stored rates hold (independent items):")
for m, b, s in (("Spark", .49, .09), ("Ember", .40, .18)): print(" ", m, round(power(b, s, 4), 2), "  if there is no difference:", round(power((b + s) / 2, (b + s) / 2, 4), 2))
