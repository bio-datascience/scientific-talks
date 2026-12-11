from pathlib import Path
import pypdfium2 as p,json
root=Path(__file__).resolve().parents[1];out=root/'drafts/zurich/figures';doc=p.PdfDocument(root/'papers/manuscript.pdf')
items=[(3,f'dstress-workflow-{j+1}',box) for j,box in enumerate([(85,202,200,370),(201,202,317,370),(317,202,432,370),(433,202,548,370)])]
items += [(8,'dstress-binsfeld-legend',(511,388,540,432)),(8,'dstress-binsfeld-panel-a',(70,310,511,407)),(8,'dstress-mean-variance',(70,525,535,630)),(13,'dstress-pfibox-effects',(91,73,320,278)),(13,'dstress-pfibox-trajectories',(320,73,518,278)),(13,'dstress-pfibox-inference',(91,283,518,421))]
records=[]
for page,name,box in items:
 im=doc[page].render(scale=5).to_pil();im.crop(tuple(round(v*5) for v in box)).save(out/(name+'.png'));records.append(dict(file=name+'.png',source='papers/manuscript.pdf',page=page+1,bbox_points=box,scale=5))
(out/'dstress-panel-provenance.json').write_text(json.dumps(records,indent=2))
