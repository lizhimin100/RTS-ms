from common import *
from PIL import Image
import hashlib,re
assert load(rec/'Godot.json')['instances']==40
qa=load(rec/'QA.json')
print("linked",qa.get('source_paths'))
for p in out.glob('*.glb'):
 print(p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
 d=qa[p.stem];ar=d['surface_m2']
 print(d['vertices'],sum(vv['frames'] for vv in d['actions'].values()),{k:round(100*j/sum(ar.values()),3) for k,j in ar.items()})
 im=Image.open(p.with_suffix('.png'));print(im.mode,im.getbbox(),im.getextrema()[-1]);assert im.size==(1024,1024) and im.mode=='RGBA'
for p in prev.glob('*'):
 im=Image.open(p);print(p.name,im.size,im.n_frames)
for p in [*Path('生产工具/B01').glob('*.py'),*rec.glob('*.md'),*rec.glob('*.json')]:
 assert not re.search(r'[A-Za-z]:[\\/]|file[:][/][/]',p.read_text(encoding='utf8')),p

