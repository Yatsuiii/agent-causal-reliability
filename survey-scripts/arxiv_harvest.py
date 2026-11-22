"""Resumable arXiv metadata harvest (OAI-PMH, cs set) in monthly datestamp windows.

Windows partition all records by datestamp, so each record is covered once. State is per
window (token + done), so a restart, a stale token or an endpoint move costs one window.
"""

import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("papers.sqlite")
ENDPOINTS = ["https://oaipmh.arxiv.org/oai", "https://export.arxiv.org/oai2"]
NS = {"o": "http://www.openarchives.org/OAI/2.0/", "a": "http://arxiv.org/OAI/arXiv/"}
FIRST = date(2007, 4, 1)
GAP = 3.5


def db():
    con = sqlite3.connect(DB)
    con.execute(
        "create table if not exists papers(id primary key, title, abstract, categories,"
        " created, updated, doi, journal_ref, authors)"
    )
    con.execute("create table if not exists state(k primary key, v)")
    return con


class Client:
    def __init__(self):
        self.base = 0

    def fetch(self, params):
        for attempt in range(40):
            url = ENDPOINTS[self.base] + "?" + urllib.parse.urlencode(params)
            time.sleep(GAP)
            try:
                with urllib.request.urlopen(url, timeout=180) as resp:
                    final = resp.geturl().split("?")[0]
                    if final != ENDPOINTS[self.base] and final.startswith("http"):
                        if final not in ENDPOINTS:
                            ENDPOINTS.insert(0, final)
                            self.base = 0
                    return ET.fromstring(resp.read())
            except urllib.error.HTTPError as err:
                if err.code == 503:
                    time.sleep(int(err.headers.get("Retry-After", "30")))
                else:
                    self.base = (self.base + 1) % len(ENDPOINTS)
                    time.sleep(min(300, 10 * (attempt + 1)))
            except Exception:
                self.base = (self.base + 1) % len(ENDPOINTS)
                time.sleep(min(300, 10 * (attempt + 1)))
        raise RuntimeError("fetch failed: " + str(params))


def text(node, tag):
    found = node.find(tag, NS)
    return " ".join((found.text or "").split()) if found is not None else None


def store(con, root):
    for rec in root.iter("{%s}record" % NS["o"]):
        meta = rec.find("o:metadata/a:arXiv", NS)
        if meta is None:
            continue
        authors = [
            " ".join(filter(None, [text(a, "a:forenames"), text(a, "a:keyname")]))
            for a in meta.findall("a:authors/a:author", NS)
        ]
        con.execute(
            "insert or replace into papers values(?,?,?,?,?,?,?,?,?)",
            (
                text(meta, "a:id"),
                text(meta, "a:title"),
                text(meta, "a:abstract"),
                text(meta, "a:categories"),
                text(meta, "a:created"),
                text(meta, "a:updated"),
                text(meta, "a:doi"),
                text(meta, "a:journal-ref"),
                "; ".join(authors),
            ),
        )


def harvest_window(con, client, lo, hi):
    key = f"{lo}:{hi}"
    if con.execute("select 1 from state where k=?", ("done:" + key,)).fetchone():
        return
    row = con.execute("select v from state where k=?", ("tok:" + key,)).fetchone()
    token = row[0] if row else None
    while True:
        if token:
            params = {"verb": "ListRecords", "resumptionToken": token}
        else:
            params = {
                "verb": "ListRecords",
                "metadataPrefix": "arXiv",
                "set": "cs",
                "from": str(lo),
                "until": str(hi),
            }
        root = client.fetch(params)
        err = root.find("o:error", NS)
        if err is not None:
            code = err.get("code")
            if code == "badResumptionToken":
                token = None
                con.execute("delete from state where k=?", ("tok:" + key,))
                continue
            if code != "noRecordsMatch":
                raise RuntimeError(f"OAI error {code}: {err.text}")
            break
        store(con, root)
        node = root.find(".//o:resumptionToken", NS)
        token = node.text if node is not None and node.text else None
        if token:
            con.execute(
                "insert or replace into state values(?,?)", ("tok:" + key, token)
            )
        con.commit()
        if not token:
            break
    con.execute("insert or replace into state values(?,?)", ("done:" + key, "1"))
    con.execute("delete from state where k=?", ("tok:" + key,))
    con.commit()
    total = con.execute("select count(*) from papers").fetchone()[0]
    print(key, total, flush=True)


def span(d):
    return 1 if d.year >= 2020 else 7 if d.year >= 2015 else 30


def windows(first, last):
    """Newest first; narrower windows where volume per day is high."""
    hi = last
    while hi >= first:
        lo = max(first, hi - timedelta(days=span(hi) - 1))
        yield lo, hi
        hi = lo - timedelta(days=1)


def main():
    con, client = db(), Client()
    for lo, hi in windows(FIRST, date.today()):
        harvest_window(con, client, lo, hi)
    print("finished", con.execute("select count(*) from papers").fetchone(), flush=True)


if __name__ == "__main__":
    main()
