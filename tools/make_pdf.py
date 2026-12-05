"""Render README.md to a print-ready PDF.

markdown-it-py parses the Markdown (tables included); the HTML is styled for A4
and printed by headless Edge, so the PDF uses the same images and text as the
repo with no extra dependencies.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

CSS = """
@page { size: A4; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  font-size: 10.2pt; line-height: 1.52; color: #1a1f1b;
  margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h1 { font-size: 25pt; letter-spacing: -0.4pt; margin: 0 0 2mm; color: #10221b; }
h2 {
  font-size: 14pt; margin: 9mm 0 3mm; padding-bottom: 1.6mm; color: #14332a;
  border-bottom: 1.2pt solid #2f6b57; break-after: avoid;
}
h3 { font-size: 11pt; margin: 6mm 0 2mm; color: #1d4a3a; break-after: avoid; }
p { margin: 0 0 2.6mm; }
strong { color: #0f2a21; }
a { color: #1f6b52; text-decoration: none; }
ul, ol { margin: 0 0 3mm; padding-left: 6mm; }
li { margin-bottom: 1.2mm; }
hr { border: 0; border-top: 0.6pt solid #cdd6cf; margin: 7mm 0; }
img {
  display: block; max-width: 100%; max-height: 132mm; margin: 4mm auto 5mm;
  border-radius: 1.5mm; break-inside: avoid;
}
table {
  width: 100%; border-collapse: collapse; margin: 3mm 0 5mm;
  font-size: 8.7pt; break-inside: avoid;
}
th {
  text-align: left; font-weight: 600; background: #eef2ee; color: #14332a;
  padding: 1.8mm 2.4mm; border-bottom: 0.8pt solid #9fb3a7;
}
td { padding: 1.7mm 2.4mm; border-bottom: 0.5pt solid #dde4de; vertical-align: top; }
tr:nth-child(even) td { background: #f8faf8; }
code {
  font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.8pt;
  background: #f1f4f1; padding: 0.4mm 1.2mm; border-radius: 1mm;
}
pre {
  background: #f4f6f4; border-left: 2pt solid #2f6b57; padding: 3mm 3.5mm;
  margin: 3mm 0 4mm; overflow-wrap: anywhere; break-inside: avoid;
}
pre code { background: none; padding: 0; font-size: 8.2pt; line-height: 1.45; }
blockquote {
  margin: 4mm 0; padding: 2.6mm 3.5mm; background: #f3f7f3;
  border-left: 2pt solid #7fb39c; color: #33443a; font-size: 9.4pt;
  break-inside: avoid;
}
blockquote p { margin: 0; }
h1 + p { font-size: 11.6pt; color: #2c3a32; }
"""


def main() -> int:
    md = MarkdownIt("commonmark").enable("table").enable("strikethrough")
    source = (ROOT / "README.md").read_text(encoding="utf-8")
    body = md.render(source)

    html = (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>Hover Perch</title><style>" + CSS + "</style></head>"
        "<body>" + body + "</body></html>"
    )
    page = ROOT / "_writeup.html"
    page.write_text(html, encoding="utf-8")

    out = ROOT / "Hover_Perch_writeup.pdf"
    if out.exists():
        out.unlink()

    cmd = [
        str(EDGE),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=20000",
        f"--user-data-dir={ROOT / '.edge-pdf'}",
        f"--print-to-pdf={out}",
        page.resolve().as_uri(),
    ]
    print("running:", " ".join(cmd[-2:]))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out.exists():
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:])
        return 1

    stamp_pages(out)
    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB)")
    return 0


def stamp_pages(path: Path) -> None:
    """Footer page numbers + document metadata (Edge cannot do either from CLI)."""
    import pymupdf

    doc = pymupdf.open(path)
    total = doc.page_count
    for i, page in enumerate(doc, start=1):
        text = f"Hover Perch  ·  {i} / {total}"
        width = page.rect.width
        page.insert_text(
            (width / 2 - 16, page.rect.height - 18),
            text,
            fontname="helv",
            fontsize=7.5,
            color=(0.45, 0.49, 0.46),
        )
    doc.set_metadata(
        {
            "title": "Hover Perch — desk-edge headphone clamp",
            "subject": "Zero-G Hacks · DEFYING GRAVITY · 3D-printing competition entry",
            "keywords": "3D printing, CAD, build123d, desk clamp, headphones, no hardware",
            "creator": "build123d 0.13 / OrcaSlicer 2.5.3 / Blender 5.3",
        }
    )
    doc.saveIncr()
    doc.close()


if __name__ == "__main__":
    sys.exit(main())
