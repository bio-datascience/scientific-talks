"""Restore two source slides without PDF-flattened text or overpaint masks."""
from pathlib import Path
import json,zipfile,io,copy,textwrap
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'drafts/zurich';F=P/'figures'
a=json.loads((P/'wuerzburg-compositional-intro.json').read_text())
def texture(text):return dict(width=720,height=540,artwork=None,text=text)
def run(txt,x,y,size=17,fill='#000000'):
 return dict(text=txt,x=x,y=y,width=0,size=size,family='Helvetica',weight='300',style='normal',fill=fill,angle=0)
def item(key,x=0,y=0,w=720,h=540):return dict(texture=key,x=x,y=y,width=w,height=h,visible=True,opacity=1)
# Slide9: source slide12. Keep the existing right-hand figure and title.
s=a[3];t=s['textures']['original'];t['text']=[r for r in t['text'] if r['y']<75 or r['x']>330]
bullets=[('Often cross-sectional data',125),('Noisy with uncertain error distributions',175),('Number of samples n ≪ p (number of predictors, e.g. OTUs, ASVs, …)',240),('Outliers present in the data',320),('Compositionality and zero inflation',380)]
r=[]
for txt,y in bullets:
 color='#65b32e' if txt.startswith('Compositionality') else '#000000'
 r.append(run('•',12,y,17,color))
 for j,line in enumerate(textwrap.wrap(txt,width=31,break_long_words=False)):
  r.append(run(line,35,y+j*22,17,color))
s['textures']['restored-bullets']=texture(r)
s['states']=[dict(objects=[item('original'),item('restored-bullets')])]
s['notes']+=' Restored the five original source-slide12 bullets as editable text. Missing PDF CID glyphs previously caused whole lines to be discarded.'
# Slide11: source slide13. The source builds remove right cover285, then left284.
# Split the original scientific artwork instead of reproducing white cover boxes.
s=a[5];old=s['textures'].get('original',s['textures'].get('title'));titles=[r for r in old['text'] if r['y']<75]
header=Image.open(F/'wuerzburg-cohort-6.webp').convert('RGBA')
header.crop((0,0,header.width,round(header.height*40/540))).save(F/'composition-source-header.png')
s['textures']={'title':texture(titles),'header':dict(width=720,height=40,artwork=dict(src='figures/composition-source-header.png',x=0,y=0,width=720,height=40),text=[])}
with zipfile.ZipFile(ROOT/'work/lifescience/source-export/LifeScienceSeminar2026.pptx') as z:
 im=Image.open(io.BytesIO(z.read('ppt/media/image25.png'))).convert('RGBA')
 source_size=im.size
 crops=[('arrows',(477,360,1005,600)),('relative',(470,625,1000,1115)),('right',(1005,260,1475,810)),('left',(0,260,460,810))]
 sx=708/source_size[0];sy=(5700515/12700)/source_size[1];oy=725685/12700
 base=[item('header',0,0,720,40),item('title')];states=[]
 for name,(x0,y0,x1,y1) in crops:
  namefile='composition-trajectory-'+name+'.png';crop=im.crop((x0,y0,x1,y1));crop.save(F/namefile)
  w,h=crop.size
  s['textures'][name]=dict(width=w,height=h,artwork=dict(src='figures/'+namefile,x=0,y=0,width=w,height=h),text=[])
  base.append(item(name,x0*sx,oy+y0*sy,w*sx,h*sy))
  if name!='arrows':states.append(dict(objects=copy.deepcopy(base)))
 s['states']=states
s['notes']+=' Recovered original image25 from source PowerPoint slide13. Initial relative-abundance panel; reveal right absolute-abundance trajectory, then left, following source animation targets285 then284. Source network cartoons remain omitted as in the authored covered view; no overpaint masks are used.'
(P/'wuerzburg-compositional-intro.json').write_text(json.dumps(a,ensure_ascii=False,indent=2))
(F/'composition-trajectories-provenance.json').write_text(json.dumps(dict(source='work/lifescience/source-export/LifeScienceSeminar2026.pptx',part='ppt/media/image25.png',sourceSlide=13,sourceSize=source_size,crops=crops,revealOrder=['relative','right','left']),indent=2))
