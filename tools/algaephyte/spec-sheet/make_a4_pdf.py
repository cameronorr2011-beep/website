#!/usr/bin/env python3
"""Fit the PDF exported from Canva onto a true A4 page.

Canva exports custom designs at a 96-dpi-equivalent page box: the 1240x1754 px
source becomes a 930 x 1315.5 pt PDF (same A4 ratio, 1.5625x larger than A4).
This script places that page, scaled, on a 595.28 x 841.89 pt A4 page and keeps
the Canva artwork as vector content.

  python3 -m pip install pymupdf
  python3 tools/algaephyte/spec-sheet/make_a4_pdf.py \
      tools/algaephyte/spec-sheet/algaephyte-a01-spec-sheet-canva.pdf \
      assets/algaephyte/algaephyte-a01-spec-sheet.pdf
"""
import sys
from pathlib import Path

import pymupdf as fitz

A4_W, A4_H = 595.2756, 841.8898  # A4 in PostScript points (210 x 297 mm)


def main(src_path: str, dst_path: str) -> None:
    src = fitz.open(src_path)
    if src.page_count != 1:
        raise SystemExit(f"expected a one-page Canva export, got {src.page_count} pages")
    out = fitz.open()
    page = out.new_page(width=A4_W, height=A4_H)
    page.show_pdf_page(page.rect, src, 0)
    out.set_metadata({
        "title": "Algaephyte A-01 — spec sheet (rev A)",
        "author": "Orr Biologicals",
        "subject": "Benchtop culture instrument, revision A design targets. Concept design study, not a built unit.",
        "creator": "Canva design DAHeOjqSMGU, A4 page fit",
        "producer": "PyMuPDF",
    })
    dst = Path(dst_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(str(dst), garbage=4, deflate=True)
    out.close()
    chk = fitz.open(str(dst))
    r = chk[0].rect
    print(f"wrote {dst} | pages={chk.page_count} | {r.width:.2f} x {r.height:.2f} pt | {dst.stat().st_size} bytes")
    chk.close()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
