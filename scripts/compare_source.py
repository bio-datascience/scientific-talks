"""Compare each final reveal with Keynote's original rendered scene."""
import json
import pathlib
import sys
import numpy as np
import pypdfium2 as pdfium
from PIL import Image
from ingest_keynote import flatten

ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCE=ROOT/'work/lifescience/source-export/native-html/assets'
QA=ROOT/'work/lifescience/qa'
deck=json.loads((ROOT/'site/lifescience/deck.json').read_text())
report=[]
for number,slide in enumerate(deck['slides'],1):
    sid=slide['sourceId']
    data=json.loads((SOURCE/sid/f'{sid}.json').read_text())
    pdf=pdfium.PdfDocument(SOURCE/sid/'assets'/f'{sid}.pdf')
    expected=Image.new('RGBA',(deck['width'],deck['height']),'white')
    for obj in flatten(data['events'][-1]['baseLayer']):
        if not obj['visible'] or obj['opacity']==0:continue
        info=data['assets'][obj['texture']]
        image=pdf[info['index']].render(scale=2,fill_color=(0,0,0,0)).to_pil().convert('RGBA')
        image=image.resize((round(obj['width']),round(obj['height'])),Image.Resampling.LANCZOS)
        if obj['opacity']!=1:image.putalpha(image.getchannel('A').point(lambda a:round(a*obj['opacity'])))
        expected.alpha_composite(image,(round(obj['x']),round(obj['y'])))
    expected=expected.convert('RGB')
    expected.save(QA/f'source-{number:03}.png')
    output=Image.open(QA/f'{slide["id"]}-build-{len(slide["states"])-1}.png').convert('RGB').resize(expected.size,Image.Resampling.LANCZOS)
    difference=np.abs(np.asarray(expected).astype(float)-np.asarray(output).astype(float)).mean(axis=2)
    report.append(dict(slide=number,title=slide['title'],meanDifference=round(float(difference.mean()),3),changedFraction=round(float((difference>40).mean()),4)))
    pdf.close()
report.sort(key=lambda r:r['changedFraction'],reverse=True)
(QA/'source-comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report[:12],ensure_ascii=False,indent=2))
