"""Export all reveal states from the same editable source as the web slides.

Artwork is embedded once at its original web resolution. Slide text remains
searchable vector text, using the original system fonts and source baselines.
"""
import json
import pathlib
from PIL import Image

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'site/lifescience'
OUT=ROOT/'site/downloads/Wuerzburg-LifeScience-2026-all-builds.pdf'


def register_fonts():
    for name,index in [('Helvetica-Regular',0),('Helvetica-Bold',1),('Helvetica-Italic',2),
                       ('Helvetica-BoldItalic',3),('Helvetica-Light',4),('Helvetica-LightItalic',5)]:
        pdfmetrics.registerFont(TTFont('Source-'+name,'/System/Library/Fonts/Helvetica.ttc',subfontIndex=index))
    for suffix,file in [('Regular','Arial.ttf'),('Bold','Arial Bold.ttf'),
                        ('Italic','Arial Italic.ttf'),('BoldItalic','Arial Bold Italic.ttf')]:
        pdfmetrics.registerFont(TTFont('Source-Arial-'+suffix,'/System/Library/Fonts/Supplemental/'+file))
    pdfmetrics.registerFont(TTFont('Source-Menlo-Regular','/System/Library/Fonts/Menlo.ttc',subfontIndex=0))


def font_for(run,family_override):
    family=family_override or run['family']
    if 'menlo' in family.lower():return 'Source-Menlo-Regular'
    family='Arial' if 'arial' in family.lower() else 'Helvetica'
    weight=int(run['weight'])
    suffix='Bold' if weight>=600 else 'Light' if weight<=300 and family=='Helvetica' else 'Regular'
    if run['style']=='italic':suffix='Italic' if suffix=='Regular' else suffix+'Italic'
    return 'Source-'+family+'-'+suffix


def main():
    deck=json.loads((BASE/'deck.json').read_text())
    register_fonts()
    OUT.parent.mkdir(parents=True,exist_ok=True)
    width,height=deck['width'],deck['height']
    image_cache=ROOT/'work/lifescience/pdf-images'
    image_cache.mkdir(parents=True,exist_ok=True)
    images={}
    for slide in deck['slides']:
        for obj in slide['textures'].values():
            if not obj['artwork']:continue
            asset=obj['artwork']['src']
            if asset in images:continue
            path=BASE/asset
            with Image.open(path) as image:
                # Opaque artwork needs no alpha mask. High-quality 4:4:4 JPEG
                # avoids storing full RGB pixel arrays repeatedly in the PDF.
                opaque=image.mode!='RGBA' or image.getchannel('A').getextrema()==(255,255)
                if opaque:
                    path=image_cache/(path.stem+'.jpg')
                    image.convert('RGB').save(path,quality=95,subsampling=0,optimize=True)
            images[asset]=path
    pdf=canvas.Canvas(str(OUT),pagesize=(width,height),pageCompression=1)
    pdf.setTitle(deck['title'])
    pdf.setAuthor(deck['speaker'])
    pdf.setSubject('Life science seminar Würzburg, 21 April 2026; all slide builds')
    pages=0
    typography=deck['typography']
    for index,slide in enumerate(deck['slides'],1):
        for build,state in enumerate(slide['states']):
            if build==0:
                pdf.bookmarkPage(slide['id'])
                pdf.addOutlineEntry(f'{index}. {slide["title"]}',slide['id'],level=0)
            pdf.setFillColorRGB(1,1,1)
            pdf.rect(0,0,width,height,fill=1,stroke=0)
            for item in state['objects']:
                if not item['visible'] or item['opacity']==0:continue
                obj=slide['textures'][item['texture']]
                pdf.saveState()
                pdf.translate(item['x'],height-item['y'])
                pdf.scale(item['width']/obj['width'],item['height']/obj['height'])
                clip=pdf.beginPath();clip.rect(0,-obj['height'],obj['width'],obj['height'])
                pdf.clipPath(clip,stroke=0,fill=0)
                pdf.setFillAlpha(item['opacity'])
                if obj['artwork']:
                    a=obj['artwork']
                    pdf.drawImage(str(images[a['src']]),a['x'],-a['y']-a['height'],width=a['width'],height=a['height'],mask='auto')
                for run in obj['text']:
                    pdf.saveState()
                    pdf.translate(run['x'],-run['y'])
                    if run['angle']:pdf.rotate(-run['angle'])
                    font=font_for(run,typography['fontFamily'])
                    size=run['size']*typography['fontScale']
                    pdf.setFillColor(HexColor(run['fill']))
                    text=pdf.beginText(0,0);text.setFont(font,size)
                    natural=pdfmetrics.stringWidth(run['text'],font,size)
                    if typography['preserveTextWidth'] and natural>0:
                        text.setHorizScale(100*run['width']/natural)
                    text.textOut(run['text']);pdf.drawText(text)
                    if run.get('href'):
                        pdf.linkURL(run['href'],(0,-size*.2,run['width'],size*.8),relative=1,thickness=0)
                    pdf.restoreState()
                pdf.restoreState()
            pdf.showPage();pages+=1
    pdf.save()
    print(json.dumps({'file':str(OUT),'pages':pages,'MB':round(OUT.stat().st_size/1_000_000,2)}))


if __name__=='__main__':main()
