# Algaephyte A-01: spec sheet (rev A)

One A4 page carrying the revision A targets, the hero render and the exploded
view. It is a **design study sheet**: every performance number on it is a
design target, not a measurement.

## Pipeline

1. `spec_sheet.html` — 1240 × 1754 px layout (A4 ratio at 150 dpi), written in
   HTML/CSS. It loads Archivo, Questrial and IBM Plex Mono from Google Fonts
   and uses the two PNG masters in `assets/algaephyte/` (`hero-still.png`,
   `exploded.png`).
2. `render_spec_sheet.cjs` — Playwright script that
   - screenshots the HTML to `algaephyte-a01-spec-sheet-source.png`
     (2480 × 3508 px, A4 at 300 dpi), and
   - writes `fallback-a4.pdf` in this folder from the same HTML (gitignored).
     It never overwrites the published PDF.
3. **Canva** — the 2480 × 3508 PNG is imported as an asset and inserted
   full-bleed into a custom 1240 × 1754 px design:
   - design: `DAHeOlG17ZA` — <https://www.canva.com/design/DAHeOlG17ZA/edit>
   - title: *Algaephyte A-01 — Spec sheet (rev A, 20 Dec 2026)*
   - asset: `MAHeOh4ao68`
   - the design lives in the Orr Biologicals Canva account and holds the page
     as **one full-page image** (no editable text layers). The earlier design
     `DAHeOjqSMGU` (asset `MAHeOkEsBxw`) has the pre-port-map copy and is
     superseded.
4. Canva exports:
   - PDF saved as `algaephyte-a01-spec-sheet-canva.pdf` (930 × 1315.5 pt: same
     A4 ratio, 1.5625× larger than true A4; single embedded image, no text
     layer).
   - PNG (1240 × 1754 px) — used only to check the export; not committed.
5. `make_a4_pdf.py` places the Canva PDF page on a true A4 page
   (595.28 × 841.89 pt) and writes
   `assets/algaephyte/algaephyte-a01-spec-sheet.pdf`, which is the file linked
   from the page.

## Re-running

```bash
# 1) PNG + fallback PDF (needs Playwright with Chromium)
node tools/algaephyte/spec-sheet/render_spec_sheet.cjs

# 2) Import the PNG into Canva (the file must be reachable by HTTPS URL),
#    create a 1240x1754 design with the asset, export PDF and PNG.

# 3) Fit the Canva PDF onto A4
python3 -m pip install pymupdf
python3 tools/algaephyte/spec-sheet/make_a4_pdf.py \
    tools/algaephyte/spec-sheet/algaephyte-a01-spec-sheet-canva.pdf \
    assets/algaephyte/algaephyte-a01-spec-sheet.pdf

# 4) Rebuild the page
python3 tools/site/build_algaephyte.py
```

## Notes

- The sheet fits 1240 × 1754 px exactly; `render_spec_sheet.cjs` prints the
  sheet's scroll and client sizes. Check that `scrollH` equals `clientH` and
  the footer is not cut if you edit the copy. The current copy leaves about
  17 px of slack above the bottom padding.
- Fonts come from Google Fonts at render time. Without network access the
  sheet falls back to Arial/Helvetica and the layout will shift; copy
  `spec_sheet.html` changes only after re-rendering the PNG and re-importing
  it into Canva.
- The 300 dpi PNG is stored in this folder because it is the exact artwork
  placed in the Canva design.
- The copy is kept in sync with `../A01-SPEC.md` by hand; if the port map or
  a target changes, update both files, re-render the PNG, redo the Canva
  design and export, and refit the PDF.
