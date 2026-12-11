"""Merge browser-printed final reveal states, preserving vector text and links."""
from pathlib import Path
import json
from pypdf import PdfReader,PdfWriter
from pypdf.generic import TextStringObject,NameObject
root=Path(__file__).resolve().parents[1];pages=root/'work/zurich/pdf-pages';titles=json.loads((pages/'titles.json').read_text());w=PdfWriter()
for i,title in enumerate(titles,1):
 r=PdfReader(pages/f'{i:03}.pdf');assert len(r.pages)==1,(i,len(r.pages));w.add_page(r.pages[0]);w.add_outline_item(f'{i}. {title}',i-1)
 for ref in w.pages[-1].get('/Annots',[]):
  a=ref.get_object().get('/A',{});uri=str(a.get('/URI',''))
  if uri.startswith('file:'):
   a[NameObject('/URI')]=TextStringObject('https://bio-datascience.github.io/scientific-talks/zurich/'+('#'+uri.split('#',1)[1] if '#' in uri else ''))
w.add_metadata({'/Title':'Playing in microbiology’s backyard','/Author':'Christian L. Müller','/Subject':'DML3 seminar · University of Zurich · 10 December 2026. Completed reveal states; appendix and references included.'})
w.compress_identical_objects(remove_identicals=True,remove_orphans=True)
out=root/'outputs/Zurich-DML3.pdf';w.write(out)
r=PdfReader(out);assert len(r.pages)==len(titles);assert all(abs(float(p.mediabox.width)-720)<1 for p in r.pages)
print(json.dumps({'pages':len(r.pages),'MB':round(out.stat().st_size/1e6,2),'searchableTextSlide7':r.pages[6].extract_text()[:250]}))
