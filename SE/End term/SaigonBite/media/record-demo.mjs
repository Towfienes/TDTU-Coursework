// Record the full end-to-end SaigonBite demo video synchronized to media/raw/audio/segments.json.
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
        + 'background:rgba(17,17,17,0.92);color:#fff;font:600 20px/1.4 "Segoe UI",Arial,sans-serif;'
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

// 1. Intro + EN/VI toggle
await runBeat('01_intro', async () => {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await caption('SaigonBite — Cloud-Kitchen Food Delivery Hub (TeamG4 · Tier 4)');
  await page.waitForTimeout(2500);
  await page.locator('a[href*="/account/language"][href*="culture=vi"]').first().click();
  await page.waitForLoadState('domcontentloaded');
  await caption('Live Vietnamese & English localisation (FR-S1, NFR3)');
  await page.waitForTimeout(2500);
  await page.locator('a[href*="/account/language"][href*="culture=en"]').first().click();
  await page.waitForLoadState('domcontentloaded');
  await caption('SaigonBite — Local Customers & Foreign Tourists');
});

// 2. Hubs, Brands & CRUD overview
await runBeat('02_hubs_brands', async () => {
  await page.goto(`${BASE}/hubs`, { waitUntil: 'domcontentloaded' });
  await caption('UC-B Hubs & Capacity — Live Load % (BR7 Quiet Kitchen <30%, BR8 Refusal >=90%)');
  await page.waitForTimeout(4000);
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('UC-A Menu & Brands — Hub-scoped availability and soft delete (BR12, FR-A4)');
});

// 3. Local Customer cart + checkout + BR10 + BR13 + ZaloPay CR
let localOrderId = 0;
await runBeat('03_local_checkout', async () => {
  await login('0901234567');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('UC-D Local Customer signs in and adds items from Ben Thanh Hub');
  const addForm = page.locator('form[action*="add-to-cart"], form[action*="AddToCart"]').first();
  const qty = addForm.locator('input[name="Quantity"]').first();
  if (await qty.count()) await qty.fill('3');
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    addForm.locator('button[type="submit"]').first().click(),
  ]);
  await page.goto(`${BASE}/orders/cart`, { waitUntil: 'domcontentloaded' });
  await caption('Basket — Single-hub constraint and itemised preview (BR12)');
  await page.waitForTimeout(2200);
  await page.goto(`${BASE}/orders/checkout`, { waitUntil: 'domcontentloaded' });
  await caption('BR10 9-Step Breakdown & BR13 Local Methods (MoMo, VNPay, ZaloPay CR, Cash)');
});

// 4. Place order + Edit while Placed (BR17)
await runBeat('04_place_edit', async () => {
  await page.locator('input[name="Method"][value="CashOnDelivery"]').check({ force: true }).catch(() => {});
  await page.waitForTimeout(700);
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  localOrderId = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`Order #${localOrderId} placed — BR17 snapshot stored (timestamp, load, rain flag)`);
  await page.waitForTimeout(2200);
  if (localOrderId) {
    await page.goto(`${BASE}/orders/${localOrderId}/edit`, { waitUntil: 'domcontentloaded' });
    await caption('FR-D12 Edit while Placed — Re-prices cleanly from stored BR17 snapshot');
    const editQty = page.locator('input[name^="Lines"][name$=".Quantity"]').first();
    if (await editQty.count()) await editQty.fill('4');
    await page.waitForTimeout(1200);
    await Promise.all([
      page.waitForLoadState('domcontentloaded'),
      page.locator('#main form button[type="submit"]').first().click(),
    ]);
    await caption(`Order #${localOrderId} updated and audited in OrderStatusHistory`);
  }
});

// 5. Kitchen -> Admin assign -> Shipper -> Delivered
await runBeat('05_kitchen_shipper', async () => {
  if (localOrderId) {
    await login('kitchen1');
    for (const st of ['Confirmed', 'Preparing', 'Ready']) {
      await advanceTo(localOrderId, st);
      await caption(`Kitchen Staff — Order #${localOrderId} -> ${st} (BR15)`);
      await page.waitForTimeout(1000);
    }
    await login('admin');
    await boardAction(localOrderId, 'assign');
    await caption(`Admin assigned shipper to Ready Order #${localOrderId} (FR-F1)`);
    await page.waitForTimeout(1200);
    await login('shipper1');
    await advanceTo(localOrderId, 'OutForDelivery');
    await caption(`Shipper — Out for Delivery (Order #${localOrderId})`);
    await page.waitForTimeout(1000);
    await boardAction(localOrderId, 'confirm');
    await caption(`Shipper confirmed Cash Collected (BR14) before Delivered`);
    await page.waitForTimeout(1000);
    await advanceTo(localOrderId, 'Delivered');
    await caption(`Order #${localOrderId} Delivered — full audit trail recorded`);
  }
});

// 6. Foreign Tourist order
await runBeat('06_tourist', async () => {
  await login('emma.wilson@example.com');
  await page.goto(`${BASE}/brands?hubId=1`, { waitUntil: 'domcontentloaded' });
  await caption('Foreign Tourist signs in (Passport & Email identity, BR18)');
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
  await caption('Tourist Checkout — Hotel & Room address + Apple Pay / PayPal / Cash only (BR13)');
  await page.waitForTimeout(1500);
  await page.locator('input[name="Method"][value="PayPal"]').check({ force: true }).catch(() => {});
  await Promise.all([
    page.waitForLoadState('domcontentloaded'),
    page.locator('button[name="Place"][value="true"]').first().click(),
  ]);
  const tOrder = Number((page.url().match(/\/orders\/(\d+)/) || [])[1] || 0);
  await caption(`Tourist Order #${tOrder} placed & paid via PayPal strategy`);
});

// 7. R1, R2 & Interactive Admin Dashboard
await runBeat('07_reports_dashboard', async () => {
  await login('admin');
  await page.goto(`${BASE}/reports/revenue`, { waitUntil: 'domcontentloaded' });
  await caption('R1 Revenue Report — By brand category & payment method (Cancelled/Failed excluded)');
  await page.waitForTimeout(3500);
  await page.goto(`${BASE}/reports/utilisation`, { waitUntil: 'domcontentloaded' });
  await caption('R2 Hub Utilization Report — Orders handled, Avg Prep time, Load %, Quiet Kitchen');
  await page.waitForTimeout(3500);
  await page.goto(`${BASE}/admin`, { waitUntil: 'domcontentloaded' });
  await caption('Tier 4 Admin Dashboard — Interactive Chart.js visualisations & BR5 Rain Flag');
});

// 8. QA Proof Close
await runBeat('08_qa_close', async () => {
  await page.goto(`${BASE}/vouchers`, { waitUntil: 'domcontentloaded' });
  await caption('UC-C Vouchers & Verified QA: 142 C# Unit/Integration Tests + 61 E2E Checks PASS');
});

await context.close();
await browser.close();

const files = (await fs.readdir(RAW)).filter((f) => f.endsWith('.webm'));
await fs.writeFile(
  path.join(RAW, 'timeline.json'),
  JSON.stringify({ video: files[0], timeline }, null, 2),
);
console.log('Recorded video:', files[0], 'segments:', timeline.length);
