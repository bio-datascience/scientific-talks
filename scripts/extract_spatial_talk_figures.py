"""Crop existing scientific paper/poster panels; never generate replacement data."""
from pathlib import Path
import pypdfium2 as pdfium,json
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'drafts/zurich/figures'
poster=ROOT/'papers/NeuRIPS26_Poster.pdf';paper=next((ROOT/'papers').glob('A Generative*'))
entries=[
(poster,0,'spatial-ntekas-healthy',(60,615,268,858),3),
(poster,0,'spatial-ntekas-tumor',(275,615,508,858),3),
(poster,0,'spatial-ntekas-boundary',(60,913,257,1056),5),
(poster,0,'spatial-model-trend',(545,455,1287,705),2.5),
(poster,0,'spatial-model-pairs',(545,715,1287,905),2.5),
(poster,0,'spatial-model-fit',(1302,455,1625,905),2.5),
(poster,0,'spatial-latent-zones',(60,1200,208,1412),4),
(poster,0,'spatial-trend-types',(60,1462,375,1865),3),
(paper,3,'spatial-reference-curves',(108,73,253,120),6),
(paper,3,'spatial-lactobacillus-curves',(108,132,253,178),6),
(paper,3,'spatial-reference-strength',(255,72,372,179),6),
(paper,3,'spatial-difference-strength',(380,72,512,179),6),
]
records=[]
for src,page,name,box,scale in entries:
 with pdfium.PdfDocument(src) as doc:
  im=doc[page].render(scale=scale).to_pil();im.crop(tuple(round(x*scale) for x in box)).save(OUT/(name+'.png'))
 records.append(dict(file=name+'.png',source=str(src.relative_to(ROOT)),page=page+1,bbox_points=box,render_scale=scale))
(OUT/'spatial-panel-provenance.json').write_text(json.dumps(records,indent=2))
