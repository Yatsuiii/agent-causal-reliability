"""Render the paper draft (or another markdown file in research/) as a PDF for reading.

Usage: python3 tools/make_pdf.py OUT.pdf [research/PAPER_DRAFT.md ...]
Needs pandoc, node and playwright with Chromium. No network.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = """
@page { size: A4; margin: 20mm 19mm 20mm 19mm; }
body { font: 10.4pt/1.46 Georgia, 'Liberation Serif', serif; color: #1a1a1a; }
h1 { font-size: 18pt; line-height: 1.25; } h2 { font-size: 14pt; margin-top: 1.7em; } h3 { font-size: 11.6pt; }
h1, h2, h3 { font-family: Helvetica, 'Liberation Sans', sans-serif; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font: 8.6pt/1.35 Helvetica, 'Liberation Sans', sans-serif; margin: 1em 0; }
th, td { border-bottom: 0.5pt solid #bbb; padding: 3px 6px; text-align: left !important; vertical-align: top; overflow-wrap: break-word; }
th { border-bottom: 1pt solid #333; } tr, img { break-inside: avoid; }
img { max-width: 100%; } figure { margin: 1em 0; } figcaption { font-size: 9pt; color: #444; }
code { font-size: 8.6pt; overflow-wrap: anywhere; } pre { white-space: pre-wrap; background: #f5f5f5; padding: 6px 8px; }
"""
JS = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + process.argv[2]);
  await p.pdf({ path: process.argv[3], preferCSSPageSize: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;text-align:center;font-size:8px;color:#666"><span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close();
})();
"""


def main():
    out = Path(sys.argv[1]).resolve()
    sources = [Path(a).resolve() for a in sys.argv[2:]] or [ROOT / "research" / "PAPER_DRAFT.md"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "s.css").write_text(CSS)
        (tmp / "p.js").write_text(JS)
        title = sources[0].read_text().splitlines()[0].lstrip("# ")
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--metadata", f"pagetitle={title}", "--embed-resources", "--standalone",
                        "--resource-path", str(sources[0].parent), "-c", str(tmp / "s.css"), "-o", str(tmp / "p.html"), *map(str, sources)], check=True)
        subprocess.run(["node", str(tmp / "p.js"), str(tmp / "p.html"), str(out)], check=True)


if __name__ == "__main__":
    main()
