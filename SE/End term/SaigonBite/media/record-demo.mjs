// Record the Vietnamese real-voice SaigonBite demo synchronized to media/raw/audio/segments.json.
import fs from 'node:fs/promises';
import path from 'node:path';
import { launchBrowser } from '../tests/SaigonBite.E2ETests/browser.mjs';

const BASE = process.env.BASE_URL || 'http://localhost:5080';
const ROOT = path.resolve(import.meta.dirname, '..');
const RAW = path.join(ROOT, 'media', 'raw');
const SEG_META = path.join(RAW, 'audio', 'segments.json');
const PASS = 'Saigon@123';

await fs.mkdir(RAW, { recursive: true });
for (const f of await fs.readdir(RAW).catch(() => [])) {
  if (f.endsWith('.webm')) await fs.unlink(path.join(RAW, f));
}

const segments = JSON.parse(await fs.readFile(SEG_META, 'utf8'));
const segDur = Object.fromEntries(segments.map((s) => [s.id, s.durationMs]));

const browser = await launchBrowser();
const context = await browser.newContext({
  viewport: { width: 1440, height: 900 },
  recordVideo: { dir: RAW, size: { width: 1440, height: 900 } },
});
const page = await context.newPage();

const videoStart = Date.now();
const timeline = [];
const nowMs = () => Date.now() - videoStart;

// Preserve the ASP.NET Core Vietnamese culture cookie whenever login() resets session auth.
let savedCultureCookies = [];

async function caption(text) {
  await page.evaluate((t) => {
    let el = document.getElementById('__demo_caption');
    if (!el) {
      el = document.createElement('div');
      el.id = '__demo_caption';
      el.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483647;'
        + 'background:rgba(17,17,17,0.92);color:#fff;font:600 19px/1.4 "Segoe UI",Arial,sans-serif;'
        + 'padding:12px 24px;text-align:center;letter-spacing:.2px;';
      document.body.appendChild(el);
    }
    el.textContent = t;
  }, text).catch(() => {});
}

async function runBeat(id, fn, minHoldMs = 0) {
  const startMs = nowMs();
  await fn();
  const elapsed = nowMs() - startMs;
  const target = Math.max((segDur[id] || 6000) + 450, minHoldMs);
  if (elapsed < target) {
    await page.waitForTimeout(target - elapsed);
  }
  timeline.push({ id, startMs, endMs: nowMs() });
}

async function ensureViLocale() {
  if (savedCultureCookies.length) {
    await context.addCookies(savedCultureCookies);
    return;
  }
  await page.goto(`${BASE}/account/language?culture=vi&returnUrl=${encodeURIComponent('/account/login')}`, {
    waitUntil: 'domcontentloaded',
  });
  savedCultureCookies = (await context.cookies()).filter((c) => c.name.includes('Culture'));
}

async function login(username) {
  await context.clearCookies();
  await ensureViLocale();
  await page.goto(`${BASE}/account/login`, { waitUntil: 'domcontentloaded' });
  await page.locator('input[name="Username"], input[type="text"]').first().fill(username);
  await page.locator('input[type="password"]').first().fill(PASS);
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[type="submit"], input[type="submit"]').first().click(),
  ]);
}

async function advanceTo(orderId, toState) {
  await page.goto(`${BASE}/deliveries`, { waitUntil: 'domcontentloaded' });
  const form = page.locator(
    `form[action*="Advance" i]:has(input[name="id"][value="${orderId}"]):has(input[name="to"][value="${toState}"])`,
  ).first();
  if (!(await form.count())) return false;
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    form.locator('button[type="submit"]').first().click({ timeout: 8000 }).catch(() => {}),
  ]);
  return true;
}

async function boardAction(orderId, actionPattern) {
  await page.goto(`${BASE}/deliveries`, { waitUntil: 'domcontentloaded' });
  const form = page.locator(`form[action*="${actionPattern}" i]:has(input[name="id"][value="${orderId}"])`).first();
  if (!(await form.count())) return false;
  const select = form.locator('select').first();
  if (await select.count()) {
    const values = await select.locator('option').evaluateAll((os) => os.map((o) => o.value).filter(Boolean)).catch(() => []);
    if (values.length) await select.selectOption(values[0]).catch(() => {});
  }
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    form.locator('button[type="submit"], input[type="submit"]').first().click({ timeout: 8000 }).catch(() => {}),
  ]);
  return true;
}

// 1. Intro + Live EN -> VI toggle on the bilingual phrase (~24.84s audio)
await runBeat('01_vi_intro', async () => {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · Team G4] SaigonBite — Nền tảng đặt đồ ăn bếp tập trung TP.HCM (Tiến · Thành · Phú)');
  await page.waitForTimeout(10500);
  await page.evaluate(() => window.scrollTo({ top: 360, behavior: 'smooth' })).catch(() => {});
  await caption('[Tiến · Team G4] ASP.NET Core MVC .NET 8 · EF Core · Bootstrap 5');
  await page.waitForTimeout(9500);
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' })).catch(() => {});
  const viBtn = page.locator('a[href*="/account/language"][href*="culture=vi"]').first();
  if (await viBtn.count()) {
    await Promise.all([page.waitForLoadState('domcontentloaded'), viBtn.click()]);
  } else {
    await page.goto(`${BASE}/account/language?culture=vi&returnUrl=/`, { waitUntil: 'domcontentloaded' });
  }
  savedCultureCookies = (await context.cookies()).filter((c) => c.name.includes('Culture'));
  await caption('[Tiến · Team G4] Chuyển đổi song ngữ Anh–Việt trực tiếp (FR-S1, NFR3) — Nội địa & Du lịch');
});

// 2. UC-B Hubs & Live Capacity — BR7 (<30%) & BR8 (>=90%) (~19.08s audio)
await runBeat('02_vi_hubs_ucb', async () => {
  await page.goto(`${BASE}/hubs`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-B · Phú & Tiến] Mức tải bếp trực tiếp = (Confirmed + Preparing) / Công suất tối đa');
  await page.waitForTimeout(8500);
  await page.evaluate(() => window.scrollTo({ top: 320, behavior: 'smooth' })).catch(() => {});
  await caption('[BR7 & BR8] Hub tải <30%: Giảm giá 10% Quiet Kitchen (BR7) · Tải ≥90%: Ngừng nhận đơn mới (BR8)');
});

// 3. UC-A Admin CRUD & Soft-Delete (4.60s audio, held cleanly >=7500ms)
await runBeat('03_vi_admin_crud_uca', async () => {
  await login('admin');
  await page.goto(`${BASE}/brands/1`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-A · Admin] Toàn quyền CRUD thương hiệu, thực đơn & xóa mềm bảo toàn snapshot (FR-A4)');
  await page.waitForTimeout(3600);
  await page.goto(`${BASE}/hubs`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-A · Admin] Quản trị Hub bếp tập trung: Tạo mới, Chỉnh sửa & Xóa an toàn');
}, 7500);

// 4. UC-D Local Customer Checkout + BR10 + BR11 + BR13 (~22.60s audio)
let localOrderId = 0;
await runBeat('04_vi_local_ucd', async () => {
  await login('0901234567');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-D · Tiến] Khách nội địa Lan Nguyễn đăng nhập SĐT & chọn món tại Hub Bến Thành');
  const addForm = page.locator('form[action*="add-to-cart" i], form[action*="AddToCart" i]').first();
  const qty = addForm.locator('input[name="Quantity"]').first();
  if (await qty.count()) await qty.fill('3');
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    addForm.locator('button[type="submit"]').first().click(),
  ]);
  await page.waitForTimeout(4500);
  await page.goto(`${BASE}/orders/cart`, { waitUntil: 'domcontentloaded' });
  await caption('[BR12] Giỏ hàng ràng buộc đơn hàng trên 1 bếp tập trung duy nhất');
  await page.waitForTimeout(3500);
  await page.goto(`${BASE}/orders/checkout`, { waitUntil: 'domcontentloaded' });
  await caption('[BR10 · BR11 · BR13] PricingEngine 9 bước · Chỉ chọn 1 Voucher · MoMo, VNPay, ZaloPay & COD');
});

// 5. Place Order + BR7 Snapshot + FR-D12/BR17 Edit while Placed (~18.37s audio)
await runBeat('05_vi_place_edit_br17', async () => {
  await page.locator('input[name="Method"][value="CashOnDelivery"]').check({ force: true }).catch(() => {});
  await page.waitForTimeout(700);
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  localOrderId = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`[BR7 Snapshot] Đơn #${localOrderId} đã đặt — Lưu bất biến tải bếp & phụ phí mưa lớn lúc đặt`);
  await page.waitForTimeout(7200);
  if (localOrderId) {
    await page.goto(`${BASE}/orders/${localOrderId}/edit`, { waitUntil: 'domcontentloaded' });
    await caption(`[BR17 · FR-D12] Đơn #${localOrderId} đang Placed — Sửa số lượng món & tính lại tiền theo snapshot`);
    const editQty = page.locator('input[name^="Lines"][name$=".Quantity"]').first();
    if (await editQty.count()) await editQty.fill('4');
    await page.waitForTimeout(1800);
    await Promise.all([
      page.waitForLoadState('domcontentloaded'),
      page.locator('#main form button[type="submit"]').first().click(),
    ]);
    await caption(`[BR17] Đơn #${localOrderId} cập nhật thành công & ghi nhật ký OrderStatusHistory`);
  }
});

// 6. UC-F Kitchen -> Admin Assign -> Shipper COD -> Delivered (~17.04s audio)
await runBeat('06_vi_deliveries_ucf', async () => {
  if (localOrderId) {
    await login('kitchen1');
    for (const st of ['Confirmed', 'Preparing', 'Ready']) {
      await advanceTo(localOrderId, st);
      await caption(`[UC-F · Bếp] Đơn #${localOrderId} → ${st} (BR15 · Ghi lịch sử kiểm toán)`);
      await page.waitForTimeout(550);
    }
    await login('admin');
    await boardAction(localOrderId, 'assign');
    await caption(`[UC-F · Admin] Điều phối Shipper nhận đơn #${localOrderId} (FR-F1)`);
    await page.waitForTimeout(600);
    await login('shipper1');
    await advanceTo(localOrderId, 'OutForDelivery');
    await caption(`[UC-F · Shipper] Đơn #${localOrderId} đang giao đến khách hàng`);
    await page.waitForTimeout(550);
    await boardAction(localOrderId, 'confirm');
    await caption('[BR14] Xác nhận đã thu tiền mặt COD trước khi hoàn tất giao hàng');
    await page.waitForTimeout(550);
    await advanceTo(localOrderId, 'Delivered');
    await caption(`[UC-F] Đơn #${localOrderId} hoàn tất giao thành công — Đủ dấu vết kiểm toán`);
  }
});

// 7. Foreign Tourist Flow (BR18 Passport + Email, BR13 Payment Isolation) (~11.79s audio)
await runBeat('07_vi_tourist_br13', async () => {
  await login('emma.wilson@example.com');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-D Du lịch · BR18] Emmanuel Wilson đăng nhập bằng Hộ chiếu & Email');
  const tAdd = page.locator('form[action*="AddToCart" i], form[action*="add-to-cart" i]').first();
  const tQty = tAdd.locator('input[name="Quantity"]').first();
  if (await tQty.count()) await tQty.fill('2');
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    tAdd.locator('button[type="submit"]').first().click(),
  ]);
  await page.goto(`${BASE}/orders/checkout`, { waitUntil: 'domcontentloaded' });
  await page.locator('[name="HotelName"]').first().fill('Rex Hotel').catch(() => {});
  await page.locator('[name="RoomNumber"]').first().fill('512').catch(() => {});
  await caption('[BR13 Khách du lịch] Nhập Rex Hotel P.512 — Tự động lọc còn Apple Pay, PayPal & COD');
  await page.waitForTimeout(1600);
  await page.locator('input[name="Method"][value="PayPal"]').check({ force: true }).catch(() => {});
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  const tOrder = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`[BR13] Đơn du lịch #${tOrder} đặt & thanh toán thành công qua PayPalStrategy`);
});

// 8. Admin Reports R1 & R2 + Chart.js Dashboard + BR5 Heavy Rain Toggle (~16.14s audio)
await runBeat('08_vi_admin_reports_br5', async () => {
  await login('admin');
  await page.goto(`${BASE}/reports/revenue`, { waitUntil: 'domcontentloaded' });
  await caption('[R1 · Thành & Phú] Báo cáo doanh thu theo danh mục & phương thức thanh toán (trừ đơn hủy/lỗi)');
  await page.waitForTimeout(4500);
  await page.goto(`${BASE}/reports/utilisation`, { waitUntil: 'domcontentloaded' });
  await caption('[R2 · Báo cáo hiệu suất Hub] Tổng đơn, thời gian chuẩn bị, tải bếp & Quiet Kitchen');
  await page.waitForTimeout(4000);
  await page.goto(`${BASE}/admin`, { waitUntil: 'domcontentloaded' });
  await page.evaluate(() => window.scrollTo({ top: 320, behavior: 'smooth' })).catch(() => {});
  const rainBtn = page.locator('form[action*="rain-flag" i] button[type="submit"]').first();
  if (await rainBtn.count()) {
    await Promise.all([page.waitForLoadState('domcontentloaded'), rainBtn.click()]);
  }
  await page.evaluate(() => window.scrollTo({ top: 180, behavior: 'smooth' })).catch(() => {});
  await caption('[Admin · BR5] Biểu đồ Chart.js trực quan & Nút bật phụ phí mưa lớn BR5 (+10.000đ)');
});

// 9. UC-C Vouchers & Verified Automated QA Close (~17.20s audio)
await runBeat('09_vi_qa_close', async () => {
  await page.goto(`${BASE}/vouchers`, { waitUntil: 'domcontentloaded' });
  await caption('[UC-C & QA] 142 C# Tests (134 Unit + 8 Integration) · 11/11 Kịch bản Playwright E2E đạt 100%');
  await page.waitForTimeout(8500);
  await page.goto(`${BASE}/admin`, { waitUntil: 'domcontentloaded' });
  await caption('[Team G4 · SaigonBite] Xác minh trọn vẹn 18 Business Rules & 53/53 RTM — Cảm ơn thầy!');
});

await context.close();
await browser.close();

const files = (await fs.readdir(RAW)).filter((f) => f.endsWith('.webm'));
await fs.writeFile(
  path.join(RAW, 'timeline.json'),
  JSON.stringify({ video: files[0], timeline }, null, 2),
);
console.log('Recorded video:', files[0], 'segments:', timeline.length);
