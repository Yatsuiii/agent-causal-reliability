"""Build the paper's reference list from saved arXiv abstract pages.
Usage: python3 -I tools/make_references.py DIR   where DIR holds one abstract page per arXiv id, named by the id.
Writes research/references.bib and replaces the text after the '## References' heading in research/PAPER_DRAFT.md,
then gives research/PAPER_SHORT.md its own list of the works that it cites.
Every arXiv id in the draft must have a page, otherwise the script stops."""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "research/PAPER_DRAFT.md"
SHORT = ROOT / "research/PAPER_SHORT.md"
HEAD = "\n## References\n"
OTHER = """Not on arXiv:
- Dubasi, P. K. (2026). The Chain Is Signed, the Handoff Is Prose: Measuring Provenance Loss at the Model Layer. Workshop on Agents in the Wild, NeurIPS 2026.
- Laurie, B., Messeri, E. and Stradling, R. (2021). Certificate Transparency Version 2.0. RFC 9162.
- Levy, A. Y. (1996). Obtaining Complete Answers from Incomplete Databases. VLDB 1996.
- Libkin, L. (2014). Incomplete Data: What Went Wrong, and How to Fix It. PODS 2014.
- Melara, M. S. et al. (2015). CONIKS: Bringing Key Transparency to End Users. USENIX Security 2015.
- Mitra, R. et al. (2026). When Testimony Is Not Enough: Corrective-Evidence Delivery in Multi-Agent LLM Teams. Workshops at NeurIPS 2026 (abstract read).
- Motro, A. (1989). Integrity = Validity + Completeness. ACM Transactions on Database Systems. doi:10.1145/76902.76904.
- Penrose (2025). Can LLMs Do Accounting? (AccountingBench). Web page.
- Razniewski, S. and Nutt, W. (2011). Completeness of Queries over Incomplete Databases. PVLDB. doi:10.14778/3402707.3402715.
- Rivest, R. L. (1998). Can We Eliminate Certificate Revocation Lists? Financial Cryptography 1998.
- Tamhane, A. C. and Mah, R. S. H. (1985). Data Reconciliation and Gross Error Detection in Chemical Process Networks. Technometrics 27(4), 409 to 422.
- Zhou et al. (2026). Trust Cascade through Provenance Erasure: How Multi-Agent Delegation Breaks Single-Agent Safety. EMNLP 2026. doi:10.18653/2026.emnlp-main.1005.
"""

# As stated in the comments or journal field of the arXiv page on 2026-12-25.
VENUE = {"2306.09896": "ICLR 2024", "2507.02778": "COLM 2026", "2602.02416": "ICML 2026", "2604.22193": "Findings of ACL 2026",
         "2608.01679": "AAAI 2027", "2608.21409": "ACL 2026", "2608.22752": "CIKM 2026", "2609.32964": "NeurIPS 2026",
         "2610.31130": "NeurIPS 2026 workshop", "2611.38579": "EACL 2027", "2609.37616": "NeurIPS 2026", "2611.35741": "Findings of EACL 2027",
         "2609.08258": "NeurIPS 2026", "2609.01836": "NeurIPS 2026 workshop", "2609.01852": "NeurIPS 2026 workshop", "2612.36177": "Findings of AAMAS 2027", "2612.28658": "ICLR 2027"}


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
        lines.append((who.lower(), f"- {who} ({year}). {title}{'' if title.endswith('?') else '.'} {VENUE[i] + ', ' if i in VENUE else ''}arXiv:{i}."))
        bib.append(f"@misc{{arxiv{i.replace('.', '_')},\n  title = {{{{{title}}}}},\n  author = {{{' and '.join(authors)}}},\n"
                   f"  year = {{{year}}},\n"
                   + (f"  note = {{{VENUE[i]}}},\n" if i in VENUE else "") + f"  eprint = {{{i}}},\n  archivePrefix = {{arXiv}}\n}}\n")
    (ROOT / "research/references.bib").write_text("\n".join(bib))
    note = "Titles, authors and years are from the arXiv pages, read on 2026-12-25 (tools/make_references.py). Venues are those that the arXiv page states; papers without one may still have been published.\n"
    DRAFT.write_text(body + "\n" + HEAD + note + "\n" + "\n".join(x for _, x in sorted(lines)) + "\n\n" + OTHER)
    print(len(ids), "references")
    entry = {i: x for i, (_, x) in zip(ids, lines)}
    short = SHORT.read_text().split(HEAD)[0].rstrip()
    cited = [(entry[i][2:].lower(), entry[i]) for i in set(re.findall(r"\b2\d{3}\.\d{5}\b", short))]
    for x in OTHER.splitlines()[1:]:
        name, year = re.match(r"- (\w+).*?\((\d{4})\)", x).groups()
        if re.search(rf"{name}(?: et al\.)? \(?{year}", short):
            cited.append((x[2:].lower(), x))
    SHORT.write_text(short + "\n" + HEAD + "\n".join(x for _, x in sorted(cited)) + "\n")
    print(len(cited), "in the short version")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
