"""Recover higher-resolution artwork from native Keynote PDF resources.
Preserve geometry and remove only the authored text already editable in the deck.
Never flatten a full slide or modify the original Würzburg assets.
"""
from pathlib import Path
import json,sys,re
import pypdfium2 as pdfium
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ingest_keynote import SOURCE,native_font,normalized,flatten
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'drafts/zurich';DEST=BASE/'figures/highres';DEST.mkdir(parents=True,exist_ok=True)
original=json.loads((ROOT/'site/lifescience/deck.json').read_text());current=json.loads((BASE/'deck.json').read_text());lookup={}
for s in original['slides']:
 for tid,t in s['textures'].items():
  a=t.get('artwork')
  if a:lookup.setdefault(Path(a['src']).name,(s['sourceId'],tid,t))
used={Path(t['artwork']['src']).name for s in current['slides'] for t in s['textures'].values() if t.get('artwork') and 'lifescience/assets/' in t['artwork']['src']}
cache={};manifest={};scale=6
for name in sorted(used):
 if name not in lookup:continue
 sid,tid,t=lookup[name];a=t['artwork'];target=DEST/(Path(name).stem+'-6x.webp')
 data=cache.get(sid)
 if data is None:
  data=json.loads((SOURCE/sid/f'{sid}.json').read_text());cache[sid]=data
 accessible=[v for event in data['events'] for v in event.get('accessibility',[]) if 'text' in v and (v['text'].startswith('http') or not re.search(r'\.(pdf|png|jpe?g|gif|tiff?|svg|heic|webp)$',v['text'],re.I))]
 positions={}
 for event in data['events']:
  for item in flatten(event.get('baseLayer',{})):positions.setdefault(item['texture'],[]).append((item['x'],item['y']))
 def authored(content,x,y):
  content=normalized(content)
  if not content:return False
  for ox,oy in positions.get(tid,[(0,0)]):
   for v in accessible:
    box=v['targetRectangle']
    if box['x']-2<=x+ox<=box['x']+box['width']+2 and box['y']-2<=y+oy<=box['y']+box['height']+2:
     txt=normalized(v['text'])
     if content in txt or txt in content or len(content)<=2 or v['text']=='\ufffc':return True
  return False
 with pdfium.PdfDocument(SOURCE/sid/'assets'/f'{sid}.pdf') as pdf:
  page=pdf[t['sourcePage']-1];textpage=page.get_textpage()
  for obj in page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_TEXT],max_depth=1,textpage=textpage):
   if not native_font(obj.get_font().get_base_name()):continue
   left,bottom,right,top=obj.get_bounds()
   if authored(obj.extract(),(left+right)/2,t['height']-(bottom+top)/2):
    if not pdfium.raw.FPDFTextObj_SetTextRenderMode(obj,3):raise RuntimeError('Cannot separate authored text')
  image=page.render(scale=scale,fill_color=(0,0,0,0)).to_pil().convert('RGBA')
  crop=image.crop(tuple(round(v*scale) for v in [a['x'],a['y'],a['x']+a['width'],a['y']+a['height']]))
  crop.save(target,format='WEBP',lossless=True,method=4)
 manifest[name]=dict(src='figures/highres/'+target.name,sourceSlide=sid,sourcePage=t['sourcePage'],renderScale=scale,pixels=list(crop.size),bytes=target.stat().st_size)
 print(len(manifest),name,flush=True)
(BASE/'highres-artwork.json').write_text(json.dumps(manifest,indent=2))
print('Recovered',len(manifest),'native artwork resources.')
