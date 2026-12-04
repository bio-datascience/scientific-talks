"""One-time ingestion of Keynote's object/build export into editable web source.

Run with the bundled Python runtime. Native PDF text is extracted as editable
SVG text; the corresponding PDF text objects are disabled before rendering
artwork. Thus artwork never contains a second copy of reconstructed text.
The resulting deck.json is the authoring source: do not regenerate over edits.
"""
import copy
import hashlib
import io
import json
import math
import pathlib
import re
import unicodedata
from contextlib import nullcontext
from types import SimpleNamespace

import pdfplumber
import pypdfium2 as pdfium

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'work/lifescience/source-export/native-html/assets'
DEST = ROOT / 'site/lifescience'
ASSETS = DEST / 'assets'
ASSETS.mkdir(parents=True, exist_ok=True)
NATIVE_FONTS=set(json.loads((SOURCE/'header.json').read_text())['fonts'])
NATIVE_FONTS.add('Menlo-Regular') # Keynote's fallback for the authored ⍺ glyph.


def native_font(name):
    return name.split('+')[-1] in NATIVE_FONTS


def normalized(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text)).lower()


def color(value):
    if not isinstance(value, (tuple, list)):
        value = (value or 0,)
    if len(value) == 1:
        value = value * 3
    if len(value) == 4:
        c, m, y, k = value
        value = (1-min(1, c+k), 1-min(1, m+k), 1-min(1, y+k))
    return '#' + ''.join(f'{max(0,min(255,round(v*255))):02x}' for v in value[:3])


def font_properties(name):
    name = name.split('+')[-1]
    low = name.lower()
    family = 'Helvetica' if 'helvetica' in low else 'Arial' if 'arial' in low or 'calibri' in low else 'Georgia' if 'times' in low or 'cambria' in low else 'Menlo' if 'menlo' in low else name
    return family, ('700' if any(s in low for s in ['bold', 'black', 'heavy']) else '300' if 'light' in low else '400'), ('italic' if any(s in low for s in ['italic', 'oblique']) else 'normal')


def text_runs(page):
    runs = []
    for c in page.chars:
        if not c['text'] or not native_font(c['fontname']):
            continue
        family, weight, style = font_properties(c['fontname'])
        matrix = c['matrix']
        # PDF's text matrix gives a true baseline; bounding boxes do not.
        baseline = page.height - matrix[5]
        angle = -math.degrees(math.atan2(matrix[1], matrix[0]))
        signature = (round(baseline, 2), round(c['size'], 3), family, weight, style, color(c['non_stroking_color']), round(angle, 2))
        prev = runs[-1] if runs else None
        gap = c['x0'] - prev['_right'] if prev else 0
        if prev and prev['_signature'] == signature and -max(1,c['size']*.25) < gap < max(4, c['size']*.6):
            if gap > max(.7, c['size']*.12) and not prev['text'].endswith(' ') and not c['text'].startswith(' '):
                prev['text'] += ' '
            prev['text'] += c['text']
            prev['_right'] = c['x1']
            prev['width'] = c['x1'] - prev['x']
        else:
            runs.append(dict(text=c['text'], x=round(c['x0'],4), y=round(baseline,4),
                width=round(c['width'],4), size=round(c['size'],4), family=family,
                weight=weight, style=style, fill=signature[5], angle=round(angle,4),
                _signature=signature, _right=c['x1']))
    for r in runs:
        del r['_signature'], r['_right']
        for glyph,letters in [('ﬀ','ff'),('ﬁ','fi'),('ﬂ','fl'),('ﬃ','ffi'),('ﬄ','ffl')]:
            r['text']=r['text'].replace(glyph,letters)
        r['width'] = round(r['width'],4)
        if r['text'].startswith('http'):
            r['href'] = r['text'].strip()
    return runs


def textures(slide_id, data, used, cache):
    cache_path=ROOT/'work/lifescience/qa'/f'{slide_id}-final-objects.json'
    if cache_path.exists():
        return json.loads(cache_path.read_text())
    pdf_path = SOURCE / slide_id / 'assets' / f'{slide_id}.pdf'
    stripped = pdfium.PdfDocument(pdf_path)
    accessible=[a for event in data['events'] for a in event.get('accessibility',[]) if 'text' in a and (a['text'].startswith('http') or not re.search(r'\.(pdf|png|jpe?g|gif|tiff?|svg|heic|webp)$',a['text'],re.I))]
    positions={}
    for event in data['events']:
        for item in flatten(event.get('baseLayer',{})):
            positions.setdefault(item['texture'],[]).append((item['x'],item['y']))
    def authored(text,x,y,texture_id):
        content=normalized(text)
        if not content:
            return False
        for ox,oy in positions.get(texture_id,[(0,0)]):
            for a in accessible:
                box=a['targetRectangle']
                if box['x']-2<=x+ox<=box['x']+box['width']+2 and box['y']-2<=y+oy<=box['y']+box['height']+2:
                    source_text=normalized(a['text'])
                    if content in source_text or source_text in content or len(content)<=2 or a['text']=='\ufffc':
                        return True
        return False
    result = {}
    text_cache=ROOT/'work/lifescience/qa'/f'{slide_id}-native-objects.json'
    cached_text=json.loads(text_cache.read_text()) if text_cache.exists() else None
    with nullcontext(None) if cached_text else pdfplumber.open(pdf_path) as original:
        for texture_id in used:
            info = data['assets'][texture_id]
            index = info['index']
            page = SimpleNamespace(width=cached_text[texture_id]['width'],height=cached_text[texture_id]['height']) if cached_text else original.pages[index]
            candidates=copy.deepcopy(cached_text[texture_id]['text']) if cached_text else text_runs(page)
            runs = [r for r in candidates if authored(r['text'],r['x']+r['width']/2,r['y']-r['size']*.35,texture_id)]
            for r in runs:
                for glyph,letters in [('ﬀ','ff'),('ﬁ','fi'),('ﬂ','fl'),('ﬃ','ffi'),('ﬄ','ffl')]:
                    r['text']=r['text'].replace(glyph,letters)
            print(f'  {slide_id[:8]} texture {index}: {len(runs)} text runs',flush=True)
            graphics_page = stripped[index]
            # Remove PDF text from the artwork at the native page-object level.
            # Render mode 3 paints no glyphs, while preserving all figure paths.
            textpage=graphics_page.get_textpage()
            for text_object in graphics_page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_TEXT],max_depth=1,textpage=textpage):
                if not native_font(text_object.get_font().get_base_name()):
                    continue
                left,bottom,right,top=text_object.get_bounds()
                if not authored(text_object.extract(),(left+right)/2,page.height-(bottom+top)/2,texture_id):
                    continue
                if not pdfium.raw.FPDFTextObj_SetTextRenderMode(text_object,3):
                    raise ValueError(f'Could not separate text: {slide_id}/{index}')
            image = graphics_page.render(scale=2, fill_color=(0,0,0,0)).to_pil().convert('RGBA')
            bounds = image.getchannel('A').getbbox()
            art = None
            if bounds:
                crop = image.crop(bounds)
                blob = io.BytesIO()
                crop.save(blob, format='WEBP', lossless=True, method=4)
                raw = blob.getvalue()
                digest = hashlib.sha256(raw).hexdigest()[:20]
                name = f'{digest}.webp'
                if name not in cache:
                    (ASSETS / name).write_bytes(raw)
                    cache.add(name)
                art = dict(src=f'assets/{name}', x=bounds[0]/2, y=bounds[1]/2,
                    width=(bounds[2]-bounds[0])/2, height=(bounds[3]-bounds[1])/2)
            result[texture_id] = dict(width=page.width, height=page.height,
                artwork=art, text=runs, sourcePage=index+1)
    stripped.close()
    temporary=cache_path.with_suffix('.tmp')
    temporary.write_text(json.dumps(result,ensure_ascii=False))
    temporary.replace(cache_path)
    return result


def flatten(layer, x=0, y=0, hidden=False, opacity=1):
    s = layer.get('initialState', {})
    pos = s.get('position', {'pointX':0, 'pointY':0})
    anchor = s.get('anchorPoint', {'pointX':0, 'pointY':0})
    x += pos['pointX'] - s.get('width',0)*anchor['pointX']
    y += pos['pointY'] - s.get('height',0)*anchor['pointY']
    hidden = hidden or s.get('hidden',False)
    opacity *= s.get('opacity',1)
    result = []
    if 'texture' in layer:
        result.append(dict(texture=layer['texture'], x=round(x,4), y=round(y,4),
            width=s.get('width'), height=s.get('height'), visible=not hidden,
            opacity=round(opacity,6)))
    for child in layer.get('layers',[]):
        result.extend(flatten(child,x,y,hidden,opacity))
    return result


def finish_animations(layer):
    def apply(animation):
        if 'property' in animation and 'to' in animation:
            value = animation['to']
            layer.setdefault('initialState',{})[animation['property']] = value.get('scalar',value.get('point',value))
        for child in animation.get('animations',[]):
            apply(child)
    for animation in layer.get('animations',[]):
        apply(animation)
    for child in layer.get('layers',[]):
        finish_animations(child)


def replace_object(scene, object_id, replacement):
    if scene.get('objectID') == object_id:
        scene.clear()
        scene.update(copy.deepcopy(replacement))
        return True
    return any(replace_object(child,object_id,replacement) for child in scene.get('layers',[]))


def main():
    header = json.loads((SOURCE/'header.json').read_text())
    deck = dict(title='“What can data science do for you?” — from bacterial single cells to growth predictions',
        speaker='Christian L. Müller', event='Life science seminar Würzburg', date='2026-04-21',
        width=header['slideWidth'],height=header['slideHeight'],
        typography=dict(fontFamily=None,fontScale=1,preserveTextWidth=True),slides=[])
    cache={p.name for p in ASSETS.glob('*.webp')}
    total_runs=0
    for number, sid in enumerate(header['slideList'],1):
        data=json.loads((SOURCE/sid/f'{sid}.json').read_text())
        events=data['events']
        scene=copy.deepcopy(events[0]['baseLayer'])
        states=[dict(objects=flatten(scene),duration=0)]
        for event in events:
            builds=[e for e in event.get('effects',[]) if e.get('type') in ['buildIn','buildOut']]
            if not builds:
                continue
            for effect in builds:
                replacement=copy.deepcopy(effect['baseLayer'])
                finish_animations(replacement)
                if not replace_object(scene,effect['objectID'],replacement):
                    raise ValueError(f'Slide {number}: missing reveal object {effect["objectID"]}')
            states.append(dict(objects=flatten(scene),duration=max(e.get('duration',0) for e in builds)))
        used={o['texture'] for state in states for o in state['objects']}
        objects=textures(sid,data,used,cache)
        runs=[r for obj in objects.values() for r in obj['text']]
        total_runs+=len(runs)
        # Title is the first substantial text in the upper part of the canvas.
        candidates=[]
        for item in states[-1]['objects']:
            for r in objects[item['texture']]['text']:
                if 8<item['y']+r['y']<105 and r['size']>=20:
                    candidates.append((item['y']+r['y'],r['text']))
        candidates.sort()
        accessible=[a for a in events[0].get('accessibility',[]) if 12<a.get('targetRectangle',{}).get('y',-100)<85 and a.get('targetRectangle',{}).get('height',0)>20 and len(a.get('text',''))>5 and not re.search(r'\.(png|jpe?g|pdf|gif)$',a['text'],re.I)]
        accessible.sort(key=lambda a:a['targetRectangle']['y'])
        title=accessible[0]['text'] if accessible else candidates[0][1] if candidates else f'Slide {number}'
        deck['slides'].append(dict(id=f'slide-{number:03}',sourceId=sid,title=title,textures=objects,states=states))
        (DEST/'deck.json').write_text(json.dumps(deck,ensure_ascii=False,separators=(',',':')))
        print(f'{number:03} {len(states)} states / {len(runs)} text runs: {title}',flush=True)
    (DEST/'deck.json').write_text(json.dumps(deck,ensure_ascii=False,separators=(',',':')))
    report=dict(slides=len(deck['slides']),states=sum(len(s['states']) for s in deck['slides']),
        textRuns=total_runs,artworkAssets=len({o['artwork']['src'] for s in deck['slides'] for o in s['textures'].values() if o['artwork']}),
        replacementCharacters=sum(r['text'].count('\ufffd') for s in deck['slides'] for o in s['textures'].values() for r in o['text']))
    (ROOT/'work/lifescience/qa/ingestion.json').write_text(json.dumps(report,indent=2))
    print(report)


if __name__=='__main__':
    main()
