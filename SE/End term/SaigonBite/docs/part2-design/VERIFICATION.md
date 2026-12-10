# Parts 1–2 course-template checkpoint — 6 November 2026

User correction: all three parts belong to one cumulative SE report. This revision extends the retained completed Part 1 DOCX. Cover date **09/11/2026** was explicitly supplied by the user. Historical Part1_Submission and original templates remain unchanged.

## Report checks

- 42 Letter pages; one section; course Calibri styles/theme/numbering/header/footer retained.
- One cover, Intellectual Property, common TOC, List of Figures, Feedback Log, Part 1, Part 2, References and common appendices. No separate TDTU covers/acknowledgement/declaration.
- Part 1 body text retained in sequence; 47 FRs, six NFRs and five assumptions verified against config/part1.json.
- 17 figures: 10 design diagrams plus seven screen captures; all captions, figure-list destinations and headings checked.
- Corrected A4/A5 meanings, decimal intermediate pricing, asynchronous VNPay Pending/callback/idempotency and dashboard filter/data consistency contracts.
- New concise sequence/schema/Strategy/architecture views; source SVGs retained. DOCX uses high-resolution raster diagram embeds; no equations are image assets.
- Existing baseline package parts preserved except document XML, content types, drawing relationships and document title metadata. New media parts are the figures. Original template SHA256 remains 46127f83a17ab4adccae2e58a5de671c11d3251323a0256faba08a5bc46066e3.
- Automated checks verify page dimensions, Calibri text, footer sequence, glyph bounds, headings/bookmarks, table text coverage and all intended requirements. Rendered pages inspected; table fonts retained, repeated headers and no split rows. Caption/diagram text may require PDF zoom; full requirements are also provided as native text tables.

## Presentation checks

10-slide PDF/PPTX, 16:9, three named speakers, ten speaker-note pages. Geometry gate passed after correcting a slide 7 overflow. Requirements count corrected to 47 FR + 6 NFR; figures to 17; precision/security terminology matches the report. Slide 7 now shows the schema diagram. PPTX rendered using bundled LibreOffice; Microsoft PowerPoint testing remains unavailable.

## HTML prototype and native Figma

Executed `node prototype/verify-part2.mjs`: **35 PASS** — 27 viewport/screen combinations at 390/768/1440 px, the 205,000 worked example, Local/Tourist method filtering, invalid-state refusal, COD delivery guard/journey/history and no browser page errors.

Executed `node prototype/build-figma-assets.mjs`: **52 SVG frames**, four staged folders, nine desktop screens + three mobile variants + Tourist payment variant per stage. XML parsing checks passed. These are prepared design assets, not a completed native Figma file or fabricated design/review history. They have no native Auto Layout, component definitions or prototype reactions until the team adds those in Figma.

Native Figma was completed through the connected Education account on 6 November. The file now has four separate stage pages; Sketch/Wireframe/Visual each have 14 concept/screens/viewport examples. Prototype has 86 scenario frames plus three flow initialisers, six starting flows, 1,166 active hotspot nodes and 383 flat if/else actions. Shared variables retain quantity/voucher prices across eligible payment and delivery scenarios. Native read-back found Inter text, no whole-UI image layers, correct brand filters and matching revenue totals (34,850,000 / 12,480,000 VND). The final geometry audit reported no overflow. Representative 390/768/1440 PNGs were inspected. Saved-reaction interpretation passed 634 assertions; the verifier reads the actual current Figma reactions rather than a local mock. Evidence and replay code: [native verification](../../../Figma_Handoff/native-verification/).

Important recovery: this MCP backend retains only two conditional blocks and rejects nested conditionals. Branches now use separate supported if/else actions with immutable selector snapshots; all six price branches were read back before checks passed. Live Present browser clicks/public access remain UNAVAILABLE: Playwright returned HTTP 403/404 and the anonymous embedded browser reported Prototype not found. Verify Share/Present in the owner account before submission. Do not equate the saved-action checks with a successful live browser session.

## Reproduce

```sh
node render/build-part2.mjs
node slides/build-part2-deck.mjs
node slides/export-part2-pptx.mjs
node prototype/build-figma-assets.mjs
node prototype/verify-part2.mjs
uv run --no-project --with pymupdf --with pypdf --with lxml python scripts/verify-part2.py
```

Report details and PNGs: render/.build/part2-course/build-report.json → qa_dir. HTML results: prototype-checks.json. Slide geometry: deck-build.log. The builder uses existing bundled Python/LibreOffice and installed Chromium, with CHROME_BIN override supported.

## Not certified by this checkpoint

Live Figma Present clicks and public access; Microsoft PowerPoint rendering; live rehearsal or presentation; eLearning/Drive upload; instructor acceptance of Core MVC/EF Core; application test counts or live sandbox payments. Existing Part 3 evidence is historical and was not rerun here. This is no course grade or submission receipt.

Historical Part 1 regression was also rerun and passed: report, 14-sheet tracking workbook, five-sheet marking sheet, pitch, independent decimal calculations and source hashes. JavaScript/Python syntax and git diff whitespace checks passed.
