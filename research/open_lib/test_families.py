"""Exactness check: streamed prefill, shared-prefix children and an identity branch against the ordinary transformers forward pass.
Usage: python3 test_layerstream.py <hf_repo>"""
import sys, os, torch, numpy as np
TH = int(os.environ.get("TH", "4"))
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer, AutoModelForCausalLM
from families import FamRunner as Runner, share_prefixes
p = snapshot_download(sys.argv[1], ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf"])
tok = AutoTokenizer.from_pretrained(p)
base = tok(" ".join(f"[line {i}] entry {i * 7} was approved by the lead;" for i in range(60))).input_ids
a, b = base + tok(" Q: which line is last?").input_ids, base[:200] + tok(" Now stop and count the entries above.").input_ids
items = [dict(ids=a, logit_pos=[-1, -5], keep=[-1]), dict(ids=b[200:], prefix=(0, 200), logit_pos=[-1, -5], keep=[-1]),
         dict(branch=(1, 3, lambda h: h), logit_pos=[-1, -5]), dict(ids=b, logit_pos=[-1, -5], keep=[-1])]
DT = torch.float32 if "f32" in sys.argv else torch.bfloat16
r = Runner(p, dtype=DT, threads=TH).run(items, log=False)
m = AutoModelForCausalLM.from_pretrained(p, dtype=DT)
for x, k in ((a, 0), (b, 1), (b, 2), (b, 3)):
    lp = torch.log_softmax(m(torch.tensor([x])).logits[0, [-1, -5]].float(), -1).numpy()
    print(k, "max abs log-prob difference on the top 50 tokens", np.abs(lp - r[k]["logp"])[:, np.argsort(-lp[0])[:50]].max())
seqs = [a, b, base[:300] + tok(" Third tail.").input_ids, b + tok(" And more?").input_ids]
r2 = Runner(p, dtype=DT, threads=TH).run([dict(x, logit_pos=[-1]) for x in share_prefixes(seqs)], log=False); r3 = Runner(p, dtype=DT, threads=TH).run([dict(ids=x, logit_pos=[-1]) for x in seqs], log=False)
print("shared prefixes, chains included: max abs log-prob difference", max(np.abs(x["logp"] - y["logp"])[:, np.argsort(-y["logp"][0])[:50]].max() for x, y in zip(r2, r3)), [x.get("prefix") for x in share_prefixes(seqs)])
