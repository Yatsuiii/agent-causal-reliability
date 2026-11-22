"""Resumable GitHub repo-metadata crawl. Search API: 30 req/min, 1000 results/query."""

import json
import sqlite3
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("repos.sqlite")
KEYWORDS = [
    "agent memory",
    "memory poisoning",
    "prompt injection agent",
    "agent rollback",
    "agent undo",
    "llm agent audit log",
    "agent observability tracing",
    "agent failure attribution",
    "counterfactual replay agent",
    "agent checkpoint",
    "agent guardrails",
    "mcp security",
    "tool poisoning",
    "agent provenance",
    "ai control monitoring",
    "agent sandbox",
    "agent benchmark",
    "agent evaluation harness",
    "long-horizon agent",
    "agent recovery",
    "llm agent safety",
    "agent governance",
    "agent policy enforcement",
    "agentic memory",
    "langgraph checkpoint",
    "tau-bench",
    "swe-bench trajectories",
    "agent trajectory analysis",
    "red teaming agents",
    "llm memory store",
]
START, END = date(2023, 1, 1), date(2026, 11, 6)
GAP = 2.2  # seconds between search calls (30/min limit)


def db():
    con = sqlite3.connect(DB)
    con.execute(
        "create table if not exists repos(full_name primary key, description, stars,"
        " created, pushed, language, topics, license, archived, fork, url, keywords)"
    )
    con.execute(
        "create table if not exists done(keyword, lo, hi, total, pages, primary key(keyword, lo, hi))"
    )
    return con


def search(q, page, attempt=0):
    time.sleep(GAP)
    out = subprocess.run(
        [
            "gh",
            "api",
            "-X",
            "GET",
            "search/repositories",
            "-f",
            f"q={q}",
            "-f",
            "per_page=100",
            "-f",
            f"page={page}",
            "-f",
            "sort=stars",
        ],
        capture_output=True,
        text=True,
    )
    if out.returncode:
        if "rate limit" in out.stderr.lower() or "403" in out.stderr:
            time.sleep(65)
            return search(q, page, attempt)
        if attempt < 40:
            time.sleep(min(300, 15 * (attempt + 1)))
            return search(q, page, attempt + 1)
        raise RuntimeError(out.stderr[:300])
    return json.loads(out.stdout)


def windows(lo, hi, step_days):
    d = lo
    while d <= hi:
        e = min(d + timedelta(days=step_days - 1), hi)
        yield d, e
        d = e + timedelta(days=1)


def crawl_window(con, kw, lo, hi):
    if con.execute(
        "select 1 from done where keyword=? and lo=? and hi=?", (kw, str(lo), str(hi))
    ).fetchone():
        return
    q = f"{kw} in:name,description,readme created:{lo}..{hi}"
    first = search(q, 1)
    total = first["total_count"]
    if total > 1000 and (hi - lo).days >= 1:
        mid = lo + (hi - lo) // 2
        crawl_window(con, kw, lo, mid)
        crawl_window(con, kw, mid + timedelta(days=1), hi)
        return
    pages = min(10, -(-total // 100)) or 0
    for page in range(1, pages + 1):
        data = first if page == 1 else search(q, page)
        for r in data["items"]:
            con.execute(
                "insert into repos values(?,?,?,?,?,?,?,?,?,?,?,?) on conflict(full_name) do update set"
                " keywords=keywords||'|'||excluded.keywords",
                (
                    r["full_name"],
                    r["description"],
                    r["stargazers_count"],
                    r["created_at"],
                    r["pushed_at"],
                    r["language"],
                    json.dumps(r.get("topics")),
                    (r.get("license") or {}).get("spdx_id"),
                    r["archived"],
                    r["fork"],
                    r["html_url"],
                    kw,
                ),
            )
    con.execute(
        "insert or replace into done values(?,?,?,?,?)",
        (kw, str(lo), str(hi), total, pages),
    )
    con.commit()
    print(kw, lo, hi, total, flush=True)


def main():
    con = db()
    keywords = KEYWORDS[: int(sys.argv[1])] if len(sys.argv) > 1 else KEYWORDS
    for kw in keywords:
        for lo, hi in windows(START, END, 91):
            crawl_window(con, kw, lo, hi)
    print("finished", con.execute("select count(*) from repos").fetchone())


if __name__ == "__main__":
    main()
