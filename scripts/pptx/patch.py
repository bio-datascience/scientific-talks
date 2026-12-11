from pathlib import Path
import json,zipfile,copy,re
from xml.etree import ElementTree as E
D=Path('work/zurich/pptx-build')
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a14':'http://schemas.microsoft.com/office/drawing/2010/main','rel':'http://schemas.openxmlformats.org/package/2006/relationships'}
for k,v in NS.items():E.register_namespace(k,v)
def tag(n):pre,local=n.split(':');return '{'+NS[pre]+'}'+local
def sub(p,n,**kw):return E.SubElement(p,tag(n),{k:str(v) for k,v in kw.items()})
def new(n,**kw):return E.Element(tag(n),{k:str(v) for k,v in kw.items()})
tex=json.loads((D/'equations.json').read_text());eqs=[]
with zipfile.ZipFile(D/'math-reference.pptx') as z:
 for name in sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+.xml$',n)],key=lambda n:int(re.search(r'(\d+)\.xml',n)[1])):
  root=E.fromstring(z.read(name));eqs.extend(root.findall('.//m:oMathPara',NS))
assert len(eqs)==len(tex),(len(eqs),len(tex));eqmap=dict(zip(tex,eqs))
manifest=json.loads((D/'manifest.json').read_text());z=zipfile.ZipFile(D/'artifact-draft.pptx');files={n:z.read(n) for n in z.namelist()};equations=0;events=0
for i,slide in enumerate(manifest,1):
 name=f'ppt/slides/slide{i}.xml';root=E.fromstring(files[name]);tree=root.find('p:cSld/p:spTree',NS);shapes={}
 for sp in tree:
  pr=sp.find('.//p:cNvPr',NS)
  if pr is not None:shapes[pr.get('name')]=sp;shapes[pr.get('descr')]=sp
 for row,sp in zip([r for r in slide['rows'] if r['type']=='image'],tree.findall('p:pic',NS)):
  shapes[row['name']]=sp
 # Relationships for preserved external citations and internal appendix links.
 relname=f'ppt/slides/_rels/slide{i}.xml.rels';rels=E.fromstring(files[relname]);rid=1000
 ids={}
 for row in slide['rows']:
  sp=shapes.get(row['name']);assert sp is not None,(i,row['name'])
  pr=sp.find('.//p:cNvPr',NS);ids[row['key']]=pr.get('id');pr.set('name',row['name'])
  if row['type']=='text':
   family=('Helvetica' if float(row['run'].get('weight',300))>=600 else 'Helvetica Light') if row['run'].get('family')=='Helvetica' else row['run'].get('family','Helvetica Light')
   for rp in sp.findall('.//a:rPr',NS)+sp.findall('.//a:defRPr',NS):
    for fonttag in ['a:latin','a:ea','a:cs']:
     font=rp.find(fonttag,NS)
     if font is None:font=sub(rp,fonttag,typeface=family)
     else:font.set('typeface',family)
   off=sp.find('p:spPr/a:xfrm/a:off',NS)
   # Browser measures ink bounds; DrawingML positions line boxes.
   off.set('y',str(round((row['frame']['y']-row['size']*.17)*12700)))
   href=row['run'].get('href')
   if href:
    if href.startswith(('../','./')):href=(Path.cwd()/'drafts/zurich'/href).resolve().as_uri()
    rid+=1;rr='rId'+str(rid)
    if href.startswith('#/slide-'):
     dest=int(re.search(r'slide-(\d+)',href)[1]);target=f'slide{dest}.xml';typ='slide';extra={}
    else:target=href;typ='hyperlink';extra={'TargetMode':'External'}
    E.SubElement(rels,tag('rel:Relationship'),dict(Id=rr,Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/'+typ,Target=target,**extra))
    for rp in sp.findall('.//a:rPr',NS):
     h=sub(rp,'a:hlinkClick',**{tag('r:id'):rr})
     if typ=='slide':h.set('action','ppaction://hlinksldjump')
  elif row['type']=='math':
   equations+=1;body=sp.find('p:txBody',NS)
   for c in list(body):body.remove(c)
   sub(body,'a:bodyPr',wrap='none',lIns=0,rIns=0,tIns=0,bIns=0,anchor='ctr');sub(body,'a:lstStyle')
   p=sub(body,'a:p');pp=sub(p,'a:pPr',algn='l');sub(pp,'a:buNone')
   dr=sub(pp,'a:defRPr',sz=round(row['size']*100));sub(dr,'a:solidFill');sub(dr[-1],'a:srgbClr',val='0A5416');sub(dr,'a:latin',typeface='Cambria Math')
   m=sub(p,'a14:m');om=copy.deepcopy(eqmap[row['tex']]);jc=om.find('m:oMathParaPr/m:jc',NS)
   if jc is not None:jc.set(tag('m:val'),'left')
   for r in om.findall('.//m:r',NS):
    # Native Office math takes DrawingML character formatting inside a14:m.
    rp=new('a:rPr',sz=round(row['size']*100));fill=sub(rp,'a:solidFill');sub(fill,'a:srgbClr',val='0A5416');sub(rp,'a:latin',typeface='Cambria Math')
    pos=1 if len(r) and r[0].tag==tag('m:rPr') else 0;r.insert(pos,rp)
   for ctrl in om.findall('.//m:ctrlPr',NS):
    rp=sub(ctrl,'a:rPr',sz=round(row['size']*100));fill=sub(rp,'a:solidFill');sub(fill,'a:srgbClr',val='0A5416')
   m.append(om);sub(p,'a:endParaRPr',sz=round(row['size']*100))
   # Allow equation width and height to match the browser box without clipping.
   ext=sp.find('p:spPr/a:xfrm/a:ext',NS)
   ext.set('cx',str(round(max(row['frame']['w']+12,100)*12700)));ext.set('cy',str(round(max(row['frame']['h']+8,row['size']*1.6)*12700)))
 # Native appear/disappear effects, grouped by the original reveal clicks.
 changes=[]
 for before,after in zip(slide['states'],slide['states'][1:]):
  add=[k for k in after if k not in before and k in ids];remove=[k for k in before if k not in after and k in ids]
  if add or remove:changes.append([(ids[k],False) for k in remove]+[(ids[k],True) for k in add])
 if changes:
  timing=sub(root,'p:timing');tn=sub(timing,'p:tnLst');par=sub(tn,'p:par');ct=sub(par,'p:cTn',id=1,dur='indefinite',restart='never',nodeType='tmRoot');children=sub(ct,'p:childTnLst');seq=sub(children,'p:seq',concurrent=1,nextAc='seek');main=sub(seq,'p:cTn',id=2,dur='indefinite',nodeType='mainSeq');mainchildren=sub(main,'p:childTnLst');tid=3
  for change in changes:
   par=sub(mainchildren,'p:par');ct=sub(par,'p:cTn',id=tid,fill='hold');tid+=1;conds=sub(ct,'p:stCondLst');sub(conds,'p:cond',delay='indefinite');cl=sub(ct,'p:childTnLst')
   for j,(spid,visible) in enumerate(change):
    events+=1;par=sub(cl,'p:par');ct=sub(par,'p:cTn',id=tid,presetID=1,presetClass='entr' if visible else 'exit',presetSubtype=0,fill='hold',nodeType='clickEffect' if j==0 else 'withEffect');tid+=1;cs=sub(ct,'p:stCondLst');sub(cs,'p:cond',delay=0);ch=sub(ct,'p:childTnLst');st=sub(ch,'p:set');bh=sub(st,'p:cBhvr');sub(bh,'p:cTn',id=tid,dur=1,fill='hold');tid+=1;target=sub(bh,'p:tgtEl');sub(target,'p:spTgt',spid=spid);attrs=sub(bh,'p:attrNameLst');an=sub(attrs,'p:attrName');an.text='style.visibility';to=sub(st,'p:to');sub(to,'p:strVal',val='visible' if visible else 'hidden')
  for local,event in [('prevCondLst','onPrev'),('nextCondLst','onNext')]:
   conds=sub(seq,'p:'+local);cond=sub(conds,'p:cond',evt=event,delay=0);tgt=sub(cond,'p:tgtEl');sub(tgt,'p:sldTgt')
 files[name]=E.tostring(root,encoding='utf-8',xml_declaration=True);files[relname]=E.tostring(rels,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(D/'editable-candidate.pptx','w',zipfile.ZIP_DEFLATED) as out:
 for n,v in files.items():out.writestr(n,v)
print(json.dumps(dict(slides=len(manifest),nativeEquations=equations,animationEffects=events,bytes=(D/'editable-candidate.pptx').stat().st_size)))
