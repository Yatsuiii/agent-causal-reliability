"""Incremental FTS5 index over repo_detail READMEs (read-only on repo_detail.sqlite; writes readme_fts.sqlite). Safe to rerun."""
import sqlite3, time
src = sqlite3.connect("file:repo_detail.sqlite?mode=ro", uri=True, timeout=120)
dst = sqlite3.connect("readme_fts.sqlite", timeout=120)
dst.execute("create virtual table if not exists docs using fts5(full_name, description, topics, readme, tokenize='porter unicode61')")
dst.execute("create table if not exists done(full_name text primary key)")
have = {r[0] for r in dst.execute("select full_name from done")}
cur = src.execute("select full_name, description, topics, readme from detail where status='ok' and readme is not null")
n = 0; batch = []
for fn, desc, topics, rd in cur:
    if fn in have: continue
    batch.append((fn, desc or "", str(topics or ""), rd[:60000]))
    if len(batch) >= 2000:
        dst.executemany("insert into docs values (?,?,?,?)", batch); dst.executemany("insert into done values (?)", [(b[0],) for b in batch]); dst.commit(); n += len(batch); batch = []
if batch:
    dst.executemany("insert into docs values (?,?,?,?)", batch); dst.executemany("insert into done values (?)", [(b[0],) for b in batch]); dst.commit(); n += len(batch)
print("indexed", n, "new; total", dst.execute("select count(*) from done").fetchone()[0], time.strftime("%Y-%m-%d %H:%M"))
