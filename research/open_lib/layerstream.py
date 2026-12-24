"""Layer-streamed inference for open-weight causal LMs on a small CPU machine (no GPU, any model size that fits on disk).

One transformer layer is loaded at a time from the safetensors files (bf16) and every sequence is pushed through it before
the next layer is loaded, so peak memory is one layer plus the hidden states. This gives exact prefill results (label
scores, hidden states, surprisal, steering) but no cheap token-by-token generation.

Runner(model_path).run(items, ...) where each item is a dict:
  ids        list[int]                     token ids (required unless it branches)
  keep       list[int]                     positions whose residual state is saved after every layer (optional)
  logit_pos  list[int]                     positions whose next-token log-probabilities are wanted (optional)
  prefix     (parent_index, plen)          the item continues the first plen tokens of an earlier item; `ids` is then only
                                           the suffix, keep/logit_pos index into the suffix, attention reuses the
                                           parent's keys and values (exact, checked against full prefill)
  branch     (parent_index, layer, fn)     copy the parent's residual stream as it leaves `layer` (0 = embeddings,
                                           l = output of the l-th layer), apply fn(h) -> h, continue from there (optional)
Results per item: states [n_layers + 1, len(keep), d] float16 numpy; logp: function results of `reduce` on log-softmax rows.
"""
import json, time, glob, gc, os
import numpy as np, torch
from safetensors import safe_open
from transformers import AutoConfig, AutoModelForCausalLM
from transformers.cache_utils import DynamicCache

class Runner:
    def __init__(self, path, dtype=torch.bfloat16, threads=4):
        torch.set_num_threads(threads); torch.set_grad_enabled(False)
        self.path, self.dtype = path, dtype
        cfg = AutoConfig.from_pretrained(path)
        self.cfg = cfg = getattr(cfg, "text_config", None) or cfg
        cfg._attn_implementation = "sdpa"
        with torch.device("meta"):
            self.skel = AutoModelForCausalLM.from_config(cfg, dtype=dtype)
        self.skel.eval(); self.core = self.skel.model
        self.n_layers = len(self.core.layers)
        self.where = {}
        for f in sorted(glob.glob(os.path.join(path, "*.safetensors"))):
            with safe_open(f, "pt") as s:
                for k in s.keys(): self.where[k] = f
        self.prefix = next(k for k in self.where if k.endswith("embed_tokens.weight"))[:-len("embed_tokens.weight")]
        self.embed = self._t(self.prefix + "embed_tokens.weight")
        self.head = self._t("lm_head.weight") if "lm_head.weight" in self.where else self.embed
        self.norm = self._mod(self.core.norm, self.prefix + "norm.")
        self.rot = type(self.core.rotary_emb)(cfg)

    def _t(self, k):
        with safe_open(self.where[k], "pt") as s: return s.get_tensor(k).to(self.dtype)

    def _mod(self, meta_mod, prefix):
        import copy
        m = copy.deepcopy(meta_mod)
        sd = {k[len(prefix):]: self._t(k) for k in self.where if k.startswith(prefix)}
        miss, unexp = m.load_state_dict(sd, strict=False, assign=True)
        assert not miss and not unexp, (miss, unexp)
        return m.eval()

    def run(self, items, reduce=None, log=True, stop_layer=None):
        n = len(items); H = [None] * n; t0 = time.time(); self.H = H  # self.H lets a branch fn read another item's state at the same layer
        keep = [it.get("keep") for it in items]
        states = [[] if k else None for k in keep]
        scale = getattr(self.cfg, "hidden_size") ** 0.5 if "gemma" in self.cfg.model_type else 1.0
        kids = {}; off = [0] * n; fam = {it["prefix"][0] for it in items if "prefix" in it}
        for i, it in enumerate(items):
            if "prefix" in it: off[i] = it["prefix"][1]; assert it["prefix"][0] < i
            if "branch" in it: off[i] = off[it["branch"][0]]
        for i, it in enumerate(items):
            if "branch" in it: kids.setdefault(it["branch"][1], []).append(i)
            else: H[i] = (self.embed[torch.tensor(it["ids"])] * scale)[None]
        def after(l):
            for i in kids.get(l, []):
                p, _, fn = items[i]["branch"]; H[i] = fn(H[p].clone())
            for i in range(n):
                if keep[i] and H[i] is not None: states[i].append(H[i][0, keep[i]].float().numpy())
        after(0); pe = {}
        last = stop_layer or self.n_layers
        for l in range(last):
            layer = self._mod(self.core.layers[l], f"{self.prefix}layers.{l}.")
            layer.self_attn.layer_idx = 0; kv = {}
            for i in range(n):
                if H[i] is None: continue
                T, o = H[i].shape[1], off[i]
                if (T, o) not in pe:
                    pos = torch.arange(o, o + T)[None]; pe[T, o] = (self.rot(H[i], pos), pos)
                it = items[i]; par = it["branch"][0] if "branch" in it else i; pre = items[par].get("prefix")
                cache = mask = None
                if pre or i in fam:
                    cache = DynamicCache()
                if pre:
                    k, v = kv[pre[0]]; cache.update(k[:, :, :o], v[:, :, :o], 0)
                    mask = torch.ones(T, o + T, dtype=torch.bool).tril(o)[None, None]
                out = layer(H[i], attention_mask=mask, position_embeddings=pe[T, o][0], position_ids=pe[T, o][1], past_key_values=cache)
                H[i] = out[0] if isinstance(out, tuple) else out
                if i in fam: kv[i] = (cache.layers[0].keys, cache.layers[0].values)
            del layer; gc.collect(); after(l + 1)
            if log and (l % 4 == 0 or l == last - 1): print(f"  layer {l + 1}/{last} {time.time() - t0:.0f}s", flush=True)
        res = []
        for i, it in enumerate(items):
            r = {"states": np.stack(states[i]) if keep[i] else None}
            if it.get("logit_pos") is not None and stop_layer is None:
                h = self.norm(H[i][0, it["logit_pos"]]); lp = torch.log_softmax((h @ self.head.T).float(), -1)
                r["logp"] = reduce(i, lp) if reduce else lp.numpy()
            res.append(r)
        return res

def share_prefixes(ids_list, min_share=64):
    """Items for a list of token-id lists, in which each sequence reuses the earlier sequence with the longest common prefix."""
    out = []
    for i, x in enumerate(ids_list):
        best, par = 0, None
        for j in range(i):
            y = ids_list[j]; k = 0; m = min(len(x) - 1, len(y))
            if m <= best or x[:best + 1] != y[:best + 1]: continue
            while k < m and x[k] == y[k]: k += 1
            if k > best: best, par = k, j
        if par is not None and best >= min_share: out.append({"ids": x[best:], "prefix": (par, best)})
        else: out.append({"ids": x})
    return out
