// Part 2 extends the retained Part 1 DOCX using the SE course template.
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { chromium } from './node_modules/playwright-core/index.mjs';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const tmp = path.join(here, '.build/part2-course');
fs.mkdirSync(tmp, {recursive:true});
const chrome = process.env.CHROME_BIN || '/home/towfienes/.cache/ms-playwright/chromium-1194/chrome-linux/chrome';
const browser = await chromium.launch({executablePath:chrome,args:['--no-sandbox']});
try {
  const page = await browser.newPage({deviceScaleFactor:3});
  for (const file of fs.readdirSync(path.join(root,'docs/part2-design/diagrams')).filter(f=>f.endsWith('.svg'))) {
    await page.goto('file://'+path.join(root,'docs/part2-design/diagrams',file));
    await page.evaluate(()=>document.fonts.ready);
    await page.locator('svg').screenshot({path:path.join(tmp,file.replace('.svg','.png'))});
  }
} finally { await browser.close(); }
const runtime='/home/towfienes/.cache/codex-runtimes/codex-primary-runtime/dependencies';
execFileSync(runtime+'/python/bin/python',[path.join(here,'build-course-report.py')],{
  stdio:'inherit',env:{...process.env,PATH:runtime+'/bin/override:'+process.env.PATH},
});
