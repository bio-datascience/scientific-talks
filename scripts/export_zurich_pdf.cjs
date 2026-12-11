// Print each slide's completed reveal state, retaining vector text and math.
const fs=require('fs');const path=require('path');
const {chromium}=require('/Users/cmueller/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{const out='work/zurich/pdf-pages';fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});const p=await b.newPage({viewport:{width:960,height:720}});
await p.goto('file://'+process.cwd()+'/site/zurich/index.html');await p.waitForFunction(()=>window.MathJax?.tex2svg);await p.evaluate(()=>document.fonts.ready);
await p.addStyleTag({content:'@page{size:720pt 540pt;margin:0} html,body{width:720pt!important;height:540pt!important;margin:0!important;padding:0!important;background:white!important;overflow:hidden!important} #presentation,#slide{display:block!important;width:720pt!important;height:540pt!important;margin:0!important;padding:0!important} nav,aside,dialog,#loading{display:none!important}'});
const titles=await p.evaluate(()=>deck.slides.map(s=>s.title));
for(let i=0;i<titles.length;i++){await p.evaluate(i=>{slideIndex=i;build=deck.slides[i].states.length-1;render()},i);await p.evaluate(async()=>{await Promise.all([...svg.querySelectorAll('image')].map(e=>new Promise(r=>{const im=new Image();im.onload=r;im.onerror=r;im.src=e.getAttribute('href')})))});await p.pdf({path:path.join(out,String(i+1).padStart(3,'0')+'.pdf'),width:'10in',height:'7.5in',printBackground:true,preferCSSPageSize:true,margin:{top:0,bottom:0,left:0,right:0}});if(i%20===0)process.stdout.write('Printed '+(i+1)+'\n')}
fs.writeFileSync(path.join(out,'titles.json'),JSON.stringify(titles));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
