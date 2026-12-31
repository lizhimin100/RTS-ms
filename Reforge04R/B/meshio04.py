"""Run at project root. GLB patcher restricted to pack.py's packed, unin­terleaved input schema."""
from pathlib import Path
import json,struct,io
import numpy as np
src=Path('delivery/war_island_rise/units_reforge_04')
work=Path('Reforge04R/B')
dst=work.parent
units={p.stem:p for p in (src/'单位/联盟').glob('*/*.glb')}
class Asset:
 def __init__(self,path):
  raw=path.read_bytes();L=struct.unpack_from('<I',raw,12)[0]
  self.j=json.loads(raw[20:20+L]);self.buf=bytearray(raw[28+L:]);self.p=self.j['meshes'][0]['primitives'];self.unit=self.j['meshes'][0]['name'][7:];self.bones=[self.j['nodes'][k]['name'] for k in self.j['skins'][0]['joints']];self.b=next(self.bones.index(n) for n in ['head','r_helm','skull'] if n in self.bones)
 def read(self,i):
  a=self.j['accessors'][i];v=self.j['bufferViews'][a['bufferView']];assert 'byteStride' not in v and not a.get('byteOffset')
  return np.frombuffer(self.buf,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],offset=v.get('byteOffset',0),count=v['byteLength']//{5126:4,5123:2,5121:1}[a['componentType']]).reshape(a['count'],{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]).copy()
 def chunks(self):
  parts={};lookup={};offset=0
  for i,p in enumerate(self.p):
   data={k:self.read(v) for k,v in p['attributes'].items()};ind=self.read(p['indices']).reshape(-1,3);self.p[i]['_a']=data;self.p[i]['_idx']=ind
   for k,row in enumerate(ind):
    if not np.all(data['JOINTS_0'][row,0]==self.b):continue
    pts=[tuple(t) for t in data['POSITION'][row].round(5)];keys={lookup[v] for v in pts if v in lookup}
    if not keys:target=offset;parts[offset]=([],set());offset+=1
    else:target=min(keys)
    tri,nodes=parts[target]
    for key in keys-{target}:
     t,v=parts.pop(key);tri.extend(t);nodes.update(v)
     for u in v:lookup[u]=target
    tri.append((i,k));nodes.update(pts)
    for u in pts:lookup[u]=target
  for n,(tri,nodes) in enumerate(parts.values()):
   pts=np.array(list(nodes))[:,[0,2,1]];pts[:,1]*=-1
   yield n,tri,pts
 def slot(self,name,metal=0.,rough=.68,emit=None):
  j=self.j;idx=len(self.p);mat=dict(name=name,pbrMetallicRoughness=dict(metallicFactor=metal,roughnessFactor=rough));j['materials'].append(mat)
  if emit:mat['emissiveFactor']=emit
  def fresh(i):
   a=j['accessors'][i].copy();a.update(bufferView=len(j['bufferViews']),count=0);j['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=0));j['accessors'].append(a);return len(j['accessors'])-1
  attr={k:fresh(i) for k,i in self.p[0]['attributes'].items()};self.p.append(dict(attributes=attr,indices=fresh(self.p[0]['indices']),material=idx,_idx=np.empty((0,3),int),_a={k:self.read(i) for k,i in attr.items()}));return idx
 def save(self,path,texture,orm):
  j=self.j;views=j['bufferViews'];acc=j['accessors'];payload=[self.buf[v['byteOffset']:v['byteOffset']+v['byteLength']] for v in views]
  def add(data):
   views.append(dict(buffer=0));payload.append(data);return len(views)-1
  def store(idx,a):
   row=acc[idx];row['count']=len(a);payload[row['bufferView']]=a.astype({5121:'u1',5123:'<u2',5126:'<f4'}[row['componentType']]).tobytes()
   if 'min' in row:row.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  for p in self.p:
   data=p.pop('_a');ind=p.pop('_idx').reshape(-1);assert ind.max()<65536
   keep,seq=np.unique(ind,return_inverse=True);store(p['indices'],seq.reshape(-1,1).astype('uint16'))
   for k,v in data.items():
    if k not in p['attributes']:
     assert k=='TEXCOORD_0';p['attributes'][k]=len(acc);acc.append(dict(bufferView=add(b''),type='VEC2',componentType=5126))
     m=j['materials'][p['material']];m['pbrMetallicRoughness'].update(baseColorTexture={'index':0},metallicRoughnessTexture={'index':1});m['occlusionTexture']={'index':1}
    store(p['attributes'][k],v[keep].astype(self.read(p['attributes'][k]).dtype) if k!='TEXCOORD_0' else v[keep])
  j['images']=[dict(name='Portrait_'+self.unit,mimeType='image/png',bufferView=add(texture))];j['images'].append(dict(name='ORM_'+self.unit,mimeType='image/png',bufferView=add(orm)));j['textures']=[dict(source=i,sampler=0) for i in range(2)];j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
  buf=bytearray()
  for v,block in zip(views,payload):
   v.update(byteOffset=len(buf),byteLength=len(block));buf+=block;buf+=bytes(-len(buf)%4)
  j['buffers'][0]['byteLength']=len(buf);j['asset']['generator']='Reforge04 / B · head patch';js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
  path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
if __name__=='__main__':
 import sys
 np.set_printoptions(precision=4,suppress=True)
 for name,path in units.items():
  gl=Asset(path)
  if sys.argv[1:] and gl.unit not in sys.argv[1:]:continue
  print(name,gl.unit,gl.b)
  for n,tri,pts in gl.chunks():
   print(n,','.join(str(i) for i in sorted(set(a for a,b in tri))),len(tri),pts.min(0),pts.max(0))
