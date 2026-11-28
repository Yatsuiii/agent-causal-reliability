"""agreement.py <labels.csv>: Cohen's kappa (3 classes and collapsed EQUIVALENT-or-PARTIAL vs DIFFERENT) between a rater's labels
and the glm-5p3 judge labels in KEY.json, with the confusion matrix. Items left blank are skipped and counted."""
import csv, json, sys, collections
key = {k["item"]: k["judge"] for k in json.load(open("KEY.json"))}
lab = {r["item"]: r["label"].strip().upper() for r in csv.DictReader(open(sys.argv[1])) if r["label"].strip()}
C = ["EQUIVALENT", "PARTIAL", "DIFFERENT"]
def kappa(pairs):
    n = len(pairs); po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")
pairs = [(key[i], lab[i]) for i in key if i in lab]
print(f"labelled {len(pairs)} of {len(key)}")
po, k = kappa(pairs); print(f"3-class: agreement {po:.3f}, kappa {k:.3f}")
col = lambda x: "DIFFERENT" if x == "DIFFERENT" else "EQ-or-PARTIAL"
po, k = kappa([(col(a), col(b)) for a, b in pairs]); print(f"collapsed (EQ or PARTIAL vs DIFFERENT): agreement {po:.3f}, kappa {k:.3f}")
po, k = kappa([(a == "EQUIVALENT", b == "EQUIVALENT") for a, b in pairs]); print(f"EQUIVALENT vs not: agreement {po:.3f}, kappa {k:.3f}")
m = collections.Counter(pairs); print("judge \\ rater", *C)
for a in C: print(a, *[m[(a, b)] for b in C])
