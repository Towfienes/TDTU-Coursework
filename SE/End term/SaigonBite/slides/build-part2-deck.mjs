#!/usr/bin/env node
/**
 * Build Presentation 2 — SaigonBite Design Review.
 *
 * Ten slides, 16:9 (960 x 540 pt), Times New Roman, the same monochrome framing
 * as Presentation 1, with the design diagrams from docs/part2-design/diagrams.
 *
 *   CHROME_BIN=... node slides/build-part2-deck.mjs
 *
 * Names and IDs come from config/team.json; nothing is invented. The build fails
 * if any slide element leaves the content box.
 */
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, '..');
const tdtu = path.resolve(repo, '../../..');
const require = createRequire(path.join(repo, 'render/'));
const { chromium } = require(path.join(repo, 'render/node_modules/playwright-core'));

const CHROME =
  process.env.CHROME_BIN ||
  '/home/towfienes/.cache/ms-playwright/chromium-1194/chrome-linux/chrome';
const OUT_PDF = path.join(here, 'Part2_DesignReview.pdf');
const OUT_HTML = path.join(here, 'part2-deck.html');

const team = JSON.parse(fs.readFileSync(path.join(repo, 'config/team.json'), 'utf8'));
const logoB64 = fs
  .readFileSync(path.join(tdtu, 'docs/report-reference/tdtu-logo.png'))
  .toString('base64');

const ACCENT = '#111111';
const GREY = '#5A5A5A';
const HAIR = '#C4C4C4';

const CSS = `
@page { size: 960pt 540pt; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #fff; }
body { font-family: "Times New Roman", "Liberation Serif", serif; color: #111; }
.slide { position: relative; width: 960pt; height: 540pt; overflow: hidden;
         background: #fff; padding: 38pt 60pt 0 60pt; }
.slide + .slide { break-before: page; page-break-before: always; }

.header-logo { position: absolute; top: 34pt; left: 60pt; width: 38pt; height: 21pt; }
.kicker { padding-left: 50pt; font-size: 15pt; letter-spacing: .16em;
          text-transform: uppercase; color: ${GREY}; }
.kicker .n { color: ${ACCENT}; font-weight: 700; margin-right: 10pt; }
h1.t { font-size: 33pt; line-height: 1.12; font-weight: 700; margin: 5pt 0 0;
       letter-spacing: -.004em; }
.standfirst { font-size: 18pt; line-height: 1.32; font-style: italic; color: #2B2B2B;
              margin: 6pt 0 0; }
.hdr { border-bottom: .75pt solid #111; margin-top: 10pt; }

.footer { position: absolute; left: 60pt; right: 60pt; bottom: 18pt;
          display: flex; justify-content: space-between; align-items: baseline;
          border-top: .75pt solid ${HAIR}; padding-top: 5pt;
          font-size: 15pt; color: ${GREY}; }
.footer b { font-weight: 700; color: #111; }

/* ---- cover ---- */
.cover .uni { display: flex; align-items: center; gap: 14pt; }
.cover .uni img { width: 86pt; height: 47.6pt; display: block; }
.cover .uni .inst { font-size: 15pt; line-height: 1.35; letter-spacing: .05em;
                    text-transform: uppercase; color: ${GREY}; }
.cover .uni .inst b { color: #111; }
.cover .hair { border-bottom: .75pt solid #111; margin-top: 15pt; }
.cover .eyebrow { margin-top: 28pt; font-size: 15pt; letter-spacing: .16em;
                  text-transform: uppercase; color: ${ACCENT}; font-weight: 700; }
.cover h1 { font-size: 46pt; font-weight: 700; margin: 5pt 0 0; line-height: 1.04; }
.cover .sub { font-size: 23pt; font-style: italic; margin: 4pt 0 0; color: #222; }
.cover .bar { width: 132pt; height: 3pt; background: ${ACCENT}; margin-top: 15pt; }
.cover .team { margin-top: 15pt; }
.cover .who { font-size: 22pt; line-height: 1.4; }
.cover .who .id { font-size: 19pt; color: ${GREY}; margin-left: 10pt; }
.cover .meta { margin-top: 10pt; font-size: 18pt; color: #222; }
.cover .meta span { color: ${GREY}; padding: 0 7pt; }
.cover .agenda { position: absolute; left: 60pt; right: 60pt; bottom: 60pt;
                 display: flex; gap: 22pt; font-size: 14pt; color: ${GREY};
                 letter-spacing: .1em; text-transform: uppercase; }
.cover .agenda i { font-style: normal; color: ${ACCENT}; font-weight: 700;
                   margin-right: 6pt; }

/* ---- generic content ---- */
.cols { display: grid; gap: 26pt; }
.c2 { grid-template-columns: 1fr 1fr; }
.c2l { grid-template-columns: 1.15fr .85fr; }
.c2r { grid-template-columns: .85fr 1.15fr; }

.figframe { border: .5pt solid ${HAIR}; background: #fff; padding: 5pt;
            overflow: hidden; }
.figframe img { display: block; width: 100%; height: 100%; object-fit: contain; }
.figcap { font-size: 15pt; color: ${GREY}; line-height: 1.28; margin-top: 6pt; }

.lead { font-size: 20pt; line-height: 1.32; margin: 0 0 8pt; }
.lead b { font-weight: 700; }
.point { border-left: 2.5pt solid ${ACCENT}; padding-left: 10pt; margin-top: 11pt; }
.point h4 { font-size: 18pt; margin: 0 0 2pt; line-height: 1.16; }
.point p { font-size: 16pt; line-height: 1.3; margin: 0; color: #1E1E1E; }
.point .tag { font-size: 13pt; letter-spacing: .1em; text-transform: uppercase;
              color: ${GREY}; display: block; margin-bottom: 1pt; }
ul.tight { margin: 0; padding-left: 16pt; }
ul.tight li { font-size: 17pt; line-height: 1.3; margin-bottom: 5pt; }
ul.tight li b { font-weight: 700; }

.stats { display: flex; gap: 22pt; margin-top: 2pt; }
.stat { border-top: 2pt solid #111; padding-top: 6pt; min-width: 0; }
.stat .n { font-size: 32pt; font-weight: 700; line-height: 1; }
.stat .c { font-size: 15pt; line-height: 1.24; margin-top: 3pt; color: #222; }
.stat .c span { color: ${GREY}; }

table.t { width: 100%; border-collapse: collapse; font-size: 15.5pt; }
table.t th { text-align: left; font-size: 13.5pt; letter-spacing: .06em;
             text-transform: uppercase; border-bottom: 1.5pt solid #111;
             padding: 0 6pt 5pt 0; vertical-align: bottom; }
table.t td { border-bottom: .5pt solid #D2D2D2; padding: 5.5pt 6pt 5.5pt 0;
             vertical-align: top; line-height: 1.22; }
table.t td.mono, table.t th.mono { font-family: "Times New Roman", serif; }
table.t td b { font-weight: 700; }
table.t .mut { color: ${GREY}; }

.chip { display: inline-block; border: .75pt solid #111; padding: 1.5pt 6pt;
        font-size: 13.5pt; letter-spacing: .05em; text-transform: uppercase; }
.chip.on { background: #111; color: #fff; }

.quote { border-top: 2pt solid #111; padding-top: 7pt; font-size: 21pt;
         line-height: 1.3; margin-top: 6pt; }
.quote b { font-weight: 700; }

.note { border: .75pt solid #111; padding: 6.5pt 10pt; }
.note .h { font-size: 12.5pt; letter-spacing: .12em; text-transform: uppercase;
           font-weight: 700; color: ${ACCENT}; }
.note p { font-size: 14.5pt; line-height: 1.26; margin: 2pt 0 0; }

/* ---- payments strategy diagram ---- */
.stratflow { display: grid; grid-template-columns: 1fr 18pt 1fr 18pt 1.45fr;
             align-items: center; justify-items: center; }
.realize { text-align: center; font-size: 12pt; letter-spacing: .09em;
           text-transform: uppercase; color: ${GREY}; margin: 4pt 0 3pt; }
.node { border: .9pt solid #111; padding: 5pt 4pt; text-align: center;
        font-size: 14pt; line-height: 1.2; width: 100%; }
.node.iface { border-width: 1.6pt; background: #F3F3F3; }
.node b { display: block; font-size: 14.5pt; }
.node span { color: ${GREY}; font-size: 12.5pt; }
.arrowx { font-size: 17pt; color: ${GREY}; }
.impl { margin-top: 5pt; display: grid; grid-template-columns: repeat(5, 1fr); gap: 5pt; }
.impl div { border: .5pt solid ${HAIR}; text-align: center; font-size: 12.5pt;
            padding: 3pt 1pt; line-height: 1.15; }
.impl div b { display: block; font-size: 13pt; }

/* ---- tiers ---- */
.tier { display: grid; grid-template-columns: 110pt 1fr; align-items: center;
        border: .75pt solid #111; min-height: 34pt; }
.tier + .tier { margin-top: 9pt; position: relative; }
.tier .lab { font-size: 15pt; font-weight: 700; letter-spacing: .03em;
             padding-left: 9pt; border-right: .75pt solid #111; height: 100%;
             display: flex; align-items: center; }
.tier .body { font-size: 15pt; padding: 4pt 0 4pt 11pt; line-height: 1.25; }
.tier.pres .lab { background: #EFEFEF; }
.tier.biz { border-width: 2pt; }
.tier.biz .lab { background: #F4E6E4; }
.tier.data .lab { background: #E8EFEE; color: #23564F; }
.tarrow { text-align: center; font-size: 14pt; line-height: 1; color: ${GREY};
          margin: 2pt 0; }

/* ---- prototype ---- */
.shots { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14pt; }
.shot img { display: block; width: 100%; height: 110pt; object-fit: cover;
            object-position: top center; border: .5pt solid ${HAIR}; }
.shot .cap { font-size: 13.5pt; line-height: 1.2; margin-top: 3pt; color: #222; }
.shot .cap b { font-weight: 700; }
.mobile { display: grid; grid-template-columns: 66pt 1fr; gap: 12pt; align-items: start; }
.mobile img { width: 66pt; height: 143pt; object-fit: cover; object-position: top;
              border: .5pt solid ${HAIR}; }
.mobile .cap { font-size: 13pt; color: ${GREY}; margin-top: 3pt; line-height: 1.2; }

/* ---- closing ---- */
.bigline { font-size: 27pt; line-height: 1.25; font-weight: 700; margin: 2pt 0 0; }
.bigline span { font-weight: 400; font-style: italic; color: #333; }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20pt; margin-top: 12pt; }
.three .k { border-top: 2pt solid #111; padding-top: 6pt; }
.three .k .h { font-size: 12.5pt; letter-spacing: .12em; text-transform: uppercase;
               color: ${GREY}; }
.three .k h4 { font-size: 18pt; margin: 2pt 0 3pt; line-height: 1.15; }
.three .k p { font-size: 15pt; line-height: 1.28; margin: 0; }
.close { position: absolute; left: 60pt; right: 60pt; bottom: 62pt;
         display: flex; justify-content: space-between; align-items: baseline;
         border-top: .75pt solid ${HAIR}; padding-top: 8pt; font-size: 17pt; }
.close b { font-weight: 700; }
`;

const esc = (s) => String(s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const isTbd = (v) => !v || String(v).trim().toUpperCase() === 'TBD';
const nameOf = (m) => (isTbd(m.full_name) ? '<b>TBD</b>' : esc(m.full_name));
const idOf = (m) => (isTbd(m.student_id) ? 'TBD' : esc(m.student_id));

const m1 = team.members[0]; // Tiến — D
const m2 = team.members[1]; // Thành — A
const m3 = team.members[2]; // Phú — B

const TOTAL = 10;
const footer = (n) => `<div class="footer">
  <span><b>SaigonBite</b> — Part 2 · Software Design Review</span>
  <span>${n} / ${TOTAL}</span></div>`;

const header = (num, kicker, title, standfirst) => `<img class="header-logo" src="data:image/png;base64,${logoB64}" alt="TDTU"><div class="kicker">
    <span class="n">${num}</span>${esc(kicker)}</div>
  <h1 class="t">${title}</h1>
  ${standfirst ? `<div class="standfirst">${standfirst}</div>` : ''}
  <div class="hdr"></div>`;

const fig = (src, h, cap) => `<div class="figframe" style="height:${h}pt">
    <img src="${src}" alt=""></div>${cap ? `<div class="figcap">${cap}</div>` : ''}`;

/* ---------------------------------------------------------------- slides -- */
const cover = `
<section class="slide cover">
  <div class="uni">
    <img src="data:image/png;base64,${logoB64}" alt="Ton Duc Thang University">
    <div class="inst"><b>Ton Duc Thang University</b><br>Faculty of Information Technology</div>
  </div>
  <div class="hair"></div>

  <div class="eyebrow">${esc(team.project.team_id)} · Presentation 2 · Design Review</div>
  <h1>SaigonBite</h1>
  <div class="sub">Software design, architecture and UI/UX</div>
  <div class="bar"></div>

  <div class="team">
    <div class="who">${nameOf(m1)}<span class="id">${idOf(m1)}</span></div>
    <div class="who">${nameOf(m2)}<span class="id">${idOf(m2)}</span></div>
    <div class="who">${nameOf(m3)}<span class="id">${idOf(m3)}</span></div>
  </div>

  <div class="meta">
    ${esc(team.project.course)} (${esc(team.project.course_code)})<span>·</span>${esc(team.project.semester_label)}<span>·</span>${esc(team.project.tier)}
  </div>

  <div class="agenda">
    <span><i>01</i>Structure</span><span><i>02</i>Behaviour</span>
    <span><i>03</i>Architecture</span><span><i>04</i>Prototype</span>
  </div>
  ${footer(1)}
</section>`;

const glance = `
<section class="slide">
  ${header('01', 'Design at a glance', 'One design, traced to numbered requirements')}

  <div class="stats">
    <div class="stat"><div class="n">53</div><div class="c">numbered requirements<br><span>47 FR + 6 NFR, from Part 1</span></div></div>
    <div class="stat"><div class="n">6</div><div class="c">primary use cases<br><span>A–F, one owner each</span></div></div>
    <div class="stat"><div class="n">8</div><div class="c">states, 8 transitions<br><span>three of them terminal</span></div></div>
    <div class="stat"><div class="n">12</div><div class="c">CONTRACT entities<br><span>one schema, two customer types</span></div></div>
    <div class="stat"><div class="n">17</div><div class="c">design figures<br><span>diagrams, CRC, screens</span></div></div>
  </div>

  <div class="cols c2" style="margin-top:16pt">
    <div>
      <div class="lead">Three decisions carry most of the design.</div>
      <ul class="tight" style="margin-top:8pt">
        <li><b>Actors generalised in one schema.</b> One abstract Customer; the discriminator selects a profile table.</li>
        <li><b>The lifecycle is a state machine.</b> Eight legal pairs, judged in the business layer, never in the view.</li>
        <li><b>Payments are a Strategy.</b> One interface, five implementations, one resolver — so Week 5 is one class.</li>
      </ul>
    </div>
    <div>
      <table class="t">
        <thead><tr><th style="width:26%">Block</th><th style="width:44%">What we present</th><th>Speaker</th></tr></thead>
        <tbody>
          <tr><td>Structure</td><td>Use case model, CRC, class diagram, schema</td><td class="mut">${nameOf(m2)}</td></tr>
          <tr><td>Behaviour</td><td>Sequence and activity diagrams, status table</td><td class="mut">${nameOf(m1)}</td></tr>
          <tr><td>Architecture</td><td>Three tiers, pricing rules, NFR1–NFR6</td><td class="mut">${nameOf(m1)}</td></tr>
          <tr><td>Prototype</td><td>Five screens, responsive grid, Figma</td><td class="mut">${nameOf(m3)}</td></tr>
        </tbody>
      </table>
      <div class="figcap" style="margin-top:7pt">9 minutes, three speakers, a question each after the walkthrough.</div>
    </div>
  </div>
  ${footer(2)}
</section>`;

const actors = `
<section class="slide">
  ${header('02', 'Overall use case model', 'One Customer, two concrete types',
    'Actor generalisation is a design decision, not a drawing convenience.')}

  <div class="cols c2l" style="margin-top:10pt">
    <div>
      ${fig('../docs/part2-design/diagrams/use-case-overall.svg', 300,
        'Actor generalisation, six primary use cases, and the two <i>«include»</i> steps of D.')}
    </div>
    <div>
      <div class="point" style="margin-top:0">
        <span class="tag">Why generalise</span>
        <h4>The two types differ in three places</h4>
        <p>Registration — a mobile number, or a passport and nationality. Payment — three methods each, with cash shared. Address — a district and street, or a hotel and room.</p>
      </div>
      <div class="point">
        <span class="tag">Schema answer</span>
        <h4>One <i>Users</i> table with a discriminator</h4>
        <p>Two customer tables would force a union in the revenue report and break an admin search that does not know the type.</p>
      </div>
      <div class="point">
        <span class="tag">Ownership</span>
        <h4>Six use cases, three owners</h4>
        <p>D — ${nameOf(m1)}. A and E — ${nameOf(m2)}. B, F and R2 — ${nameOf(m3)}.</p>
      </div>
    </div>
  </div>
  ${footer(3)}
</section>`;

const state = `
<section class="slide">
  ${header('03', 'Order lifecycle', 'Eight states, eight transitions, one judge',
    'The contract is the pair (from, to) plus the actor plus the guard — nothing else.')}

  <div class="cols c2l" style="margin-top:8pt">
    <div>
      ${fig('../docs/part2-design/diagrams/order-state.svg', 288, 'Figure 2.3.4 of the report.')}
    </div>
    <div>
      <table class="t" style="font-size:14pt">
        <thead><tr><th style="width:8%">#</th><th style="width:52%">Transition</th><th>Actor</th></tr></thead>
        <tbody>
          <tr><td>T1</td><td>Placed → Confirmed</td><td>Kitchen</td></tr>
          <tr><td>T2</td><td>Placed → Cancelled</td><td>Customer, Kitchen</td></tr>
          <tr><td>T3</td><td>Confirmed → Preparing</td><td>Kitchen</td></tr>
          <tr><td>T4</td><td>Confirmed → Cancelled</td><td>Customer, Admin</td></tr>
          <tr><td>T5</td><td>Preparing → Ready</td><td>Kitchen</td></tr>
          <tr><td>T6</td><td>Ready → Out for Delivery</td><td>Shipper</td></tr>
          <tr><td>T7</td><td>Out → Delivered</td><td>Shipper</td></tr>
          <tr><td>T8</td><td>Out → Failed</td><td>Shipper</td></tr>
        </tbody>
      </table>
      <div class="figcap" style="margin-top:4pt"><b>Terminal:</b> Delivered, Cancelled, Failed — no transition leaves them.</div>
    </div>
  </div>

  <div class="figcap" style="margin-top:3pt">
    <b>Enforced in the service, not the view.</b> A refusal returns 409 / 422 and writes no history row; cash confirmation stays in the order service.
  </div>
  ${footer(4)}
</section>`;

const crc = `
<section class="slide">
  ${header('04', 'CRC cards', 'Responsibilities before attributes',
    'Thirteen responsibility groups; four central collaborations are shown here.')}

  <div class="cols c2" style="margin-top:10pt; gap:22pt">
    <div class="note">
      <div class="h">Utility · pure</div>
      <h4 style="font-size:20pt;margin:2pt 0">PricingEngine</h4>
      <p><b>Responsibilities.</b> Reject on BR1, BR2, BR8, BR12. Apply the nine BR10 steps and nothing else; round once, halves up. Return rejections, never throw. No I/O, no state.</p>
      <p><b>Collaborators.</b> PriceContext, PriceResult, VoucherRequest, PriceRejection.</p>
    </div>
    <div class="note">
      <div class="h">Utility · the only judge</div>
      <h4 style="font-size:20pt;margin:2pt 0">OrderStateMachine</h4>
      <p><b>Responsibilities.</b> Answer <i>CanTransition(from, to, actor)</i> for exactly the eight legal pairs; require a reason for staff cancellations; answer <i>IsTerminal</i> and <i>AllowedNext</i>.</p>
      <p><b>Collaborators.</b> OrderStatus, ActorRole, TransitionResult.</p>
    </div>
  </div>

  <div class="cols c2" style="margin-top:10pt; gap:22pt">
    <div class="note">
      <div class="h">Interface · the varying part</div>
      <h4 style="font-size:20pt;margin:2pt 0">IPaymentStrategy</h4>
      <p><b>Responsibilities.</b> Name one method, expose a stable Key stored on the payment record, decide <i>IsAvailableFor(CustomerType)</i> — the BR13 matrix — and charge.</p>
      <p><b>Collaborators.</b> Five implementations, PaymentRequest, PaymentResult.</p>
    </div>
    <div class="note">
      <div class="h">Service · composition root</div>
      <h4 style="font-size:20pt;margin:2pt 0">OrderService</h4>
      <p><b>Responsibilities.</b> Snapshot and price; persist order/history atomically; record payment attempts and authenticated callback outcomes. Refuse what the machine rejects.</p>
      <p><b>Collaborators.</b> PricingEngine, resolver, OrderStateMachine, DbContext.</p>
    </div>
  </div>

  <div class="figcap" style="margin-top:5pt">The full CRC set is in §2.4.1 of the report.</div>
  ${footer(5)}
</section>`;

const strategy = `
<section class="slide">
  ${header('05', 'Payments as a Strategy', 'The change request costs one class, one line',
    'BR13 is a family of behaviours with a per-actor visibility rule, not a validation branch.')}

  <div class="cols" style="grid-template-columns:1.25fr .75fr; gap:26pt; margin-top:8pt">
    <div>
      <div class="stratflow">
        <div class="node"><b>OrderService</b><span>owns the flow</span></div>
        <div class="arrowx">→</div>
        <div class="node"><b>Resolver</b><span>knows five keys</span></div>
        <div class="arrowx">→</div>
        <div class="node iface"><b>«interface»</b><span>IPaymentStrategy</span></div>
      </div>
      <div class="realize">five realisations of one interface · resolver holds, never inherits</div>
      <div class="impl">
        <div><b>Momo</b>Local</div>
        <div><b>VnPay</b>Local</div>
        <div><b>ApplePay</b>Tourist</div>
        <div><b>PayPal</b>Tourist</div>
        <div><b>COD</b>both · ≤ 1,000,000</div>
      </div>
      <div class="figcap" style="margin-top:6pt">Each implementation owns its own gateway call, reference format and failure modes. <i>OrderService</i> never names a concrete gateway.</div>
    </div>
    <div>
      <table class="t">
        <thead><tr><th style="width:30%">CustomerType</th><th>Permitted methods</th></tr></thead>
        <tbody>
          <tr><td><b>Local</b></td><td>Momo · VnPay · COD</td></tr>
          <tr><td><b>Tourist</b></td><td>Apple Pay · PayPal · COD</td></tr>
        </tbody>
      </table>
      <div class="figcap" style="margin-top:4pt">The screen and the server read the same rule, inside <i>IsAvailableFor</i>.</div>
    </div>
  </div>

  <div class="three" style="margin-top:16pt">
    <div class="k">
      <div class="h">Rejected</div>
      <h4>A switch in OrderService</h4>
      <p>Five gateways, the actor matrix and the COD ceiling in one method; every new method edits it.</p>
    </div>
    <div class="k">
      <div class="h">Rejected</div>
      <h4>A subclass per customer type</h4>
      <p>Duplicates the whole ordering flow to vary one list of three methods, and breaks on a third type.</p>
    </div>
    <div class="k">
      <div class="h">Chosen</div>
      <h4>Strategy + one resolver</h4>
      <p>Adding a method is one class and one registration line; no existing payment class is opened.</p>
    </div>
  </div>
  ${footer(6)}
</section>`;

const database = `
<section class="slide">
  ${header('06', 'Database logic', 'One schema for two customer types',
    'The schema is the design decision most likely to be inspected, so the delete policy is explicit.')}

  <div class="cols c2l" style="margin-top:10pt; gap:24pt">
    <div>
      <img src="../docs/part2-design/diagrams/class-diagram.svg" alt="Shared customer schema and order relationships" style="display:block;width:100%;height:275pt;object-fit:contain">
      <div class="figcap" style="margin-top:5pt">Figure 2.4.2 · referenced catalogue rows use soft delete; order/history/payment records are retained.</div>
    </div>
    <div>
      <div class="point" style="margin-top:0">
        <span class="tag">Money</span>
        <h4>Whole-VND final total; decimal intermediates</h4>
        <p>Keep Q, V and raw total as decimal. Round once at the end; never truncate intermediate values.</p>
      </div>
      <div class="point">
        <span class="tag">Price snapshot</span>
        <h4>The order line stores the name and unit price</h4>
        <p>A menu item removed next month still renders on a delivered order from last month.</p>
      </div>
      <div class="point">
        <span class="tag">Identity</span>
        <h4>One nullable discriminator, two profile tables</h4>
        <p><i>Role</i> names all five actor kinds; <i>CustomerType</i> selects which profile row must exist.</p>
      </div>
    </div>
  </div>
  ${footer(7)}
</section>`;

const architecture = `
<section class="slide">
  ${header('07', 'Architecture and quality', 'The dependency arrow points one way',
    'The pricing engine and the state machine know no framework, no database and no browser.')}

  <div class="cols c2r" style="margin-top:10pt; gap:26pt">
    <div>
      <div class="tier pres"><div class="lab">Presentation</div>
        <div class="body">Razor · Bootstrap 5 · Chart.js · EN/VI resources</div></div>
      <div class="tarrow">↓</div>
      <div class="tier biz"><div class="lab">Business</div>
        <div class="body"><b>PricingEngine</b> · <b>OrderStateMachine</b> · <b>IPaymentStrategy</b> + resolver</div></div>
      <div class="tarrow">↓</div>
      <div class="tier data"><div class="lab">Data</div>
        <div class="body">EF Core 8 Code-First · SQL Server 2022 · soft-delete filters</div></div>

      <div class="figcap" style="margin-top:9pt">Pricing and state rules can be tested without a database or browser. Part 3 must record actual measurements and results.</div>
    </div>
    <div>
      <table class="t">
        <thead><tr><th style="width:15%">NFR</th><th style="width:38%">Target</th><th>Mechanism</th></tr></thead>
        <tbody>
          <tr><td><b>1</b> Perf.</td><td>30 lines &lt; 1.5 s</td><td>one pass, one rounding</td></tr>
          <tr><td><b>2</b> Maint.</td><td>new method = 1 class + 1 line</td><td>Strategy + DI resolver</td></tr>
          <tr><td><b>3</b> Usability</td><td>390 → 1440 px, EN/VI</td><td>grid, .resx resources</td></tr>
          <tr><td><b>4</b> Security</td><td>role reaches only its functions</td><td>Identity hash + role policies</td></tr>
          <tr><td><b>5</b> Audit</td><td>100 % of changes audited</td><td>same-transaction append rows</td></tr>
          <tr><td><b>6</b> Reliability</td><td>zero invalid transitions</td><td>one judge, pure pricing</td></tr>
        </tbody>
      </table>
      <div class="figcap" style="margin-top:5pt">Each NFR is pinned to a Part 3 test that can fail.</div>
    </div>
  </div>
  ${footer(8)}
</section>`;

const prototype = `
<section class="slide">
  ${header('08', 'UI/UX prototype', 'Four stages, five screens that matter',
    'Sketch → wireframe → visual → interactive. The checkout is the screen to inspect.')}

  <div class="shots" style="margin-top:8pt">
    <div class="shot"><img src="../prototype/screens/04-checkout.png" alt=""><div class="cap"><b>Checkout</b><br>nine BR10 steps, one total</div></div>
    <div class="shot"><img src="../prototype/screens/05-payment.png" alt=""><div class="cap"><b>Payment</b><br>method set by customer type</div></div>
    <div class="shot"><img src="../prototype/screens/06-track.png" alt=""><div class="cap"><b>Tracking</b><br>the eight real states</div></div>
    <div class="shot"><img src="../prototype/screens/07-revenue.png" alt=""><div class="cap"><b>R1 Revenue</b><br>category and payment method</div></div>
  </div>

  <div class="cols" style="grid-template-columns:66pt 1fr 250pt; gap:20pt; margin-top:14pt">
    <div class="mobile">
      <div>
        <img src="../prototype/screens/_mobile-390-menu.png" alt="">
        <div class="cap">390 px</div>
      </div>
    </div>
    <div>
      <ul class="tight" style="font-size:16pt">
        <li>The breakdown and the total must agree; if they differ, the design is wrong, not the arithmetic.</li>
        <li>Tables collapse to cards under 768 px; one column at 390 px, no horizontal scroll (NFR3).</li>
        <li>Status and money are shown in words and numbers, not colour alone.</li>
      </ul>
    </div>
    <div class="note">
      <div class="h">Public Figma link</div>
      <p style="font-size:16pt"><b>Figma file supplied</b> — open the linked file from the speaker notes; four native stage pages and six flows are saved; check public Present access before submission.</p>
      <p style="font-size:14pt;color:${GREY}">The report includes the design evidence and the Figma link.</p>
    </div>
  </div>
  ${footer(9)}
</section>`;

const close = `
<section class="slide">
  ${header('09', 'Change-request readiness', 'Week 5: one class, one registration line',
    'The design was judged by the change it must absorb, not by the diagrams it produces.')}

  <div class="bigline">A new payment method — <span>nothing else moves.</span></div>

  <div class="three">
    <div class="k">
      <div class="h">What changes</div>
      <h4>Two touched files</h4>
      <p>One class implementing <i>IPaymentStrategy</i>; one DI registration line in the resolver's composition root.</p>
    </div>
    <div class="k">
      <div class="h">What does not</div>
      <h4>Every existing payment class</h4>
      <p><i>OrderService</i>, the five strategies, the state machine, the schema and every view stay unmodified (NFR2).</p>
    </div>
    <div class="k">
      <div class="h">How we prove it</div>
      <h4>Count added and modified files</h4>
      <p>The one-page impact note lists the exact files; SC-005 counts added against modified in the Week 5 PR.</p>
    </div>
  </div>

  <div class="note" style="margin-top:18pt">
    <div class="h">Before the session</div>
    <p>Verify public access to the four-stage Figma file · walk the prototype end to end · rehearse nine minutes. The cumulative report contains Part 1 followed by Part 2 in the SE course template.</p>
  </div>

  <div class="close">
    <span><b>Thank you.</b> Questions on any use case, and its owner answers.</span>
    <span>${nameOf(m1)} · ${nameOf(m2)} · ${nameOf(m3)}</span>
  </div>
  ${footer(10)}
</section>`;

/* ----------------------------------------------------------------- build -- */
const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>SaigonBite — Presentation 2 — Design Review</title>
<style>${CSS}</style>
</head>
<body>
${cover}
${glance}
${actors}
${state}
${crc}
${strategy}
${database}
${architecture}
${prototype}
${close}
</body>
</html>`;

fs.writeFileSync(OUT_HTML, html, 'utf8');

const browser = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
await page.goto('file://' + OUT_HTML, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);

const report = await page.evaluate(() => {
  const LIMIT_BOTTOM_PT = 540 - 56;
  const LIMIT_RIGHT_PT = 960 - 60;
  return [...document.querySelectorAll('.slide')].map((s, i) => {
    const sr = s.getBoundingClientRect();
    const k = 960 / sr.width;
    const bad = [];
    for (const el of s.querySelectorAll('*')) {
      if (el.closest('.footer')) continue;
      const r = el.getBoundingClientRect();
      const bottom = (r.bottom - sr.top) * k;
      const right = (r.right - sr.left) * k;
      if (r.height > 0 && (bottom > LIMIT_BOTTOM_PT || right > LIMIT_RIGHT_PT + 1)) {
        bad.push(`${el.tagName.toLowerCase()}.${el.className || '-'} bottom=${bottom.toFixed(1)}pt right=${right.toFixed(1)}pt`);
      }
    }
    const worst = [...s.querySelectorAll('*')]
      .filter((el) => !el.closest('.footer'))
      .reduce((m, el) => Math.max(m, (el.getBoundingClientRect().bottom - sr.top) * k), 0);
    return { slide: i + 1, worst: worst.toFixed(1), overflow: bad.slice(0, 3) };
  });
});

const pdf = await page.pdf({
  preferCSSPageSize: true, printBackground: true,
  margin: { top: 0, right: 0, bottom: 0, left: 0 },
});
fs.writeFileSync(OUT_PDF, pdf);
await browser.close();

console.log(`wrote ${path.relative(repo, OUT_HTML)} (${html.length} bytes)`);
console.log(`wrote ${path.relative(repo, OUT_PDF)} (${pdf.length} bytes)`);
let bad = 0;
for (const r of report) {
  if (r.overflow.length) {
    bad++;
    console.log(`slide ${r.slide}: OVERFLOW (lowest element ${r.worst}pt of 484)`);
    for (const o of r.overflow) console.log('   ', o);
  } else {
    console.log(`slide ${r.slide}: ok (lowest element ${r.worst}pt of 484)`);
  }
}
console.log(bad ? `geometry: ${bad} slide(s) overflow` : `geometry: all ${TOTAL} slides inside the content box`);
if (bad) process.exitCode = 1;
