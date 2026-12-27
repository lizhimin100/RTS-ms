from pathlib import Path
import sys,json,struct,os,math
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
old=Path('../美术资源/美术资产')
legacy=[old/'单位/联盟/联盟步兵/方块人_联盟步兵.glb',old/'玩家/联盟/模型/民兵.glb']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
v=args[0] if args else 'B01'
assert v.replace('_','').isalnum()
src,out,rec,prev=[Path(p)/v for p in ['生产源','候选交付','批次记录','预览场景']]
for p in [src,out,rec,prev]: p.mkdir(parents=True,exist_ok=True)
master=src/'BlockyHuman_Master.blend'
def read(p):
 b=p.read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 d=json.loads(b[20:20+n])
 def acc(i):
  a=d['accessors'][i];w=d['bufferViews'][a['bufferView']]
  typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.ndarray((a['count'],dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]),typ,b,28+n+w.get('byteOffset',0)+a.get('byteOffset',0),strides=(w['byteStride'],np.dtype(typ).itemsize) if 'byteStride' in w else None)
 return d,acc
def geo(d,acc):
 names=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
 for m in d['meshes']:
  for pr in m['primitives']:
   a=pr['attributes'];x=acc(a['POSITION']);w=acc(a['WEIGHTS_0'])
   yield x,np.array(names)[acc(a['JOINTS_0'])[np.arange(len(w)),w.argmax(1)]],d['materials'][pr['material']]['name'],acc(pr['indices']).reshape(-1,3)
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def load(p):return json.loads(p.read_text(encoding='utf8'))
def fmt(x):return ' '.join('%0.5f'%f for f in x)

