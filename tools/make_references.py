"""Build the paper's reference list from saved arXiv abstract pages.
Usage: python3 -I tools/make_references.py DIR   where DIR holds one abstract page per arXiv id, named by the id.
Writes research/references.bib and replaces the text after the '## References' heading in research/PAPER_DRAFT.md.
Every arXiv id in the draft must have a page, otherwise the script stops."""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "research/PAPER_DRAFT.md"
HEAD = "\n## References\n"
OTHER = """Not on arXiv, or found by title only:
- Dubasi. The Chain Is Signed, the Handoff Is Prose. NeurIPS 2026 workshop.
- Penrose. Can LLMs Do Accounting? (AccountingBench). Web page, 2025.
- Rivest, R. L. Can We Eliminate Certificate Revocation Lists? Financial Cryptography 1998.
- Zhou et al. Trust Cascade through Provenance Erasure. EMNLP 2026.
"""


def meta(page):
    text = page.read_text(errors="ignore")
    get = lambda key: [html.unescape(x) for x in re.findall(rf'<meta name="citation_{key}" content="([^"]*)"', text)]
    title, authors, date = get("title"), get("author"), get("date")
    if not (title and authors and date):
        sys.exit(f"no metadata in {page}")
    return " ".join(title[0].split()), authors, date[0][:4]


def main(folder):
    draft = DRAFT.read_text()
    body = draft.split(HEAD)[0].rstrip()
    ids = sorted(set(re.findall(r"\b2\d{3}\.\d{5}\b", body)))
    bib, lines = [], []
    for i in ids:
        title, authors, year = meta(folder / i)
        last = [a.split(",")[0] for a in authors]
        who = last[0] if len(last) == 1 else " and ".join(last) if len(last) == 2 else f"{last[0]} et al."
        lines.append((who.lower(), f"- {who} ({year}). {title}. arXiv:{i}."))
        bib.append(f"@misc{{arxiv{i.replace('.', '_')},\n  title = {{{{{title}}}}},\n  author = {{{' and '.join(authors)}}},\n"
                   f"  year = {{{year}}},\n  eprint = {{{i}}},\n  archivePrefix = {{arXiv}}\n}}\n")
    (ROOT / "research/references.bib").write_text("\n".join(bib))
    note = "Titles, authors and years are from the arXiv pages, read on 2026-12-25 (tools/make_references.py). Peer-reviewed versions have not been looked up.\n"
    DRAFT.write_text(body + "\n" + HEAD + note + "\n" + "\n".join(x for _, x in sorted(lines)) + "\n\n" + OTHER)
    print(len(ids), "references")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
