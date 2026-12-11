// deck.json owns text, artwork placement, and ordered reveal states.
// Rendering never inserts corrective masks or a second copy of text.
const NS='http://www.w3.org/2000/svg';
const svg=document.querySelector('#slide');
const deck=window.ZURICH_DECK;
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
      const text=el('text',{'data-text':`${item.texture}:${i}`,x:r.x,y:r.y,fill:r.fill,'text-anchor':r.anchor||null,
        'font-family':`${r.family==='Helvetica'?'ZurichHelvetica':(type.fontFamily||r.family)}, Helvetica, Arial, sans-serif`,
        'font-size':r.size*type.fontScale,'font-weight':r.weight,'font-style':r.style,
        'textLength':type.preserveTextWidth&&r.width>0?r.width:null,
        'lengthAdjust':type.preserveTextWidth?'spacingAndGlyphs':null,
        transform:r.angle?`rotate(${r.angle} ${r.x} ${r.y})`:null});
      text.textContent=r.text;
      if(r.href){const link=el('a',{href:r.href,target:r.href.startsWith('#/')?'_self':'_blank',rel:'noopener noreferrer'});link.append(text);group.append(link)}else group.append(text);
    }
    if(obj.math&&window.MathJax?.tex2svg){
      const tex=obj.math.slice(2,-2);
      const math=window.MathJax.tex2svg(tex,{display:true}).querySelector('svg');
      math.setAttribute('x','4');math.setAttribute('y','4');
      const vb=math.getAttribute('viewBox').split(/\s+/).map(Number);
      const mathSize=obj.mathSize||21;
      const naturalWidth=vb[2]*mathSize/1000,naturalHeight=vb[3]*mathSize/1000;
      const fit=Math.min(1,(obj.width-8)/naturalWidth,(obj.height-8)/naturalHeight);
      math.setAttribute('width',naturalWidth*fit);math.setAttribute('height',naturalHeight*fit);
      math.setAttribute('y',Math.max(4,(obj.height-naturalHeight*fit)/2));
      math.setAttribute('preserveAspectRatio','xMinYMid meet');
      math.style.cssText='color:#0a5416;overflow:visible';
      math.setAttribute('data-tex',obj.math);math.setAttribute('aria-label',tex);
      group.append(math);
    }
    svg.append(group);
  }

  const review=document.querySelector('#review-status');
  if(review){const r=slide.review;review.textContent=`${slide.section} · ${r.status}: ${r.reason}`;review.dataset.status=r.status;}
  document.querySelector('#position').textContent=`${slideIndex+1} / ${deck.slides.length} · ${build+1} / ${slide.states.length}`;
  document.querySelector('#previous').disabled=slideIndex===0&&build===0;
  document.querySelector('#next').disabled=slideIndex===deck.slides.length-1&&build===slide.states.length-1;
  document.title=`${slide.title} · Zurich working copy`;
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
  const li=document.createElement('li'),a=document.createElement('a');a.textContent=`${s.section} · [${s.review.status}] ${s.title}`;a.href=`#/${s.id}/0`;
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

document.querySelector('#review-toggle').onclick=()=>document.body.classList.toggle('hide-review');
