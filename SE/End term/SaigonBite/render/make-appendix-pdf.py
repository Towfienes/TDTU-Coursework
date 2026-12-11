"""Generate standalone Appendix.pdf (Generative AI Usage Log for Parts 1-3) for Final Submission."""
from pathlib import Path
import subprocess
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'docs/part3-qa'
OUT_DIR.mkdir(parents=True, exist_ok=True)
DOCX_PATH = OUT_DIR / 'Appendix.docx'
PDF_PATH = OUT_DIR / 'Appendix.pdf'

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11.0)
sec.top_margin = Inches(0.75)
sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.75)
sec.right_margin = Inches(0.75)

style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10)

h = doc.add_paragraph()
h.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = h.add_run('APPENDIX: GENERATIVE AI USAGE LOG (PARTS 1–3)\n')
r.bold = True
r.font.size = Pt(14)
r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
r2 = h.add_run('SaigonBite — Cloud-Kitchen Food Delivery Hub · TeamG4 (524H0195, 524H0191, 524H0179) · Class N06 · Sem01_2627')
r2.font.size = Pt(10)

doc.add_paragraph(
    'This standalone appendix records all generative AI assistance used across Parts 1, 2, and 3 in chronological order '
    '(matching Appendix B of TeamG4_SE_Final_Report_SaigonBite.pdf and AI Usage Log in the Team Workbook). '
    'Every generated artifact, rule formula, diagram, code change, and metric was independently inspected and verified against '
    'course specifications and automated test runs by TeamG4.'
)

rows = [
    ('DeepSeek Harness, 23 Oct 2026', 'Part 1 initial BR/FR extraction', 'Extract BR1–BR18, FRs, and initial proposal structure from brief.', 'Retained core FR taxonomy; manually fixed threshold & ownership mismatches.', 'Cross-checked against all 3 course PDFs.'),
    ('OpenAI Codex, 24 Oct 2026', 'Strict Part 1 audit & synchronization', 'Perform lecturer-style audit of Part 1 and fix ambiguities/rounding.', 'Unified FR/NFR/ambiguity register; repaired BR11 rounding counterexample.', 'Verified independent calculations, PDFs, and report builds.'),
    ('OpenAI Codex, 25 Oct 2026', '14-sheet Team Workbook & MarkingSheet setup', 'Populate the official 14-sheet Excel template and 5-sheet MarkingSheet.', 'Kept all formulas, formatting, dropdowns, and blanks in lecturer cells.', 'Recalculated 266 + 48 formulas with zero errors.'),
    ('OpenAI Codex, 6 Nov 2026', 'Part 2 cumulative report extension', 'Extend retained Part 1 report with Part 2 using SE report template.', 'Corrected precision, R1/R2 aggregation, and 6-flow contracts.', 'Verified Word COM PDF bookmarks, TOC/LOF 1-page fit.'),
    ('OpenAI Codex, 6–7 Nov 2026', 'Education native Figma prototype & Part 2 upload set', 'Build 4-stage Figma frames/flows and package Part 2 upload ZIP.', 'Completed 89 frames, 1,166 interactive hotspots, 6 user flows.', 'Ran 634 reaction assertions and inspected exported PNGs.'),
    ('Claude Code Sonnet 5.5, 13 Nov 2026', 'Part 2 TDTU slides & Excel sync', 'Rebuild Design Review slides in TDTU format and sync Part 2 Excel rows.', 'Created 12 monochrome slides with Figma screens; updated T17–T20 & R-08.', 'Rendered all 12 slides via LibreOffice; checked formulas.'),
    ('Claude Code Sonnet 5.5, 14 Nov 2026', 'Part 2 completion & workbook review', 'Update final Part 2 Excel statuses after Figma and rehearsal confirmations.', 'Marked T01–T20 Done cleanly without inventing instructor feedback.', 'Verified cell-by-cell diffs and 266/48 formula integrity.'),
    ('Google Antigravity (Gemini), 28 Nov 2026', 'Part 3 implementation & initial QA', 'Implement ASP.NET Core MVC app, unit tests, Playwright E2E, and Part 3 docs.', 'Built Core/Web/UnitTests/E2E packages and initial Part 3 report/slides.', 'Executed 133 UnitTests and Playwright E2E against localhost:5080.'),
    ('Google Antigravity (Gemini), 10 Dec 2026', 'Bug diagnosis, ZaloPay CR, VNPay callback & Integration tests', 'Apply diagnosing-bugs & karpathy-guidelines; implement ZaloPay CR & full QA.', 'Added ZaloPayStrategy.cs (0 edits to existing gateways), PaymentsController /payments/vnpay-return HMAC check, fixed OrderService.EditAsync (BR14/BR17) & Program.cs SQLite seeding; added 8 IntegrationTests.', 'Ran dotnet test src/SaigonBite.sln (142/142 PASS: 134 Unit + 8 Integration) and Playwright E2E (61/61 PASS).'),
    ('Google Antigravity (Gemini), 10–11 Dec 2026', 'VN Real-Voice Demo Video, Merged Deck & Final Packaging', 'Isolate team lead real microphone recording, record Vietnamese 9-scene UI demo, merge 31 slides, sync all 14 Excel sheets & Rubric.', 'Denoised real voice via RNNoise + vocal EQ and muxed 2m41s (160.8s, -16.3 LUFS) 9-scene Vietnamese demo video; merged 31-slide deck; updated Final Report (53/53 RTM PASS), Self-Assessment Rubric, Contribution Statement, all 14 Excel sheets, and clean ZIP.', 'Verified ffprobe, ebur128 loudness, direct audio playback & extracted PNG keyframes, Word/Excel/PPT COM exports, and clean ZIP build/test.'),
]

headers = ['Tool and Date', 'Purpose', 'Prompt (Summary)', 'What Was Kept / Changed', 'How Verified']
widths = [Inches(1.25), Inches(1.15), Inches(1.45), Inches(1.75), Inches(1.40)]
tbl = doc.add_table(rows=len(rows) + 1, cols=5)
tbl.style = 'Table Grid'

for j, text in enumerate(headers):
    cell = tbl.cell(0, j)
    cell.width = widths[j]
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F3864"/>'))
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

# Repeat table header on new pages + cantSplit rows
tr0 = tbl.rows[0]._tr.get_or_add_trPr()
tr0.append(OxmlElement('w:tblHeader'))

for i, row in enumerate(rows, start=1):
    tbl.rows[i]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        cell.width = widths[j]
        if i % 2 == 0:
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F7FB"/>'))
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(val)
        run.font.size = Pt(8.5)

doc.save(DOCX_PATH)
ps = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
  $d = $word.Documents.Open('{str(DOCX_PATH).replace("'", "''")}', $false, $true)
  $d.ExportAsFixedFormat('{str(PDF_PATH).replace("'", "''")}', 17)
  $d.Close($false)
}} finally {{
  $word.Quit()
}}
"""
subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
print('Saved', PDF_PATH)
