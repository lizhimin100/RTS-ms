from pathlib import Path
import sys,struct,json,math
import bpy,numpy as np
from mathutils import Vector,Matrix
X=Matrix.Rotation(-math.pi/2,4,'X')
def convert(m):return X@m
def local(m,n,lock):
 p=lock['tree'][n];return m[p].inverted()@m[n] if p else m[n]
def trs(m):
 t,r,s=m.decompose()
 return list(t),[r.x,r.y,r.z,r.w],list(s)
def export(file,kit,D,cols,baked):
 factor={'farmer':1.62/1.701,'swordsman':2.57/1.966,'musketeer':1.42/1.701}.get(kit,1)
 bones=[b.name for b in D.data.bones];lock={'tree':{b.name:b.parent.name if b.parent else None for b in D.data.bones}}
 bind={n:convert(D.data.bones[n].matrix_local) for n in bones}
 buf=bytearray();nodes=[dict(name='DEFORM_RIG',children=[1,len(bones)+1])]
 doc=dict(asset=dict(version='2.0',generator='War Island / Reforge 03'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,accessors=[],bufferViews=[],materials=[],animations=[])
 def data(values,typ='f',kind=None):
  A=np.asarray(values,dtype={'f':'<f4','s':'<u2','b':'u1'}[typ]).reshape(len(values),-1)
  view=len(doc['bufferViews']);doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=A.nbytes))
  buf.extend(A.tobytes());buf.extend(bytes(-len(buf)%4))
  ac=dict(bufferView=view,count=len(A),componentType={'f':5126,'s':5123,'b':5121}[typ],type=kind or {1:'SCALAR',3:'VEC3',4:'VEC4',16:'MAT4'}[A.shape[1]])
  if A.shape[1] in (1,3):ac.update(min=A.min(0).tolist(),max=A.max(0).tolist())
  doc['accessors'].append(ac);return view
 for i,n in enumerate(bones):
  t,q,_=trs(local(bind,n,lock));node=dict(name=n,translation=t,rotation=q)
  if n=='root':node=dict(name=n)
  kids=[bones.index(k)+1 for k,p in lock['tree'].items() if p==n]
  if kids:node['children']=kids
  nodes.append(node)
 nodes.append(dict(name='Mesh_BlockyBase',mesh=0,skin=0))
 doc['skins']=[dict(name='Skin',joints=list(range(1,len(bones)+1)),skeleton=1,inverseBindMatrices=data([np.array(bind[n].inverted()).T for n in bones]))]
 groups={}
 for col in cols:
  for ob in bpy.data.collections[col].objects:
   if ob.type!='MESH' or ob.hide_render:continue
   me=ob.data;me.calc_loop_triangles();colors=me.color_attributes['Enamel'].data
   ns=me.corner_normals
   for tri in me.loop_triangles:
    m=me.materials[tri.material_index];points,indices=groups.setdefault(m.name,({},[]))
    for l in tri.loops:
     vt=me.vertices[me.loops[l].vertex_index]
     j,w=zip(*[(bones.index(ob.vertex_groups[g.group].name),g.weight) for g in vt.groups if g.weight>0])
     assert len(j)<=4 and abs(sum(w)-1)<1e-5
     value=tuple(X.to_3x3()@vt.co)+tuple(X.to_3x3()@ns[l].vector)+tuple(colors[l].color)+j+(0,)*(4-len(j))+w+(0,)*(4-len(w))
     indices.append(points.setdefault(value,len(points)))
 prims=[]
 for n,(points,indices) in sorted(groups.items(),key=lambda it:it[0]!='team'):
  s=bpy.data.materials[n].node_tree.nodes.get('Principled BSDF').inputs
  pbr=dict(metallicFactor=s['Metallic'].default_value,roughnessFactor=s['Roughness'].default_value)
  if n in ('team','team_trim'):pbr['baseColorFactor']=list(s['Base Color'].default_value)
  a=np.array(list(points));attrs=dict(POSITION=data(a[:,:3]),NORMAL=data(a[:,3:6]),JOINTS_0=data(a[:,10:14],'b'),WEIGHTS_0=data(a[:,14:]))
  attrs['COLOR_0']=data(np.ones_like(a[:,6:10]) if n in ('team','team_trim') else a[:,6:10])
  prims.append(dict(attributes=attrs,indices=data(indices,'s'),material=len(doc['materials'])))
  doc['materials'].append(dict(name=n,pbrMetallicRoughness=pbr))
  if n=='主体_透明':
   pbr['baseColorFactor']=[1,1,1,.49];doc['materials'][-1].update(alphaMode='BLEND',doubleSided=False)
  if n=='自发光':doc['materials'][-1]['emissiveFactor']=[.32,.14,.045]
 doc['meshes']=[dict(name='Blocky_'+kit,primitives=prims)]
 for name,frames in baked.items():
  ch=[];sam=[];times=data(np.arange(len(frames))/30)
  for i,n in enumerate(bones):
   if n=='root':continue
   for k,path in enumerate(['translation','rotation','scale']):
    vs=np.array([row[i][k] for row in frames])
    if k==2 and np.max(abs(vs-1))<1e-5:continue
    if k==1:
     for j in range(1,len(vs)):
      if vs[j]@vs[j-1]<0:vs[j]*=-1
    if k==0 and np.max(abs(vs-np.array(nodes[i+1]['translation'])))<1e-5:continue
    ch.append(dict(target=dict(node=i+1,path=path),sampler=len(sam)));sam.append(dict(input=times,output=data(vs)))
  doc['animations'].append(dict(name=name,channels=ch,samplers=sam))
 doc['buffers']=[dict(byteLength=len(buf))]
 if factor!=1:
  for n in nodes:
   if 'translation' in n:n['translation']=[i*factor for i in n['translation']]
  def rows(idx):
   view=doc['bufferViews'][idx]
   return np.frombuffer(buf,dtype='<f4',offset=view['byteOffset'],count=view['byteLength']//4)
  rows(0).reshape(-1,16)[:,12:15]*=factor
  for prim in prims:
   idx=prim['attributes']['POSITION'];rows(idx)[:]*=factor
   for key in ('min','max'):doc['accessors'][idx][key]=[i*factor for i in doc['accessors'][idx][key]]
  for anim in doc['animations']:
   for channel in anim['channels']:
    if channel['target']['path']=='translation':
     idx=anim['samplers'][channel['sampler']]['output'];rows(idx)[:]*=factor
     for key in ('min','max'):doc['accessors'][idx][key]=[i*factor for i in doc['accessors'][idx][key]]
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 print(file,sum(len(i)//3 for p,i in groups.values()))

