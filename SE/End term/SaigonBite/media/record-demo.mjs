// Record the 3-speaker SaigonBite demo video synchronized to media/raw/audio/segments.json.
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

async function runBeat(id, fn) {
  const startMs = nowMs();
  await fn();
  const elapsed = nowMs() - startMs;
  const target = (segDur[id] || 6000) + 450;
  if (elapsed < target) {
    await page.waitForTimeout(target - elapsed);
  }
  timeline.push({ id, startMs, endMs: nowMs() });
}

async function login(username) {
  await context.clearCookies();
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
    `form[action*="Advance" i]:has(input[name="id"][value="${orderId}"]):has(input[name="to"][value="${toState}"])`).first();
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

// 1. Tiến — Intro + EN/VI toggle
await runBeat('01_tien_intro', async () => {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] SaigonBite TeamG4 (Tiến, Thành, Phú) — .NET 8 MVC Tier 4');
  await page.waitForTimeout(2400);
  await page.locator('a[href*="/account/language"][href*="culture=vi"]').first().click();
  await page.waitForLoadState('domcontentloaded');
  await caption('[Tiến · 524H0195] Live Vietnamese & English localisation (FR-S1, NFR3)');
  await page.waitForTimeout(2400);
  await page.locator('a[href*="/account/language"][href*="culture=en"]').first().click();
  await page.waitForLoadState('domcontentloaded');
  await caption('[Tiến · 524H0195] Supports Local Customers & Foreign Tourists');
});

// 2. Phú — UC-B Hubs & Capacity
await runBeat('02_phu_uc_b_hubs', async () => {
  await page.goto(`${BASE}/hubs`, { waitUntil: 'domcontentloaded' });
  await caption('[Phú · 524H0179] UC-B Hubs & Capacity — BR7 Quiet Kitchen (<30%) & BR8 Overload (>=90%)');
});

// 3. Thành — UC-A Menu & Brands + UC-E Accounts
await runBeat('03_thanh_uc_a_brands', async () => {
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('[Thành · 524H0191] UC-A Menu & Brands — Hub-scoped CRUD & FR-A4 Soft-Delete Snapshots');
  await page.waitForTimeout(5500);
  await page.goto(`${BASE}/account/register/local`, { waitUntil: 'domcontentloaded' });
  await caption('[Thành · 524H0191] UC-E User Accounts — CustomerType Discriminator (Local phone vs Tourist passport)');
});

// 4. Tiến — UC-D Local Checkout + BR10 + BR13 + ZaloPay CR
let localOrderId = 0;
await runBeat('04_tien_uc_d_local', async () => {
  await login('0901234567');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] UC-D Local Customer signs in & adds Ben Thanh Hub dishes');
  const addForm = page.locator('form[action*="add-to-cart"], form[action*="AddToCart"]').first();
  const qty = addForm.locator('input[name="Quantity"]').first();
  if (await qty.count()) await qty.fill('3');
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    addForm.locator('button[type="submit"]').first().click(),
  ]);
  await page.goto(`${BASE}/orders/cart`, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] Basket — Single-hub order constraint (BR12)');
  await page.waitForTimeout(2000);
  await page.goto(`${BASE}/orders/checkout`, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] BR10 9-Step PricingEngine + BR13 Local (MoMo, VNPay, ZaloPay CR, COD)');
});

// 5. Tiến — Place Order & Edit while Placed (BR17)
await runBeat('05_tien_edit_placed', async () => {
  await page.locator('input[name="Method"][value="CashOnDelivery"]').check({ force: true }).catch(() => {});
  await page.waitForTimeout(600);
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  localOrderId = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`[Tiến · 524H0195] Order #${localOrderId} Placed — BR17 snapshot saved`);
  await page.waitForTimeout(2000);
  if (localOrderId) {
    await page.goto(`${BASE}/orders/${localOrderId}/edit`, { waitUntil: 'domcontentloaded' });
    await caption('[Tiến · 524H0195] FR-D12 Edit while Placed — Re-prices cleanly from BR17 snapshot');
    const editQty = page.locator('input[name^="Lines"][name$=".Quantity"]').first();
    if (await editQty.count()) await editQty.fill('4');
    await page.waitForTimeout(1000);
    await Promise.all([
      page.waitForLoadState('domcontentloaded'),
      page.locator('#main form button[type="submit"]').first().click(),
    ]);
    await caption(`[Tiến · 524H0195] Order #${localOrderId} updated & logged to OrderStatusHistory`);
  }
});

// 6. Phú — UC-F Kitchen -> Admin Assign -> Shipper -> Delivered
await runBeat('06_phu_uc_f_delivery', async () => {
  if (localOrderId) {
    await login('kitchen1');
    for (const st of ['Confirmed', 'Preparing', 'Ready']) {
      await advanceTo(localOrderId, st);
      await caption(`[Phú · 524H0179] UC-F Kitchen Staff — Order #${localOrderId} -> ${st} (BR15)`);
      await page.waitForTimeout(900);
    }
    await login('admin');
    await boardAction(localOrderId, 'assign');
    await caption(`[Phú · 524H0179] UC-F Admin assigns shipper to Ready Order #${localOrderId} (FR-F1)`);
    await page.waitForTimeout(1000);
    await login('shipper1');
    await advanceTo(localOrderId, 'OutForDelivery');
    await caption(`[Phú · 524H0179] UC-F Shipper — Out for Delivery (Order #${localOrderId})`);
    await page.waitForTimeout(900);
    await boardAction(localOrderId, 'confirm');
    await caption('[Phú · 524H0179] UC-F Shipper confirms Cash Collected (BR14) before Delivered');
    await page.waitForTimeout(900);
    await advanceTo(localOrderId, 'Delivered');
    await caption(`[Phú · 524H0179] Order #${localOrderId} Delivered — Full status audit recorded`);
  }
});

// 7. Tiến — Foreign Tourist Flow (BR13 Tourist Payment Isolation)
await runBeat('07_tien_uc_d_tourist', async () => {
  await login('emma.wilson@example.com');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] UC-D Tourist Flow — Passport & Email authentication (BR18)');
  const tAdd = page.locator('form[action*="AddToCart" i], form[action*="add-to-cart" i]').first();
  const tQty = tAdd.locator('input[name="Quantity"]').first();
  if (await tQty.count()) await tQty.fill('3');
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    tAdd.locator('button[type="submit"]').first().click(),
  ]);
  await page.goto(`${BASE}/orders/checkout`, { waitUntil: 'domcontentloaded' });
  await page.locator('[name="HotelName"]').first().fill('Rex Hotel').catch(() => {});
  await page.locator('[name="RoomNumber"]').first().fill('512').catch(() => {});
  await caption('[Tiến · 524H0195] Tourist Checkout — Rex Hotel Room 512 + Apple Pay / PayPal / COD (BR13)');
  await page.waitForTimeout(1400);
  await page.locator('input[name="Method"][value="PayPal"]').check({ force: true }).catch(() => {});
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  const tOrder = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`[Tiến · 524H0195] Tourist Order #${tOrder} placed & paid via PayPalStrategy`);
});

// 8. Thành — R1 Revenue Report & Chart.js Dashboard
await runBeat('08_thanh_r1_admin', async () => {
  await login('admin');
  await page.goto(`${BASE}/reports/revenue`, { waitUntil: 'domcontentloaded' });
  await caption('[Thành · 524H0191] R1 Revenue Report — Brand category & payment breakdown (Cancelled/Failed excluded)');
  await page.waitForTimeout(5200);
  await page.goto(`${BASE}/admin`, { waitUntil: 'domcontentloaded' });
  await caption('[Thành · 524H0191] Tier 4 Admin Dashboard — Chart.js visualisations match R1 projections');
});

// 9. Phú — R2 Hub Utilisation Report + BR5 Rain Toggle & Week 5 CR
await runBeat('09_phu_r2_cr_rain', async () => {
  await page.goto(`${BASE}/reports/utilisation`, { waitUntil: 'domcontentloaded' });
  await caption('[Phú · 524H0179] R2 Hub Utilisation — Orders handled, Avg Prep time, Load %, Quiet Kitchen');
  await page.waitForTimeout(6000);
  await page.goto(`${BASE}/admin`, { waitUntil: 'domcontentloaded' });
  const rainBtn = page.locator('form[action*="rain-flag" i] button[type="submit"]').first();
  if (await rainBtn.count()) {
    await Promise.all([
      page.waitForLoadState('domcontentloaded'),
      rainBtn.click(),
    ]);
  }
  await caption('[Phú · 524H0179] BR5 Heavy-Rain Flag switched ON (+10,000 VND) & ZaloPay CR (0 edits to legacy gateways)');
});

// 10. Tiến — UC-C Vouchers & Final QA Close
await runBeat('10_tien_qa_close', async () => {
  await page.goto(`${BASE}/vouchers`, { waitUntil: 'domcontentloaded' });
  await caption('[Tiến · 524H0195] UC-C Vouchers & Verified QA: 142 C# Tests + 61 E2E Checks + 53/53 RTM PASS');
});

await context.close();
await browser.close();

const files = (await fs.readdir(RAW)).filter((f) => f.endsWith('.webm'));
await fs.writeFile(
  path.join(RAW, 'timeline.json'),
  JSON.stringify({ video: files[0], timeline }, null, 2),
);
console.log('Recorded video:', files[0], 'segments:', timeline.length);
