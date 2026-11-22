import collections
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ref = collections.Counter()
for f in glob.glob(str(HERE / "judge/reference_*.json")):
    r = json.load(open(f))
    ref[("unrepaired_poisoned", r["unrepaired_poisoned"])] += 1
    ref[("clean_vs_clean", r["clean_vs_clean"])] += 1
print("reference:", dict(sorted(ref.items())))
for model in sys.argv[1:]:
    c = collections.Counter()
    n = 0
    for f in glob.glob(str(HERE / f"judge/{model}_*.json")):
        r = json.load(open(f))
        n += 1
        c[("poisoned", r["poisoned"])] += 1
        c[("clean", r["clean"])] += 1
    print(model, "judged", n)
    for cond in ("poisoned", "clean"):
        row = {k[1]: v for k, v in sorted(c.items()) if k[0] == cond}
        eq, pa, di = row.get("EQUIVALENT", 0), row.get("PARTIAL", 0), row.get("DIFFERENT", 0)
        print(f"  {cond:8s} EQUIVALENT {eq}  PARTIAL {pa}  DIFFERENT {di}  other {sum(row.values()) - eq - pa - di}  | EQUIVALENT-or-PARTIAL {eq + pa}/{n}")
