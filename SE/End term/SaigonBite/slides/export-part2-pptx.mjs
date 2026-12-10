// Export the measured Part 2 deck as editable PowerPoint text, lines, fills and images.
// Diagrams and screenshots are rasterised from the rendered slide, so the PPTX matches the PDF.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { chromium } from '../render/node_modules/playwright-core/index.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const runtime =
  '/home/towfienes/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json';
const PptxGenJS = createRequire(runtime)('pptxgenjs');

const CHROME =
  process.env.CHROME_BIN ||
  '/home/towfienes/.cache/ms-playwright/chromium-1194/chrome-linux/chrome';

const browser = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
const page = await browser.newPage({ deviceScaleFactor: 2 });
await page.goto('file://' + path.join(here, 'part2-deck.html'));
await page.evaluate(() => document.fonts.ready);

// Rasterise every <img> as it is rendered on the slide.
const handles = await page.$$('.slide img');
const images = [];
for (const el of handles) {
  const png = await el.screenshot({ type: 'png' });
  images.push({ data: 'data:image/png;base64,' + png.toString('base64') });
}

const slides = await page.evaluate(() => {
  const allImgs = [...document.querySelectorAll('.slide img')];
  return [...document.querySelectorAll('.slide')].map((section) => {
    const bounds = section.getBoundingClientRect();
    const rect = (r) => ({
      x: (r.left - bounds.left) / 96,
      y: (r.top - bounds.top) / 96,
      w: r.width / 96,
      h: r.height / 96,
    });
    const hex = (c) => {
      const m = c.match(/\d+/g);
      return m ? m.slice(0, 3).map((v) => (+v).toString(16).padStart(2, '0')).join('') : '000000';
    };

    const shapes = [];
    for (const el of section.querySelectorAll('*')) {
      if (el.tagName === 'IMG') continue;
      const r = rect(el.getBoundingClientRect());
      const s = getComputedStyle(el);
      if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' && s.backgroundColor !== 'rgb(255, 255, 255)') {
        shapes.push({ ...r, fill: hex(s.backgroundColor) });
      }
      for (const side of ['Top', 'Bottom', 'Left', 'Right']) {
        const width = parseFloat(s['border' + side + 'Width']);
        if (width > 0) {
          const horizontal = side === 'Top' || side === 'Bottom';
          shapes.push({
            x: r.x + (side === 'Right' ? r.w : 0),
            y: r.y + (side === 'Bottom' ? r.h : 0),
            w: horizontal ? r.w : 0,
            h: horizontal ? 0 : r.h,
            line: hex(s['border' + side + 'Color']),
            width: width * 0.75,
          });
        }
      }
    }

    const texts = [];
    const walker = document.createTreeWalker(section, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const style = getComputedStyle(node.parentElement);
      let run = null;
      const flush = () => {
        if (run && run.text.trim()) {
          texts.push({
            ...run,
            text: run.text.replace(/\s+/g, ' '),
            fontSize: parseFloat(style.fontSize) * 0.75,
            bold: parseInt(style.fontWeight) >= 600,
            italic: style.fontStyle === 'italic',
            color: hex(style.color),
          });
        }
        run = null;
      };
      for (let i = 0; i < node.length; i++) {
        const range = document.createRange();
        range.setStart(node, i);
        range.setEnd(node, i + 1);
        const box = range.getBoundingClientRect();
        if (!box.width || !box.height) continue;
        const r = rect(box);
        const char = style.textTransform === 'uppercase' ? node.textContent[i].toUpperCase() : node.textContent[i];
        if (run && Math.abs(run.y - r.y) < 0.01) {
          run.text += char;
          run.w = r.x + r.w - run.x;
        } else {
          flush();
          run = { ...r, text: char };
        }
      }
      flush();
    }

    return {
      texts,
      shapes,
      images: [...section.querySelectorAll('img')].map((el) => ({
        ...rect(el.getBoundingClientRect()),
        idx: allImgs.indexOf(el),
      })),
    };
  });
});
await browser.close();

const pptx = new PptxGenJS();
pptx.defineLayout({ name: 'TDTU', width: 40 / 3, height: 7.5 });
pptx.layout = 'TDTU';
pptx.author = 'SaigonBite team';
pptx.subject = 'Part 2 Design Review';
pptx.title = 'SaigonBite — Presentation 2';
pptx.lang = 'en-GB';

const notes = await fs.readFile(path.join(here, 'Part2_SpeakerNotes_VI.md'), 'utf8');
const notesFor = (i) => {
  const start = notes.indexOf(`## Slide ${i + 1} — `);
  if (start < 0) return '';
  const next = notes.indexOf(`## Slide ${i + 2} — `, start + 1);
  const end = next > 0 ? next : notes.indexOf('## Rehearsal', start);
  return notes.slice(start, end < 0 ? undefined : end).trim();
};
const rehearsal = notes.indexOf('## Rehearsal');

for (const [i, model] of slides.entries()) {
  const slide = pptx.addSlide();
  slide.background = { color: 'FFFFFF' };

  for (const s of model.shapes) {
    slide.addShape(s.line ? 'line' : 'rect', {
      x: s.x, y: s.y, w: s.w, h: s.h,
      line: s.line ? { color: s.line, width: s.width } : { transparency: 100 },
      ...(s.fill ? { fill: { color: s.fill } } : {}),
    });
  }
  for (const img of model.images) {
    if (!images[img.idx]) continue;
    slide.addImage({ x: img.x, y: img.y, w: img.w, h: img.h, data: images[img.idx].data });
  }
  for (const t of model.texts) {
    slide.addText(t.text, {
      x: t.x, y: t.y - 0.015, w: t.w + 0.05,
      h: Math.max(t.h + 0.03, (t.fontSize / 72) * 1.3),
      fontFace: 'Times New Roman', fontSize: t.fontSize, bold: t.bold, italic: t.italic,
      color: t.color, margin: 0, valign: 'top', paraSpaceAfterPt: 0,
      lineSpacingMultiple: 1, wrap: false, breakLine: false,
    });
  }
  slide.addNotes(notesFor(i) + (i === slides.length - 1 && rehearsal > 0 ? '\n\n' + notes.slice(rehearsal).trim() : ''));
}

await pptx.writeFile({ fileName: path.join(here, 'Part2_DesignReview.pptx') });
console.log(`Exported ${slides.length} editable slides with Vietnamese speaker notes`);
