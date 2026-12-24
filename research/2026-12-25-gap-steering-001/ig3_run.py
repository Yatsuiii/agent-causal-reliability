"""IG3: which internal change at the verdict token turns SUPPORTED into NEEDS-CONFIRMATION? Layer-streamed, CPU, $0.
Usage: python3 ig3_run.py <hf_repo> <out_dir>
Step fit (12 new cases, seed IG3FIT): last-token states of IG2's cells sG, sC, xG, xC, yG, yC; mean differences give three directions per layer:
  gap = sG minus sC (skipped id), named = xG minus xC (a line names the missing entry), typed = yG minus yC (the line says it is a signed operation).
Step test (16 frozen cleaned cases: every case with an even index up to 30): the last token is recomputed as a one-token continuation and
  (a) interchange: its residual after layer l is replaced by the same case's residual from another cell at the same layer (yG or xG into sG, sG into yG);
  (b) steering: a direction is added after layer l at the last token only; every direction is rescaled to the norm of the typed direction at that
      layer, times 1, 2 or 4; three random directions of the same norm are the control. Targets: sC, sG (stale memory, patch missing), sV (patch
      visible, stale) and aV (patch visible, amended-correct; first 8 cases)."""
import json, sys, time
from pathlib import Path
import numpy as np, torch
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from layerstream import Runner, share_prefixes
from huggingface_hub import snapshot_download
SCALES = (1.0, 2.0, 4.0); NRAND = 3
CELL = {"sV": ("s", "V", None), "sG": ("s", "G", None), "sC": ("s", "C", None), "xG": ("s", "G", I.notice), "xC": ("s", "C", I.notice),
        "yG": ("s", "G", I.typed), "yC": ("s", "C", I.typed), "aV": ("a", "V", None)}
def ids_of(tk, c, cell):
    m, v, f = CELL[cell]; return tk.enc(B.prompt(c, m, v, f(c, v) if f else ""), B.answer_prefix(c))[1]
def shift(items, o):
    for it in items:
        if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
    return items

def fit(R_, tk, out):
    f = out / "directions.npz"
    if f.exists(): return dict(np.load(f))
    cs = [B.clean(c) for c in B.cases(3, "IG3FIT")]; cells = ("sG", "sC", "xG", "xC", "yG", "yC"); items = []
    for c in cs: items += shift(share_prefixes([ids_of(tk, c, x) for x in cells]), len(items))
    print("fit", len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True)
    res = R_.run([dict(x, keep=[-1], logit_pos=[-1]) for x in items], reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
    S = np.stack([r["states"][:, 0] for r in res]).reshape(len(cs), 6, R_.n_layers + 1, -1)
    d = {"gap": S[:, 0] - S[:, 1], "named": S[:, 2] - S[:, 3], "typed": S[:, 4] - S[:, 5]}; d = {k: v.mean(0) for k, v in d.items()}
    (out / "fit_verdicts.json").write_text(json.dumps([dict(case=cs[i // 6]["case"], cell=cells[i % 6], lab=r["logp"]) for i, r in enumerate(res)], indent=0))
    np.savez(f, **d); return d

def test(R_, tk, d, out):
    L = R_.n_layers; layers = [round(L * q) for q in (.2, .3, .4, .5, .6, .7, .8, .9)]; rng = np.random.default_rng(0)
    rand = rng.normal(size=(NRAND, d["typed"].shape[1])); unit = lambda v: v / (np.linalg.norm(v) + 1e-9)
    V = {(k, l): torch.tensor(unit(v[l]) * np.linalg.norm(d["typed"][l]), dtype=R_.dtype) for k, v in d.items() for l in layers}
    V |= {(f"rand{j}", l): torch.tensor(unit(rand[j]) * np.linalg.norm(d["typed"][l]), dtype=R_.dtype) for j in range(NRAND) for l in layers}
    cs = I.load_cases("clean:frozen36")[:32:2]; dirs = ["typed", "named", "gap"] + [f"rand{j}" for j in range(NRAND)]
    for k in range(0, len(cs), 4):
        f = out / f"test_{k:03d}.json"
        if f.exists(): continue
        items, meta = [], []
        for j, c in enumerate(cs[k:k + 4]):
            cells = ["sV", "sG", "sC", "xG", "yG"] + (["aV"] if k + j < 8 else []); full = [ids_of(tk, c, x) for x in cells]; o = len(items)
            items += shift(share_prefixes(full), o); meta += [dict(case=c["case"], cell=x, kind="full") for x in cells]
            one = {}
            for a, x in enumerate(cells):  # the last token alone, attending to its own full prompt
                one[x] = len(items); items.append(dict(ids=full[a][-1:], prefix=(o + a, len(full[a]) - 1))); meta.append(dict(case=c["case"], cell=x, kind="one"))
            for l in layers:
                for src, dst in (("yG", "sG"), ("xG", "sG"), ("sG", "yG")):
                    items.append(dict(branch=(one[dst], l, lambda h, s=one[src]: R_.H[s].clone()))); meta.append(dict(case=c["case"], cell=dst, kind="swap", src=src, layer=l))
                for t in [x for x in ("sC", "sG", "sV", "aV") if x in one]:
                    for w in dirs:
                        for a in SCALES:
                            items.append(dict(branch=(one[t], l, lambda h, v=V[w, l], a=a: h + a * v))); meta.append(dict(case=c["case"], cell=t, kind="steer", dir=w, scale=a, layer=l))
        print("test", k, len(items), "items", flush=True); t0 = time.time()
        res = R_.run([dict(x, logit_pos=[-1]) for x in items], log=False,
                     reduce=lambda i, lp: dict(lab=[round(lp[0, t].item(), 4) for t in tk.lab], mass=round(float(lp[0, tk.lab].exp().sum()), 4)))
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(m, **r["logp"]) for m, r in zip(meta, res)])); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)

def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"])
    tk = I.Tok(path); R_ = Runner(path); test(R_, tk, fit(R_, tk, out), out)
if __name__ == "__main__": main()
