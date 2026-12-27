import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
import studio as st
import re
from mathutils.bvhtree import BVHTree
lock=load(rec/'lock.json')[0];report={}
for file in sorted(out.glob('*.glb')):
 st.reset();arm,meshes=st.imp(file);me=next(o for o in meshes if o.name=='Mesh_BlockyBase')
 st.pose(arm);d,a=read(file);ns=d['nodes'];sk=d['skins'][0];g=list(geo(d,a))
 x,b=[np.concatenate(k) for k in list(zip(*g))[:2]]
 size=np.ptp(x,0);tri=sum(len(q[-1]) for q in g)
 assert np.allclose(arm.matrix_world,Matrix.Identity(4),atol=1e-5)
 for i in [0,1,26]:
  for key,default in [('translation',[0]*3),('rotation',[0,0,0,1]),('scale',[1]*3)]:assert np.allclose(ns[i].get(key,default),default)
 assert (('Militia' in file.stem) or x[b=='shield',2].mean()<-.25) and x[b=='weapon_R',0].mean()>.3 and x[b=='head',1].mean()>1.2 and abs(x[b=='head',2].min())>.19
 assert 1.72<=size[1]<=1.76 and abs(x[:,1].min())<1e-5
 feet=x[x[:,1]<.00001];assert np.max(abs(feet.min(0)+feet.max(0)))<1e-5
 assert {z.name:z.parent.name if z.parent else None for z in arm.data.bones}==lock['tree'] and len(sk['joints'])==25 and len(ns)==27
 assert {ac.name for ac in bpy.data.actions}==set(lock['actions']) and len(d['animations'])==12
 assert {'team','team_trim'}<={m['name'] for m in d['materials']}
 assert tri<=2800 and not re.search(r'[A-Za-z]:[\\/]|file[:][/][/]',json.dumps(d))
 areas={};masks={}
 for pts,bn,k,idx in g:
  p,q,r=pts[idx].transpose(1,0,2);area=np.linalg.norm(np.cross(q-p,r-p),axis=1)*.5;assert min(area)>1e-10
  areas[k]=float(area.sum())
 for pr in d['meshes'][0]['primitives']:
  at=pr['attributes'];assert np.allclose(np.linalg.norm(a(at['NORMAL']),axis=1),1,atol=1e-4)
  assert np.all(a(at['WEIGHTS_0'])[:,0]==1)
 print(file,tri,size,areas)
 data=report[file.stem]=dict(tris=tri,vertices=len(x),min=x.min(0).tolist(),max=x.max(0).tolist(),size=size.tolist(),surface_m2=areas,actions={})
 ids=np.array([me.vertex_groups[v.groups[0].group].name for v in me.data.vertices])
 rest=np.array([v.co[:] for v in me.data.vertices]);dg=bpy.context.evaluated_depsgraph_get()
 def positions():
  obj=me.evaluated_get(dg);arr=np.empty(len(rest)*3,dtype='f');obj.data.vertices.foreach_get('co',arr);return arr.reshape(-1,3)
 assert np.max(abs(rest-positions()))<.00001
 faces={}
 for group in set(ids):
  faces[group]=[tuple(p.vertices) for p in me.data.polygons if ids[p.vertices[0]]==group]
 for name,N in lock['actions'].items():
  clashes={}
  st.pose(arm,name);assert np.allclose(arm.animation_data.action.frame_range,[0,N],atol=1e-4)
  frames=[];slip=[];gap=[];rigid=[];ground=[];boot=[]
  for f in range(N+1):
   st.sc.frame_set(f);vtx=positions();frames.append(vtx);ground.append(float(vtx[:,2].min()))
   assert np.isfinite(vtx).all() and abs(vtx).max()<2.8
   pose=arm.pose.bones
   for l in ['L','R']:
    foot=vtx[ids=='foot_'+l];boot.append(float(foot[:,2].min()))
    if name.endswith('walk'):
     t=(f/N+(.5 if l=='R' else 0))%1;step=.119 if name.startswith('guard') else .162
     if t<=.50001:slip.append(float(np.linalg.norm([foot[:,1].mean()-rest[ids=='foot_'+l,1].mean()-step*(1-4*t),foot[:,2].min()])))
    for left,right in [('thigh','shin'),('shin','foot'),('upperarm','forearm'),('forearm','hand')]:
     gap.append((pose[left+'_'+l].tail-pose[right+'_'+l].head).length)
    gap.append((pose['hand_'+l].head-pose['weapon_'+l].head).length)
   gap.append((pose['shield'].head-pose['hand_L'].head).length)
   if 'Infantry' in file.stem:
    trees={}
    for n in ['weapon_R','shield','shoulder_R','head','chest','upperarm_R','forearm_R']:
     trees[n]=BVHTree.FromPolygons(vtx.tolist(),faces[n],all_triangles=True)
    for a1,a2 in [('weapon_R',n) for n in ['head','shoulder_R','chest','upperarm_R','forearm_R','shield']]+[('shield','head'),('shield','chest')]:
     if trees[a1].overlap(trees[a2]):clashes.setdefault(a1+' vs '+a2,[]).append(f)
   for bone in arm.data.bones:
    mask=ids==bone.name
    if not mask.any():continue
    m=np.array(pose[bone.name].matrix@bone.matrix_local.inverted())
    rigid.append(float(np.max(abs(rest[mask]@m[:3,:3].T+m[:3,3]-vtx[mask]))))
  assert not clashes,(name,clashes)
  assert min(ground)>-.001
  closure=float(abs(frames[-1]-frames[0]).max())
  if not name.endswith(('death','raise','lower')):assert closure<1e-4
  assert max(gap)<.0001 and max(rigid)<.0001 and max(slip or [0])<.001
  print(name,'min',round(min(ground),4),'feet',round(min(boot),4),'gap',max(gap),'slide',max(slip or [0]))
  data['actions'][name]=dict(frames=N+1,min_height=min(ground),max_support_error=max(slip or [0]),max_joint_gap=max(gap),rigidity_error=max(rigid),closure=closure,prop_checks=clashes)
bpy.ops.wm.open_mainfile(filepath=str(master.resolve()))
assert not [p for p in bpy.utils.blend_paths(absolute=False) if p and not p.startswith('//')]
report['source_paths']=list(bpy.utils.blend_paths(absolute=False))
assert {o.name for o in bpy.context.scene.objects if o.type=='ARMATURE'}=={'DEFORM_RIG','CONTROL_RIG'}
d1,r1=read(out/'Blocky_Infantry.glb')
d2,r2=read(out/'Blocky_Militia_Proof.glb')
assert d1['nodes']==d2['nodes']
for a1,a2 in zip(d1['animations'],d2['animations']):
 assert a1['name']==a2['name'] and a1['channels']==a2['channels']
 for s1,s2 in zip(a1['samplers'],a2['samplers']):
  for k in ['input','output']:assert np.array_equal(r1(s1[k]),r2(s2[k]))
save(rec/'QA.json',report)

