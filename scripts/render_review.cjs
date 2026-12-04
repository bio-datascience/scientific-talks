// Render the same native SVG objects used by the browser for visual review.
const fs=require('fs');const path=require('path');
const sharp=require(process.env.SLIDES_SHARP_MODULE||'sharp');
const root=path.resolve(__dirname,'..'),base=path.join(root,'site/lifescience');
const deck=JSON.parse(fs.readFileSync(path.join(base,'deck.json')));
const pngCache=new Map();
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
function svgFor(slide,state){
 let result=`<svg xmlns="http://www.w3.org/2000/svg" width="${deck.width}" height="${deck.height}" viewBox="0 0 ${deck.width} ${deck.height}"><rect width="100%" height="100%" fill="white"/>`;
 for(const item of state.objects){
  if(!item.visible||item.opacity===0)continue;const obj=slide.textures[item.texture];
  result+=`<defs><clipPath id="clip-${item.texture}"><rect x="0" y="0" width="${obj.width}" height="${obj.height}"/></clipPath></defs><g transform="translate(${item.x} ${item.y}) scale(${item.width/obj.width} ${item.height/obj.height})" opacity="${item.opacity}" clip-path="url(#clip-${item.texture})">`;
  if(obj.artwork){const a=obj.artwork;result+=`<image href="data:image/png;base64,${pngCache.get(a.src)}" x="${a.x}" y="${a.y}" width="${a.width}" height="${a.height}"/>`;}
  for(const r of obj.text){
   result+=`<text x="${r.x}" y="${r.y}" fill="${r.fill}" font-size="${r.size*deck.typography.fontScale}" font-family="${esc(deck.typography.fontFamily||r.family)}, Helvetica, Arial, sans-serif" font-weight="${r.weight}" font-style="${r.style}" ${deck.typography.preserveTextWidth&&r.width>0?`textLength="${r.width}" lengthAdjust="spacingAndGlyphs"`:''} ${r.angle?`transform="rotate(${r.angle} ${r.x} ${r.y})"`:''} xml:space="preserve">${esc(r.text)}</text>`;
  }
  result+='</g>';
 }
 return result+'</svg>';
}
async function main(){
 const qa=path.join(root,'work/lifescience/qa');fs.mkdirSync(qa,{recursive:true});
 const wanted=process.argv.includes('--all')?deck.slides.map((_,i)=>i):[0,1];
 const thumbs=[];
 for(const i of wanted)for(const obj of Object.values(deck.slides[i].textures))if(obj.artwork&&!pngCache.has(obj.artwork.src))pngCache.set(obj.artwork.src,(await sharp(path.join(base,obj.artwork.src)).png().toBuffer()).toString('base64'));
 for(const i of wanted){const slide=deck.slides[i];
  for(const [b,state]of slide.states.entries()){
   const svg=svgFor(slide,state),name=`${slide.id}-build-${b}`;
   fs.writeFileSync(path.join(qa,name+'.svg'),svg);
   const png=await sharp(Buffer.from(svg),{density:144}).png().toBuffer();
   fs.writeFileSync(path.join(qa,name+'.png'),png);
   const thumb=await sharp(png).resize(360,270).extend({top:22,bottom:0,left:0,right:0,background:'white'}).composite([{input:Buffer.from(`<svg width="360" height="22"><text x="8" y="16" font-size="13">Slide ${i+1} · build ${b+1} / ${slide.states.length}</text></svg>`),top:0,left:0}]).png().toBuffer();
   thumbs.push(thumb);
  }
 }
 for(let offset=0;offset<thumbs.length;offset+=24){
  const group=thumbs.slice(offset,offset+24);const sheet=sharp({create:{width:360*4,height:292*Math.ceil(group.length/4),channels:3,background:'#ccc'}});
  await sheet.composite(group.map((input,i)=>({input,left:(i%4)*360,top:Math.floor(i/4)*292}))).png().toFile(path.join(qa,`contact-${Math.floor(offset/24)+1}.png`));
 }
 console.log(`${wanted.length} slides, ${thumbs.length} reveal states rendered`);
}
main().catch(e=>{console.error(e);process.exit(1)});
