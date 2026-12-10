"""Generate a clean one-page Signed Contribution Statement DOCX + PDF for Part 3 submission."""
from pathlib import Path
import subprocess
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'docs/part3-qa'
OUT_DIR.mkdir(parents=True, exist_ok=True)
DOCX_PATH = OUT_DIR / 'Signed_Contribution_Statement.docx'
PDF_PATH = OUT_DIR / 'Signed_Contribution_Statement.pdf'

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11.0)
sec.top_margin = Inches(0.8)
sec.bottom_margin = Inches(0.8)
sec.left_margin = Inches(0.9)
sec.right_margin = Inches(0.9)

style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

h = doc.add_paragraph()
h.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = h.add_run('CONTRIBUTION STATEMENT — PART 3 SUBMISSION\n')
r.bold = True
r.font.size = Pt(15)
r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
r2 = h.add_run('SaigonBite — Cloud-Kitchen Food Delivery Hub · TeamG4 · Class N06 · Sem01_2627')
r2.font.size = Pt(11)

doc.add_paragraph(
    'We, the undersigned members of TeamG4, declare that the percentages and deliverables below accurately reflect '
    'our individual contributions to Part 3 (Implementation, Automated Testing, Traceability, Change Request Impact Note, '
    'and Product Demo) of the SaigonBite project. Each member is responsible for demonstrating their assigned use case '
    'and answering individual viva questions.'
)

rows = [
    ('Ngô Lâm Tiến', '524H0195', 'UC-D (Orders), UC-C (Vouchers), PricingEngine (BR1–BR12), PaymentStrategyResolver, ZaloPayStrategy CR, PaymentsController (VNPay HMAC), 142 C# & 61 E2E Tests, Final Report & Merged Deck', '34%', ''),
    ('Nguyễn Công Thành', '524H0191', 'UC-A (Menu & Brands), UC-E (Accounts & Auth), EF Core Code-First Schema & Seeding, Soft Delete + OrderLine Snapshots, R1 Revenue Report & Integration Tests', '33%', ''),
    ('Nguyễn Trọng Phú', '524H0179', 'UC-B (Hubs & Capacity), UC-F (Deliveries), OrderStateMachine (BR15–BR16), R2 Hub Utilization Report, Week 5 Change Request Impact Note (ZaloPayStrategy) & State Tests', '33%', ''),
]

tbl = doc.add_table(rows=len(rows) + 1, cols=5)
tbl.style = 'Table Grid'
headers = ['Full Name', 'Student ID', 'Implemented Use Cases & Deliverables', 'Share', 'Signature']
widths = [Inches(1.4), Inches(0.95), Inches(2.9), Inches(0.6), Inches(0.85)]
for j, text in enumerate(headers):
    cell = tbl.cell(0, j)
    cell.width = widths[j]
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(10)

for i, row in enumerate(rows, start=1):
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        cell.width = widths[j]
        p = cell.paragraphs[0]
        run = p.add_run(val)
        run.font.size = Pt(10)

doc.add_paragraph('\nDate: 10 December 2026  |  Advisor: ThS. Phạm Thái Kỳ Trung')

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
