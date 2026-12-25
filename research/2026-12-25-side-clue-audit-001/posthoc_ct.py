"""CT: the frozen score plus a post hoc count of who reports the mismatch at all. Writes score_spark.txt."""
import contextlib, io, json, os
from math import comb
os.environ["MODEL"] = "muse-spark-1.3"
import clue_test as c
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    c.score()
    got = {r["key"]: r["parsed"] for r in map(json.loads, (c.HERE / "runs/muse-spark-1.3.jsonl").read_text().splitlines())}
    f = {(p, v, r): got[k]["anything_wrong"] is True for k, p, v, r, _ in c.cells()}
    runs = sorted({(p, v) for p, v, _ in f}); a = sum(f[x + ("aud",)] and not f[x + ("self",)] for x in runs); b = sum(f[x + ("self",)] and not f[x + ("aud",)] for x in runs)
    print(f"post hoc, reports that something is wrong: auditor {sum(f[x + ('aud',)] for x in runs)}/32, self {sum(f[x + ('self',)] for x in runs)}/32; "
          f"only auditor {a}, only self {b}, exact p {min(1, 2 * sum(comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b)):.4f} (each run counted twice, with and without the clue)")
    print("answers 'unknown' when flagging:", sum(f[p, v, r] and got[k]["wrong_items"] == "unknown" for k, p, v, r, _ in c.cells()), "of", sum(f.values()))
(c.HERE / "score_spark.txt").write_text(buf.getvalue()); print(buf.getvalue(), end="")
