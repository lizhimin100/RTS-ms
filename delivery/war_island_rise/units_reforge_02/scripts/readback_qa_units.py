from pathlib import Path
import sys,os,json,re,struct
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
import stage as st
from mathutils.bvhtree import BVHTree
from audit_legacy_units import data,read,save
def test(u,v):
 reset();p=Path('glb',v['side'],u+'.glb')
 d=read(p);r=bring(p);arm=r[0];m=r[1][0];s=data(p)
 ns=d['nodes'];assert ns[1]['name']=='root' and len(ns)==s['bones']+2
 for n in (ns[0],ns[1],ns[-1]):
  assert all(k not in n for k in ('matrix','rotation','translation','scale'))
 assert set(s['actions'])==set(v['required'])=={a.name for a in r[2]} and all(a.islower() for a in s['actions'])
 assert all(not b.name.startswith(('GRIP','IK_','CONTROL')) for b in arm.data.bones)
 assert len(arm.data.bones)==s['bones'] and len(r[1])==1
 assert set(v['slots']).intersection(['team','team_trim','主体_透明'])<=set(s['slots'])
 assert not d.get('textures') and not d.get('images')
 obj=m.data;ids=np.array([m.vertex_groups[q.groups[0].group].name for q in obj.vertices])
 assert all(len(q.groups)==1 and q.groups[0].weight==1 for q in obj.vertices)
 rest=np.array([q.co[:] for q in obj.vertices]);assert abs(rest[:,2].min())<1e-5
 feet=rest[rest[:,2]<.00001];assert np.max(abs(feet.min(0)+feet.max(0)))<.00001
 s['contact_xz']=np.ptp(feet,axis=0)[:2].round(5).tolist()
 h={'archer':1.72,'crossbowman':1.72,'infantry':1.755,'spearman':2.27,'militia':1.72,'knight':2.82}.get(u,v['bbox'][1])
 assert abs(s['bbox'][1]-h)<.03 and set(['team','team_trim'])<=set(s['slots'])
 if u.startswith(('gnoll','slime')) or u=='golem':assert np.all(abs(np.array(s['bbox'])/v['bbox']-1)<.1)
 marker='core' if u.startswith('slime') else 'horse_head' if u=='knight' else 'jaw' if u.startswith('gnoll') else 'skull' if u=='golem' else 'head'
 assert rest[ids==marker,1].max()>0 and rest[ids==marker,2].mean()>0
 assert abs(rest[:,2].max()-s['bbox'][1])<.0001
 assert all(abs(q.normal.length-1)<.001 and q.area>1e-11 for q in obj.polygons)
 assert np.allclose(arm.matrix_world,Matrix.Identity(4),atol=1e-5)
 pix=np.array([i for f in obj.polygons if obj.materials[f.material_index].name in ('team','team_trim') for i in f.vertices])
 assert len(pix)>0
 s['frames']={};s['collision']={};s['vertices']=len(rest);s['bytes']=p.stat().st_size
 faces={}
 for f in obj.polygons:
  face=tuple(f.vertices);faces.setdefault(ids[face[0]],[]).append(face)
 pairs=[(a,b) for a in ['weapon_R','weapon_L','shield','lance','axe','staff','blade','buckler'] for b in ['head','chest','spine','hips','shield','shoulder_R','shoulder_L','horse_head','neck','barrel','skull','jaw'] if a in faces and b in faces and a!=b and not (b=='shield' and u in ['archer','crossbowman'])]
 if u in ('infantry','militia','swordsman','spellbreaker','blackiron','farmer','spearman','archer','crossbowman','musketeer'):
  pairs.extend([('weapon_R',n) for n in ('forearm_R','upperarm_R','upperarm_L','forearm_L') if 'weapon_R' in faces])
  if u=='archer':pairs.extend([('shield',n) for n in ('forearm_L','forearm_R','upperarm_L','upperarm_R')])
 if u=='knight':pairs+=[(a,'barrel') for a in faces if a.startswith('r_boot')]
 dg=bpy.context.evaluated_depsgraph_get()
 compact={}
 for k,fs in faces.items():
  ix,remap=np.unique(np.array(fs).flatten(),return_inverse=True);compact[k]=(ix,remap.reshape(-1,3).tolist())
 for ac in r[2]:
  name=ac.name;N=round(ac.frame_range[1]);pose(r,name,0);g=[];bounds=[];hits={};bad=[];gap=[]
  for f in range(N+1):
   st.sc.frame_set(f);o=m.evaluated_get(dg);vs=np.empty(rest.size,np.float32);o.data.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)
   assert np.isfinite(vs).all() and abs(vs).max()<10
   g.append(float(vs[:,2].min()));bounds.append(vs.max(0)-vs.min(0))
   if g[-1]<-.0001:bad.append(str(ids[vs[:,2].argmin()]))
   if 'hand_L' in arm.pose.bones:
    ps=arm.pose.bones
    gap.append(max((ps['forearm_'+l].tail-ps['hand_'+l].head).length for l in ['L','R']))
   if f==0:first=vs.copy()
   trees={}
   for a,b in pairs:
    for k in (a,b):
     if k not in trees:trees[k]=BVHTree.FromPolygons(vs[compact[k][0]].tolist(),compact[k][1],all_triangles=True)
    if trees[a].overlap(trees[b]):hits.setdefault(a+'/'+b,[]).append(f)
  if hits:s['collision'][name]=hits
  s['frames'][name]=dict(end=N,gap=round(max(gap or [0]),4),lowest=round(min(g),5),low_frame=int(np.argmin(g)),max_height=round(float(np.max(bounds,0)[2]),4),under=sorted(set(bad)),loop_error=round(float(abs(vs-first).max()),5))
 assert not s['collision'] and all(not t['under'] for t in s['frames'].values()),(u,s['collision'])
 print(u,s['bbox'],[(a,t['lowest'],t['under']) for a,t in s['frames'].items() if t['under']],{a:list(x) for a,x in s['collision'].items()},flush=True)
 save('audit/'+u+'.json',s)
for u,v in roster.items():
 if u in args or 'all' in args or ('built' in args and Path('glb',v['side'],u+'.glb').exists()):test(u,v)
