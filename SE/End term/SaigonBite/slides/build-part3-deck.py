"""Build TeamG4_Part3_Presentation.pptx using python-pptx with TDTU monochrome framing and speaker notes."""
import struct
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
TDTU = REPO.parents[2]
LOGO = TDTU / 'docs/report-reference/tdtu-logo.png'
SHOTS = REPO / 'docs/part3-qa/screenshots'
OUT_PPTX = HERE / 'TeamG4_Part3_Presentation.pptx'

prs = Presentation()
prs.slide_width = Inches(13.333)   # 16:9 (960pt x 540pt)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

BLACK = RGBColor(0x11, 0x11, 0x11)
DARK = RGBColor(0x2B, 0x2B, 0x2B)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
HAIR = RGBColor(0xC4, 0xC4, 0xC4)
PALE = RGBColor(0xF3, 0xF4, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = 'Times New Roman'


def add_line(slide, x, y, w, h=Pt(0.75), color=BLACK):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False, color=BLACK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=14):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = f'• {lead}: ' if lead else '• '
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = BLACK
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = DARK
    return tb


def add_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=11):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), x, y, w, h)
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = cw
    for j, htext in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLACK
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = htext
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    for i, row in enumerate(rows):
        bg = WHITE if i % 2 == 0 else PALE
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.color.rgb = BLACK
    return tbl_shape


def fit_picture(slide, path: Path, x, y, max_w, max_h, center_x=False):
    if not path.exists():
        return
    data = path.read_bytes()
    pw, ph = struct.unpack('>II', data[16:24])
    scale = min(max_w / pw, max_h / ph)
    w, h = int(pw * scale), int(ph * scale)
    px = x + (max_w - w) // 2 if center_x else x
    slide.shapes.add_picture(str(path), px, y, width=w, height=h)


def chrome(slide, num, total, kicker, title, standfirst, note):
    if LOGO.exists():
        slide.shapes.add_picture(str(LOGO), Inches(0.83), Inches(0.45), width=Inches(0.55))
    add_text(slide, Inches(1.52), Inches(0.44), Inches(9.5), Inches(0.28), f'{num:02d}  |  {kicker.upper()}', size=11, bold=True, color=GREY)
    add_text(slide, Inches(0.83), Inches(0.78), Inches(11.67), Inches(0.5), title, size=24, bold=True, color=BLACK)
    add_text(slide, Inches(0.83), Inches(1.26), Inches(11.67), Inches(0.32), standfirst, size=14, italic=True, color=DARK)
    add_line(slide, Inches(0.83), Inches(1.64), Inches(11.67), Pt(0.75), BLACK)
    add_line(slide, Inches(0.83), Inches(6.95), Inches(11.67), Pt(0.75), HAIR)
    add_text(slide, Inches(0.83), Inches(7.02), Inches(8.0), Inches(0.3), 'SaigonBite · TeamG4 · Part 3 Implementation & Live Demo', size=11, color=GREY)
    add_text(slide, Inches(10.5), Inches(7.02), Inches(2.0), Inches(0.3), f'{num} / {total}', size=11, bold=True, color=BLACK, align=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = note


TOTAL = 10

# Slide 1: Cover
s1 = prs.slides.add_slide(BLANK)
if LOGO.exists():
    s1.shapes.add_picture(str(LOGO), Inches(0.83), Inches(0.6), width=Inches(1.15))
add_text(s1, Inches(2.15), Inches(0.66), Inches(9.5), Inches(0.6), 'TON DUC THANG UNIVERSITY\nFaculty of Information Technology · Software Engineering (Sem01_2627 · Class N06)', size=12, bold=True, color=GREY)
add_line(s1, Inches(0.83), Inches(1.42), Inches(11.67), Pt(0.75), BLACK)
add_text(s1, Inches(0.83), Inches(1.75), Inches(11.67), Inches(0.35), 'PART 3 SUBMISSION & LIVE PRODUCT DEMO  ·  TIER 4 TARGET', size=13, bold=True, color=GREY)
add_text(s1, Inches(0.83), Inches(2.15), Inches(11.67), Inches(0.85), 'SaigonBite', size=44, bold=True, color=BLACK)
add_text(s1, Inches(0.83), Inches(2.98), Inches(11.67), Inches(0.45), 'Cloud-Kitchen Food Delivery Hub — Implementation, QA & Traceability', size=20, italic=True, color=DARK)
add_line(s1, Inches(0.83), Inches(3.58), Inches(1.8), Pt(3.0), BLACK)
add_text(s1, Inches(0.83), Inches(3.92), Inches(11.67), Inches(1.4),
         'Ngô Lâm Tiến (524H0195) — UC-D, UC-C, PricingEngine & Payments\n'
         'Nguyễn Công Thành (524H0191) — UC-A, UC-E, EF Core Schema & R1 Revenue\n'
         'Nguyễn Trọng Phú (524H0179) — UC-B, UC-F, State Machine, R2 Utilisation & Change Request',
         size=16, color=BLACK)
add_text(s1, Inches(0.83), Inches(5.65), Inches(11.67), Inches(0.4), 'TeamG4  ·  Advisor: ThS. Phạm Thái Kỳ Trung  ·  Final Submission (12 December 2026)', size=14, color=GREY)
s1.notes_slide.notes_text_frame.text = 'Slide 1 (Tiến, 0:20): Chào thầy và giới thiệu 3 thành viên cùng use case phụ trách (Tiến: UC-D, Thành: UC-A & R1, Phú: UC-B & R2).'

# Slide 2: Demo Plan & Ownership
s2 = prs.slides.add_slide(BLANK)
chrome(s2, 2, TOTAL, 'Live Demo Plan', '12-Minute Live Demo & Individual Use-Case Ownership',
       'Every member runs their assigned use case live and answers individual technical questions.',
       'Slide 2 (Tiến, 0:30): Trình bày lịch demo 12 phút, mỗi bạn tự chạy use case của mình trên app localhost:5080.')
add_table(s2, Inches(0.83), Inches(1.85), Inches(11.67), Inches(4.5),
          ['Time', 'Presenter', 'Primary Use Case & Reports', 'Supporting Scope & Verification'],
          [
              ['0:00–1:30', 'Ngô Lâm Tiến (524H0195)', 'Intro + Architecture + Strategy overview', '3-tier boundary, 6->4 consolidation, Tier 4 stack'],
              ['1:30–4:30', 'Nguyễn Công Thành (524H0191)', 'UC-A: Manage Menu & Brands + R1 Revenue', 'UC-E accounts, soft-delete snapshot, R1 live chart/table'],
              ['4:30–7:30', 'Nguyễn Trọng Phú (524H0179)', 'UC-B: Manage Hubs + UC-F: Deliveries + R2', '90% overload guard, Quiet Kitchen, Change Request note'],
              ['7:30–10:30', 'Ngô Lâm Tiến (524H0195)', 'UC-D: Place & Manage Orders + UC-C Vouchers', 'BR1–BR12 9-step breakdown, Local/Tourist BR13, Edit/Cancel'],
              ['10:30–12:00', 'TeamG4', 'QA Evidence (142 C# + 61 E2E) & Q&A', 'EP/BVA, 6 illegal transitions, 53/53 RTM PASS, individual Q&A'],
          ],
          col_widths=[Inches(1.3), Inches(2.7), Inches(3.9), Inches(3.77)], font_size=12)

# Slide 3: Design Justification
s3 = prs.slides.add_slide(BLANK)
chrome(s3, 3, TOTAL, 'Design Justification', 'Part 2 Design vs Delivered Code (.NET 8 MVC)',
       'Load-bearing boundaries held; six Part 2 service names were consolidated into four to eliminate pass-through layers.',
       'Slide 3 (Tiến, 1:00): Giải thích vì sao 6 service trong Part 2 được gộp còn 4 service trong code thật, nhưng 3 tầng, PricingEngine thuần và Strategy vẫn giữ nguyên.')
add_table(s3, Inches(0.83), Inches(1.85), Inches(11.67), Inches(4.7),
          ['Part 2 Design Name', 'Delivered Component', 'Reason for Consolidation'],
          [
              ['MenuItemService', 'BrandsController + MenuItem', 'Thin CRUD + availability toggle; a service added no behaviour.'],
              ['HubLoadCalculator', 'Services/HubLoadService.cs', 'Single source of truth for both BR8 order admission and R2 report.'],
              ['OrderAdmissionService', 'HubLoadService + OrderService', 'Split into coverage (BR2) and load (BR8) where each rule already lived.'],
              ['VoucherService', 'PricingEngine + OrdersController', 'Pure BR9 calculation stays testable without DB; lookup stays in query.'],
              ['DeliveryService', 'DeliveriesController + OrderService', 'Delivery steps are state-machine transitions; kept together in OrderService.'],
              ['PaymentService', 'Services/Payments + PaymentRecord', 'PaymentStrategyResolver already dispatches; avoided a second dispatcher.'],
          ],
          col_widths=[Inches(2.5), Inches(3.3), Inches(5.87)], font_size=12)

# Slide 4: Thành — UC-A & R1
s4 = prs.slides.add_slide(BLANK)
chrome(s4, 4, TOTAL, 'UC-A · Nguyễn Công Thành (524H0191)', 'Use Case A: Menu & Brands + R1 Revenue Report',
       'Live demo: Brand/Menu CRUD, availability toggle, soft delete preserving order snapshots, and R1 Revenue.',
       'Slide 4 (Thành, 3:00): Demo trực tiếp /brands (tạo/sửa món, tắt availability, soft-delete), giải thích vì sao món đã xoá mềm vẫn hiện đúng giá trên đơn cũ, sau đó mở R1 Revenue.')
add_bullets(s4, Inches(0.83), Inches(1.85), Inches(5.7), Inches(4.8), [
    ('Routes', '/brands, /brands/create, /brands/{id}/edit, /brands/items/{id}/edit'),
    ('Soft Delete (FR-A4)', 'EF Core global query filter IsDeleted; OrderLine stores item name + unit price snapshot so historical orders & R1 stay intact.'),
    ('UC-E Accounts', 'Single Users table with CustomerType discriminator (Local phone vs Tourist passport/email).'),
    ('R1 Revenue (/reports/revenue)', 'Aggregates revenue by brand category & payment method for any date range, excluding Cancelled and Failed.'),
], size=13)
fit_picture(s4, SHOTS / 'j10-revenue-report.png', Inches(6.75), Inches(1.85), Inches(5.75), Inches(4.9))

# Slide 5: Phú — UC-B, UC-F & R2
s5 = prs.slides.add_slide(BLANK)
chrome(s5, 5, TOTAL, 'UC-B & UC-F · Nguyễn Trọng Phú (524H0179)', 'Use Case B: Hubs & Capacity + UC-F Deliveries + R2',
       'Live demo: Derived hub load, 90% overload guard, Quiet Kitchen (<30%), shipper delivery & R2 Utilisation.',
       'Slide 5 (Phú, 3:00): Demo /hubs (tải tính từ Confirmed+Preparing, chặn >=90% theo BR8, giảm 10% Quiet Kitchen <30% theo BR7), sau đó demo /deliveries (gán shipper, xác nhận tiền mặt COD) và R2.')
add_bullets(s5, Inches(0.83), Inches(1.85), Inches(5.7), Inches(4.8), [
    ('Derived Load (BR8)', 'Active load = (Confirmed + Preparing orders) / MaxCapacity. Placed orders are excluded to prevent queue deadlock.'),
    ('Admission Guard', 'Load >= 90% refuses new orders in PricingEngine & HubLoadService; Load < 30% grants 10% Quiet Kitchen discount (BR7).'),
    ('UC-F Deliveries (/deliveries)', 'Shipper advances Ready through OutForDelivery to Delivered or Failed; COD requires cash confirmation (BR14).'),
    ('R2 Utilisation (/reports/utilisation)', 'Shows orders handled, average Confirmed->Ready time, current load %, and Quiet Kitchen discounts.'),
], size=13)
fit_picture(s5, SHOTS / 'j11-utilisation-report.png', Inches(6.75), Inches(1.85), Inches(5.75), Inches(4.9))

# Slide 6: Tiến — UC-D, Pricing & Payments
s6 = prs.slides.add_slide(BLANK)
chrome(s6, 6, TOTAL, 'UC-D & UC-C · Ngô Lâm Tiến (524H0195)', 'Use Case D: Place & Manage Orders + BR1–BR14',
       'Live demo: Single-hub cart, 9-step BR10 pricing breakdown, Local vs Tourist payments, Edit & Cancel.',
       'Slide 6 (Tiến, 3:00): Demo đặt món từ 1 hub, áp voucher, kiểm tra bảng tính 9 bước BR10 (ví dụ 205,000 VND), thử thanh toán Local (MoMo/VNPay/COD) vs Tourist (ApplePay/PayPal/COD), sửa đơn khi Placed và huỷ đơn.')
add_bullets(s6, Inches(0.83), Inches(1.85), Inches(5.7), Inches(4.8), [
    ('Pure PricingEngine', 'PricingEngine.Calculate(PriceContext) -> PriceResult with 0 DB/HTTP dependencies; single half-up rounding to 1,000 VND at step 9 (BR11).'),
    ('9-Step Order (BR10)', 'Subtotal -> Delivery (BR3) -> Rush (BR4) -> Rain (BR5) -> Free waiver (BR6) -> Quiet Kitchen (BR7) -> Voucher (BR9) -> Final round.'),
    ('BR13 & BR14 Payments', 'Local: MoMo/VNPay/ZaloPay/COD; Tourist: ApplePay/PayPal/COD. COD refused above 1,000,000 VND (including Edits).'),
    ('State Machine (BR15/16)', 'Enforced in OrderStateMachine + OrderStatusHistory audit log; Edit allowed in Placed; Cancel in Placed/Confirmed.'),
], size=13)
fit_picture(s6, SHOTS / 'j06-checkout-breakdown.png', Inches(6.75), Inches(1.85), Inches(5.75), Inches(4.9))

# Slide 7: Admin Dashboard
s7 = prs.slides.add_slide(BLANK)
chrome(s7, 7, TOTAL, 'Tier 4 Interactive Dashboard', 'Admin Dashboard: Live Chart.js Reports & Heavy-Rain Toggle',
       'Authorised Admin view combining R1 Revenue, R2 Hub Utilisation, date/hub controls and BR5 Rain Flag.',
       'Slide 7 (Thành & Phú, 1:00): Chỉ vào biểu đồ Chart.js trên /admin, thử bật/tắt cờ mưa BR5 và chứng minh tổng tiền đơn hàng thay đổi đúng +10,000 VND.')
fit_picture(s7, SHOTS / 'j09-admin-dashboard.png', Inches(0.83), Inches(1.82), Inches(5.8), Inches(4.95), center_x=True)
add_bullets(s7, Inches(6.9), Inches(1.9), Inches(5.6), Inches(4.6), [
    ('Role Guard (NFR4)', 'Non-Admin accounts receive HTTP 403; verified by Playwright RBAC tests.'),
    ('Consistent Totals', 'Chart.js datasets and report tables query the same ReportService projections.'),
    ('BR5 Rain Flag', 'Live toggle updates PlatformSettings; verified +10,000 VND delta on checkout.'),
], size=13)

# Slide 8: Change Request Impact Note
s8 = prs.slides.add_slide(BLANK)
chrome(s8, 8, TOTAL, 'Change Request Impact Note', 'Admitting a New Payment Method with Zero Edits to Existing Strategies',
       'Because PaymentStrategyResolver dispatches via IPaymentStrategy, new gateways are pure additions.',
       'Slide 8 (Phú, 1:00): Nhấn mạnh điểm ăn tiền của Change Request: thêm ZaloPay chỉ thêm 1 class mới + 1 dòng DI + 1 enum, 0 sửa các class thanh toán cũ.')
add_table(s8, Inches(0.83), Inches(1.85), Inches(11.67), Inches(4.2),
          ['File / Class', 'Change Type', 'Existing Payment Class Modified?'],
          [
              ['src/SaigonBite.Core/Payments/ZaloPayStrategy.cs', 'Added (implements IPaymentStrategy / OnlineGatewayStrategy)', 'No (new file)'],
              ['src/SaigonBite.Core/Payments/PaymentMethod.cs', 'Modified (+1 enum member ZaloPay = 5)', 'Enum only'],
              ['src/SaigonBite.Core/Payments/PaymentStrategyResolver.cs', 'Modified (+1 line in CreateDefault; Web auto-discovers via DI)', 'No'],
              ['tests/SaigonBite.UnitTests/PaymentStrategyTests.cs', 'Modified (+matrix & ZaloPay strategy tests)', 'No'],
              ['MomoStrategy, VnPayStrategy, ApplePayStrategy, PayPalStrategy, CodStrategy', 'Unchanged', 'ZERO existing classes edited'],
          ],
          col_widths=[Inches(5.6), Inches(3.4), Inches(2.67)], font_size=12)

# Slide 9: QA & Testing Evidence
s9 = prs.slides.add_slide(BLANK)
chrome(s9, 9, TOTAL, 'QA & Automated Testing', '142 C# Tests (134 Unit + 8 Integration), 83 EP/BVA & 61 E2E Checks',
       'Executed from a clean .NET 8 build (0 warnings, 0 errors); NFR1 pricing runs in 0.0006 ms.',
       'Slide 9 (Tiến, 1:00): Show ảnh chụp màn hình dotnet test 142/142 pass (134 Unit + 8 Integration), nhấn mạnh 83 EP/BVA (vượt mốc 20), 6 invalid transitions (vượt mốc 5), và 61/61 Playwright E2E.')
fit_picture(s9, SHOTS / 'unit-test-passed.png', Inches(0.83), Inches(1.82), Inches(5.8), Inches(4.95))
add_table(s9, Inches(6.35), Inches(1.85), Inches(6.15), Inches(4.5),
          ['Metric', 'Result', 'Target'],
          [
              ['Unit + Integration', '142 / 142 Pass', 'Tier 4'],
              ['EP + BVA cases', '83 cases', '>= 20'],
              ['Invalid transitions', '6 cases', '>= 5'],
              ['Payment & VNPay HMAC', '22 + callback', 'Strategy + HMAC'],
              ['NFR1 speed', '0.0006 ms', '<= 1,500 ms'],
              ['Playwright E2E', '61 / 61 Pass', '4 roles, 3 widths'],
          ],
          col_widths=[Inches(2.35), Inches(1.90), Inches(1.90)], font_size=12)

# Slide 10: RTM, Deployment & Q&A
s10 = prs.slides.add_slide(BLANK)
chrome(s10, 10, TOTAL, 'Traceability, Deployment & Q&A', '47 FR + 6 NFR Verified (53/53 PASS, 0 FAIL) · Tagged Release v1.0.0',
       'Repository, database setup, narrated demo video and individual Q&A readiness.',
       'Slide 10 (TeamG4, 0:40): Chốt RTM 53/53 PASS (0 PARTIAL, 0 FAIL), repo GitHub tag v1.0.0, video demo có thuyết minh đầy đủ và sẵn sàng trả lời Q&A.')
add_bullets(s10, Inches(0.83), Inches(1.85), Inches(11.67), Inches(4.7), [
    ('Requirements Traceability (RTM)', '53 requirements (47 FR + 6 NFR): 53 PASS via automated Unit, Integration, and Playwright E2E suites — 0 PARTIAL, 0 FAIL.'),
    ('GitHub & Tag', 'https://github.com/Towfienes/TDTU-Coursework/tree/main/SE/End%20term/SaigonBite (release tag v1.0.0).'),
    ('Deployment & Narrated Demo Video', 'docker compose up -d db && dotnet run --project src/SaigonBite.Web (or USE_SQLITE=1) · http://localhost:5080 · media/SaigonBite_Demo.mp4.'),
    ('Individual Q&A Ready', 'Tiến (UC-D, BR1–BR14, Strategy) · Thành (UC-A, Soft Delete, R1) · Phú (UC-B, BR8 90%, UC-F, R2, ZaloPay CR).'),
], size=14)

prs.save(OUT_PPTX)
print('Saved', OUT_PPTX)
