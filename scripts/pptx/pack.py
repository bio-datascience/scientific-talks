import zipfile,hashlib,posixpath
from pathlib import Path
from xml.etree import ElementTree as E
E.register_namespace('', 'http://schemas.openxmlformats.org/package/2006/relationships')
p=Path('work/zurich/pptx-build');z=zipfile.ZipFile(p/'editable-candidate.pptx');files={n:z.read(n) for n in z.namelist()};seen={};redirect={}
for n in list(files):
 if n.startswith('ppt/media/'):
  f=p/'media'/Path(n).name
  if f.exists():files[n]=f.read_bytes()
  h=hashlib.sha256(files[n]).hexdigest()
  if h in seen:redirect[n]=seen[h];del files[n]
  else:seen[h]=n
for n in list(files):
 if n.endswith('.rels'):
  r=E.fromstring(files[n]);base=posixpath.dirname(posixpath.dirname(n))
  for rel in r:
   target=posixpath.normpath(posixpath.join(base,rel.get('Target',''))).lstrip('/')
   if target in redirect:rel.set('Target','/'+redirect[target])
  files[n]=E.tostring(r,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(p/'optimized-candidate.pptx','w',zipfile.ZIP_DEFLATED) as out:
 for n,b in files.items():out.writestr(n,b)
print('deduplicated',len(redirect),'size MB',round((p/'optimized-candidate.pptx').stat().st_size/1e6,1))
