import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
bpy.ops.wm.open_mainfile(filepath=str(master.resolve()))
sc=bpy.context.scene
D,C=[bpy.data.objects[k] for k in ['DEFORM_RIG','CONTROL_RIG']]
lock=load(rec/'lock.json')[0];bones=list(lock['tree'])
assert {b.name:b.parent.name if b.parent else None for b in D.data.bones}==lock['tree']
X=Matrix.Rotation(-math.pi/2,4,'X')
def convert(m):return X@m
bind={n:convert(D.data.bones[n].matrix_local) for n in bones}
def local(m,n):
 p=lock['tree'][n];return m[p].inverted()@m[n] if p else m[n]
def trs(m):
 t,r,s=m.decompose();assert (s-Vector((1,1,1))).length<.00001
 return list(t),[r.x,r.y,r.z,r.w]
baked={}
for act,N in lock['actions'].items():
 C.animation_data.action=bpy.data.actions[act];frames=[]
 for f in range(N+1):
  sc.frame_set(f)
  poses={n:convert(D.pose.bones[n].matrix) for n in bones}
  frames.append([trs(local(poses,n)) for n in bones])
 baked[act]=frames
for kit in ['Infantry','Militia_Proof']:
 file=out/('Blocky_'+kit+'.glb')
 buf=bytearray();nodes=[dict(name='DEFORM_RIG',children=[1,26])]
 doc=dict(asset=dict(version='2.0',generator='War Island / B01'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,accessors=[],bufferViews=[],materials=[],animations=[])
 def data(values,typ='f',kind=None):
  A=np.asarray(values,dtype={'f':'<f4','s':'<u2','b':'u1'}[typ]).reshape(len(values),-1)
  view=len(doc['bufferViews']);doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=A.nbytes))
  buf.extend(A.tobytes());buf.extend(bytes(-len(buf)%4))
  ac=dict(bufferView=view,count=len(A),componentType={'f':5126,'s':5123,'b':5121}[typ],type=kind or {1:'SCALAR',3:'VEC3',4:'VEC4',16:'MAT4'}[A.shape[1]])
  if A.shape[1] in (1,3):ac.update(min=A.min(0).tolist(),max=A.max(0).tolist())
  doc['accessors'].append(ac);return view
 for i,n in enumerate(bones):
  t,q=trs(local(bind,n));node=dict(name=n,translation=t,rotation=q)
  if n=='root':node=dict(name=n)
  kids=[bones.index(k)+1 for k,p in lock['tree'].items() if p==n]
  if kids:node['children']=kids
  nodes.append(node)
 nodes.append(dict(name='Mesh_BlockyBase',mesh=0,skin=0))
 doc['skins']=[dict(name='Skin',joints=list(range(1,26)),skeleton=1,inverseBindMatrices=data([np.array(bind[n].inverted()).T for n in bones]))]
 groups={}
 for col in ['BaseBody','Kit_'+kit]:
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
 doc['meshes']=[dict(name='Blocky_'+kit,primitives=prims)]
 for name,frames in baked.items():
  ch=[];sam=[];times=data(np.arange(len(frames))/30)
  for i,n in enumerate(bones):
   if n=='root':continue
   for k,path in enumerate(['translation','rotation']):
    vs=np.array([row[i][k] for row in frames])
    if k==1:
     for j in range(1,len(vs)):
      if vs[j]@vs[j-1]<0:vs[j]*=-1
    if k==0 and np.max(abs(vs-np.array(nodes[i+1]['translation'])))<1e-5:continue
    ch.append(dict(target=dict(node=i+1,path=path),sampler=len(sam)));sam.append(dict(input=times,output=data(vs)))
  doc['animations'].append(dict(name=name,channels=ch,samplers=sam))
 doc['buffers']=[dict(byteLength=len(buf))]
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 print(file,sum(len(i)//3 for p,i in groups.values()))

