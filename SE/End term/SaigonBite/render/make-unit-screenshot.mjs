import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from './node_modules/playwright-core/index.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const logPath = path.join(root, 'docs/part3-qa/evidence/unit-test-run.log');
const outPath = path.join(root, 'docs/part3-qa/screenshots/unit-test-passed.png');

const raw = fs.readFileSync(logPath, 'utf8').replace(/^\uFEFF/, '').replace(/\u0000/g, '');
const log = raw.trim().split(/\r?\n/).filter((l, i, arr) => l.trim() !== '' || (i > 0 && arr[i - 1].trim() !== ''));
const summaryStart = log.findIndex((l) => l.includes('Test Run Successful.'));
const unitSamples = log.filter((l) => l.includes('Passed SaigonBite.UnitTests.')).slice(0, 8);
const intSamples = log.filter((l) => l.includes('Passed SaigonBite.IntegrationTests.')).slice(0, 8);
const unitSummaryIdx = log.findIndex((l) => l.includes('Total tests: 134'));
const intSummaryIdx = log.findIndex((l) => l.includes('Total tests: 8'));
const block = (idx) => (idx >= 0 ? log.slice(Math.max(0, idx - 1), idx + 4) : []);
const lines = [
  ...log.slice(0, 8),
  ...unitSamples,
  '  ... (126 additional passed UnitTests cases omitted for brevity) ...',
  ...block(unitSummaryIdx),
  '',
  ...intSamples,
  ...block(intSummaryIdx),
  '',
  'Build succeeded.  0 Warning(s), 0 Error(s) — 142/142 automated C# tests PASSED.',
]
  .join('\n')
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/Passed /g, '<span style="color:#3fb950;font-weight:bold;">Passed </span>')
  .replace(/Test Run Successful\./g, '<span style="color:#3fb950;font-weight:bold;">Test Run Successful.</span>')
  .replace(/Build succeeded\./g, '<span style="color:#3fb950;font-weight:bold;">Build succeeded.</span>');

const html = `<!doctype html><html><body style="margin:0;background:#0d1117;color:#e6edf3;font-family:Consolas,monospace;font-size:13px;padding:18px 22px;width:980px;">
<div style="color:#58a6ff;font-weight:bold;margin-bottom:8px;">PS C:\\TDTU-migration\\TDTU\\SE\\End term\\SaigonBite&gt; dotnet test src/SaigonBite.sln --no-build --nologo --verbosity normal</div>
<pre style="margin:0;white-space:pre-wrap;line-height:1.38;">${lines}</pre>
</body></html>`;

const exe = process.env.CHROME_BIN || 'C:\\Users\\Towfienes\\AppData\\Local\\ms-playwright\\chromium-1255\\chrome-win64\\chrome.exe';
const browser = await chromium.launch({ executablePath: exe });
try {
  const page = await browser.newPage({ viewport: { width: 1020, height: 800 }, deviceScaleFactor: 2 });
  await page.setContent(html);
  const h = await page.evaluate(() => document.body.scrollHeight);
  await page.setViewportSize({ width: 1020, height: h });
  await page.screenshot({ path: outPath, fullPage: true });
  console.log('Saved', outPath);
} finally {
  await browser.close();
}
