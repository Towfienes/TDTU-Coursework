// Export source-derived SVG frames; Figma wiring remains a native editor step.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from '../render/node_modules/playwright-core/index.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const out=path.join(here,'figma-import');
const screens=['hubs','menu','cart','checkout','payment','track','revenue','utilization','dashboard','payment-tourist'];
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/home/towfienes/.cache/ms-playwright/chromium-1194/chrome-linux/chrome',args:['--no-sandbox']});
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let count=0;
try {
 const page=await browser.newPage({viewport:{width:1440,height:900}});
 for(const width of [1440,390])for(const [i,screen]of screens.entries()){
  if(width===390&&!['menu','checkout','track'].includes(screen))continue;
  await page.setViewportSize({width,height:width===390?844:900});
  await page.goto('file://'+path.join(here,'index.html')+'#'+(screen==='payment-tourist'?'payment':screen));await page.evaluate(()=>document.fonts.ready);
  if(screen==='payment-tourist')await page.locator('[data-act="type"][data-v="tourist"]').click();
  const model=await page.evaluate(()=>{
   const boxes=[],texts=[],svgs=[];
   for(const el of document.querySelectorAll('body *')){
    if(el.closest('svg')||['SCRIPT','STYLE'].includes(el.tagName))continue;
    const r=el.getBoundingClientRect(),s=getComputedStyle(el);
    if(!r.width||!r.height||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth||s.visibility==='hidden')continue;
    const b={x:r.x,y:r.y,w:r.width,h:r.height};
    if(el.tagName.toLowerCase()==='svg'){svgs.push({...b,html:el.outerHTML});continue;}
    if(s.backgroundColor!=='rgba(0, 0, 0, 0)'||parseFloat(s.borderTopWidth)>0)boxes.push({...b,fill:s.backgroundColor,stroke:s.borderTopColor,border:parseFloat(s.borderTopWidth),radius:parseFloat(s.borderRadius)||0});
   }
   // Inline SVGs retain chart geometry, legends and icons.
   for(const el of document.querySelectorAll('svg')){const r=el.getBoundingClientRect();if(r.width&&r.height&&r.top<innerHeight)svgs.push({x:r.x,y:r.y,w:r.width,h:r.height,html:el.outerHTML});}
   const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
   let node;
   while((node=walker.nextNode())){
    if(node.parentElement.closest('svg,script,style'))continue;
    const s=getComputedStyle(node.parentElement);if(s.display==='none'||s.visibility==='hidden')continue;
    let run=null;
    for(let i=0;i<node.length;i++){
     const range=document.createRange();range.setStart(node,i);range.setEnd(node,i+1);const r=range.getBoundingClientRect();
     if(!r.width||!r.height||r.y<0||r.y>innerHeight||r.x<0||r.x>innerWidth)continue;
     if(!run||Math.abs(run.y-r.y)>1){if(run)texts.push(run);run={x:r.x,y:r.y,w:r.width,h:r.height,text:'',font:parseFloat(s.fontSize),weight:s.fontWeight,color:s.color};}
     run.text+=s.textTransform==='uppercase'?node.textContent[i].toUpperCase():node.textContent[i];run.w=r.right-run.x;
    }
    if(run)texts.push(run);
   }
   return{boxes,texts,svgs,width:innerWidth,height:innerHeight};
  });
  for(const stage of ['01-Sketch','02-Wireframe','03-Visual','04-Prototype']){
   const rough=stage.startsWith('01'),grey=rough||stage.startsWith('02');
   const parts=[`<svg xmlns="http://www.w3.org/2000/svg" width="${model.width}" height="${model.height}" viewBox="0 0 ${model.width} ${model.height}"><rect width="100%" height="100%" fill="white"/>`];
   for(const b of model.boxes){
    if(rough&&(b.w<70||b.h<25))continue;
    const fill=grey?(b.fill==='rgba(0, 0, 0, 0)'?'none':'#F3F3F3'):b.fill;
    parts.push(`<rect x="${b.x.toFixed(1)}" y="${b.y.toFixed(1)}" width="${b.w.toFixed(1)}" height="${b.h.toFixed(1)}" rx="${rough?0:b.radius}" fill="${fill}" stroke="${grey?'#808080':b.stroke}" stroke-width="${grey?1:b.border}" ${rough?'stroke-dasharray="5 3"':''}/>`);
   }
   if(!rough)for(const original of model.svgs){const v={...original,html:grey?original.html.replace(/#[0-9a-fA-F]{3,8}\b/g,'#777'):original.html};parts.push(`<svg x="${v.x}" y="${v.y}" width="${v.w}" height="${v.h}" viewBox="0 0 ${v.w} ${v.h}">${v.html}</svg>`);}
   for(const t of model.texts){
    if(rough&&t.font<18){if(t.text.trim())parts.push(`<line x1="${t.x}" y1="${t.y+t.h/2}" x2="${t.x+Math.min(t.w,180)}" y2="${t.y+t.h/2}" stroke="#aaa" stroke-width="3"/>`);continue;}
    parts.push(`<text x="${t.x.toFixed(1)}" y="${(t.y+t.h*.8).toFixed(1)}" font-family="Arial, sans-serif" font-size="${t.font}" font-weight="${t.weight}" fill="${grey?'#222':t.color}">${esc(t.text)}</text>`);
   }
   parts.push('</svg>');const dir=path.join(out,stage);fs.mkdirSync(dir,{recursive:true});
   fs.writeFileSync(path.join(dir,`${String(i+1).padStart(2,'0')}-${screen}-${width}.svg`),parts.join('\n'));count++;
  }
 }
}finally{await browser.close();}
if(count!==52)throw new Error(`Expected 52 source-derived frames, found ${count}`);
console.log(`Prepared ${count} SVG frames across four stages. Native Figma import/wiring not executed.`);
