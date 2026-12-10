// Part 2 Design Review deck in the TDTU academic format (see .agents/skills/tdtu-presentation).
// Native, editable PowerPoint objects only: text, tables, shapes and real images.
// Run: node build-part2-tdtu-deck.mjs  ->  Part2_DesignReview_TDTU.pptx + Part2_SpeakerNotes_VI.md
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const here = path.dirname(fileURLToPath(import.meta.url));
const runtime =
  '/home/towfienes/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json';
const PptxGenJS = createRequire(runtime)('pptxgenjs');
const A = (f) => path.join(here, 'part2-tdtu-assets', f);

const FIGMA = 'https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=11-615';
const FONT = 'Arial';
const INK = '000000';
const GRAY = '595959';
const LINE = '7F7F7F';
const HEAD_FILL = 'EDEDED';

const pptx = new PptxGenJS();
pptx.defineLayout({ name: 'TDTU', width: 40 / 3, height: 7.5 });
pptx.layout = 'TDTU';
pptx.author = 'TeamG4';
pptx.subject = 'Part 2 Design Review';
pptx.title = 'SaigonBite Part 2 Design Review';
pptx.lang = 'en-GB';

const TOTAL = 12;
const SPEAKER = {
  tien: 'Ngô Lâm Tiến',
  thanh: 'Nguyễn Công Thành',
  phu: 'Nguyễn Trọng Phú',
};

// ---------- shared pieces ----------
function frame(slide, n, title) {
  slide.background = { color: 'FFFFFF' };
  slide.addImage({ path: A('logo.png'), x: 0.44, y: 0.21, w: 1.646, h: 0.91 });
  slide.addText(title, {
    x: 2.5, y: 0.3, w: 10.4, h: 0.8, fontFace: FONT, fontSize: 32, bold: true,
    color: INK, valign: 'middle', margin: 0, fit: 'shrink',
  });
  slide.addShape(pptx.ShapeType.line, { x: 0.44, y: 1.31, w: 12.45, h: 0, line: { color: INK, width: 1.25 } });
  slide.addText('SaigonBite Part 2 Design Review', {
    x: 0.44, y: 7.08, w: 6, h: 0.28, fontFace: FONT, fontSize: 12, color: GRAY, margin: 0, valign: 'middle',
  });
  slide.addText(`${n} / ${TOTAL}`, {
    x: 11.4, y: 7.08, w: 1.49, h: 0.28, fontFace: FONT, fontSize: 12, color: GRAY, margin: 0,
    align: 'right', valign: 'middle',
  });
}

const box = (slide, text, o) =>
  slide.addText(text, {
    fontFace: FONT, fontSize: 20, color: INK, align: 'center', valign: 'middle', margin: 0.05,
    shape: pptx.ShapeType.rect, fill: { color: 'FFFFFF' }, line: { color: INK, width: 1.25 },
    ...o,
  });

const arrow = (slide, x1, y1, x2, y2, o = {}) =>
  slide.addShape(pptx.ShapeType.line, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color: INK, width: 1.5, endArrowType: 'triangle', ...o },
  });

const label = (slide, text, o) =>
  slide.addText(text, { fontFace: FONT, fontSize: 18, color: INK, margin: 0, valign: 'middle', ...o });

// A heading plus one short sentence, used on the right-hand side of diagram slides.
function point(slide, x, y, w, head, body) {
  slide.addText(head, { x, y, w, h: 0.4, fontFace: FONT, fontSize: 22, bold: true, color: INK, margin: 0, valign: 'top' });
  slide.addText(body, { x, y: y + 0.42, w, h: 0.95, fontFace: FONT, fontSize: 20, color: INK, margin: 0, valign: 'top' });
}

const cell = (text, o = {}) => ({ text, options: { fontFace: FONT, fontSize: 20, color: INK, valign: 'middle', ...o } });
const head = (text, o = {}) => cell(text, { bold: true, fill: { color: HEAD_FILL }, ...o });
const tableBorder = { type: 'solid', pt: 0.75, color: LINE };

const notes = [];
const add = (n, title, speaker, time, say, vi) => notes.push({ n, title, speaker, time, say, vi });

// ---------- 1 cover ----------
{
  const s = pptx.addSlide();
  s.background = { color: 'FFFFFF' };
  s.addImage({ path: A('logo.png'), x: 0.44, y: 0.3, w: 2.53, h: 1.4 });
  s.addText('TON DUC THANG UNIVERSITY', { x: 3.3, y: 0.55, w: 9.5, h: 0.45, fontFace: FONT, fontSize: 24, bold: true, color: INK, margin: 0 });
  s.addText('Faculty of Information Technology', { x: 3.3, y: 1.05, w: 9.5, h: 0.4, fontFace: FONT, fontSize: 20, color: GRAY, margin: 0 });
  s.addShape(pptx.ShapeType.line, { x: 0.44, y: 1.95, w: 12.45, h: 0, line: { color: INK, width: 1.25 } });
  s.addText('SaigonBite', { x: 0.7, y: 2.25, w: 11.5, h: 1.0, fontFace: FONT, fontSize: 54, bold: true, color: INK, margin: 0 });
  s.addText('Part 2: Software Design, Architecture and UI/UX', { x: 0.7, y: 3.3, w: 11.5, h: 0.55, fontFace: FONT, fontSize: 28, color: INK, margin: 0 });
  s.addText('Design Review presentation', { x: 0.7, y: 3.9, w: 11.5, h: 0.45, fontFace: FONT, fontSize: 22, color: GRAY, margin: 0 });
  s.addTable(
    [
      [cell('524H0195', { color: GRAY }), cell(SPEAKER.tien)],
      [cell('524H0191', { color: GRAY }), cell(SPEAKER.thanh)],
      [cell('524H0179', { color: GRAY }), cell(SPEAKER.phu)],
    ],
    { x: 0.7, y: 4.65, w: 6.6, colW: [1.6, 5.0], rowH: 0.42, border: { type: 'none' }, margin: [0, 0, 0, 0] },
  );
  s.addText(
    [
      { text: 'Introduction to Software Engineering, Semester 1, 2026-2027, Team G4', options: { breakLine: true } },
      { text: 'Advisor: ThS. Phạm Thái Kỳ Trung' },
    ],
    { x: 0.7, y: 6.15, w: 11.8, h: 0.75, fontFace: FONT, fontSize: 18, color: GRAY, margin: 0, valign: 'top', paraSpaceAfter: 4 },
  );
  s.addText(`1 / ${TOTAL}`, { x: 11.4, y: 7.08, w: 1.49, h: 0.28, fontFace: FONT, fontSize: 12, color: GRAY, margin: 0, align: 'right' });
  add(1, 'Title', 'Tiến', '0:00 to 0:20',
    'Good morning. This is the design that turns our requirements into a working structure. I am Tiến; with me are Thành and Phú. We will walk through the structure, the behaviour, the architecture and the Figma prototype, and each of us will answer for our own use case.',
    'Chào, giới thiệu 3 người, nêu 4 phần sẽ trình bày. Không đọc tên trường và không đọc mã số.');
}

// ---------- 2 outline ----------
{
  const s = pptx.addSlide();
  frame(s, 2, 'Presentation outline');
  s.addTable(
    [
      [head('Part'), head('What we present'), head('Speaker')],
      [cell('Structure', { bold: true }), cell('Use case model, CRC cards, database design'), cell(SPEAKER.thanh)],
      [cell('Behaviour', { bold: true }), cell('Order lifecycle, payment Strategy'), cell(SPEAKER.tien)],
      [cell('Architecture', { bold: true }), cell('Three tiers, where pricing lives, quality attributes'), cell(SPEAKER.tien)],
      [cell('Prototype', { bold: true }), cell('Figma design stages and live demo'), cell(SPEAKER.phu)],
    ],
    { x: 0.72, y: 1.85, w: 11.9, colW: [2.4, 6.5, 3.0], rowH: 0.7, border: tableBorder, margin: [0, 0.12, 0, 0.12], fontSize: 22 },
  );
  s.addText('Each member answers questions on their own use case.', {
    x: 0.72, y: 5.75, w: 11.9, h: 0.45, fontFace: FONT, fontSize: 24, bold: true, color: INK, margin: 0,
  });
  s.addText('D Orders: Tiến. A Menu and Brands: Thành. B Hubs and Capacity: Phú.', {
    x: 0.72, y: 6.25, w: 11.9, h: 0.4, fontFace: FONT, fontSize: 20, color: INK, margin: 0,
  });
  add(2, 'Outline', 'Tiến', '0:20 to 0:40',
    'Four parts. Thành takes the structure, I take the behaviour and the architecture, and Phú closes with the Figma prototype and a live demo. The use case owners are on the slide.',
    'Slide định hướng, nói đúng 20 giây rồi chuyển ngay sang Thành.');
}

// ---------- 3 use case model ----------
{
  const s = pptx.addSlide();
  frame(s, 3, 'Overall use case model');
  s.addImage({ path: A('use-case-overall.png'), x: 0.6, y: 1.5, w: 5.5, h: 4.9 });
  point(s, 6.9, 1.75, 5.9, 'One abstract Customer', 'Local Customer and Foreign Tourist inherit every customer use case.');
  point(s, 6.9, 3.45, 5.9, 'Two types differ in three places', 'Registration, payment methods and address format.');
  point(s, 6.9, 5.15, 5.9, 'Six use cases, one owner each', 'D and C: Tiến. A and E: Thành. B and F: Phú.');
  label(s, 'Figure 2.1.1 of the report', { x: 0.6, y: 6.5, w: 5.5, h: 0.3, fontSize: 12, color: GRAY });
  add(3, 'Overall use case model', 'Thành', '0:40 to 1:30',
    'One abstract Customer and two concrete types. This is a design decision, not a drawing. The two types register differently, may use different payment methods, and write addresses differently. A local customer gives a mobile number; a tourist gives a passport, a nationality and an email. The schema follows the diagram: one Users table with a discriminator and one profile table per type. Two customer tables would force a union in the revenue report.',
    'Chỉ vào hình khi nói "abstract Customer". Câu chốt: hai bảng khách hàng sẽ buộc báo cáo phải union. Nói rõ chủ sở hữu 6 use case.');
}

// ---------- 4 order lifecycle ----------
{
  const s = pptx.addSlide();
  frame(s, 4, 'Order lifecycle');
  const bw = 1.9, bh = 0.7, y1 = 2.1;
  const xs = [0.75, 3.25, 5.75, 8.25, 10.75];
  const names = ['Placed', 'Confirmed', 'Preparing', 'Ready', 'Out for Delivery'];
  names.forEach((t, i) => box(s, t, { x: xs[i], y: y1, w: bw, h: bh }));
  const actors = ['Kitchen', 'Kitchen', 'Kitchen', 'Shipper'];
  actors.forEach((a, i) => {
    arrow(s, xs[i] + bw, y1 + bh / 2, xs[i + 1], y1 + bh / 2);
    label(s, a, { x: xs[i] + bw - 0.1, y: y1 - 0.42, w: 0.8, h: 0.35, align: 'center', fontSize: 16 });
  });
  // Cancelled branch
  const y2 = 4.15;
  box(s, 'Cancelled', { x: 1.45, y: y2, w: 3.0, h: bh, line: { color: INK, width: 3 } });
  arrow(s, xs[0] + bw / 2, y1 + bh, xs[0] + bw / 2, y2);
  arrow(s, xs[1] + bw / 2, y1 + bh, xs[1] + bw / 2, y2);
  label(s, 'Customer, Kitchen', { x: 1.8, y: 3.05, w: 2.3, h: 0.35, fontSize: 16 });
  label(s, 'Customer, Admin', { x: 4.3, y: 3.05, w: 2.3, h: 0.35, fontSize: 16 });
  // Delivery outcomes
  box(s, 'Delivered', { x: 8.4, y: y2, w: 1.9, h: bh, line: { color: INK, width: 3 } });
  box(s, 'Failed', { x: 10.9, y: y2, w: 1.8, h: bh, line: { color: INK, width: 3 } });
  arrow(s, xs[4] + bw / 2, y1 + bh, 9.35, y2);
  arrow(s, xs[4] + bw / 2, y1 + bh, 11.8, y2);
  label(s, 'Shipper', { x: 9.5, y: 3.05, w: 1.0, h: 0.35, fontSize: 16 });
  label(s, 'Shipper', { x: 12.0, y: 3.05, w: 0.9, h: 0.35, fontSize: 16 });
  label(s, 'Terminal states have a bold border. No transition leaves them.', { x: 0.75, y: 5.05, w: 11.9, h: 0.35, fontSize: 18, color: GRAY });
  const bullets = [
    'The service layer judges every transition and refuses an illegal one with 409 or 422.',
    'A cash order becomes Delivered only after the shipper confirms the cash collected.',
  ];
  s.addText(bullets.map((t) => ({ text: t, options: { bullet: true, breakLine: true } })), {
    x: 0.75, y: 5.5, w: 11.9, h: 1.3, fontFace: FONT, fontSize: 22, color: INK, margin: 0, valign: 'top', paraSpaceAfter: 8,
  });
  add(4, 'Order lifecycle', 'Tiến', '1:30 to 2:30',
    'Eight states and eight permitted transitions. Each arrow names the actor who may take it. Delivered, Cancelled and Failed are terminal. The important claim is where this is enforced: the service layer refuses an illegal transition and returns 409 or 422; hiding a button is not enough. A refused attempt writes no history row. For a cash order, the shipper must confirm the cash collected before the order can become Delivered.',
    'Đây là slide ăn điểm. Đi theo mũi tên từ trái sang phải, đừng đọc cả 8 chuyển tiếp thành tiếng. Nhấn: máy trạng thái là nơi phán quyết, không phải giao diện.');
}

// ---------- 5 CRC cards ----------
{
  const s = pptx.addSlide();
  frame(s, 5, 'CRC cards');
  const cards = [
    ['PricingEngine', 'Apply the nine BR10 steps and reject BR1, BR2, BR8 and BR12 failures. No input or output, no state.', 'PriceContext, PriceResult'],
    ['OrderStateMachine', 'Decide whether an actor may move an order from one state to another. Knows the eight legal pairs.', 'OrderStatus, ActorRole'],
    ['IPaymentStrategy', 'Say which customer types may use the method, then charge. One implementation per method.', 'Five payment strategies'],
    ['OrderService', 'Snapshot and price the order, save it with its history, refuse what the state machine rejects.', 'PricingEngine, resolver'],
  ];
  const pos = [[0.72, 1.65], [6.85, 1.65], [0.72, 4.2], [6.85, 4.2]];
  cards.forEach(([name, resp, collab], i) => {
    const [x, y] = pos[i];
    s.addShape(pptx.ShapeType.rect, { x, y, w: 5.75, h: 2.4, fill: { color: 'FFFFFF' }, line: { color: INK, width: 1.25 } });
    s.addText(name, { x: x + 0.2, y: y + 0.12, w: 5.35, h: 0.45, fontFace: FONT, fontSize: 24, bold: true, color: INK, margin: 0 });
    s.addShape(pptx.ShapeType.line, { x, y: y + 0.65, w: 5.75, h: 0, line: { color: LINE, width: 0.75 } });
    s.addText(
      [
        { text: 'Responsibility  ', options: { bold: true } },
        { text: resp, options: { breakLine: true } },
        { text: 'Collaborators  ', options: { bold: true } },
        { text: collab },
      ],
      { x: x + 0.2, y: y + 0.75, w: 5.35, h: 1.55, fontFace: FONT, fontSize: 18, color: INK, margin: 0, valign: 'top', paraSpaceAfter: 6 },
    );
  });
  label(s, 'Four of the thirteen responsibility groups. The full set is in section 2.4.1 of the report.', { x: 0.72, y: 6.7, w: 11.9, h: 0.3, fontSize: 14, color: GRAY });
  add(5, 'CRC cards', 'Thành', '2:30 to 3:15',
    'We wrote the CRC cards before the class diagram: responsibilities and collaborators, no attributes. Four are shown; the report has thirteen responsibility groups. PricingEngine calculates and returns the reasons a calculation is forbidden. It has no input or output and no state. OrderStateMachine answers one question: may this actor move this order from here to there. That discipline decided the classes before any table was drawn.',
    'Nhấn: không thẻ CRC nào nhắc đến cơ sở dữ liệu. Nếu bị hỏi CRC để làm gì: buộc nhóm quyết định trách nhiệm trước khi tranh luận về cột và kiểu dữ liệu.');
}

// ---------- 6 payment Strategy ----------
{
  const s = pptx.addSlide();
  frame(s, 6, 'Payments as a Strategy');
  box(s, 'OrderService', { x: 0.9, y: 1.7, w: 3.2, h: 0.8 });
  box(s, 'Payment resolver', { x: 5.07, y: 1.7, w: 3.2, h: 0.8 });
  box(s, '<<interface>> IPaymentStrategy', { x: 9.23, y: 1.7, w: 3.2, h: 0.8, fill: { color: HEAD_FILL }, bold: true });
  arrow(s, 4.1, 2.1, 5.07, 2.1);
  arrow(s, 8.27, 2.1, 9.23, 2.1);
  const impl = ['MoMo', 'VNPay', 'Apple Pay', 'PayPal', 'COD'];
  const iw = 2.0, gap = 0.4, x0 = 0.9;
  s.addShape(pptx.ShapeType.line, { x: 10.83, y: 2.5, w: 0, h: 0.4, line: { color: INK, width: 1.5 } });
  s.addShape(pptx.ShapeType.line, { x: x0 + iw / 2, y: 2.9, w: (x0 + 4 * (iw + gap) + iw / 2) - (x0 + iw / 2), h: 0, line: { color: INK, width: 1.5 } });
  impl.forEach((t, i) => {
    const x = x0 + i * (iw + gap);
    s.addShape(pptx.ShapeType.line, { x: x + iw / 2, y: 2.9, w: 0, h: 0.4, line: { color: INK, width: 1.5, endArrowType: 'triangle' } });
    box(s, t, { x, y: 3.3, w: iw, h: 0.65 });
  });
  label(s, 'The resolver holds five implementations. OrderService never names a gateway.', { x: 0.9, y: 4.05, w: 11.5, h: 0.35, fontSize: 18, color: GRAY });
  s.addTable(
    [
      [head('Customer type'), head('Permitted methods')],
      [cell('Local', { bold: true }), cell('MoMo, VNPay, COD')],
      [cell('Tourist', { bold: true }), cell('Apple Pay, PayPal, COD')],
    ],
    { x: 0.9, y: 4.65, w: 6.4, colW: [2.2, 4.2], rowH: 0.55, border: tableBorder, margin: [0, 0.12, 0, 0.12] },
  );
  s.addText('A new payment method is one new class and one registration line.', {
    x: 7.8, y: 4.65, w: 4.7, h: 1.2, fontFace: FONT, fontSize: 22, bold: true, color: INK, margin: 0, valign: 'top',
  });
  s.addText('No existing payment class is opened.', { x: 7.8, y: 5.95, w: 4.7, h: 0.45, fontFace: FONT, fontSize: 20, color: INK, margin: 0, valign: 'top' });
  add(6, 'Payments as a Strategy', 'Tiến', '3:15 to 4:15',
    'BR13 is not a validation rule; it is a family of behaviours with a rule about who may see each one. A switch inside OrderService would put five gateway calls and the actor rules in one method, and every new method would edit it. The Strategy isolates the varying part. OrderService asks the resolver; the resolver holds five implementations; OrderService never names a gateway. The actor rule lives in IsAvailableFor, next to the method it constrains. So the Week 5 change request costs one class and one registration line.',
    'Chỉ lần lượt 3 hộp trên rồi 5 hộp dưới. Câu chốt phải thuộc: one class plus one registration line, zero edits to existing payment classes. Bảng bên dưới là quy tắc BR13 theo loại khách.');
}

// ---------- 7 database ----------
{
  const s = pptx.addSlide();
  frame(s, 7, 'Database design');
  s.addImage({ path: A('class-diagram.png'), x: 0.7, y: 1.5, w: 4.53, h: 4.9 });
  point(s, 6.2, 1.75, 6.6, 'Money is whole VND', 'Intermediate values stay decimal. The total rounds once, half up.');
  point(s, 6.2, 3.45, 6.6, 'The order keeps what was sold', 'Each line stores the item name and unit price. Soft delete keeps old orders readable.');
  point(s, 6.2, 5.15, 6.6, 'One Users table', 'A discriminator selects the profile table for each customer type.');
  label(s, 'Figure 2.4.2 of the report', { x: 0.7, y: 6.5, w: 4.53, h: 0.3, fontSize: 12, color: GRAY });
  add(7, 'Database design', 'Thành', '4:15 to 5:00',
    'Two points about the schema. The final total is whole VND, but discounts and the raw total stay decimal until one half-up rounding; truncating in the middle can turn a correct 64,000 into 65,000. And nothing an order references is hard-deleted. The order line stores the item name and the unit price it was sold at, so a menu item removed next month does not change last month\'s delivered order or the revenue report. One Users table with a discriminator serves both customer types.',
    '"Money is not a float" dễ bị hỏi lại: chuẩn bị giải thích làm tròn 1.000 đồng. Nhấn: history never deleted.');
}

// ---------- 8 architecture ----------
{
  const s = pptx.addSlide();
  frame(s, 8, 'Architecture and quality');
  box(s, 'Presentation tier\nRazor views, Bootstrap 5, Chart.js', { x: 0.72, y: 1.75, w: 5.4, h: 1.2, fontSize: 20 });
  box(s, 'Business tier\nPricingEngine, OrderStateMachine,\npayment Strategy resolver', { x: 0.72, y: 3.55, w: 5.4, h: 1.5, fontSize: 20, bold: true, line: { color: INK, width: 3 } });
  box(s, 'Data tier\nEF Core Code-First, SQL Server', { x: 0.72, y: 5.65, w: 5.4, h: 1.1, fontSize: 20 });
  arrow(s, 3.42, 2.95, 3.42, 3.55);
  arrow(s, 3.42, 5.05, 3.42, 5.65);
  s.addTable(
    [
      [head('Attribute'), head('How the design meets it')],
      [cell('Performance', { fontSize: 18 }), cell('One pass, one rounding', { fontSize: 18 })],
      [cell('Maintainability', { fontSize: 18 }), cell('Strategy with a resolver', { fontSize: 18 })],
      [cell('Usability', { fontSize: 18 }), cell('Responsive grid, EN and VI', { fontSize: 18 })],
      [cell('Security', { fontSize: 18 }), cell('Hashed passwords, role policies', { fontSize: 18 })],
      [cell('Audit', { fontSize: 18 }), cell('Append-only history', { fontSize: 18 })],
      [cell('Reliability', { fontSize: 18 }), cell('One judge, pure pricing', { fontSize: 18 })],
    ],
    { x: 6.6, y: 1.75, w: 6.2, colW: [2.3, 3.9], rowH: 0.5, border: tableBorder, margin: [0, 0.1, 0, 0.1], fontSize: 18 },
  );
  s.addText('Pricing rules live in the business tier, so they are tested without a database or a browser.', {
    x: 6.6, y: 5.55, w: 6.2, h: 1.0, fontFace: FONT, fontSize: 20, bold: true, color: INK, margin: 0, valign: 'top',
  });
  add(8, 'Architecture and quality', 'Tiến', '5:00 to 5:50',
    'Three tiers, and the dependency arrow points one way. The pricing rules live in the business tier. PricingEngine and the state machine depend on no framework, no database and no browser, so rule tests do not need any of them; Part 3 will report the actual results. Every quality attribute is tied to a mechanism. The one to remember is maintainability: adding a payment method touches one class and one registration line, and we will count modified files to prove it.',
    'Không đọc cả bảng. Nói NFR về khả năng bảo trì rồi "the rest are on the slide". Nếu hết giờ, bỏ phần Security và Audit.');
}

// ---------- 9 UI/UX stages ----------
{
  const s = pptx.addSlide();
  frame(s, 9, 'UI/UX design in four stages');
  const stages = [['Sketch', 'Concept sheets'], ['Wireframe', 'Grayscale screens'], ['Visual', 'Brand, components'], ['Prototype', 'Linked flows']];
  const sw = 2.4, sgap = 0.7;
  stages.forEach(([t, d], i) => {
    const x = 0.72 + i * (sw + sgap);
    box(s, t, { x, y: 1.7, w: sw, h: 0.6, fontSize: 22, bold: true });
    label(s, d, { x, y: 2.35, w: sw, h: 0.4, align: 'center', fontSize: 18, color: GRAY });
    if (i < 3) arrow(s, x + sw, 2.0, x + sw + sgap, 2.0);
  });
  const ih = 2.65, iy = 3.2;
  s.addImage({ path: A('cart-mobile.png'), x: 0.72, y: iy, w: ih * 390 / 844, h: ih });
  s.addImage({ path: A('menu-tablet.png'), x: 0.72 + 1.22 + 0.3, y: iy, w: ih * 768 / 900, h: ih });
  s.addImage({ path: A('checkout.png'), x: 0.72 + 1.22 + 0.3 + 2.26 + 0.3, y: iy, w: ih * 1440 / 900, h: ih });
  const ix = [0.72, 0.72 + 1.22 + 0.3, 0.72 + 1.22 + 0.3 + 2.26 + 0.3];
  [['390 px mobile', 1.22], ['768 px tablet', 2.26], ['1440 px desktop', 4.24]].forEach(([t, w], i) =>
    label(s, t, { x: ix[i] + w / 2 - 0.9, y: iy + ih + 0.08, w: 1.8, h: 0.35, align: 'center', fontSize: 16, bold: true }),
  );
  const pts = [
    'Tables become cards below 768 px.',
    'One column at 390 px, no horizontal scroll.',
    'Status and money use words and numbers, not colour alone.',
  ];
  s.addText(pts.map((t) => ({ text: t, options: { bullet: true, breakLine: true } })), {
    x: 9.4, y: 3.2, w: 3.45, h: 3.2, fontFace: FONT, fontSize: 20, color: INK, margin: 0, valign: 'top', paraSpaceAfter: 12,
  });
  add(9, 'UI/UX design in four stages', 'Phú', '5:50 to 6:30',
    'The prototype went through four stages in Figma: sketch, wireframe, visual and an interactive prototype. These are three of the viewports we checked: 390 pixels for mobile, 768 for tablet and 1440 for desktop. Tables collapse into cards below 768, there is one column and no horizontal scrolling at 390, and status and money are always shown in words and numbers, not colour alone.',
    'Phú nói chậm, chỉ tay vào từng ảnh. Chuẩn bị mở sẵn Figma ở trang 04 Prototype trước khi sang slide 10.');
}

// ---------- 10 Figma demo: customer journey ----------
{
  const s = pptx.addSlide();
  frame(s, 10, 'Figma demo: customer order journey');
  const shots = [['hubs', '1 Hubs'], ['menu', '2 Menu'], ['cart', '3 Cart'], ['checkout', '4 Checkout'], ['payment', '5 Payment'], ['track', '6 Tracking']];
  const w = 3.6, h = 2.25, gx = 0.25;
  shots.forEach(([f, t], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 1.01 + col * (w + gx), y = 1.8 + row * (h + 0.37);
    s.addImage({ path: A(f + '.png'), x, y, w, h });
    s.addShape(pptx.ShapeType.rect, { x, y, w, h, fill: { color: 'FFFFFF', transparency: 100 }, line: { color: LINE, width: 0.75 } });
    label(s, t, { x, y: y + h + 0.02, w, h: 0.3, bold: true, fontSize: 18 });
  });
  s.addText(
    [
      { text: 'Live demo in Figma: ', options: { bold: true, color: INK } },
      { text: 'page 04 Prototype, Present, flow Local order journey. Simulated payment, no real charge.', options: { color: GRAY } },
    ],
    { x: 1.01, y: 1.4, w: 11.3, h: 0.32, fontFace: FONT, fontSize: 16, margin: 0, valign: 'middle' },
  );
  add(10, 'Figma demo: customer order journey', 'Phú', '6:30 to 7:45',
    'Now the prototype itself. I open Present on the Local order journey. A local customer picks a hub, adds dishes, and sees the cart. At checkout every price component of BR10 is shown separately, in the order the rule defines, ending in one rounded total. I apply the voucher and the total changes with it. Payment offers only the methods this customer type may use, and the order is then tracked through its states. The payment is simulated; no money is charged.',
    'DEMO TRỰC TIẾP trên Figma Present (khoảng 75 giây). Nếu Figma không mở được, đứng nguyên slide này và đi theo 6 ảnh như bản dự phòng offline. Không nói đã kiểm tra bấm Present công khai nếu chưa thử.');
}

// ---------- 11 Figma demo: admin reports ----------
{
  const s = pptx.addSlide();
  frame(s, 11, 'Figma demo: Admin reports');
  const w = 5.95, h = 3.72;
  s.addImage({ path: A('revenue.png'), x: 0.72, y: 1.75, w, h });
  s.addImage({ path: A('util.png'), x: 0.72 + w + 0.3, y: 1.75, w, h });
  [0.72, 0.72 + w + 0.3].forEach((x) => s.addShape(pptx.ShapeType.rect, { x, y: 1.75, w, h, fill: { color: 'FFFFFF', transparency: 100 }, line: { color: LINE, width: 0.75 } }));
  point(s, 0.72, 5.6, w, 'R1 Revenue report', 'Revenue by category and by payment method with one total.');
  point(s, 0.72 + w + 0.3, 5.6, w, 'R2 Hub utilization report', 'Load and preparation time for each hub.');
  label(s, 'Illustrative prototype data, not live server results.', { x: 0.72, y: 6.7, w: 11.9, h: 0.3, fontSize: 14, color: GRAY });
  add(11, 'Figma demo: Admin reports', 'Phú', '7:45 to 8:30',
    'The same prototype also covers the Admin reports. R1 shows revenue by category and by payment method, and both views reach the same total. R2 shows each hub\'s load against the ninety percent refusal threshold, with the preparation time. Both reports are visible to the Admin only. The data in the prototype is illustrative; the live figures come from the server in Part 3.',
    'Chỉ vào hai tổng bằng nhau ở R1 và thanh 91 phần trăm màu đỏ ở R2. Nói rõ dữ liệu trong Figma là minh hoạ, không phải kết quả server.');
}

// ---------- 12 close ----------
{
  const s = pptx.addSlide();
  frame(s, 12, 'Ready for the Week 5 change request');
  s.addText('A new payment method is one new class and one registration line.', {
    x: 0.72, y: 1.85, w: 11.9, h: 0.9, fontFace: FONT, fontSize: 30, bold: true, color: INK, margin: 0, valign: 'top',
  });
  s.addTable(
    [
      [head('What changes'), head('What does not change')],
      [cell('One class implementing IPaymentStrategy\nOne registration line in the resolver'), cell('OrderService, the other strategies,\nthe state machine, the schema and the views')],
    ],
    { x: 0.72, y: 3.1, w: 11.9, colW: [5.95, 5.95], rowH: [0.55, 1.2], border: tableBorder, margin: [0, 0.15, 0, 0.15] },
  );
  s.addText('The impact note will list the exact files, and we will count added against modified files.', {
    x: 0.72, y: 5.2, w: 11.9, h: 0.5, fontFace: FONT, fontSize: 20, color: INK, margin: 0,
  });
  s.addText('Thank you. Questions on any use case: its owner answers.', {
    x: 0.72, y: 6.0, w: 11.9, h: 0.5, fontFace: FONT, fontSize: 24, bold: true, color: INK, margin: 0,
  });
  add(12, 'Close', 'Tiến', '8:30 to 9:00',
    'We expect the Week 5 change request to be a new payment method: one class, one registration line, and no existing payment class opened. The impact note will list the exact files. Thank you. Questions on any use case; its owner will answer.',
    'Kết thúc dứt khoát, không xin lỗi, không nói "còn thiếu". Chuyển sang Q&A: Tiến trả lời D, Thành trả lời A, Phú trả lời B.');
}

// ---------- notes ----------
notes.forEach((nt, i) => {
  const text = `${nt.title} (${nt.time}, ${nt.speaker})\n\nSay: ${nt.say}\n\nTiếng Việt: ${nt.vi}`;
  pptx.slides[i].addNotes(text);
});

await pptx.writeFile({ fileName: path.join(here, 'Part2_DesignReview_TDTU.pptx') });

const md = [
  '# Speaker notes: Presentation 2, Design Review',
  '',
  'Ghi chú tiếng Việt cho người nói; câu nói trên sân khấu viết bằng tiếng Anh. Tổng thời lượng kế hoạch 9 phút, chừa 1 phút đệm (yêu cầu của thầy: 7 đến 10 phút).',
  '',
  'Phân công: Tiến 524H0195 (slide 1, 2, 4, 6, 8, 12), Thành 524H0191 (slide 3, 5, 7), Phú 524H0179 (slide 9, 10, 11). Mỗi người trả lời câu hỏi về use case của mình: D Tiến, A Thành, B Phú.',
  '',
  'Nguyên tắc: không đọc slide. Mỗi slide chỉ nói 2 đến 3 ý. Nếu hết giờ, bỏ slide 5 và phần Security, Audit ở slide 8; không bỏ slide 4, 6 và phần demo.',
  '',
  `Figma: ${FIGMA}`,
  'Figma Present: mở file, chọn trang 04 Prototype, chọn flow Local order journey (frame hubs 1440), bấm Present. Chủ file phải thử Share, Anyone with the link, Can view trong cửa sổ ẩn danh trước khi nộp. Slide 10 là bản dự phòng offline nếu Figma không mở được.',
  '',
  ...notes.flatMap((nt) => [`## Slide ${nt.n}: ${nt.title} (${nt.time}, ${nt.speaker})`, '', `**Nói:** "${nt.say}"`, '', `**Tiếng Việt:** ${nt.vi}`, '']),
  '## Câu hỏi dự phòng',
  '',
  '- Vì sao không đưa xác nhận tiền mặt vào state machine? Máy chỉ mô hình trạng thái đơn; tiền là dữ kiện của đơn, chặn một chuyển tiếp.',
  '- Vì sao một bảng Users thay vì hai? Báo cáo và tìm kiếm của admin trải cả hai loại; hai bảng buộc phải union.',
  '- Hub capacity bằng 0 thì sao? Chặn lúc tạo bằng check constraint; chia cho 0 là trường hợp spec không định nghĩa.',
  '- Thêm một quy tắc giá thì sửa ở đâu? Một bước trong PricingEngine và cặp biên của nó; không đụng controller, view, entity hay migration.',
  '- Vì sao lưu tên món trên OrderLine? Để đơn đã giao vẫn tái hiện được sau khi thực đơn đổi; cùng lý do với price snapshot.',
  '- Requirement nào khó test nhất? BR17, vì cần một chuỗi thao tác (đặt, đổi dữ kiện, sửa) chứ không phải một lời gọi.',
  '- Không nói "em nghĩ là" hay "chắc là" về một con số trong báo cáo: mở đúng bảng hoặc nói đó là giả định A-x, không phải quy tắc của đề.',
  '',
].join('\n');
await fs.writeFile(path.join(here, 'Part2_SpeakerNotes_VI.md'), md);
console.log('Wrote Part2_DesignReview_TDTU.pptx and Part2_SpeakerNotes_VI.md');
