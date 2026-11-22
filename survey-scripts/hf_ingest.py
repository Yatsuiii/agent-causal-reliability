"""Download the HF arXiv metadata snapshot shards and ingest cs.* / stat.ML rows into papers_all.sqlite."""

import json
import sqlite3
import subprocess
from pathlib import Path

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
DIR = HERE / "hf_arxiv"
BASE = "https://huggingface.co/datasets/librarian-bots/arxiv-metadata-snapshot/resolve/main/data/"
N = 11


def keep(categories):
    return any(
        c.startswith("cs.") or c == "stat.ML" for c in (categories or "").split()
    )


def main():
    con = sqlite3.connect(HERE / "papers_all.sqlite")
    con.execute(
        "create table if not exists papers(id primary key, title, abstract, categories, update_date,"
        " doi, journal_ref, authors, comments)"
    )
    con.execute(
        "create table if not exists shards(name primary key, rows_in, rows_kept)"
    )
    for i in range(N):
        name = f"train-{i:05d}-of-{N:05d}.parquet"
        if con.execute("select 1 from shards where name=?", (name,)).fetchone():
            continue
        path = DIR / name
        for _ in range(5):
            if (
                subprocess.run(
                    ["curl", "-sL", "-C", "-", "-o", str(path), BASE + name]
                ).returncode
                == 0
            ):
                break
        table = pq.ParquetFile(path)
        rows_in = kept = 0
        for batch in table.iter_batches(
            batch_size=20000,
            columns=[
                "id",
                "title",
                "abstract",
                "categories",
                "update_date",
                "doi",
                "journal-ref",
                "authors",
                "comments",
            ],
        ):
            rows = batch.to_pylist()
            rows_in += len(rows)
            out = [
                (
                    r["id"],
                    " ".join((r["title"] or "").split()),
                    " ".join((r["abstract"] or "").split()),
                    r["categories"],
                    r["update_date"],
                    r["doi"],
                    r["journal-ref"],
                    r["authors"],
                    r["comments"],
                )
                for r in rows
                if keep(r["categories"])
            ]
            kept += len(out)
            con.executemany(
                "insert or replace into papers values(?,?,?,?,?,?,?,?,?)", out
            )
        con.execute("insert into shards values(?,?,?)", (name, rows_in, kept))
        con.commit()
        print(name, rows_in, kept, flush=True)
        path.unlink()
    print("finished", con.execute("select count(*) from papers").fetchone(), flush=True)


if __name__ == "__main__":
    main()
