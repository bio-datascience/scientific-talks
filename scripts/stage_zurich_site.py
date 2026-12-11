"""Stage Zurich for GitHub Pages; publishing itself remains an explicit action.
Copies current slide assets, never source paper PDFs. Public paper links without
an available URL lead to the corresponding research section in the talk.
"""
from pathlib import Path
import json,shutil,re,zipfile
from xml.etree import ElementTree as E
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'drafts/zurich';DEST=ROOT/'site/zurich';DEST.mkdir(parents=True,exist_ok=True)
URL='https://bio-datascience.github.io/scientific-talks/zurich/'
deck=json.loads((SOURCE/'deck.json').read_text())
spatial=next(s for s in deck['slides'] if s['title']=='A latent spatial point-process model')
spatial_hash='#/'+spatial['id']+'/0'
assets=set()
for slide in deck['slides']:
 for t in slide['textures'].values():
  a=t.get('artwork')
  if a:
   if 'lifescience/assets/' in a['src']:a['src']='../lifescience/assets/'+Path(a['src']).name
   elif a['src'].startswith('figures/'):assets.add(a['src'])
  for run in t.get('text',[]):
   if run.get('href','').startswith(('../../papers/','file:')):run.pop('href',None)
 slide['notes']=slide.get('notes','').replace('The workshop-paper link points to the user-supplied named-author PDF; no public paper URL is recorded.','Schwarzmeier & Müller (2026): workshop paper; source PDF retained locally.')
for asset in assets:
 out=DEST/asset;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(SOURCE/asset,out)
for name in ['slides.css','slides.js','math-arc.tex']:
 shutil.copyfile(SOURCE/name,DEST/name)
(DEST/'slides.css').write_text((DEST/'slides.css').read_text()+'\n#review-toggle{display:none}\n')
(DEST/'vendor').mkdir(exist_ok=True)
shutil.copyfile(SOURCE/'vendor/mathjax-tex-svg.js',DEST/'vendor/mathjax-tex-svg.js')
(DEST/'deck.json').write_text(json.dumps(deck,ensure_ascii=False,indent=2));(DEST/'deck-data.js').write_text('window.ZURICH_DECK='+json.dumps(deck,ensure_ascii=False)+';\n')
html=(SOURCE/'index.html').read_text().replace('../../site/lifescience/','../lifescience/').replace('<a href="backup.html">Backup/source slides</a>','')
html=re.sub(r'<a\b[^>]*>Original Würzburg</a>', '', html)
html=html.replace('<a href="deck.json">','<a href="../downloads/Zurich-DML3.pdf" download>PDF</a><a href="deck.json">')
(DEST/'index.html').write_text(html)
# Publish a PDF download; the editable PowerPoint remains local.
public_pdf=ROOT/'site/downloads/Zurich-DML3.pdf'
public_pdf.parent.mkdir(exist_ok=True)
shutil.copyfile(ROOT/'outputs/Zurich-DML3.pdf',public_pdf)
# Add Zurich above the existing Würzburg section; keep the prior talk accessible.
index=ROOT/'site/index.html';h=index.read_text()
if 'href="zurich/"' not in h:
 h=h.replace('<title>Life science seminar Würzburg · Christian L. Müller</title>','<title>Scientific talks · Christian L. Müller</title>')
 h=h.replace('<body><main>', '<body><main><h1>Playing in microbiology’s backyard</h1><p>Statistical methods and workflows for microbial data science across scales</p><p class="meta">Christian L. Müller · DML3 seminar · University of Zurich<br>10 December 2026</p><p><a class="launch" href="zurich/">Open the Zurich talk</a></p><p><a href="downloads/Zurich-DML3.pdf" download>Download the PDF</a></p><hr>')
 index.write_text(h)
# Replace the previous download link on an already published landing page.
h=index.read_text().replace('downloads/Zurich-DML3-PowerPoint.pptx','downloads/Zurich-DML3.pdf').replace('Download the editable PowerPoint','Download the PDF');index.write_text(h)
# No local paper path, PDF, or computer-specific file link may enter the site.
assert not any(DEST.rglob('*.pdf'))
assert '../../papers/' not in (DEST/'deck-data.js').read_text()
assert '/Users/' not in (DEST/'deck-data.js').read_text()
print(json.dumps(dict(slides=len(deck['slides']),revealStates=sum(len(s['states']) for s in deck['slides']),figureAssets=len(assets),publicPdfMB=round(public_pdf.stat().st_size/1e6,1),url=URL)))
