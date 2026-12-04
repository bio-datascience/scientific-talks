// deck.json owns text, artwork placement, and ordered reveal states.
// Rendering never inserts corrective masks or a second copy of text.
const NS='http://www.w3.org/2000/svg';
const svg=document.querySelector('#slide');
const deck=await fetch('deck.json').then(r=>{if(!r.ok)throw Error('Could not load slides');return r.json()});
svg.setAttribute('viewBox',`0 0 ${deck.width} ${deck.height}`);
let slideIndex=0,build=0;
const el=(tag,attrs={})=>{const n=document.createElementNS(NS,tag);for(const [k,v]of Object.entries(attrs))if(v!==null)n.setAttribute(k,v);return n};
function render(){
  const slide=deck.slides[slideIndex],state=slide.states[build];
  svg.replaceChildren();
  svg.setAttribute('aria-label',`${slide.title}, slide ${slideIndex+1}, reveal ${build+1} of ${slide.states.length}`);
  const title=el('title');title.textContent=slide.title;svg.append(title);
  const type=deck.typography;
  for(const item of state.objects){
    if(!item.visible||item.opacity===0)continue;
    const obj=slide.textures[item.texture];
    const group=el('g',{'data-object':item.texture,transform:`translate(${item.x} ${item.y}) scale(${item.width/obj.width} ${item.height/obj.height})`,opacity:item.opacity});
    // Each exported PDF resource has a page boundary. Keep reconstructed text
    // inside it, just as PDF rendering clips the corresponding artwork.
    const clipId=`clip-${item.texture}`,defs=el('defs'),clip=el('clipPath',{id:clipId});
    clip.append(el('rect',{x:0,y:0,width:obj.width,height:obj.height}));defs.append(clip);group.append(defs);
    group.setAttribute('clip-path',`url(#${clipId})`);
    if(obj.artwork){const a=obj.artwork;group.append(el('image',{href:a.src,x:a.x,y:a.y,width:a.width,height:a.height}));}
    for(const [i,r]of obj.text.entries()){
      const text=el('text',{'data-text':`${item.texture}:${i}`,x:r.x,y:r.y,fill:r.fill,
        'font-family':`${type.fontFamily||r.family}, Helvetica, Arial, sans-serif`,
        'font-size':r.size*type.fontScale,'font-weight':r.weight,'font-style':r.style,
        'textLength':type.preserveTextWidth&&r.width>0?r.width:null,
        'lengthAdjust':type.preserveTextWidth?'spacingAndGlyphs':null,
        transform:r.angle?`rotate(${r.angle} ${r.x} ${r.y})`:null});
      text.textContent=r.text;
      if(r.href){const link=el('a',{href:r.href,target:'_blank',rel:'noopener noreferrer'});link.append(text);group.append(link)}else group.append(text);
    }
    svg.append(group);
  }
  document.querySelector('#position').textContent=`${slideIndex+1} / ${deck.slides.length} · ${build+1} / ${slide.states.length}`;
  document.querySelector('#previous').disabled=slideIndex===0&&build===0;
  document.querySelector('#next').disabled=slideIndex===deck.slides.length-1&&build===slide.states.length-1;
  document.title=`${slide.title} · Würzburg LifeScience`;
  const hash=`#/${slide.id}/${build}`;
  if(location.hash!==hash)history.replaceState(null,'',hash);
}
function navigate(direction){
  if(direction>0){if(build<deck.slides[slideIndex].states.length-1)build++;else if(slideIndex<deck.slides.length-1){slideIndex++;build=0}}
  else{if(build>0)build--;else if(slideIndex>0){slideIndex--;build=deck.slides[slideIndex].states.length-1}}
  render();
}
function fromHash(){
  const match=location.hash.match(/^#\/slide-(\d+)(?:\/(\d+))?$/);
  if(match){slideIndex=Math.max(0,Math.min(deck.slides.length-1,Number(match[1])-1));build=Math.max(0,Math.min(deck.slides[slideIndex].states.length-1,Number(match[2]||0)))}
  render();
}
const overview=document.querySelector('#overview');
for(const [i,s]of deck.slides.entries()){
  const li=document.createElement('li'),a=document.createElement('a');a.textContent=s.title;a.href=`#/${s.id}/0`;
  a.addEventListener('click',()=>{overview.close();slideIndex=i;build=0;render()});li.append(a);document.querySelector('#slide-list').append(li);
}
document.querySelector('#overview-button').onclick=()=>overview.showModal();
document.querySelector('#close-overview').onclick=()=>overview.close();
document.querySelector('#previous').onclick=()=>navigate(-1);
document.querySelector('#next').onclick=()=>navigate(1);
document.querySelector('#fullscreen').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
svg.addEventListener('click',e=>{if(!e.target.closest('a')&&getSelection().isCollapsed)navigate(1)});
document.addEventListener('keydown',e=>{
  if(overview.open)return;
  if(['ArrowRight','ArrowDown',' ','PageDown'].includes(e.key)){e.preventDefault();navigate(1)}
  if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();navigate(-1)}
  if(e.key==='Home'){slideIndex=0;build=0;render()}
  if(e.key==='End'){slideIndex=deck.slides.length-1;build=deck.slides[slideIndex].states.length-1;render()}
  if(e.key==='Escape')overview.showModal();
  if(e.key.toLowerCase()==='f')document.querySelector('#fullscreen').click();
});
window.addEventListener('hashchange',fromHash);
document.querySelector('#loading').remove();
fromHash();
