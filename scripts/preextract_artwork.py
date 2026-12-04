"""Pre-extract independent later slides while the ordered ingestion proceeds."""
import concurrent.futures
import json
from ingest_keynote import SOURCE,ASSETS,textures,flatten

def extract(sid):
    data=json.loads((SOURCE/sid/f'{sid}.json').read_text())
    used={o['texture'] for o in flatten(data['events'][0]['baseLayer'])}
    for event in data['events']:
        for effect in event.get('effects',[]):
            if effect.get('type') in ['buildIn','buildOut']:
                used.update(o['texture'] for o in flatten(effect['baseLayer']))
    textures(sid,data,used,{p.name for p in ASSETS.glob('*.webp')})
    return sid

if __name__=='__main__':
    ids=json.loads((SOURCE/'header.json').read_text())['slideList'][19:]
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
        for sid in pool.map(extract,ids):print('Prepared',sid,flush=True)
