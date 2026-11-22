"""Fetch repo metadata and README for paper-linked repos. Resumable; paced to leave API budget (about 3000 calls/hour)."""

import json
import sys
import sqlite3
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAP = 1.2
README_CAP = 60000


def gh(args):
    time.sleep(GAP)
    out = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    return out.returncode, out.stdout, out.stderr


def guard(calls):
    """Every 150 calls check the core budget and back off if it is low."""
    if calls % 150:
        return
    code, out, _ = gh(["rate_limit", "--jq", ".resources.core"])
    if code == 0:
        info = json.loads(out)
        if info["remaining"] < 1500:
            time.sleep(max(60, info["reset"] - time.time() + 5))


def order():
    s = sqlite3.connect(HERE / "shortlist.sqlite")
    first = [
        r[0]
        for r in s.execute(
            "select repo from cand group by repo order by max(hits) desc, max(date) desc"
        )
    ]
    links = sqlite3.connect(HERE / "links.sqlite")
    rest = [r[0] for r in links.execute("select distinct repo from links")]
    seen, out = set(), []
    for repo in first + rest:
        if repo not in seen:
            seen.add(repo)
            out.append(repo)
    return out


def main():
    con = sqlite3.connect(HERE / "repo_detail.sqlite", timeout=120)
    con.execute(
        "create table if not exists detail(full_name primary key, status, stars, forks, license, pushed, created,"
        " archived, topics, description, language, default_branch, readme)"
    )
    done = {r[0] for r in con.execute("select full_name from detail")}
    calls = 0
    names = order()
    if len(sys.argv) > 1 and sys.argv[1] == "reverse":
        names.reverse()
    for n, name in enumerate(names):
        if n % 50 == 0:
            done = {r[0] for r in con.execute("select full_name from detail")}
        if name in done:
            continue
        code, out, err = gh([f"repos/{name}"])
        calls += 1
        guard(calls)
        if code != 0:
            low = err.lower()
            if "rate limit" in low or "403" in low:
                time.sleep(180)
                continue
            if "404" in low or "not found" in low or "451" in low:
                con.execute(
                    "insert into detail(full_name, status) values(?, ?)",
                    (name, "missing"),
                )
                con.commit()
                continue
            time.sleep(30)
            continue
        d = json.loads(out)
        code2, readme, _ = gh(
            [f"repos/{name}/readme", "-H", "Accept: application/vnd.github.raw+json"]
        )
        calls += 1
        con.execute(
            "insert or replace into detail values(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                name,
                "ok",
                d.get("stargazers_count"),
                d.get("forks_count"),
                (d.get("license") or {}).get("spdx_id"),
                d.get("pushed_at"),
                d.get("created_at"),
                d.get("archived"),
                json.dumps(d.get("topics")),
                d.get("description"),
                d.get("language"),
                d.get("default_branch"),
                readme[:README_CAP] if code2 == 0 else None,
            ),
        )
        con.commit()
        if calls % 200 == 0:
            print(calls, name, flush=True)
    print("finished", con.execute("select count(*) from detail").fetchone(), flush=True)


if __name__ == "__main__":
    main()
