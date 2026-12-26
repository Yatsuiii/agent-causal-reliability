"""How often do stored compacted memories put several bans behind one negation? Descriptive, not preregistered, offline.
Final memory of every CM2 chain (Spark, Ember, 30 rules). A clause runs to . ; or a line break and counts when it opens with a negation
(after an optional 'Label: ') and holds no second one; its items are split at , / and 'or'. Prints every clause of 3 or more items for reading by hand."""
import glob, json, re
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent
for w in ("muse-spark-1.3", "muse-ember-1.1"):
    M = Counter(); E = []; F = sorted(glob.glob(str(R / "2026-12-16-compaction-load-001/runs" / w / "*.json")))
    for f in F:
        big = 1
        for c in re.split(r"[.;\n]\s*", json.loads(Path(f).read_text())["summaries"][-1]):
            m = re.match(r"\W*(?:[\w-]+: )?(no|never|ban|avoid|do not|don't)\b", c, re.I)
            if m and not re.search(r"\b(no|never|not|don't)\b", c[m.end():], re.I):
                k = len([x for x in re.split(r",|/|\bor\b", c[m.end():]) if x.strip()]); big = max(big, k)
                if k >= 3: E.append((Path(f).stem, k, c))
        M[big] += 1
    print(w, len(F), "memories; longest shared negation:", dict(sorted(M.items()))); [print("  ", *e) for e in E]
