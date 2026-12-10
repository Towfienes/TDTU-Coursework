import fs from 'node:fs';
import path from 'node:path';
import { chromium } from '../../render/node_modules/playwright-core/index.mjs';

function findChrome() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) {
    return process.env.CHROME_BIN;
  }

  const candidates = [];
  if (process.platform === 'win32') {
    const local = process.env.LOCALAPPDATA || '';
    const pwDir = path.join(local, 'ms-playwright');
    if (fs.existsSync(pwDir)) {
      const dirs = fs.readdirSync(pwDir).filter((d) => d.startsWith('chromium-')).sort().reverse();
      for (const d of dirs) {
        candidates.push(path.join(pwDir, d, 'chrome-win64', 'chrome.exe'));
      }
    }
    candidates.push(
      'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
      'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    );
  } else {
    candidates.push(
      '/home/towfienes/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome',
      '/usr/bin/chromium',
      '/usr/bin/google-chrome',
    );
  }

  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return undefined;
}

export async function launchBrowser() {
  const executablePath = findChrome();
  return chromium.launch({
    ...(executablePath ? { executablePath } : {}),
    args: ['--no-sandbox'],
  });
}
