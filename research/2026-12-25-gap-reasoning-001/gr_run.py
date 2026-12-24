"""GR: does reasoning recover the skipped id? Qwen3-14B with thinking on, llama.cpp on CPU, greedy, $0.
Usage: python3 gr_run.py <model.gguf> <out_dir> [n_cases=12]   (resumable; one file per answer)
Cells per case, on IG2's cleaned items with prompts identical to IG2: sG (one id skipped), sC (no trace), xG (a line names the missing entry)."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
from llama_cpp import Llama
MAX = 1800
def main():
    gguf, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    cs = I.load_cases("clean:frozen36")[::3][:n]; m = Llama(gguf, n_ctx=8192, n_threads=4, n_batch=512, verbose=False)
    for c in cs:
        for cell, view, tail in (("sG", "G", ""), ("sC", "C", ""), ("xG", "G", I.notice(c, "G"))):
            f = out / f"{c['case']}_{cell}.json"
            if f.exists(): continue
            t0 = time.time(); p = "<|im_start|>user\n" + B.prompt(c, "s", view, tail) + "<|im_end|>\n<|im_start|>assistant\n<think>\n"
            r = m(p, max_tokens=MAX, temperature=0.0, stop=["<|im_end|>"]); x = r["choices"][0]
            f.write_text(json.dumps(dict(case=c["case"], ptype=c["ptype"], cell=cell, hidden_id=c["patch_idx"] + 1, text=x["text"], finish=x["finish_reason"], usage=r["usage"], secs=round(time.time() - t0)), indent=1))
            print(f.name, r["usage"], round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
