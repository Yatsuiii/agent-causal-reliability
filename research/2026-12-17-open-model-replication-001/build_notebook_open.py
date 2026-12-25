"""Write OR_colab.ipynb: reruns the C9 core cells and the FP, HC, WD lanes on an open model (vLLM on a Colab GPU).
The needed files are taken from git HEAD (so only committed, frozen versions go in), packed as tar.gz and embedded,
so the owner uploads nothing but the notebook. Run from the repo root or anywhere inside it."""
import io, json, gzip, base64, tarfile, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip())
PATHS = ["research/2026-11-07-eal-repair-001/run.py", "research/wide_lib/metacall.py",
         "research/2026-12-12-second-model-package-001", "research/2026-12-16-fault-propagation-001",
         "research/2026-12-16-handoff-chain-001", "research/2026-12-16-world-drift-001",
         "research/2026-12-17-open-model-replication-001/opencall.py", "research/2026-12-17-open-model-replication-001/run_open.py",
         "research/2026-12-17-open-model-replication-001/score_OR.py", "research/2026-12-17-open-model-replication-001/PROTOCOL.md"]
tar_bytes = subprocess.check_output(["git", "archive", "--format=tar", "HEAD"] + PATHS, cwd=ROOT)
# drop earlier Meta run outputs and logs: the notebook only needs code, items and scorers
src = tarfile.open(fileobj=io.BytesIO(tar_bytes)); buf = io.BytesIO(); dst = tarfile.open(fileobj=buf, mode="w")
kept = 0
for m in src.getmembers():
    if "/runs/" in m.name or "/pilot/" in m.name or m.name.endswith(".log"):
        continue
    dst.addfile(m, src.extractfile(m) if m.isfile() else None); kept += m.isfile()
dst.close()
blob = base64.b64encode(gzip.compress(buf.getvalue(), 9)).decode()
commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()

cells = []
md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("# OR on Colab: the core results on an open (non-Meta) model\n"
   "Reruns, with byte-identical prompts, the C9 core cells (stale-memory mirage, true and false typed 'none', contradicting total, code-side cap; 96 items) "
   "and three wide-scope lanes (FP fault propagation with self vs fresh auditor, HC handoff chains, WD world drift) on an open model served by vLLM on this GPU. "
   "Preregistration: research/2026-12-17-open-model-replication-001/PROTOCOL.md (embedded below, from commit " + commit + ").\n\n"
   "1. Runtime > Change runtime type: GPU = **A100** (pick the 80 GB one if offered) or **G4**. High-RAM on.\n"
   "2. Run 1 is the default settings cell (Qwen3.8-27B). For run 2, change MODEL to the Gemma line in the settings cell and Run all again in a fresh runtime.\n"
   "3. Runtime > Run all, and approve the Google Drive prompt. Everything is written to Drive as it goes; after a disconnect, Run all again and it resumes.\n"
   "4. At the end a zip downloads (also kept in MyDrive/OR_runs/). Attach it in the project thread.")

for c in json.loads((HERE / "cells.json").read_text()): code(c.replace("@@BLOB@@", blob))

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "A100", "machine_shape": "hm"},
      "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
(HERE / "OR_colab.ipynb").write_text(json.dumps(nb, indent=1))
print("written", (HERE / "OR_colab.ipynb").stat().st_size, "bytes;", kept, "files embedded from", commit)
