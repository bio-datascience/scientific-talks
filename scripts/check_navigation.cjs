// Exercise the actual player against every reveal and every deep link.
// This checks player logic without substituting for browser visual inspection.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'..'),deck=JSON.parse(fs.readFileSync(path.join(root,'site/lifescience/deck.json')));
class Element{
 constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.handlers={};this.open=false;this.textContent=''}
 setAttribute(k,v){this.attrs[k]=String(v)}append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}addEventListener(k,f){this.handlers[k]=f}
 remove(){}showModal(){this.open=true}close(){this.open=false}click(){this.onclick?.()}
}
const nodes=new Map(),events={},windowEvents={},location={hash:'#/slide-001/0'};
const document={querySelector:s=>{if(!nodes.has(s))nodes.set(s,new Element(s));return nodes.get(s)},
 createElement:t=>new Element(t),createElementNS:(_,t)=>new Element(t),
 addEventListener:(k,f)=>events[k]=f,documentElement:{requestFullscreen:()=>Promise.resolve()}};
const context={document,location,history:{replaceState:(_,__,hash)=>location.hash=hash},
 fetch:async()=>({ok:true,json:async()=>deck}),window:{addEventListener:(k,f)=>windowEvents[k]=f},getSelection:()=>({isCollapsed:true}),console};
function key(key){events.keydown({key,preventDefault(){}})}
function texts(n){return [...(n.tag==='text'?[n.textContent]:[]),...n.children.flatMap(texts)]}
async function main(){
 const code=fs.readFileSync(path.join(root,'site/lifescience/slides.js'),'utf8');
 await vm.runInNewContext(`(async()=>{${code}\n})()`,context);
 let count=0;
 for(const [i,s]of deck.slides.entries())for(let b=0;b<s.states.length;b++){
  assert.equal(location.hash,`#/${s.id}/${b}`);assert(texts(nodes.get('#slide')).length>0);
  count++;key('ArrowRight');
 }
 assert(nodes.get('#next').disabled);
 for(let i=1;i<count;i++)key('ArrowLeft');
 assert.equal(location.hash,'#/slide-001/0');assert(nodes.get('#previous').disabled);
 for(const s of deck.slides){location.hash=`#/${s.id}/${s.states.length-1}`;windowEvents.hashchange();assert.equal(location.hash,`#/${s.id}/${s.states.length-1}`)}
 location.hash='#/slide-002/0';windowEvents.hashchange();
 for(let i=0;i<5;i++){key(' ');assert(location.hash.startsWith('#/slide-002/'))}
 key(' ');assert.equal(location.hash,'#/slide-003/0');
 console.log(`${count} reveals traversed forwards and backwards; ${deck.slides.length} deep links and the first teaching sequence passed.`);
}
main().catch(e=>{console.error(e);process.exit(1)});
