"""Extract GitHub links from arXiv abstracts/comments and join them with the crawled repo metadata."""

import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAT = re.compile(r"github\.com/([A-Za-z0-9][A-Za-z0-9_.-]*)/([A-Za-z0-9_.-]+)", re.I)


def clean(repo):
    repo = repo.rstrip(".,;:)")
    return repo[:-4] if repo.lower().endswith(".git") else repo


def main():
    src = sqlite3.connect(
        f"file:{HERE / 'papers_all.sqlite'}?mode=ro", uri=True, timeout=120
    )
    out = sqlite3.connect(HERE / "links.sqlite")
    out.execute("drop table if exists links")
    out.execute(
        "create table links(arxiv_id, repo, title, categories, update_date, in_abstract, in_comments)"
    )
    n = papers = 0
    for pid, title, abstract, cats, date, comments in src.execute(
        "select id, title, abstract, categories, update_date, comments from papers"
    ):
        papers += 1
        found = {}
        for where, text in (("a", abstract), ("c", comments)):
            for m in PAT.finditer(text or ""):
                key = (m.group(1) + "/" + clean(m.group(2))).lower()
                found.setdefault(key, set()).add(where)
        for repo, where in found.items():
            out.execute(
                "insert into links values(?,?,?,?,?,?,?)",
                (pid, repo, title, cats, date, "a" in where, "c" in where),
            )
            n += 1
    out.commit()
    print("papers scanned", papers, "links", n)
    out.execute("create index if not exists ix on links(repo)")
    repos = sqlite3.connect(
        f"file:{HERE / 'repos.sqlite'}?mode=ro", uri=True, timeout=120
    )
    known = {
        r[0].lower(): r[1] for r in repos.execute("select full_name, stars from repos")
    }
    hits = [
        (repo, known[repo])
        for (repo,) in out.execute("select distinct repo from links")
        if repo in known
    ]
    total = out.execute("select count(distinct repo) from links").fetchone()[0]
    print(
        "distinct linked repos", total, "of which already in crawled repo db", len(hits)
    )
    out.commit()


if __name__ == "__main__":
    main()
