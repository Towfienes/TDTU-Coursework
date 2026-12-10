import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from '../render/node_modules/playwright-core/index.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const b=await chromium.launch({executablePath:process.env.CHROME_BIN||'/home/towfienes/.cache/ms-playwright/chromium-1194/chrome-linux/chrome',args:['--no-sandbox']});
const checks=[],errors=[];
try{
 const p=await b.newPage();p.on('pageerror',e=>errors.push(String(e)));
 for(const width of [390,768,1440])for(const screen of ['hubs','menu','cart','checkout','payment','track','revenue','utilization','dashboard']){
  await p.setViewportSize({width,height:900});await p.goto('file://'+path.join(here,'index.html')+'#'+screen);
  const geom=await p.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
  assert(geom.scroll<=geom.width+1,`${screen} overflows at ${width}`);checks.push(`${screen} at ${width}: no page overflow`);
 }
 await p.goto('file://'+path.join(here,'index.html')+'#payment');
 assert.equal(await p.evaluate(()=>totalNow().total),205000);checks.push('BR10 worked example 205000');
 await p.locator('[data-act="type"][data-v="tourist"]').click();
 assert.deepEqual(await p.locator('[data-act="pay"]').evaluateAll(es=>es.map(e=>e.dataset.v)),['apple','paypal','cod']);checks.push('BR13 Tourist methods');
 await p.locator('[data-act="type"][data-v="local"]').click();
 assert.deepEqual(await p.locator('[data-act="pay"]').evaluateAll(es=>es.map(e=>e.dataset.v)),['momo','vnpay','cod']);checks.push('BR13 Local methods');
 await p.locator('[data-act="pay"][data-v="cod"]').click();await p.locator('[data-act="place"]').click();
 await p.locator('[data-act="illegal"]').click();assert.equal(await p.evaluate(()=>state.order.status),'Placed');checks.push('BR15 illegal move leaves Placed');
 await p.locator('[data-act="role"][data-v="kitchen"]').click();
 for(const to of ['Confirmed','Preparing','Ready'])await p.locator(`[data-act="move"][data-v="${to}"]`).click();
 await p.locator('[data-act="role"][data-v="admin"]').click();await p.locator('[data-act="assign"]').click();
 await p.locator('[data-act="role"][data-v="shipper"]').click();await p.locator('[data-act="move"][data-v="OutForDelivery"]').click();
 assert(await p.locator('[data-act="move"][data-v="Delivered"]').isDisabled());checks.push('BR14 Delivered disabled until cash confirmed');
 await p.locator('[data-act="cash"]').check();await p.locator('[data-act="move"][data-v="Delivered"]').click();
 assert.equal(await p.evaluate(()=>state.order.status),'Delivered');checks.push('COD journey Placed to Delivered');
 assert.equal(await p.evaluate(()=>state.order.log.length),6);checks.push('Six accepted lifecycle history entries');
 assert.equal(errors.length,0);checks.push('No browser page errors');
 const result={scope:'standalone HTML prototype; not application or native Figma',passed:checks.length,checks};
 fs.writeFileSync(path.join(here,'../render/.build/part2-course/prototype-checks.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await b.close();}
