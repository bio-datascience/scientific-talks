import fs from 'node:fs/promises';
import path from 'node:path';
import {chromium} from 'playwright';
const root=process.cwd(),dir=path.join(root,'work/zurich/pptx-build');
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
const p=await b.newPage({viewport:{width:1200,height:940}});
await p.goto('file://'+root+'/drafts/zurich/index.html');await p.waitForFunction(()=>window.MathJax?.tex2svg);await p.evaluate(()=>document.fonts.ready);
const result=await p.evaluate(()=>{
 const out=[];
 for(let i=0;i<deck.slides.length;i++){
  const s=deck.slides[i],entries={},states=[];
  for(let st=0;st<s.states.length;st++){
   slideIndex=i;build=st;render();let keys=[];
   const box=svg.getBoundingClientRect(),rx=720/box.width,ry=540/box.height;
   const frame=e=>{const r=e.getBoundingClientRect();return {x:(r.x-box.x)*rx,y:(r.y-box.y)*ry,w:r.width*rx,h:r.height*ry}};
   for(const g of svg.children){
    const texture=g.getAttribute('data-object');if(!texture)continue;
    const item=s.states[st].objects.find(o=>o.texture===texture),t=s.textures[texture];
    const suffix=JSON.stringify([item.x,item.y,item.width,item.height,item.opacity]);
    if(t.artwork){const key=texture+suffix+'-image';entries[key]={key,type:'image',texture,item,resource:t};keys.push(key);}
    for(const text of g.querySelectorAll('text[data-text]')){
     const idx=+text.getAttribute('data-text').split(':').pop(),run=t.text[idx];if(!run.text.trim())continue;
     const key=texture+suffix+'-text'+idx;
     entries[key]={key,type:'text',run,frame:frame(text),item,resource:t};keys.push(key);
    }
    const math=g.querySelector('svg[data-tex]');
    if(math){const key=texture+suffix+'-math';entries[key]={key,type:'math',tex:t.math.slice(2,-2),frame:frame(math),size:(t.mathSize||21)*item.height/t.height,item};keys.push(key);}
   }
   states.push(keys);
  }
  out.push({title:s.title,notes:s.notes||'',section:s.section,entries:Object.values(entries),states});
 }
 return out;
});
await fs.writeFile(path.join(dir,'extracted.json'),JSON.stringify(result));
const tex=[...new Set(result.flatMap(s=>s.entries.filter(e=>e.type==='math').map(e=>e.tex)))];
await fs.writeFile(path.join(dir,'equations.json'),JSON.stringify(tex));
await fs.writeFile(path.join(dir,'equations.md'),tex.map((t,i)=>`EQUATION${i}\n\n$$\n${t}\n$$\n`).join('\n'));
console.log(JSON.stringify({slides:result.length,math:tex.length,entries:result.reduce((a,s)=>a+s.entries.length,0)}));await b.close();
