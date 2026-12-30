"""Two runners overlapped at the end of Gemma's THINK cell (a retry loop that had not been stopped), so some prompts were answered twice.
Keep the first finished answer to each prompt, whatever it says, and move later ones to runs/gemma_second_answers.jsonl. Rule fixed while the last two prompts were still open. It matters for one prompt, known then: n41 BARE was cut at the limit first and answered ACT (right) the second time; it counts as wrong."""
import json
import hc8
p = hc8.HERE / "runs/gemma.jsonl"; seen, keep, later = set(), [], []
for l in p.read_text().splitlines():
    k = json.loads(l)["key"]; (later if k in seen else keep).append(l); seen.add(k)
if later:
    p.write_text("\n".join(keep) + "\n")
    with (hc8.HERE / "runs/gemma_second_answers.jsonl").open("a") as f: f.write("\n".join(later) + "\n")
print(len(keep), "kept", len(later), "moved")
