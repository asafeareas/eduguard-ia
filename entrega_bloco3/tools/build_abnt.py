"""Build the ABNT-formatted technical documentation PDF with a paginated table of contents.

Pass 1 prints the HTML to PDF, finds the page of every numbered section, writes the table of
contents (sumário, NBR 6027) into a temporary copy of the HTML and prints it again. Page numbers
follow NBR 14724: counted from the title page (the cover is not counted) and printed from the
introduction on, so the displayed number is the physical page minus one.

    python entrega_bloco3/tools/build_abnt.py

Needs Microsoft Edge and pypdfium2 (pip install pypdfium2), used only to read the PDF text.
"""

from __future__ import annotations

import asyncio
import html
import re
import sys
from pathlib import Path

import pypdfium2 as pdfium

sys.path.insert(0, str(Path(__file__).parent))
from cdp_shot import pdf  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "documentacao_tecnica.html"
TMP = HERE / "_documentacao_tecnica_build.html"   # must sit next to the source: images use relative paths
OUT = HERE / "EduGuard_IA_Documentacao_Tecnica_Bloco3.pdf"

HEAD = re.compile(r'<h([12]) id="([^"]+)"[^>]*>(.*?)</h\1>', re.S)


def headings(src: str) -> list[tuple[int, str, str, str]]:
    out = []
    for level, hid, inner in HEAD.findall(src):
        text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        m = re.match(r"(\d+(?:\.\d+)*)\s+(.*)", text)
        num, title = (m.group(1), m.group(2)) if m else ("", text)
        out.append((int(level), num, title, hid))
    return out


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().upper()


def find_pages(pdf_path: Path, heads) -> list[int]:
    doc = pdfium.PdfDocument(str(pdf_path))
    texts = [norm(doc[i].get_textpage().get_text_range()) for i in range(len(doc))]
    toc_page = next(i for i, t in enumerate(texts) if "SUMÁRIO" in t)
    pages, cur = [], toc_page + 1
    for _, num, title, _ in heads:
        key = norm(f"{num} {title}" if num else title)[:40]
        while cur < len(texts) and key not in texts[cur]:
            cur += 1
        if cur == len(texts):
            raise RuntimeError(f"heading not found in PDF: {key}")
        pages.append(cur + 1 - 1)  # physical (1-based) minus the uncounted cover
    return pages


def toc_rows(heads, pages) -> str:
    rows = []
    for (level, num, title, _), pg in zip(heads, pages):
        cls = "t1" if level == 1 else "t2"
        rows.append(f'<tr class="{cls}"><td class="num">{num}</td>'
                    f'<td class="dots">{html.escape(title)}</td><td class="pg">{pg}</td></tr>')
    return "\n".join(rows)


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    heads = headings(src)
    TMP.write_text(src, encoding="utf-8")
    try:
        asyncio.run(pdf(str(TMP), str(OUT), False))
        pages = find_pages(OUT, heads)
        TMP.write_text(src.replace("<!--TOC-->", toc_rows(heads, pages)), encoding="utf-8")
        asyncio.run(pdf(str(TMP), str(OUT), False))
        if find_pages(OUT, heads) != pages:
            raise RuntimeError("page numbers moved after filling the table of contents")
    finally:
        TMP.unlink(missing_ok=True)
    for (level, num, title, _), pg in zip(heads, pages):
        print(f"{'  ' * (level - 1)}{num} {title} .... {pg}")


if __name__ == "__main__":
    main()
