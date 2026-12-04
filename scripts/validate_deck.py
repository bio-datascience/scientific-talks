"""Check source coverage and reveal order against the original exports."""
import hashlib
import json
import pathlib
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT=pathlib.Path(__file__).resolve().parents[1]
deck=json.loads((ROOT/'site/lifescience/deck.json').read_text())
source=ROOT/'work/lifescience/source-export/native-html/assets'
header=json.loads((source/'header.json').read_text())
assert len(deck['slides'])==header['slideCount']
expected_states=0
for slide,sid in zip(deck['slides'],header['slideList']):
    assert slide['sourceId']==sid
    native=json.loads((source/sid/f'{sid}.json').read_text())
    expected=1+sum(any(e.get('type') in ['buildIn','buildOut'] for e in event.get('effects',[])) for event in native['events'])
    assert len(slide['states'])==expected,(slide['id'],expected)
    expected_states+=expected
    for obj in slide['textures'].values():
        if obj['artwork']:
            assert (ROOT/'site/lifescience'/obj['artwork']['src']).is_file()
        for r in obj['text']:
            assert '\ufffd' not in r['text'] and '(cid:' not in r['text'],(slide['id'],r['text'])
    for state in slide['states']:
        for obj in state['objects']:
            assert obj['texture'] in slide['textures']
            assert obj['width']>0 and obj['height']>0

# The first teaching question has five distinct clicks, before the next slide.
s=deck['slides'][1]
phrases=['Ishtar Gate (replica)','Fram Strait (North Atlantic)','Mouse gut','B. subtilis biofilm','Most of the biomass in these pictures comes from bacteria.']
def visible_text(state):
    return '\n'.join(r['text'] for item in state['objects'] if item['visible'] for r in s['textures'][item['texture']]['text'])
for step,state in enumerate(s['states']):
    text=visible_text(state)
    assert 'What’s common here?' in text
    for i,phrase in enumerate(phrases):
        assert (phrase in text)==(step>i),(step,phrase)

def norm(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text)).lower()
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
missing=[]
active=[]
with zipfile.ZipFile(ROOT/'work/lifescience/source-export/LifeScienceSeminar2026.pptx') as z:
    for i in range(1,120):
        xml=ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
        if xml.get('show','1')!='0':
            active.append((i,xml))
    assert len(active)==len(deck['slides'])
    for slide,(original,xml) in zip(deck['slides'],active):
        corpus='\n'.join(''.join(r['text'] for r in obj['text']) for obj in slide['textures'].values())
        normalized=norm(corpus)
        off_canvas=[]
        for shape in xml.findall('.//p:sp',ns):
            off=shape.find('p:spPr/a:xfrm/a:off',ns)
            ext=shape.find('p:spPr/a:xfrm/a:ext',ns)
            if off is not None and ext is not None and int(off.get('y'))+int(ext.get('cy'))<0:
                off_canvas.extend(''.join(t.text or '' for t in p.findall('.//a:t',ns)) for p in shape.findall('p:txBody/a:p',ns))
        for paragraph in xml.findall('.//p:sp/p:txBody/a:p',ns):
            text=''.join(t.text or '' for t in paragraph.findall('.//a:t',ns))
            if text in off_canvas:
                continue
            if len(text.strip())>10 and norm(text) not in normalized:
                missing.append({'slide':slide['id'],'keynoteSlide':original,'text':text})
report={'slides':len(deck['slides']),'states':expected_states,
        'nativeTextRuns':sum(len(o['text']) for s in deck['slides'] for o in s['textures'].values()),
        'sourceParagraphsToInspect':missing}
(ROOT/'work/lifescience/qa/validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
