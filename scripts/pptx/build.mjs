import fs from 'node:fs/promises';import path from 'node:path';import crypto from 'node:crypto';
import sharp from 'sharp';import {Presentation,PresentationFile} from '@oai/artifact-tool';
const root=process.cwd(),dir=path.join(root,'work/zurich/pptx-build'),data=JSON.parse(await fs.readFile(path.join(dir,'extracted.json'),'utf8'));
const presentation=Presentation.create({slideSize:{width:960,height:720}}),S=4/3;
const manifest=[],cache=new Map(),displayScales=new Map();let total=0;
for(const slide of data)for(const e of slide.entries)if(e.type==='image'){const t=e.resource,k=JSON.stringify([t.artwork,t.width,t.height]);displayScales.set(k,Math.max(displayScales.get(k)||0,e.item.width/t.width));}
function text(slide,name,txt,f,size,family,color,bold=false,italic=false){
 const sh=slide.shapes.add({name,geometry:'textbox',position:{left:f.x*S,top:f.y*S,width:Math.max(3,f.w*S),height:Math.max(3,f.h*S)},fill:'none',line:{fill:'none',width:0}});
 sh.text=txt;sh.text.style={typeface:family,fontSize:size*S,color,bold,italic,wrap:'none',autoFit:'none',verticalAlignment:'top',insets:0};return sh;
}
async function artwork(e){
 const t=e.resource,a=t.artwork,key=JSON.stringify([a,t.width,t.height]);if(cache.has(key))return cache.get(key);
 const source=path.resolve(root,'drafts/zurich',a.src),scale=Math.min(6,(displayScales.get(key)||1)*4);
 const meta=await sharp(source).metadata();
 // Crop to the resource viewport, exactly as the SVG renderer does.
 const x0=Math.max(0,a.x),y0=Math.max(0,a.y),x1=Math.min(t.width,a.x+a.width),y1=Math.min(t.height,a.y+a.height);
 if(x1<=x0||y1<=y0)return null;
 const buf=await sharp(source).resize(Math.max(1,Math.round(a.width*scale)),Math.max(1,Math.round(a.height*scale)),{fit:'fill'}).png().toBuffer();
 const crop={left:Math.max(0,Math.round((x0-a.x)*scale)),top:Math.max(0,Math.round((y0-a.y)*scale)),width:Math.max(1,Math.round((x1-x0)*scale)),height:Math.max(1,Math.round((y1-y0)*scale))};
 const bytes=await sharp(buf).extract(crop).png().toBuffer();
 const answer={bytes,x:x0,y:y0,w:x1-x0,h:y1-y0};cache.set(key,answer);return answer;
}
for(let i=0;i<data.length;i++){
 const s=data[i],slide=presentation.slides.add(),rows=[];slide.background.fill='#FFFFFF';
 slide.speakerNotes.text=[s.notes,...s.entries.filter(e=>e.type==='math').map(e=>'LaTeX: '+e.tex)].join('\n\n');
 for(let j=0;j<s.entries.length;j++){
  const e=s.entries[j],name=`export-${i}-${j}`;
  if(e.type==='text'){
   const r=e.run,scale=e.item.height/e.resource.height,fsz=r.size*scale;
   // Use measured browser ink width, plus editable text margin; post-export
   // baseline and horizontal metrics are set explicitly in DrawingML.
   const f={...e.frame,w:e.frame.w+Math.max(3,fsz*.18),h:fsz*1.35};
   text(slide,name,r.text,f,fsz,(r.family==='Helvetica'?(+r.weight>=600?'Helvetica':'Helvetica Light'):r.family)||'Helvetica Light',r.fill||'#0a5416',+r.weight>=600,r.style==='italic');
   rows.push({...e,name,size:fsz});
  }else if(e.type==='math'){
   text(slide,name,'EQUATION',e.frame,e.size,'Cambria Math','#0a5416');rows.push({...e,name});
  }else{
   const a=await artwork(e);if(!a)continue;const it=e.item,t=e.resource;
   const f={left:(it.x+a.x*it.width/t.width)*S,top:(it.y+a.y*it.height/t.height)*S,width:a.w*it.width/t.width*S,height:a.h*it.height/t.height*S};
   slide.images.add({blob:a.bytes,contentType:'image/png',alt:name,fit:'contain',position:f});rows.push({...e,name});
  }
 }
 manifest.push({title:s.title,states:s.states,rows});total+=rows.length;
 if(i%10===0)console.log('Slide '+(i+1));
}
await fs.writeFile(path.join(dir,'manifest.json'),JSON.stringify(manifest));
await (await PresentationFile.exportPptx(presentation)).save(path.join(dir,'artifact-draft.pptx'));
console.log(JSON.stringify({slides:data.length,objects:total,images:cache.size}));
