"""Append Part 3 to the retained Parts 1-2 DOCX and export PDF via Microsoft Word."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, json, re, subprocess, sys, time
from lxml import etree as E
from docx import Document
from docx.shared import Inches
from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/part2-design/TeamG4_SE_Final_Report_SaigonBite.docx'
REF = ROOT.parent / 'SE_Sem01_2627_Report_Template.docx'
OUT = ROOT / 'docs/part3-qa'
TMP = ROOT / 'render/.build/part3-course'
TEAM = json.loads((ROOT / 'config/team.json').read_text(encoding='utf-8'))
PART1_CFG = json.loads((ROOT / 'config/part1.json').read_text(encoding='utf-8'))
NAME = TEAM['project']['team_id'] + '_SE_Final_Report_SaigonBite'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
q = lambda n: '{' + W + '}' + n
text = lambda e: ''.join(t.text or '' for t in e.iter(q('t')))

TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

with ZipFile(BASE) as z:
    original = {n: z.read(n) for n in z.namelist()}
with ZipFile(REF) as z:
    template = E.fromstring(z.read('word/document.xml')).find('w:body', NS)

reference_hash = hashlib.sha256(REF.read_bytes()).hexdigest()
doc = Document(BASE)
body = doc._element.body

# Preserve References (until Appendix) after Part 3; Appendices A-C will be rebuilt cleanly with Final data
start = next(i for i, e in enumerate(body) if e.tag == q('p') and text(e) == 'References')
app_start = next(i for i, e in enumerate(body) if e.tag == q('p') and text(e) == 'Appendix')
refs_tail = [deepcopy(e) for e in list(body)[start:app_start]]
for e in list(body)[start:-1]:
    body.remove(e)

# Update Title Page metadata for Final Submission (Parts 1-3)
for t in body.iter(q('t')):
    if t.text == 'v1.1 — Parts 1–2':
        t.text = 'v1.3 — Final Submission'
    elif t.text == '09/11/2026':
        t.text = '10/12/2026'
    elif t.text and 'Implementation and execution evidence remain Part 3 deliverables.' in t.text:
        t.text = t.text.replace(
            'Implementation and execution evidence remain Part 3 deliverables.',
            'Part 3 delivers the ASP.NET Core MVC implementation, the Week 5 ZaloPay Change Request via Strategy pattern, VNPay HMAC-SHA512 callback trust, 142 automated C# tests (134 unit + 8 integration), 61 Playwright end-to-end checks, 53/53 verified requirements traceability, and a narrated product demo.',
        )

toc = body.find('w:sdt', NS)
toc_content = toc.find('w:sdtContent', NS)
list_heading = next(e for e in body if e.tag == q('p') and text(e) == 'List of Figures')
feedback_heading = next(e for e in body if e.tag == q('p') and text(e) == 'Feedback Log')

# Clear existing List of Figures entries so we rebuild all 17 (Part 2) + new Part 3 figures cleanly
idx_lh = list(body).index(list_heading)
idx_fh = list(body).index(feedback_heading)
for e in list(body)[idx_lh + 1:idx_fh]:
    body.remove(e)


def clear(p):
    for e in list(p):
        if e.tag != q('pPr'):
            p.remove(e)


def rich(p, value):
    existing = p.find('w:r/w:rPr', NS)
    props = deepcopy(existing) if existing is not None else E.Element(q('rPr'))
    clear(p)
    for token in re.split(r'(\*\*[^*]+\*\*|`[^`]+`|(?<!\*)\*[^*]+\*(?!\*))', value):
        if not token:
            continue
        r = E.SubElement(p, q('r'))
        pr = deepcopy(props)
        r.append(pr)
        if token.startswith('**') and token.endswith('**'):
            E.SubElement(pr, q('b'))
            token = token[2:-2]
        elif token.startswith('*') and token.endswith('*'):
            E.SubElement(pr, q('i'))
            token = token[1:-1]
        elif token.startswith('`') and token.endswith('`'):
            token = token[1:-1]
        token = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1 (\2)', token)
        for i, line in enumerate(token.split('\n')):
            if i:
                E.SubElement(r, q('br'))
            node = E.SubElement(r, q('t'))
            node.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            node.text = line
    return p


def paragraph(value, prototype=26):
    e = deepcopy(template[prototype])
    rich(e, value)
    body.insert(len(body) - 1, e)
    return e


def heading(value, level, page_break=False):
    e = paragraph(value, {1: 59, 2: 60, 3: 65}[level])
    if level == 1 or page_break:
        ppr = e.find(q('pPr'))
        if ppr.find(q('pageBreakBefore')) is None:
            E.SubElement(ppr, q('pageBreakBefore'))
    return e


def build_table(headers, rows, widths=None):
    t = deepcopy(template[84])
    tbl_pr = t.find(q('tblPr'))
    if tbl_pr is not None:
        layout = tbl_pr.find(q('tblLayout'))
        if layout is None:
            layout = E.SubElement(tbl_pr, q('tblLayout'))
        layout.set(q('type'), 'fixed')
    originals = t.findall(q('tr'))
    for r in originals:
        t.remove(r)
    n = len(headers)
    if widths is None:
        if n == 2:
            widths = [2300, 7060]
        elif n == 3:
            widths = [1900, 4660, 2800]
        elif n == 4:
            widths = [1700, 2400, 2660, 2600]
        elif n == 5:
            widths = [1400, 1800, 2200, 2260, 1700]
        elif n == 6:
            widths = [800, 1600, 1800, 1800, 1800, 1560]
        elif n == 7:
            widths = [720, 1550, 1450, 1550, 1550, 740, 1800]
        else:
            widths = [9360 // n] * n
            widths[-1] += 9360 - sum(widths)
    grid = t.find(q('tblGrid'))
    for e in list(grid):
        grid.remove(e)
    for width in widths:
        E.SubElement(grid, q('gridCol'), {q('w'): str(width)})
    for i, values in enumerate([headers] + rows):
        row = deepcopy(originals[0] if i == 0 else originals[1])
        cells = row.findall(q('tc'))
        for cell in cells:
            row.remove(cell)
        trpr = row.find(q('trPr'))
        if trpr is None:
            trpr = E.SubElement(row, q('trPr'))
        if trpr.find(q('cantSplit')) is None:
            E.SubElement(trpr, q('cantSplit'))
        if i == 0 and trpr.find(q('tblHeader')) is None:
            E.SubElement(trpr, q('tblHeader'))
        for j, value in enumerate(values):
            cell = deepcopy(cells[min(j, len(cells) - 1)])
            p = cell.find(q('p'))
            for el in list(cell):
                if el.tag != q('tcPr') and el is not p:
                    cell.remove(el)
            cell.find('w:tcPr/w:tcW', NS).set(q('w'), str(widths[j]))
            rich(p, str(value))
            for spacing in cell.findall('.//w:pPr/w:spacing', NS):
                spacing.set(q('after'), '20')
            row.append(cell)
        t.append(row)
    return t


def add_table(headers, rows, widths=None):
    body.insert(len(body) - 1, build_table(headers, rows, widths))


# Replace stale Feedback Log table right after Feedback Log heading
idx_fb = list(body).index(feedback_heading)
if idx_fb + 1 < len(body) and body[idx_fb + 1].tag == q('tbl'):
    body.remove(body[idx_fb + 1])
fb_table = build_table(
    ['Source', 'Feedback received', 'What we changed and where', 'Done'],
    [
        ['Presentation 1 & Audit (24 Oct 2026)', 'Clarify BR11 single rounding step, close A1/A2 ambiguities, and enforce strict TDTU report/slide formatting.', 'Verified 205,000 VND worked example & boundary tests, implemented A1/A2 contracts in OrderService, and adopted course DOCX/TDTU slide formats.', 'Done'],
        ['Part 2 Design Review (13 Nov 2026)', 'Demonstrate end-to-end Figma interactive flows, state R1/R2 exclusion rules, and justify service count.', 'Wired 89 Figma prototype frames across 6 user flows, enforced Cancelled/Failed exclusion in ReportService (§3.1/§3.2), and documented 6->4 consolidation (§3.2).', 'Done'],
        ['Part 3 Pre-Submission QA & CR (10 Dec 2026)', 'Prove Week 5 payment extensibility in live code (ZaloPay), verify VNPay HMAC callback, guard EditAsync BR14/BR17, and ensure seeded standalone boot.', 'Added ZaloPayStrategy.cs with 0 existing strategy edits (§3.3), added /payments/vnpay-return HMAC check, fixed OrderService.EditAsync & Program.cs seeding, passed 142 C# + 61 E2E checks (§3.4).', 'Done'],
    ],
    widths=[1800, 2700, 4060, 800],
)
body.insert(idx_fb + 1, fb_table)


def add_figure(caption, img_rel):
    asset = ROOT / img_rel
    assert asset.exists(), asset
    with Image.open(asset) as im:
        w, h = im.size
    width = min(6.3, 6.8 * w / h)
    p = doc.add_paragraph()
    p.alignment = 1
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(asset), width=Inches(width))
    # Move paragraph from end of body to just before sectPr
    p_el = p._p
    body.remove(p_el)
    body.insert(len(body) - 1, p_el)
    cap = paragraph(caption, 26)
    pr = cap.find(q('pPr'))
    jc = pr.find(q('jc'))
    if jc is None:
        jc = E.SubElement(pr, q('jc'))
    jc.set(q('val'), 'center')
    for r in cap.findall(q('r')):
        E.SubElement(r.find(q('rPr')), q('sz'), {q('val'): '19'})


# ==================== PART 3 CONTENT ====================
heading('Part 3: Implementation, Testing & Product Demo (30 marks)', 1, page_break=True)
paragraph(
    'This part reports the implemented SaigonBite system, its alignment and justified simplifications relative to the Part 2 design, the one-page Change Request Impact Note, automated and end-to-end QA evidence, the complete Requirements Traceability Matrix, and deployment details.'
)

# 3.1
heading('3.1 Implementation Overview & Use Case Ownership', 2)
paragraph(
    'SaigonBite is implemented on the Tier 4 stack proposed in Part 1: ASP.NET Core MVC (.NET 8) with Entity Framework Core 8 Code-First, Bootstrap 5, Chart.js, EN/VI localisation resources, a pure domain pricing engine, a business-layer order state machine, and a Strategy-based payment module with VNPay sandbox support.'
)
add_table(
    ['Layer', 'Implementation', 'Location'],
    [
        ['Presentation', 'ASP.NET Core MVC, Razor views, Bootstrap 5, Chart.js, EN/VI .resx', '`src/SaigonBite.Web/Views`, `Resources`'],
        ['Application', 'Thin controllers per use case; services for cart, orders, reports, hub load, settings', '`src/SaigonBite.Web/Controllers`, `Services`'],
        ['Domain', 'Pure `PricingEngine` (BR1–BR12), `OrderStateMachine` (BR15–BR16), `IPaymentStrategy`', '`src/SaigonBite.Core`'],
        ['Data', 'EF Core 8 Code-First, SQL Server (Docker), SQLite fallback for local demo/tests', '`src/SaigonBite.Web/Data`'],
        ['Payments', '6 strategies (`MoMo`, `VNPay`, `ZaloPay` CR, `ApplePay`, `PayPal`, `COD`) + `PaymentStrategyResolver` + `PaymentsController` (`/payments/vnpay-return`)', '`src/SaigonBite.Core/Payments`, `Controllers/PaymentsController.cs`'],
    ],
    widths=[1400, 5060, 2900],
)
paragraph('Table 3.1.1 summarises the individual use-case ownership carried from Part 1 and Part 2 into implementation, testing, and live demonstration.')
add_table(
    ['Member', 'Student ID', 'Primary Use Case', 'Supporting Scope & Reports'],
    [
        ['Ngô Lâm Tiến (34%)', '524H0195', 'UC-D: Place and Manage Orders (`OrdersController`, `OrderService`, `CartService`, `PaymentsController`)', 'UC-C: Vouchers; `PricingEngine` (BR1–BR12); Payment Strategy, ZaloPay CR & VNPay HMAC; 142 C# & 61 E2E tests'],
        ['Nguyễn Công Thành (33%)', '524H0191', 'UC-A: Manage Menu & Brands (`BrandsController`, `MenuItem` soft delete)', 'UC-E: User Accounts (`AccountController`, `AccountService`); EF Core schema/seeding; R1 Revenue Report & integration tests'],
        ['Nguyễn Trọng Phú (33%)', '524H0179', 'UC-B: Manage Hubs & Capacity (`HubsController`, `HubLoadService`)', 'UC-F: Deliveries (`DeliveriesController`); `OrderStateMachine`; R2 Hub Utilization; Change Request Impact Note'],
    ],
    widths=[1650, 1150, 3200, 3360],
)

# 3.2
heading('3.2 Detailed Design & Justification (Part 2 vs Delivered Code)', 2)
paragraph(
    'The three-tier architectural boundary, pure pricing calculation (`PricingEngine.Calculate`), business-layer state enforcement (`OrderStateMachine`), and `IPaymentStrategy` contract all survived unchanged from Part 2. Six service names from Part 2 were consolidated into four services to eliminate pass-through layers without behaviour:'
)
add_table(
    ['Part 2 Design Name', 'Delivered As', 'Justification for Change'],
    [
        ['`MenuItemService`', '`BrandsController` + `MenuItem` entity', 'Availability toggle and catalogue CRUD had no multi-entity business rule beyond validation, so a separate service would be a thin pass-through.'],
        ['`HubLoadCalculator`', '`Services/HubLoadService.cs`', 'Renamed for consistency with the Services layer; serves as the single source of truth for both BR8 order admission and R2 utilisation.'],
        ['`OrderAdmissionService`', '`HubLoadService` + `OrderService`', 'Admission consists of two distinct rules (coverage BR2 and load BR8); keeping them in `PricingEngine`/`HubLoadService` avoided a redundant wrapper.'],
        ['`VoucherService`', '`PricingEngine` + `OrdersController`', 'Voucher lookup is a DB query while discount calculation (BR9) is pure arithmetic; splitting them keeps BR9 unit-testable without a database.'],
        ['`DeliveryService`', '`DeliveriesController` + `OrderService`', 'Delivery progression and cash confirmation are state-machine transitions (`OrderStateMachine`), so centralising them in `OrderService` prevents split transition logic.'],
        ['`PaymentService`', '`Services/Payments` + `PaymentRecord`', '`PaymentStrategyResolver` already dispatches by `PaymentMethod`; adding a second service dispatcher would duplicate routing.'],
    ],
    widths=[1900, 2400, 5060],
)

# 3.3 Dedicated 1-page Change Request Impact Note
heading('3.3 Change Request Impact Note (One Page)', 2, page_break=True)
paragraph(
    '**Prepared by:** Nguyễn Trọng Phú (524H0179) and TeamG4  |  **Module affected:** UC-D Payment Strategy (`SaigonBite.Core/Payments`) & `PricingEngine`  |  **Status:** Implemented & Verified'
)
paragraph(
    '**1. Change Request Scenario:** Admit a new payment method (`ZaloPay` for Local Customers under BR13) — and isolate any numeric pricing threshold tweak under BR1–BR12 — without disrupting existing payment flows.'
)
paragraph(
    '**2. Why the Impact Is Strictly Local:** Payments dispatch via `IPaymentStrategy` (`Key`, `IsAvailableFor(CustomerType)`, and `ChargeAsync`). `OrderService` depends solely on `PaymentStrategyResolver` and never branches on gateway names. Adding `ZaloPay` in the delivered codebase required **one new strategy class plus one enum/registration line** — **zero edits to any of the five existing concrete payment classes**.'
)
add_table(
    ['Artifact / Class', 'Action Taken in Repo', 'Existing Class Edited?', 'Verification / Evidence'],
    [
        ['`src/SaigonBite.Core/Payments/\nZaloPayStrategy.cs`', 'Added (`OnlineGatewayStrategy`, `IsAvailableFor(Local)`)', 'No (new class)', 'Unit matrix + Local E2E checkout'],
        ['`src/SaigonBite.Core/Payments/\nPaymentMethod.cs`', 'Modified (+1 enum member `ZaloPay = 5`)', 'Enum only (not a strategy)', 'Builds with 0 warnings'],
        ['`src/SaigonBite.Core/Payments/\nPaymentStrategyResolver.cs`', 'Modified (+1 line in `CreateDefault`; Web DI auto-discovers)', 'No', 'Unit + Web Integration + E2E'],
        ['`tests/SaigonBite.UnitTests/\nPaymentStrategyTests.cs`', 'Modified (+`BR13_Local_includes_\nZaloPay_after_change_request`)', 'No', '142/142 C# + 61/61 E2E pass'],
        ['`MomoStrategy`, `VnPayStrategy`, `ApplePayStrategy`, `PayPalStrategy`, `CodStrategy`', 'Unchanged', '**No (0 files modified)**', 'Verified unchanged by diff'],
    ],
    widths=[2800, 2600, 1700, 2260],
)
paragraph(
    '**3. Alternate Pricing Rule Change:** Because `PricingEngine.Calculate(PriceContext)` is a pure function with zero I/O or EF dependencies, any threshold change (e.g., quiet-kitchen or rush surcharge) touches only `PricingEngine.cs` and `Pricing*Tests.cs`, leaving controllers, Razor views, and database migrations untouched.'
)
paragraph(
    '**4. Post-Change Verification Gate Executed:** `dotnet test src/SaigonBite.sln --no-build` (**142/142 passed**: 134 unit + 8 integration) and Playwright `node tests/SaigonBite.E2ETests/tourist.mjs` / `journey.mjs` confirm Local sees `MoMo, VNPay, ZaloPay, CashOnDelivery` while Tourist sees only `ApplePay, PayPal, CashOnDelivery`.'
)

# 3.4 QA and Testing Report (starts on a new page so 3.3 stays cleanly 1 page)
heading('3.4 QA and Testing Report', 2, page_break=True)
paragraph(
    'Automated verification was executed from a clean `.NET 8` build (`0 warnings, 0 errors`) using xUnit (`tests/SaigonBite.UnitTests` + `tests/SaigonBite.IntegrationTests`) and Playwright (`tests/SaigonBite.E2ETests`).'
)
add_table(
    ['QA Metric', 'Measured Result', 'Course Requirement'],
    [
        ['Total automated C# tests (`dotnet test src/SaigonBite.sln`)', '**142 passed, 0 failed, 0 skipped** (134 UnitTests + 8 IntegrationTests)', 'Automated suite (Tier 4)'],
        ['EP + BVA cases covering BR1–BR12 & BR14', '**83 cases** (74 BVA + 9 EP)', 'At least 20 cases'],
        ['Invalid order-state transition tests (BR15/BR16)', '**6 illegal-transition cases** (+ 23 legal transition tests)', 'At least 5 invalid transitions'],
        ['Payment Strategy, ZaloPay CR & VNPay HMAC callback', '**22 cases** (BR13 matrix, BR14 COD ceiling, HMAC-SHA512 + amount + idempotency)', 'Strategy + sandbox callback'],
        ['NFR1 Pricing performance (30-line order)', '**0.0006 ms** mean per calculation (50 JIT warm-up + 1,000 timed runs)', '<= 1,500 ms'],
        ['Playwright E2E checks (public, responsive, journey, lifecycle, CRUD, tourist)', '**61/61 checks** across 5 scripts (390/768/1440 px, VI/EN toggle, 403 RBAC, ZaloPay)', 'End-to-end verification'],
    ],
    widths=[3500, 3460, 2400],
)
add_figure('Figure 3.4.1: Verified xUnit execution output showing 142 passed, 0 failed automated C# tests (134 unit + 8 integration)', 'docs/part3-qa/screenshots/unit-test-passed.png')

paragraph('**Test Plan Table (Representative Matrix):** Table 3.4.2 presents key test cases with inputs, expected results, actual results, verdicts, and linked FR/BR IDs. All 142 automated C# cases (TC-001..TC-142) and 61 E2E assertions are recorded in `docs/part3-qa/test-plan.md` and `TeamG4_SE_Team_Workbook_SaigonBite.xlsx`.')
add_table(
    ['Test ID', 'Description', 'Input Data', 'Expected Result', 'Actual Result', 'Verdict', 'FR & BR'],
    [
        ['TC-001', 'Illegal transition Placed -> Preparing', 'Order=Placed, Actor=Kitchen', 'Rejected by `OrderStateMachine`', 'Rejected (false)', 'Pass', 'FR-F2, BR15'],
        ['TC-002', 'Illegal transition Placed -> Delivered', 'Order=Placed, Actor=Shipper', 'Rejected by `OrderStateMachine`', 'Rejected (false)', 'Pass', 'FR-F2, BR15'],
        ['TC-003', 'Illegal transition Placed -> OutForDelivery', 'Order=Placed, Actor=Shipper', 'Rejected by `OrderStateMachine`', 'Rejected (false)', 'Pass', 'FR-F2, BR15'],
        ['TC-004', 'Illegal self-transition Placed -> Placed', 'Order=Placed, Actor=Customer', 'Rejected by `OrderStateMachine`', 'Rejected (false)', 'Pass', 'FR-F2, BR15'],
        ['TC-016', 'Undefined OrderStatus value rejected', 'Status=(OrderStatus)999', 'Rejected by `OrderStateMachine`', 'Rejected (false)', 'Pass', 'FR-F2, BR15'],
        ['TC-025', 'Kitchen reject Placed without reason', 'From=Placed, To=Cancelled, Reason=""', 'Rejected; reason required', 'Rejected (false)', 'Pass', 'FR-D13, BR16'],
        ['TC-030', 'Local customer payment methods incl. ZaloPay CR', 'CustomerType=Local', 'MoMo, VNPay, ZaloPay, COD only', 'MoMo, VNPay, ZaloPay, COD', 'Pass', 'FR-P1, BR13'],
        ['TC-031', 'Tourist customer payment methods', 'CustomerType=Tourist', 'ApplePay, PayPal, COD only', 'ApplePay, PayPal, COD', 'Pass', 'FR-P1, BR13'],
        ['TC-040', 'COD ceiling upper boundary (allowed)', 'Total=1,000,000 VND', 'COD allowed', 'Allowed (true)', 'Pass', 'FR-P2, BR14'],
        ['TC-041', 'COD ceiling exceeded (refused)', 'Total=1,001,000 VND', 'COD refused', 'Refused (false)', 'Pass', 'FR-P2, BR14'],
        ['TC-047', 'VNPay URL sorted & HMAC-SHA512 signed', 'OrderRef + Amount + ReturnUrl', 'Valid `vnp_SecureHash`', 'Hash verified', 'Pass', 'FR-P3, NFR2'],
        ['TC-055', 'BR1 minimum subtotal below boundary', 'Subtotal=49,999 VND', 'Order refused (BR1)', 'Refused', 'Pass', 'FR-D2, BR1'],
        ['TC-056', 'BR1 minimum subtotal at boundary', 'Subtotal=50,000 VND', 'Order accepted', 'Accepted', 'Pass', 'FR-D2, BR1'],
        ['TC-060', 'BR2 coverage distance boundary', 'd=8.00 km vs d=8.01 km', '8.00 accept; 8.01 refuse', '8.00 ok; 8.01 refuse', 'Pass', 'FR-D3, BR2'],
        ['TC-070', 'BR3 delivery fee tier step', 'd=2.00 km vs d=2.01 km', '15,000 vs 20,000 VND', '15,000 / 20,000', 'Pass', 'FR-D4, BR3'],
        ['TC-082', 'BR4 rush window boundary', '11:30 rush; 13:00 not rush', '+10,000 vs 0 VND', '+10,000 / 0', 'Pass', 'FR-D5, BR4'],
        ['TC-090', 'BR6 free delivery waiver + rain', 'S=300,000, Rain=true', 'Delivery=0, Rain=10,000', '0 + 10,000', 'Pass', 'FR-D7, BR6'],
        ['TC-095', 'BR7 Quiet Kitchen load boundary', 'Load=29.9% vs 30.0%', '10% off vs 0% off', '10% / 0%', 'Pass', 'FR-D8, BR7'],
        ['TC-100', 'BR8 hub overload admission guard', 'Load=89.9% vs 90.0%', 'Accept vs Refuse', 'Accept / Refuse', 'Pass', 'FR-B5, BR8'],
        ['TC-115', 'BR10 worked example end-to-end', 'S=200k, d=3.2km, 20% load, 10% cap 30k', 'Total=205,000 VND', '205,000 VND', 'Pass', 'FR-D10, BR10'],
        ['TC-122', 'BR11 single final half-up rounding', 'Raw=64,499 vs 64,500 VND', '64,000 vs 65,000 VND', '64,000 / 65,000', 'Pass', 'FR-D10, BR11'],
        ['TC-135..142', 'SQLite EF Integration Suite (`OrderService.EditAsync`, `VnPayReturn`, `Reports`, `Account`)', 'Seeded SQLite + services', 'Snapshot preserved; COD>1M rejected; HMAC & idempotency verified', '8/8 integration tests pass', 'Pass', 'FR-D12, FR-P4, R1/R2'],
        ['E2E-01', 'Full lifecycle + Admin R1/R2 + Rain flag + RBAC', 'Playwright 4-role browser run', 'Placed->Delivered + +10k rain + 403 RBAC', 'All 61 E2E checks pass', 'Pass', 'FR-D1..S5'],
    ],
    widths=[750, 1850, 1550, 1500, 1450, 660, 1600],
)

paragraph('**Live Application & Dashboard Captures:** Figures 3.4.2–3.4.5 show the running ASP.NET Core MVC application during Playwright E2E verification.')
add_figure('Figure 3.4.2: Running checkout page showing itemised BR10 price breakdown', 'docs/part3-qa/screenshots/j06-checkout-breakdown.png')
add_figure('Figure 3.4.3: Interactive Admin Dashboard with Chart.js visualisations and heavy-rain toggle', 'docs/part3-qa/screenshots/j09-admin-dashboard.png')
add_figure('Figure 3.4.4: R1 Revenue Report by brand category and payment method', 'docs/part3-qa/screenshots/j10-revenue-report.png')
add_figure('Figure 3.4.5: R2 Hub Utilization Report showing active load and Quiet Kitchen counts', 'docs/part3-qa/screenshots/j11-utilisation-report.png')

# 3.5 Complete RTM (47 FR + 6 NFR)
heading('3.5 Requirements Traceability Matrix (RTM)', 2)
paragraph(
    'Every requirement (47 Functional Requirements and 6 Non-Functional Requirements = 53 total) is traced from Part 1 through Part 2 design, delivered code, and executed automated tests. All 47 FRs and all 6 NFRs achieve **PASS (53/53)** across 134 unit tests, 8 integration tests, and 61 Playwright E2E assertions; **0 PARTIAL and 0 FAIL**.'
)

rtm_md = (OUT / 'rtm.md').read_text(encoding='utf-8').splitlines()
rtm_rows = []
for line in rtm_md:
    if re.match(r'^\|\s*\d+\s*\|', line):
        cols = [c.strip() for c in line.strip('|').split('|')]
        # cols: #, FR, UC, Rules, Report, Design element, Code component, Tests, Verdict
        test_desc = f"{cols[7]} automated cases ({cols[3]}) + E2E" if cols[7] != '0' else 'Playwright E2E + Integration'
        rtm_rows.append([cols[1], cols[2], cols[5], cols[6], test_desc, cols[8]])

nfr_design = [
    ('Pure `PricingEngine`', '`PricingEngine.cs`', '0.0006 ms benchmark (`PricingPerformanceTests`)', 'PASS'),
    ('Payment Strategy + DI', '`IPaymentStrategy`, `PaymentStrategyResolver`, `PaymentsController`', '22 unit/integration cases incl. ZaloPay + VNPay HMAC', 'PASS'),
    ('Bootstrap 5 + EN/VI `.resx`', '`Views/`, `Resources/SharedResource*.resx`', 'Playwright 390/768/1440 px + VI/EN toggle + favicon', 'PASS'),
    ('Role-based Auth policies', '`[Authorize(Roles=...)]`, `AccountService`', 'IntegrationTests (`AccountService`) + Playwright 403 RBAC', 'PASS'),
    ('Append-only audit writer', '`OrderStatusHistory` in `OrderService`', '23 transition tests + Integration + E2E lifecycle', 'PASS'),
    ('State machine + snapshot', '`OrderStateMachine.cs`, `Order` & `OrderLine` snapshots', '29 state tests + `EditAsync` Integration + E2E', 'PASS'),
]
for idx, nfr in enumerate(PART1_CFG['nfr']):
    d_el, c_comp, t_desc, verd = nfr_design[idx]
    rtm_rows.append([nfr['id'], 'All', d_el, c_comp, t_desc, verd])

add_table(
    ['ID', 'UC', 'Design Element', 'Code Component', 'Test Evidence', 'Verdict'],
    rtm_rows,
    widths=[850, 650, 1900, 2100, 2660, 1200],
)

# 3.6 Deployment, Demo & Lessons Learnt
heading('3.6 Deployment, Screen Recording & Lessons Learnt', 2)
paragraph(
    '**Repository & Deployment:** The source code is tagged `v1.0.0` in GitHub (`https://github.com/Towfienes/TDTU-Coursework/tree/main/SE/End%20term/SaigonBite`). To run locally with SQL Server: `docker compose up -d db && dotnet run --project src/SaigonBite.Web` (port `5080`). For self-contained local/demo execution without Docker, run `USE_SQLITE=1 dotnet run --project src/SaigonBite.Web` (automatic demo seeding works regardless of `ASPNETCORE_ENVIRONMENT`).'
)
paragraph(
    '**Screen Recording:** A narrated Vietnamese live-UI product demonstration video (`media/SaigonBite_Demo.mp4`, 2 min 41 s / 160.8 s, 1440x900 H.264 + 48 kHz AAC at -16.3 LUFS, 9 continuous scenes) and synced scene script (`media/TRANSCRIPT_3_THANH_VIEN.md`) accompany this submission. The narration is a real microphone voiceover recorded by team lead Ngô Lâm Tiến on behalf of TeamG4 (cleaned via RNNoise noise suppression, vocal EQ, and cosine-crossfade slicing in `media/prepare-voice-vi.py`), demonstrating live EN→VI language switching, hubs and BR7 Quiet Kitchen / BR8 Overload rules, Admin Brand/Menu/Hub CRUD and FR-A4 soft-delete, Local checkout with ZaloPay CR, Placed-order Snapshot Editing (BR17), Kitchen/Shipper transitions to Delivered (BR14/BR15), Foreign Tourist checkout (BR13/BR18), R1 Revenue & R2 Hub Utilization with Chart.js visuals and live BR5 Heavy-Rain Toggle (+10,000 VND), plus Vouchers and 142/142 C# & 61/61 E2E QA verification.'
)
paragraph(
    '**Lessons Learnt:** Separating pure domain rules (`PricingEngine`, `OrderStateMachine`, `IPaymentStrategy`) from ASP.NET Core and EF Core enabled sub-second automated regression verification (142 C# tests + 61 E2E assertions), while diagnosing edge cases late in Part 3 revealed three real-world lessons captured by each member below:'
)
add_table(
    ['Member', 'Student ID', 'Individual Reflection Summary'],
    [
        ['Ngô Lâm Tiến', '524H0195', 'Owned UC-D, UC-C, `PricingEngine`, Payment Strategy, ZaloPay CR, and automated QA integration. Isolating BR1–BR12 into a single pure function with one final half-up rounding step at BR11 eliminated intermediate truncation drift. Debugging `OrderService.EditAsync` also proved why placed orders must freeze surviving `OrderLine` unit prices (BR17) and re-validate the COD ceiling (BR14) rather than trusting the initial checkout snapshot. Integrating VNPay HMAC-SHA512 return verification with duplicate-callback idempotency reinforced defensive boundary thinking across untrusted redirects.'],
        ['Nguyễn Công Thành', '524H0191', 'Owned UC-A, UC-E, EF Core schema/seeding, and the R1 Revenue Report. Combining EF Core global soft-delete query filters (`IsDeleted`) with immutable `OrderLine` snapshots ensured menu updates or deletions never corrupt historical customer invoices or R1 revenue totals by category and payment method. Investigating standalone deployment also exposed how relying solely on `IsDevelopment()` skips demo seeding under `dotnet run --no-launch-profile`, reinforcing why database initialization must be explicit and tested via integration tests against SQLite.'],
        ['Nguyễn Trọng Phú', '524H0179', 'Owned UC-B, UC-F, R2 Hub Utilization, and the Change Request Impact Note. Deriving live hub load strictly from `Confirmed + Preparing` orders while excluding `Placed` prevents queue deadlock at the 90% BR8 admission threshold and keeps Quiet Kitchen (BR7) responsive. Extending the codebase with `ZaloPayStrategy` validated the Part 2 Strategy pattern design: adding a new payment channel modified zero lines of `MomoStrategy`, `VnPayStrategy`, `ApplePayStrategy`, `PayPalStrategy`, or `CodStrategy`, demonstrating true Open-Closed extensibility under deadline pressure.'],
    ],
    widths=[1650, 1150, 6560],
)

# Re-attach References and rebuild clean Appendices A, B, C (no stale Part 1 "Planned" entries)
for e in refs_tail:
    body.insert(len(body) - 1, e)

heading('Appendix', 1, page_break=True)

heading('Appendix A: Contribution Statement', 2)
paragraph(
    '**Final Part 3 Sign-off (10 December 2026):** All three members confirm their ownership, peer verification, and fair effort share (`34% / 33% / 33%`) for the implemented modules, automated test suites, report, and merged presentation. The standalone signature sheet is supplied separately as `Signed_Contribution_Statement.pdf`.'
)
add_table(
    ['Student (ID)', 'Contribution %', 'Owned Use Cases & Delivered Components', 'Signature and date'],
    [
        ['Ngô Lâm Tiến (524H0195)', '34%', 'UC-D, UC-C, `PricingEngine` (BR1–BR12), `PaymentStrategyResolver`, `ZaloPayStrategy` CR, `PaymentsController` (VNPay HMAC), 142 C# & 61 E2E tests, Final Consolidated Report & Merged Deck', 'Signature: __________\nDate: __________'],
        ['Nguyễn Công Thành (524H0191)', '33%', 'UC-A (`BrandsController`), UC-E (`AccountController`, `AccountService`), EF Core schema & SQLite/Docker seeding, Soft Delete + OrderLine Snapshots, R1 Revenue Report, Integration Tests', 'Signature: __________\nDate: __________'],
        ['Nguyễn Trọng Phú (524H0179)', '33%', 'UC-B (`HubsController`, `HubLoadService`), UC-F (`DeliveriesController`), `OrderStateMachine`, R2 Hub Utilisation Report, Week 5 Change Request Impact Note (`ZaloPayStrategy`)', 'Signature: __________\nDate: __________'],
    ],
    widths=[2100, 900, 4460, 1900],
)

heading('Appendix B: Generative AI Usage Log', 2)
paragraph(
    'AI assistance across Parts 1–3 is logged chronologically below. Every generated requirement, diagram, class, test, and report metric was independently reviewed and executed by TeamG4 (complete 10-entry audit trail also provided in standalone `Appendix.pdf`).'
)
add_table(
    ['Tool and date', 'Purpose', 'Prompt (summary)', 'What you kept or changed', 'How you verified it'],
    [
        ['DeepSeek Harness, 23 Oct 2026', 'Part 1 initial BR/FR extraction', 'Extract BR1–BR18, FRs, and initial proposal structure from brief.', 'Retained core FR taxonomy; corrected threshold & ownership errors.', 'Cross-checked manually against all 3 course PDFs.'],
        ['OpenAI Codex, 24–25 Oct 2026', 'Part 1 audit, 14-sheet workbook & MarkingSheet', 'Audit Part 1, populate 14-sheet Excel template & MarkingSheet conservatively.', 'Adopted 14-sheet template layout, fixed rounding counterexample.', 'Recalculated 266 + 48 formulas; inspected rendered ranges.'],
        ['OpenAI Codex, 6–7 Nov 2026', 'Part 2 cumulative report & Education Figma prototype', 'Extend report in SE template; build 4-stage native Figma frames.', 'Kept cumulative DOCX layout; built 89 Figma frames & 6 flows.', 'Word/PDF page & bookmark checks; 634 reaction checks; inspected PNGs.'],
        ['Claude Code Sonnet 5.5, 13–14 Nov 2026', 'Part 2 TDTU slides & Part 2 Excel sync', 'Rebuild Design Review slides in TDTU style and update Excel Part 2.', '12 monochrome slides + Figma exports; Excel T01–T20 updated.', 'LibreOffice PNG check; 266/48 Excel formulas verified.'],
        ['Google Antigravity (Gemini), 28 Nov 2026', 'Part 3 implementation scaffolding & initial QA', 'Implement ASP.NET Core MVC app, unit tests, Playwright E2E, Part 3 draft.', 'Delivered Core/Web/UnitTests/E2E structure and initial Part 3 DOCX.', 'Ran 133 UnitTests + Playwright E2E against localhost:5080.'],
        ['Google Antigravity (Gemini), 10–11 Dec 2026', 'Final bug fixes, ZaloPay CR, VN real-voice video & packaging', 'Diagnose bugs, add ZaloPay CR & VNPay test, isolate real voice recording into Vietnamese demo video, update Excel/deck/rubric.', 'Fixed `EditAsync` (BR14/17), `Program.cs` seeding, `/payments/vnpay-return`; added `ZaloPayStrategy` + 8 IntegrationTests; denoised real voice recording via RNNoise and muxed 2m41s (160.8s) Vietnamese 9-scene demo; synced all 14 Excel sheets, 31 slides, and rubric.', 'Executed `dotnet test` (142/142), Playwright E2E (61/61), Word/Excel/PPT COM exports, `ffprobe`/`ebur128`, audio ear checks & PNG visual checks.'],
    ],
    widths=[1450, 1550, 1850, 2350, 2160],
)

heading('Appendix C: Final Requirements Traceability Matrix Verification', 2)
paragraph(
    'This closing appendix confirms that all 53 requirements seeded in Part 1 (47 Functional Requirements and 6 Non-Functional Requirements) are fully implemented, traced in Section 3.5, and verified as **PASS (53/53 — 0 PARTIAL, 0 FAIL)** across 134 unit tests, 8 integration tests, and 61 Playwright E2E assertions.'
)
add_table(
    ['ID', 'UC', 'Delivered Code Component', 'Verified Test Coverage', 'Final Verdict'],
    [[r[0], r[1], r[3], r[4], r[5]] for r in rtm_rows],
    widths=[900, 700, 2600, 3860, 1300],
)

# Rebuild bookmarks for all Headings (1..3) and Figures
headings = []
for e in body:
    if e.tag != q('p'):
        continue
    style = e.find('w:pPr/w:pStyle', NS)
    if style is None or not re.fullmatch('Heading[123]', style.get(q('val'))):
        continue
    title = text(e)
    key = 'course_h_' + str(len(headings))
    bid = str(5000 + len(headings))
    for tag in ['bookmarkStart', 'bookmarkEnd']:
        for n in e.findall(q(tag)):
            e.remove(n)
    e.insert(1, E.Element(q('bookmarkStart'), {q('id'): bid, q('name'): key}))
    e.append(E.Element(q('bookmarkEnd'), {q('id'): bid}))
    headings.append({'title': title, 'key': key, 'level': int(style.get(q('val'))[-1])})

fig_captions = [
    text(e) for e in body
    if e.tag == q('p') and text(e).startswith('Figure ')
]
lof = []
insert_at = list(body).index(list_heading) + 1
for idx, caption in enumerate(fig_captions):
    e = next(p for p in body if p.tag == q('p') and text(p) == caption)
    key = 'course_fig_' + str(idx)
    bid = str(6000 + idx)
    for tag in ['bookmarkStart', 'bookmarkEnd']:
        for n in e.findall(q(tag)):
            e.remove(n)
    e.insert(1, E.Element(q('bookmarkStart'), {q('id'): bid, q('name'): key}))
    e.append(E.Element(q('bookmarkEnd'), {q('id'): bid}))
    p = deepcopy(template[34].find('w:sdtContent/w:p', NS))
    clear(p)
    body.insert(insert_at + idx, p)
    lof.append((p, caption, key))


def field(p, code, visible):
    for tag, val in [('fldChar', 'begin'), ('instrText', code), ('fldChar', 'separate'), ('t', str(visible)), ('fldChar', 'end')]:
        n = E.SubElement(E.SubElement(p, q('r')), q(tag))
        if tag == 'fldChar':
            n.set(q('fldCharType'), val)
        else:
            n.text = val


def entry(p, title, key, page):
    clear(p)
    link = E.SubElement(p, q('hyperlink'), {q('anchor'): key, q('history'): '1'})
    E.SubElement(E.SubElement(link, q('r')), q('t')).text = title
    E.SubElement(E.SubElement(link, q('r')), q('tab'))
    field(link, ' PAGEREF ' + key + ' \\h ', page)


def update(pages):
    for n in list(toc_content):
        toc_content.remove(n)
    for idx, h in enumerate(headings):
        p = deepcopy(template[34].find('w:sdtContent/w:p', NS))
        entry(p, h['title'], h['key'], pages.get(h['title'], 0))
        p.find('w:pPr/w:pStyle', NS).set(q('val'), 'TOC' + str(h['level']))
        E.SubElement(p.find(q('pPr')), q('spacing'), {q('before'): '0', q('after'): '0', q('line'): '220', q('lineRule'): 'auto'})
        if idx == 0:
            r = E.Element(q('r'))
            E.SubElement(r, q('fldChar'), {q('fldCharType'): 'begin'})
            p.insert(1, r)
            r = E.Element(q('r'))
            E.SubElement(r, q('instrText')).text = ' TOC \\o "1-3" \\h '
            p.insert(2, r)
            r = E.Element(q('r'))
            E.SubElement(r, q('fldChar'), {q('fldCharType'): 'separate'})
            p.insert(3, r)
        if idx == len(headings) - 1:
            E.SubElement(E.SubElement(p, q('r')), q('fldChar'), {q('fldCharType'): 'end'})
        toc_content.append(p)
    for p, cap, key in lof:
        entry(p, cap, key, pages.get(cap, 0))


output = OUT / (NAME + '.docx')
intermediate = TMP / 'assembled.docx'
update({})
doc.save(intermediate)
with ZipFile(intermediate) as z:
    generated = {n: z.read(n) for n in z.namelist()}

allowed = {'word/document.xml', 'word/_rels/document.xml.rels', '[Content_Types].xml', 'docProps/core.xml'}
core = E.fromstring(original['docProps/core.xml'])
for node in core:
    if E.QName(node).localname == 'title':
        node.text = 'TeamG4 SaigonBite — Parts 1, 2 and 3'
generated['docProps/core.xml'] = E.tostring(core, xml_declaration=True, encoding='UTF-8', standalone=True)


def save_docx():
    generated['word/document.xml'] = E.tostring(doc._element, xml_declaration=True, encoding='UTF-8', standalone=True)
    with ZipFile(output, 'w', ZIP_DEFLATED) as z:
        for name, value in original.items():
            z.writestr(name, generated[name] if name in allowed else value)
        for name, value in generated.items():
            if name not in original:
                assert name.startswith('word/media/'), name
                z.writestr(name, value)


def word_to_pdf(docx_path, pdf_path):
    ps = f"""
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    try {{
      $doc = $word.Documents.Open('{str(docx_path).replace("'", "''")}', $false, $true)
      $doc.ExportAsFixedFormat('{str(pdf_path).replace("'", "''")}', 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
      $doc.Close($false)
    }} finally {{
      $word.Quit()
    }}
    """
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)


final_pdf = OUT / (NAME + '.pdf')
previous = None
for iteration in range(1, 5):
    save_docx()
    word_to_pdf(output, final_pdf)
    reader = PdfReader(final_pdf)
    pages = {}

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
            else:
                pages[item.title] = reader.get_destination_page_number(item) + 1

    walk(reader.outline)
    for cap in fig_captions:
        target = re.sub(r'\s+', '', cap)
        hits = [i + 1 for i, page in enumerate(reader.pages) if target in re.sub(r'\s+', '', page.extract_text() or '')]
        if hits:
            pages[cap] = hits[-1]
    if pages == previous:
        break
    previous = pages
    update(pages)

(OUT / 'TeamG4_Part3_Report.pdf').write_bytes(final_pdf.read_bytes())
for suffix in ['.pdf', '.docx']:
    (ROOT.parent / (NAME + suffix)).write_bytes((OUT / (NAME + suffix)).read_bytes())

report = {
    'pages': len(PdfReader(final_pdf).pages),
    'figures': len(fig_captions),
    'headings_bookmarked': len(PdfReader(final_pdf).outline),
    'docx': str(output),
    'pdf': str(final_pdf),
    'part3_pdf': str(OUT / 'TeamG4_Part3_Report.pdf'),
}
(TMP / 'build-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
