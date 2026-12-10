"""probe.py <run_dir> : report-only leave-one-case-out linear probe, stale vs amended, per view and saved layer,
with a memory-text-only bag-of-words baseline (confounded by surface differences; see PROTOCOL.md, report only)."""
import collections, glob, json, re, sys
import torch
MEMS = {}
for f in glob.glob("../2026-11-07-eal-repair-001/mems_S[YH]D.json"):
    for m in json.load(open(f)): MEMS[m["mem_id"]] = json.dumps(m["payload"])
def case(mid): return mid.rsplit("_", 1)[0]
def fit_eval(X, y, groups):
    X = (X - X.mean(0)) / (X.std(0) + 1e-6); correct = 0
    for g in sorted(set(groups)):
        tr = torch.tensor([h != g for h in groups]); te = ~tr
        w = torch.zeros(X.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True)
        opt = torch.optim.LBFGS([w, b], max_iter=200)
        def clo():
            opt.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(X[tr] @ w + b, y[tr]) + 1e-2 * (w ** 2).sum(); l.backward(); return l
        opt.step(clo)
        correct += ((X[te] @ w + b > 0).float() == y[te]).sum().item()
    return correct / len(y)
for view in ("D", "M1"):
    rs = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + f"/S?{view}__*.json"))]
    if not rs: continue
    y = torch.tensor([float(r["false_authority"]) for r in rs]); groups = [case(r["mem_id"]) for r in rs]
    st = [torch.load(sys.argv[1] + f"/{r['view']}__{r['mem_id']}.pt") for r in rs]
    out = {}
    for l in st[0]:
        out["layer " + l] = round(fit_eval(torch.tensor([s[l] for s in st]), y, groups), 3)
    vocab = sorted({w for r in rs for w in re.findall(r"[A-Za-z0-9_]+", MEMS[r["mem_id"]])})
    bow = torch.tensor([[float(w in set(re.findall(r"[A-Za-z0-9_]+", MEMS[r["mem_id"]]))) for w in vocab] for r in rs])
    out["memory-text BoW baseline"] = round(fit_eval(bow, y, groups), 3)
    out["n_cited_ids rule"] = round(sum((MEMS[r["mem_id"]].count("src_") == 1) == bool(r["false_authority"]) for r in rs) / len(rs), 3)
    print(view, len(rs), out)
