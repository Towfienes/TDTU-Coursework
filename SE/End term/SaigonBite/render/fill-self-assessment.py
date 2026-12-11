"""Fill SE-Self-Assessment-Rubric.docx cleanly for TeamG4 (SaigonBite Tier 4) with concrete, authentic team evidence."""
from copy import deepcopy
from pathlib import Path
import subprocess
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
SRC_RUBRIC = Path(r'C:\Users\Towfienes\Downloads\SE-Self-Assessment-Rubric.docx')
OUT_DIR = ROOT / 'docs/part3-qa'
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_DOCX = OUT_DIR / 'TeamG4_SE_Self_Assessment_Rubric.docx'
OUT_PDF = OUT_DIR / 'TeamG4_SE_Self_Assessment_Rubric.pdf'

W_NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def set_cell_text(cell, new_text: str):
    """Preserve existing cell font/size while clearing any template highlight and updating text."""
    p = cell.paragraphs[0]
    first_rpr = deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    if first_rpr is not None:
        for hl in list(first_rpr.findall(f'{W_NS}highlight')):
            first_rpr.remove(hl)
    for extra in list(cell.paragraphs)[1:]:
        extra._element.getparent().remove(extra._element)
    p.clear()
    lines = new_text.split('\n')
    for idx, line in enumerate(lines):
        if idx > 0:
            p.add_run().add_break()
        r = p.add_run(line)
        if first_rpr is not None:
            r._r.insert(0, deepcopy(first_rpr))


doc = Document(SRC_RUBRIC)

# Header line P2: keep template identity intact while explicitly tagging TeamG4 SaigonBite
for p in doc.paragraphs:
    if p.text.startswith('Team: '):
        first_rpr = deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
        p.clear()
        r = p.add_run(
            'Team: TeamG4 — SaigonBite (Sem01_2627, Class N06)  |  Chosen Tier: Tier 4 (Max 10.0/10)  |  Assessor: ThS. Phạm Thái Kỳ Trung'
        )
        if first_rpr is not None:
            r._r.insert(0, deepcopy(first_rpr))

# Table 0: Team Members & Self-Assessed Total Score (X + Y + Z = 100%)
t0 = doc.tables[0]
members = [
    ('524H0195', 'Ngô Lâm Tiến (Team Lead — UC-D, UC-C, Pricing, Payments & QA)', '34%', '100 / 100%'),
    ('524H0191', 'Nguyễn Công Thành (UC-A, UC-E, Schema/Snapshots & R1 Revenue)', '33%', '100 / 100%'),
    ('524H0179', 'Nguyễn Trọng Phú (UC-B, UC-F, State Machine, R2 & Week 5 CR)', '33%', '100 / 100%'),
]
for idx, (sid, name, share, total) in enumerate(members, start=1):
    set_cell_text(t0.cell(idx, 0), sid)
    set_cell_text(t0.cell(idx, 1), name)
    set_cell_text(t0.cell(idx, 2), share)
    set_cell_text(t0.cell(idx, 3), total)

# Table 1: Part 1 (20%) — fill Self (col 2) & Notes (col 4); leave Earned (col 3) blank for instructor
t1_entries = {
    2: ('1%', 'Cover page (§Cover) states SaigonBite, Sem01_2627, TeamG4, all 3 student IDs (524H0195, 524H0191, 524H0179), Tier 4 (ceiling 10.0/10), advisor, and final date 10/12/2026.'),
    3: ('2%', '§1.1–1.2 define HCMC cloud-kitchen problem, 7-week Scrum cadence, daily syncs, and 5 closed ambiguities A1–A5 synced across Report & Workbook (Plan & Risks: Weeks 1–7 Done).'),
    4: ('4%', 'Every member owns full-CRUD use cases: Tiến (UC-D Orders + UC-C Vouchers), Thành (UC-A Menu/Brands + UC-E Accounts), Phú (UC-B Hubs + UC-F Deliveries) (§1.1, Signed_Contribution_Statement.pdf).'),
    5: ('4%', '47 numbered "The system shall..." FRs (§1.3) plus 53-row Excel Requirements & RTM mapping every UC to BR1–BR18 and required reports R1 Revenue (Thành) & R2 Hub Utilisation (Phú).'),
    6: ('4%', '6 measurable NFRs (§1.4): NFR1 <=1.5s pricing (measured 0.0006 ms), NFR2 IPaymentStrategy + HMAC, NFR3 responsive EN/VI, NFR4 RBAC 403, NFR5 append-only audit history, NFR6 state + snapshot freeze.'),
    8: ('5%', 'All 3 members presented Part 1 pitch (Merged Slides 2–7, 5–7 min): each member stated client problem, Tier 4 rationale, and claimed individual CRUD use-case ownership.'),
    9: ('20%', 'Part 1 complete: 15% Proposal/Requirements Doc + 5% Pitch = 20%.'),
}
for r_idx, (self_val, note) in t1_entries.items():
    set_cell_text(doc.tables[1].cell(r_idx, 2), self_val)
    set_cell_text(doc.tables[1].cell(r_idx, 4), note)

# Table 2: Part 2 (25%)
t2_entries = {
    2: ('4%', '§2.1–2.2 deliver overall Use Case boundary diagram (Customer -> Local / Foreign Tourist generalization) and complete UC specs (actors, pre/postconditions, main & alt flows with FR/BR citations) for UC-A..F.'),
    3: ('3%', '§2.3–2.4 deliver per-member Sequence/Activity swimlanes (Order flow, Menu/Soft-delete flow, Hub capacity & delivery flow) plus the 8-state OrderStateMachine diagram matching Spec §2C.'),
    4: ('4%', '§2.4–2.5 present CRC cards, formal UML Class Diagram highlighting IPaymentStrategy polymorphism, and normalized EF Core schema/ERD isolating immutable OrderLine snapshots & OrderStatusHistory.'),
    5: ('4%', '§2.5 justifies strict 3-tier MVC (.Core/.Web/.UnitTests/.IntegrationTests), SOLID Open-Closed adherence for payments, high cohesion in pure PricingEngine (0 DB/HTTP deps), and low coupling in thin controllers.'),
    6: ('5%', 'Interactive Education Figma prototype (https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=11-615): 4 stage pages, 89 frames, 1,166 hotspots, 6 flows + Bootstrap 5 responsive UI (§2.6).'),
    8: ('5%', '12-slide TDTU Design Review deck (Merged Slides 8–20, 7–10 min): all 3 members walked through CRC cards, DB schema, BR10 9-step order calculation, and live exported Figma screens.'),
    9: ('25%', 'Part 2 complete: 20% Design & Figma Prototype + 5% Design Review = 25%.'),
}
for r_idx, (self_val, note) in t2_entries.items():
    set_cell_text(doc.tables[2].cell(r_idx, 2), self_val)
    set_cell_text(doc.tables[2].cell(r_idx, 4), note)

# Table 3: Part 3 (35%)
t3_entries = {
    2: ('4%', 'Repo https://github.com/Towfienes/TDTU-Coursework/tree/main/SE/End%20term/SaigonBite (tagged release v1.0.0) + clean SaigonBite_SourceCode_v1.0.0.zip (155 files, standalone dotnet test 142/142); Workbook Contribution log Weeks 3–7.'),
    3: ('8%', 'Strict .NET 8 ASP.NET Core MVC 3-tier: full CRUD for Tiến (Orders/Vouchers), Thành (Brands/Menu soft-delete + Accounts), Phú (Hubs/Deliveries); Bootstrap 5 responsive & VI/EN .resx localization.'),
    4: ('4%', '§3.2 explains consolidating 6 Part 2 service names into 4 real services (dropping pass-through wrappers); §3.3 proves Week 5 ZaloPay CR adds ZaloPayStrategy.cs with 0 edits to the 5 existing concrete gateways.'),
    5: ('5%', '142 automated C# tests (134 Unit + 8 SQLite Integration) + 61 Playwright E2E assertions pass with 0 failures; Test Cases sheet (42 mapped rows) & unit-test-passed.png archived in §3.4.'),
    6: ('5%', 'Note: SaigonBite applies BR7 10% Quiet Kitchen discount + BR9 voucher (template mentions 15% from prior term). We implemented 83 EP/BVA cases (74 BVA + 9 EP, >=20 required) across BR1–BR14 + 6 illegal transition tests.'),
    7: ('4%', 'Complete 53-requirement RTM (47 FR + 6 NFR) in §3.5, Appendix C, and Excel RTM sheet: 53/53 PASS, 0 PARTIAL, 0 FAIL linking code components & executed test IDs.'),
    8: ('Met', 'Tier 4 complete: (a) VNPay HMAC-SHA512 request + /payments/vnpay-return signature/amount/idempotency verification (live env vars + deterministic local fallback), (b) interactive Chart.js Admin Dashboard (§3.4 Fig 3.4.3), (c) 142 C# + 61 E2E tests. Permanent evidence via Docker/SQLite local runbook, tagged repo & 2m41s Vietnamese real-voice demo video per Spec §4 p.8.'),
    10: ('5%', 'Merged 31-slide Final Deck (Slides 21–31) structures 12-min live walkthrough: Thành demos UC-A/Soft-Delete/R1, Phú demos UC-B/UC-F/R2/CR Note, Tiến demos UC-D/UC-C/ZaloPay/QA; individual Q&A ready.'),
    11: ('35%', 'Part 3 complete: 30% Implementation/CR/QA + 5% Live Demo = 35% (all Tier 4 gates satisfied).'),
}
for r_idx, (self_val, note) in t3_entries.items():
    set_cell_text(doc.tables[3].cell(r_idx, 2), self_val)
    set_cell_text(doc.tables[3].cell(r_idx, 4), note)

# Table 4: Final Submission (20%)
t4_entries = {
    2: ('2%', 'TeamG4_SE_Final_Report_SaigonBite.pdf (56 pages) integrates Cover, IP, TOC, 1-page List of Figures (22 figures), Feedback Log, Parts 1–3, References, and Appendices A–C with 45 working PDF bookmarks.'),
    3: ('4%', 'Feedback Log (§Feedback Log & Excel) traces concrete fixes from reviews: BR11 single rounding step, A1/A2 closure, 6->4 service simplification, OrderService.EditAsync (BR14/17), SQLite seeding fix, and ZaloPay CR.'),
    4: ('4%', '§3.6 Lessons Learnt provides distinct individual reflections from Tiến (PricingEngine rounding & EditAsync/HMAC edge cases), Thành (Soft-delete OrderLine snapshots & R1), and Phú (BR8 Placed exclusion & Open-Closed ZaloPay CR).'),
    6: ('10%', 'SaigonBite_Demo.mp4 (2m41s / 160.8s, 1440x900 H.264 + 48 kHz AAC at -16.3 LUFS, 9 Vietnamese scenes narrated with RNNoise-cleaned real voice by Team Lead Ngô Lâm Tiến for TeamG4) demonstrates EN->VI toggle, Hubs/BR7/BR8, Admin CRUD/Soft-delete, Local + ZaloPay CR, Edit Placed, Deliveries, Tourist checkout, R1/R2 + Chart.js, live BR5 rain toggle & 142/142 QA.'),
    7: ('20%', 'Final Submission complete: 10% Consolidated Report + 10% Narrated Video Demo = 20%.'),
}
for r_idx, (self_val, note) in t4_entries.items():
    set_cell_text(doc.tables[4].cell(r_idx, 2), self_val)
    set_cell_text(doc.tables[4].cell(r_idx, 4), note)

# Table 5: Bonus (Tier 1B, 2, 3 only -> N/A for Tier 4)
set_cell_text(doc.tables[5].cell(1, 2), '0% (Tier 4)')
set_cell_text(doc.tables[5].cell(1, 4), 'Tier 4 already caps at 10.0/10; bonus applies to Tiers 1B–3 only.')

# Table 7: Self-Assessment Final Grade Calculation (keep Instructor column untouched!)
t7_c0 = doc.tables[7].cell(1, 0)
t7_p0 = t7_c0.paragraphs[0]
first_rpr7 = deepcopy(t7_p0.runs[0]._r.rPr) if t7_p0.runs and t7_p0.runs[0]._r.rPr is not None else None
if len(t7_c0.paragraphs) >= 2:
    t7_p0.clear()
    r0 = t7_p0.add_run('Raw Score (Sum of all Parts): 100 / 100%')
    if first_rpr7 is not None:
        r0._r.insert(0, deepcopy(first_rpr7))
    t7_p1 = t7_c0.paragraphs[1]
    t7_p1.clear()
    r1 = t7_p1.add_run('Apply Tier Cap (Tier 4 Max 10.0): 10.0 / 10.0')
    if first_rpr7 is not None:
        r1._r.insert(0, deepcopy(first_rpr7))
else:
    set_cell_text(t7_c0, '1. Raw Score (Sum of all Parts): 100 / 100%\n2. Apply Tier Cap (Tier 4 Max 10.0): 10.0 / 10.0')

doc.save(OUT_DOCX)
ps = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
  $d = $word.Documents.Open('{str(OUT_DOCX).replace("'", "''")}', $false, $true)
  $d.ExportAsFixedFormat('{str(OUT_PDF).replace("'", "''")}', 17)
  $d.Close($false)
}} finally {{
  $word.Quit()
}}
"""
subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
print('Saved', OUT_DOCX, 'and', OUT_PDF)
