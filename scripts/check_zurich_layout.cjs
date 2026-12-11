const fs=require('fs');const path=require('path');
const runtime='/Users/cmueller/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const {chromium}=require(runtime+'/playwright');const sharp=require(runtime+'/sharp');
(async()=>{
const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
const page=await browser.newPage({viewport:{width:1200,height:940}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('file://'+process.cwd()+'/drafts/zurich/index.html');await page.waitForFunction(()=>window.MathJax?.tex2svg);await page.waitForTimeout(500);
const dir='work/zurich/story-review';fs.mkdirSync(dir,{recursive:true});
const audit=await page.evaluate(()=>{
 let issues=[],mathErrors=[],states=0;
 for(let i=0;i<deck.slides.length;i++)for(let b=0;b<deck.slides[i].states.length;b++){
  slideIndex=i;build=b;render();states++;const box=svg.getBoundingClientRect();
  for(const t of svg.querySelectorAll('text')){let r=t.getBoundingClientRect();if(r.width&&r.height&&(r.left<box.left-2||r.right>box.right+2||r.top<box.top-2||r.bottom>box.bottom+2))issues.push({slide:i+1,build:b,text:t.textContent});}
  for(const e of svg.querySelectorAll('[data-mjx-error],[data-mml-node="merror"]'))mathErrors.push({slide:i+1,build:b,error:e.textContent});
 }
 return {slides:deck.slides.length,states,issues,mathErrors,fontFaces:[...document.fonts].map(f=>({family:f.family,weight:f.weight,status:f.status}))};
});
const total=await page.evaluate(()=>deck.slides.length);let thumbs=[];
for(let i=0;i<total;i++){
 await page.evaluate(i=>{slideIndex=i;build=deck.slides[i].states.length-1;render()},i);
 await page.waitForTimeout(15);const pic=await page.locator('#slide').screenshot();fs.writeFileSync(path.join(dir,`slide-${String(i+1).padStart(3,'0')}.png`),pic);
 thumbs.push(await sharp(pic).resize(360,270).extend({top:22,bottom:0,left:0,right:0,background:'white'}).composite([{input:Buffer.from(`<svg width="360" height="22"><text x="8" y="16" font-size="13">Slide ${i+1}</text></svg>`),top:0,left:0}]).png().toBuffer());
}
for(let start=0;start<thumbs.length;start+=20){let group=thumbs.slice(start,start+20);await sharp({create:{width:1440,height:292*Math.ceil(group.length/4),channels:3,background:'#ccc'}}).composite(group.map((input,i)=>({input,left:(i%4)*360,top:Math.floor(i/4)*292}))).png().toFile(path.join(dir,`contact-${start/20+1}.png`));}
audit.browserErrors=errors;fs.writeFileSync(path.join(dir,'audit.json'),JSON.stringify(audit,null,2));console.log(JSON.stringify(audit));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
