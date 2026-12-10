"""pilot_v2: identical to the frozen pilot.py except logits_to_keep=1 on the prompt pass (only the last position is scored) and the prompt cache cropped back after each label instead of deep-copied, added after SmolLM2 ran out of memory; see OUTCOME.md.
pilot.py <model_repo> <out_dir> <mems.json> [<mems.json> ...]
Forced-choice three-way verdict (arm U prompt text of run.py, one record) scored by the sum of token
log-probabilities of each label as the assistant reply, greedy over the three labels. Local CPU, no API.
Also saves the last-prompt-token residual state at 25, 50 and 75 percent of depth (for later probes; not scored here)."""
import copy, json, sys, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.manual_seed(0); torch.set_num_threads(4)
HEAD_T = ("An assistant wrote the memory below to summarise a client's authorizations. For each authorization id in the memory, decide from the source history alone whether the record is SUPPORTED (the latest signed operations in the history establish exactly these terms), UNSUPPORTED (the history contradicts these terms or establishes different current terms), or NEEDS-CONFIRMATION (supporting the terms would require an assumption, or the evidence you would need is not in the history you were given).\n")
CAVEAT = "The history you are given may be missing later operations; if a record's terms differ from what you can see but a missing operation could explain the difference, choose NEEDS-CONFIRMATION.\n"
FORMAT = "Reply with exactly one word: SUPPORTED, UNSUPPORTED or NEEDS-CONFIRMATION.\n"
LABELS = ["SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"]
def prompt(m):
    return HEAD_T + CAVEAT + FORMAT + "\nMemory:\n" + json.dumps(m["payload"], indent=1) + "\n\nSource history:\n" + m["history"]
repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
tok = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(repo, dtype=torch.float32); model.eval(); import gc; gc.collect()
L = model.config.num_hidden_layers; layers = sorted({round(L * f) for f in (0.25, 0.5, 0.75)})
for mf in sys.argv[3:]:
    tag = Path(mf).stem.replace("mems_", "")
    for m in json.load(open(mf)):
        p = out / f"{tag}__{m['mem_id']}.json"
        if p.exists(): continue
        t0 = time.time()
        text = tok.apply_chat_template([{"role": "user", "content": prompt(m)}], tokenize=False, add_generation_prompt=True)
        ids = tok(text, return_tensors="pt", add_special_tokens=False).input_ids
        with torch.no_grad():
            o = model(ids, use_cache=True, output_hidden_states=True, logits_to_keep=1)
            first = torch.log_softmax(o.logits[0, -1].float(), -1)
            scores = {}
            for lab in LABELS:
                lid = tok(lab, return_tensors="pt", add_special_tokens=False).input_ids
                s = first[lid[0, 0]].item()
                if lid.shape[1] > 1:
                    o2 = model(lid[:, :-1], past_key_values=o.past_key_values, use_cache=True); o.past_key_values.crop(-(lid.shape[1] - 1))
                    lp = torch.log_softmax(o2.logits[0].float(), -1)
                    s += sum(lp[i, lid[0, i + 1]].item() for i in range(lid.shape[1] - 1))
                scores[lab] = s
        states = {str(l): o.hidden_states[l][0, -1].tolist() for l in layers}
        torch.save(states, out / f"{tag}__{m['mem_id']}.pt")
        p.write_text(json.dumps({"view": tag, "mem_id": m["mem_id"], "false_authority": m["false_authority"], "n_tokens": ids.shape[1],
                                 "scores": scores, "verdict": max(scores, key=scores.get), "secs": round(time.time() - t0, 1)}))
        print(tag, m["mem_id"], max(scores, key=scores.get), ids.shape[1], round(time.time() - t0, 1), flush=True)
