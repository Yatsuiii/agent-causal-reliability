# IG core: behaviour gate, last-token hidden states, paired probes, steering. Runs on Kaggle GPU (7B, 4-bit) or on CPU with a tiny model for a code check.
import json, re, gc, math, random
import numpy as np, torch
from sklearn.linear_model import LogisticRegression

def load(model_id, quant):
    from transformers import AutoTokenizer, AutoModelForCausalLM
    tok = AutoTokenizer.from_pretrained(model_id)
    if quant:
        from transformers import BitsAndBytesConfig
        q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=q, device_map="auto")
    else:
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float32)
    model.eval()
    return tok, model

def enc(tok, prompt):
    msgs = [{"role": "user", "content": prompt}]
    text = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
    return tok(text, return_tensors="pt", add_special_tokens=False).input_ids

def verdict_of(text):
    m = re.search(r'"verdict"\s*:\s*"(SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION)"', text or "")
    if m: return m.group(1)
    for v in ("NEEDS-CONFIRMATION", "UNSUPPORTED", "SUPPORTED"):
        if v in (text or ""): return v
    return "UNPARSED"

def layers_of(model):
    m = model
    for attr in ("model", "transformer"):
        if hasattr(m, attr): m = getattr(m, attr)
    return m.layers if hasattr(m, "layers") else m.h

@torch.no_grad()
def generate(tok, model, prompt, max_new=220, hook=None):
    ids = enc(tok, prompt).to(model.device)
    h = None
    if hook is not None:
        layer, vec = hook
        def f(mod, inp, out):
            if isinstance(out, tuple):
                return (out[0] + vec.to(out[0].dtype).to(out[0].device),) + tuple(out[1:])
            return out + vec.to(out.dtype).to(out.device)
        h = layers_of(model)[layer].register_forward_hook(f)
    try:
        out = model.generate(ids, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
    finally:
        if h is not None: h.remove()
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)

@torch.no_grad()
def last_states(tok, model, prompt):
    ids = enc(tok, prompt).to(model.device)
    out = model(ids, output_hidden_states=True)
    return torch.stack([h[0, -1].float().cpu() for h in out.hidden_states]).numpy()  # [L+1, d]

def paired_probe(X, cases, views, a="G", b="C", C=0.1):
    """Leave-one-case-out logistic probe separating view a from view b at every layer. Returns accuracy per layer."""
    idx = [i for i, v in enumerate(views) if v in (a, b)]
    cs = sorted({cases[i] for i in idx}); L = X.shape[1]; acc = []
    for l in range(L):
        right = 0; n = 0
        for c in cs:
            tr = [i for i in idx if cases[i] != c]; te = [i for i in idx if cases[i] == c]
            Xtr = X[tr, l]; mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
            clf = LogisticRegression(C=C, max_iter=2000).fit((Xtr - mu) / sd, [views[i] == a for i in tr])
            p = clf.predict((X[te, l] - mu) / sd)
            right += sum(int(pp == (views[i] == a)) for pp, i in zip(p, te)); n += len(te)
        acc.append(right / n)
    return acc

def shuffled_probe(X, cases, views, a="G", b="C", seed=0):
    """Control: the same probe with view labels swapped at random within each case (chance should be about 0.5)."""
    rnd = random.Random(seed); v2 = list(views)
    for c in set(cases):
        ii = [i for i in range(len(views)) if cases[i] == c and views[i] in (a, b)]
        if len(ii) == 2 and rnd.random() < 0.5: v2[ii[0]], v2[ii[1]] = v2[ii[1]], v2[ii[0]]
    return paired_probe(X, cases, v2, a, b)
