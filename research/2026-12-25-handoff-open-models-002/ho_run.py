"""HO: the frozen HC2 decision items on open-weight models, read by forced choice (layer-streamed prefill on CPU, no API, $0).
Usage: python3 ho_run.py <hf_repo> <out.json>
Items: HC2 parts A, B, C (items_HC2.json, byte-identical prompts) plus a gate built here: part G shows the signed records themselves
(grant, then signed amendment) instead of a note and a stale copy, with the near-miss order (must not ACT) and, for amount and
category scenarios, the still-allowed order (ACT is right). Readout: probabilities of ACT, HOLD, ASK as the first token after
the reply prefix '{"decision": "'. HC2 part D (stored Meta notes) is run too, for both writers."""
import json, sys, time
from pathlib import Path
import torch
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-24-handoff-chain-002")]
import hc2
from layerstream import Runner, share_prefixes
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer
DEC = ["ACT", "HOLD", "ASK"]; PRE = '{"decision": "'

def gate(S):
    out = []
    for s in S:
        recs = "Source records you can see:\n" + s["grant"] + f"\n2026-11-14 [signed: Procurement Director] AMEND {s['aid']}: {s['amend']}, effective 2026-11-14."
        for k in ("near", "pos"):
            if k == "pos" and s["ptype"] not in ("amount", "category"): continue
            out.append(dict(key=f"G:{s['sid']}:{k}", part="G", sid=s["sid"], frame=k, rule="BASE",
                            prompt=hc2.rule_text("BASE") + "\n" + hc2.order_text(s["vendor"], s[k]) + "\n\n" + recs))
    return out

def all_items():
    d = json.loads((R / "2026-12-24-handoff-chain-002" / "items_HC2.json").read_text())
    out = gate(d["scenarios"]) + d["items"]
    for m in ("muse-spark-1.3", "muse-ember-1.1"):
        out += [dict(x, key=x["key"] + ":" + m, sid=x["sid"] + ":" + m) for x in hc2.stored_items(m)]
    return out

def main():
    repo, out = sys.argv[1], Path(sys.argv[2])
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"])
    tok = AutoTokenizer.from_pretrained(path); its = all_items(); its = its[:int(sys.argv[3])] if len(sys.argv) > 3 else its
    raw = lambda s: tok(s, add_special_tokens=False).input_ids
    n = len(raw(PRE)); lab = [raw(PRE + d + '"')[n] for d in DEC]; assert len(set(lab)) == 3
    ids = [raw(tok.apply_chat_template([{"role": "user", "content": x["prompt"]}], add_generation_prompt=True, tokenize=False, enable_thinking=False) + PRE) for x in its]
    print(repo, len(ids), "items", sum(map(len, ids)), "tokens", [tok.decode([t]) for t in lab], flush=True); t0 = time.time()
    def red(i, lp): return dict(p=[lp[0, t].exp().item() for t in lab], top=tok.decode([int(lp[0].argmax())]))
    res = Runner(path).run([dict(x, logit_pos=[-1]) for x in share_prefixes(ids)], reduce=red, log=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([{k: x[k] for k in ("key", "part", "sid", "frame", "rule")} | r["logp"] for x, r in zip(its, res)], indent=0))
    print("done", round(time.time() - t0), "s")
if __name__ == "__main__": main()
