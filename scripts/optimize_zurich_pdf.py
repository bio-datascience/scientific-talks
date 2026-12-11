from pathlib import Path
from pypdf import PdfReader,PdfWriter
from PIL import Image
p=Path('outputs/Zurich-DML3.pdf');w=PdfWriter(clone_from=str(p));seen=set();count=0
for page in w.pages:
 for img in page.images:
  ref=img.indirect_reference
  key=(ref.idnum,ref.generation) if ref else img.name
  if key in seen:continue
  seen.add(key)
  im=img.image
  if im.mode=='RGBA':
   bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);im=bg.convert('RGB')
  else:im=im.convert('RGB')
  im.thumbnail((1800,1350),Image.Resampling.LANCZOS)
  img.replace(im,quality=88,optimize=True);count+=1
w.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
t=p.with_suffix('.small.pdf');w.write(t);t.replace(p)
print('Optimized',count,'images; PDF MB',round(p.stat().st_size/1e6,2))
