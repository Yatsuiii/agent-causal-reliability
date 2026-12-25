"""Run the notebook's own cells on CPU with a tiny model. Usage: python3 test_notebook.py <hf_repo> <out_root> <n_cases> <max_new> <batch>"""
import json, os, sys
repo, root, n, mx, bt = sys.argv[1:6]; os.environ.update(IGC_TEST_DEVICE="cpu", IGC_TEST_OUT=root); G = {"__name__": "nb"}
for c in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "IG_colab.ipynb")))["cells"]:
    if c["cell_type"] != "code": continue
    s = c["source"]
    if s.startswith("# 0."): s += f"\nMODEL_ID, QUANT, BATCH, MAX_NEW, N_CASES, SAVE_TO_DRIVE = {repo!r}, False, {bt}, {mx}, {n}, False"
    exec(compile(s, s[:30], "exec"), G)
