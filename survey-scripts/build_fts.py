"""Build a SQLite FTS5 full-text index over the arXiv cs/stat.ML metadata (title + abstract). Separate file; source is read-only."""

import sqlite3
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
dst = sqlite3.connect(HERE / "papers_fts.sqlite")
dst.execute("drop table if exists docs")
dst.execute(
    "create virtual table docs using fts5(title, abstract, id unindexed, categories unindexed, created unindexed, tokenize='porter unicode61')"
)
src = sqlite3.connect(
    f"file:{HERE / 'papers_all.sqlite'}?mode=ro", uri=True, timeout=120
)
t0 = time.time()
n = 0
batch = []
for row in src.execute(
    "select title, abstract, id, categories, coalesce(update_date,'') from papers"
):
    batch.append(row)
    if len(batch) == 20000:
        dst.executemany(
            "insert into docs(title, abstract, id, categories, created) values(?,?,?,?,?)",
            batch,
        )
        dst.commit()
        n += len(batch)
        batch = []
        print(n, round(time.time() - t0), "s", flush=True)
if batch:
    dst.executemany(
        "insert into docs(title, abstract, id, categories, created) values(?,?,?,?,?)",
        batch,
    )
    n += len(batch)
dst.commit()
print("finished", n, round(time.time() - t0), "s", flush=True)
