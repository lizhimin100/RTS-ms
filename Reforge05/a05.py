import sys,json,os
from pathlib import Path as P
from math import *
import bpy as b, numpy as np
from mathutils import Vector as V,Matrix
assert P('PREFLIGHT_REFORGE_05_AUDIT.md').exists()
L=P('PropLibrary');Q=P('Reforge05/QA');old=P('Reforge04/C/Props')
groups={'01_Vegetation':'Oak Fir Shrub Grass Wildflower Reed Scrub','02_Woodland_Debris':'Log BrokenLog Stump Branch Uprooted','03_Terrain_Geology':'Rock Rubble Cliff Ledge Talus','04_Camp_Supplies':'Crate Barrel Sack Firewood LogStack Rack Dummy Campfire Tent Cart','05_Road_Infrastructure':'Fence BrokenFence Sign Milestone Wall Curb'}
wood='8f5736';bark='63412e';end='dda867';iron='49505a';stone='948e85';gold='d9b55c';moss='78863c';cloth='dfc899';dark='362d29'
def rgb(c):return tuple((i/255)**2.2 for i in bytes.fromhex(c))+(1,)
def rings(rr,c):
 n=len(rr[0]);k=len(vs);vs.extend(t for r in rr for t in r);fs.append(list(range(k+n-1,k-1,-1)));cs.append(c)
 for r in rr[1:]:
  for i in range(n):
   j=(i+1)%n;fs.append((k+i,k+j,k+n+j,k+n+i));cs.append(c)
  k+=n
 fs.append(list(range(k,k+n)));cs.append(c)
def rod(a,d,r,c=wood,t=None,n=8,box=False):
 a=V(a);v=V(d)-a;q=v.to_track_quat('Z','Y') if abs(v.normalized().z)<.99999 else V((0,0,1)).rotation_difference(v.normalized());h=v.length;t=r if t is None else t;e=min(r*.16,h*.15);rr=[]
 for z,w in [(0,.88*r),(e,r),(h-e,t),(h,.88*t)]:
  rr.append([a+q@V((cos(tau*i/n+pi/n)*w,sin(tau*i/n+pi/n)*w,z)) for i in range(n)])
 rings(rr,c)
def box(x,y,z,w,d,h,c=wood,ang=0,axis='Z'):
 q=Matrix.Rotation(ang,3,axis);e=min(w,d,h,.24)*.115;rr=[]
 for a,r in [(-h/2,e),(-h/2+e,0),(h/2-e,0),(h/2,e)]:
  X=w/2-r;Y=d/2-r;rr.append([V((x,y,z))+q@V((u,v,a)) for u,v in [(-X,-Y),(X,-Y),(X,Y),(-X,Y)]])
 rings(rr,c)
def lump(x,y,z,w,d,h,c,phase=0):
 rings([[(x+w*sc*cos(i*tau/7+phase)*(.51+.048*sin(i*7)),y+d*sc*sin(i*tau/7+phase)*.52,z+h*a+h*.065*sin(i*3+phase)) for i in range(7)] for a,sc in [(-.44,.76),(-.14,1),(.29,.86),(.44,.58)]],c)
def timber(a,d,r):
 rod(a,d,r,bark,r*.87,9);u=(V(d)-V(a)).normalized()
 for o,s in [(V(a),-1),(V(d),1)]:
  rod(o,o+u*.018*s,r*.74,end);rod(o+u*.018*s,o+u*.021*s,r*.36,'ae7643')
def build(k,j):
 global vs,fs,cs
 vs=[];fs=[];cs=[];o=None;v=j-1
 def source(n,x=0,y=0,z=0,s=1,a=0):
  b.ops.import_scene.gltf(filepath=str((old/(n+'.glb')).resolve()));ob=b.context.active_object;me=ob.data
  if k in ('Oak','Fir','Rock'):return ob
  attr=me.color_attributes.active_color;idx=len(vs);q=Matrix.Rotation(a,3,'Z');vs.extend(V((x,y,z))+q@u.co*s for u in me.vertices)
  for f in me.polygons:
   fs.append([idx+i for i in f.vertices]);cs.append(tuple(attr.data[f.vertices[0] if attr.domain=='POINT' else f.loop_start].color) if attr else rgb(wood))
  b.data.objects.remove(ob,do_unlink=True)
 if k in ('Oak','Fir','Rock'):
  o=source(k if k!='Rock' else 'ROCK_'+'ABC'[j]);me=o.data
  if k!='Rock':
   for u in me.vertices:
    x,y,z=u.co;f=min(1,max(0,(z-.8)/4));u.co=(x*(1+v*.13*f)+v*.53*f,y*(1-v*.09*f)+.22*abs(v)*f*f,z*(1-v*.08)-.21*max(0,1-z/.3))
   for m in me.materials:m.use_backface_culling=False
  else:
   for f in me.polygons:
    fs.append(list(f.vertices));cs.append(['948f85','a49d90','8c8981','b2a999'][int(max(0,min(3,1.4+f.center.z*.66+f.normal.z*1.5)))])
   vs.extend(u.co.copy() for u in me.vertices);b.data.objects.remove(o,do_unlink=True);o=None
 elif k in ('Shrub','Grass','Wildflower','Reed','Scrub'):
  n=dict(Shrub='Hazel',Grass='Fan',Wildflower='Star',Reed='Rush',Scrub='Oat')[k];r={'Shrub':.32,'Reed':.108}.get(k,.12)
  for i in range(2+j):
   a=i*2.4+.7*j;source(n,r*cos(a),r*sin(a),0,(1-.15*(i%3))*(1.95 if k=='Reed' else 1),a)
  if k in ('Grass','Wildflower'):source('Clover',0,0,0,1.2)
  if k=='Wildflower':
   for i in range(3+j):
    x=.14*cos(i*2.4);y=.14*sin(i*2.4);h=.19+.03*(i%3);rod((x,y,0),(x,y,h),.006,moss,n=4);lump(x,y,h,.072,.072,.052,['ffc444','e1d9fc','fff3c4'][j])
  if k=='Scrub':cs[:]=[(.51,.334,.105,1) if i%3 else (.36,.22,.074,1) for i in range(len(cs))]
 elif k in ('Log','BrokenLog','Uprooted','Branch'):
  l={'Log':1.48,'BrokenLog':.79,'Branch':1.03,'Uprooted':1.72}[k]+v*.18;r=.09 if k=='Branch' else .32+.04*j
  a=(-l,0,r*.57);d=(l,.09*v,r*.58+.08*j);timber(a,d,r)
  for i in range(2+j):
   x=(-.53+.41*i)*l;sg=(-1)**i;rod((x,0,r*.68),(x+.28,.45*sg,r*(1.16+i*.32)),r*.38,bark,.026)
   if k!='Branch':lump(x,.04,r*1.56,.5,.31,.105,moss,i)
  if k=='Uprooted':
   lump(-l,0,.54,.78,1.54,1.44,'604333');
   for i in range(9):rod((-l,0,.52),(-l-.41,.99*cos(i*.69),.65+.81*sin(i*.69)),.145,bark,.034)
  if k=='BrokenLog':
   for i in range(5):rod((l,.2*cos(i*1.25),r+.16*sin(i*1.25)),(l+.26+.12*sin(i),.21*cos(i*1.25),r+.18*sin(i*1.25)),.069,end,.009,5)
  rod((0,0,-.19),(0,0,r*.7),r*.57,bark)
 elif k=='Stump':
  h=.41+.14*j;timber((0,0,-.2),(0,0,h),.43)
  for i in range(5+j):
   a=i*2.4;rod((0,0,h*.8),(.68*cos(a),.68*sin(a),-.085),.21,bark,.075,6)
 elif k in ('Rubble','Talus'):
  for i in range((5 if k=='Rubble' else 19)+2*j):
   a=2.4*i+j;r=sqrt(i)*(.24 if k=='Rubble' else .46);w=.25+.36*(.5+.5*sin(i*4+j));lump(r*cos(a),.54*r*sin(a),-.018,w*1.45,w,.26+.2*(i%3==0),[stone,'b5aa97','80796f'][i%3],a)
 elif k in ('Cliff','Ledge'):
  h=([6.35,8.1,9.42] if k=='Cliff' else [1.23,1.88,2.51])[j];w=4 if k=='Cliff' else 2;d=2 if k=='Cliff' else 1.4
  for i,(a,bh) in enumerate(zip([0,.32,.43,.74,.82],[.32,.43,.74,.82,1])):
   rr=[]
   for f,sc in [(a,.968),(a+.025,1),(bh-.023,1),(bh,.954)]:
    rr.append([(w*(u*(1-.075*f)+.065*sin(j+i*2)+.048*f*v)*sc,d*(y*(1-.22*f)+.078*sin(i+j*3))*sc,h*f-.21+min(1,f*3)*(.13*u*v+.09*sin(t+j)) if f else -.21) for t,(u,y) in enumerate([(-1,-.61),(-.63,-1),(.14,-.92),(.71,-1.08),(1,-.59),(1,.65),(.64,1),(-.7,1),(-1,.7)])])
   rings(rr,['736557','a48e75','897769','b29c7f','9b8e7d'][i])
  if k=='Cliff':
   for t in range(5):
    x=(-.78+.382*t+.06*sin(j+t))*w;z=h*(.38+.18*sin(t*7+j*3)+.09*(t%2));y=-1.67+.21*sin(t*4+j);width=1.64+.37*cos(t+j*4)
    for a,c,f in [(0,'786758',.62),(.62,'a28c76',.11),(.73,'8e7c68',.27)]:
     rr=[]
     for g,r in [(a,.87),(a+.03,1),(a+f-.04,.98),(a+f,.89)]:
      rr.append([(x+width*u*r*(1-.14*g)+g*.33*v,y+q*r+.22*g,-.18+g*(z+.24*u+.14*q)) for u,q in [(-.56,-.21),(-.27,-.62),(.29,-.47),(.52,-.12),(.41,.65),(-.44,.74)]])
     rings(rr,c)
 elif k=='Crate':
  w=[1,1.34,.86][j];h=[.95,.75,1.13][j];box(0,0,h/2,w,.87,h,bark)
  for i in range(6):box(w*((i+.5)/6-.5),0,h/2,w/6-.012,.89,h+.02,['a26d45','b37c50'][i%2])
  for s in [-1,1]:
   for t in [-1,1]:box(s*(w/2-.058),t*.46,h/2,.12,.095,h+.08,wood);box(0,t*.47,h/2+s*(h/2-.04),w,.1,.12,wood)
   box(0,s*.505,h/2,hypot(w-.18,h-.18),.06,.1,end,atan2(h-.18,w-.18)*(-1)**j,'Y')
  if j==2:
   for x in [-.29,.29]:box(x,0,h+.04,.07,.98,.04,iron)
 elif k=='Barrel':
  h=[.91,1.13,.7][j];r=[.42,.39,.47][j];rings([[(cos(i*pi/6)*r*f,sin(i*pi/6)*r*f,z*h) for i in range(12)] for z,f in [(0,.82),(.22,.95),(.5,1),(.78,.95),(1,.82)]],wood)
  for z in ([.12,.88] if j==0 else [.1,.5,.9]):rod((0,0,z*h-.044),(0,0,z*h+.044),r*(1.04 if z==.5 else .938),iron,n=12)
  rod((0,0,h),(0,0,h+.02),r*.78,'ba8956',n=12);rod((r*.41,0,h),(r*.41,0,h+.045),.057,bark)
 elif k=='Sack':
  for i in range(j+1):
   x=(i-j/2)*.48;y=.19*(i%2);h=.65+.09*((i+j)%3);rings([[(x+.32*f*cos(t*pi/5)+z*z*.084,y+.28*f*sin(t*pi/5),z*h) for t in range(10)] for z,f in [(0,.74),(.28,1),(.68,.92),(.9,.22),(1,.44)]],cloth);rod((x+.07,y,h*.86),(x+.07,y,h*.93),.105,bark)
 elif k in ('Firewood','LogStack'):
  r=.104 if k=='Firewood' else .207;l=.39 if k=='Firewood' else 1.28
  for i in range(2+j):
   for t in range(3+j-i):
    y=(t-(2+j-i)/2)*r*2;z=r*(.93+i*1.68);timber((-l,y,z),(l+.065*sin(t*7+i),y,z),r)
 elif k in ('Rack','Dummy'):
  for s in ([-1,1] if k=='Rack' else [1]):box(.61*s if k=='Rack' else 0,0,.06,.14,.84,.12,bark);box(.61*s if k=='Rack' else 0,0,.73,.13,.13,1.46,wood)
  box(0,0,1.23,1.52,.14,.16,wood)
  if k=='Rack':
   for i in range(3+j):
    x=(i-1-j*.5)*.29;h=1.61+.32*(i%2);rod((x,-.32,.02),(x,-.08,h),.041,end);rod((x,-.08,h),(x,-.04,h+.34),.095,iron,.006,5)
  else:
   lump(0,0,1.08,.67,.55,.87,cloth);lump(0,0,1.67,.47,.49,.48,end)
   for i,c in enumerate(['8e392c',cloth,'9d4135']):rod((0,-.22-i*.036,1.1),(0,-.26-i*.036,1.1),.32-i*.105,c,n=12)
   if j:rod((0,0,1.77),(0,0,1.98),.29,iron if j==1 else moss,.105)
 elif k=='Campfire':
  for i in range(9+j):
   a=i*tau/(9+j);lump(.53*cos(a),.53*sin(a),.09,.38,.35,.29,[stone,'786e62'][i%2],a)
  for i in range(3+j):rod((-.33*cos(i*2),-.33*sin(i*2),.06),(.32*cos(i*2),.32*sin(i*2),.18),.078,dark)
 elif k=='Tent':
  h=1.46+j*.16
  for s in [-1,1]:
   box(.54*s,0,h/2,hypot(1.08,h),2.56,.074,[cloth,'997052','a89e72'][j],s*atan2(h,1.08),'Y');rod((0,1.26*s,0),(0,1.26*s,h+.19),.058,bark)
   for t in [-1,1]:rod((s*.57,t*1.16,h*.5),(s*1.43,t*1.36,.02),.021,end)
  rod((0,-1.48,h),(0,1.48,h),.07,wood)
 elif k=='Cart':
  for i in range(6):box(0,(i-2.5)*.18,.69,1.81,.17,.1,wood)
  for s in [-1,1]:
   for i in range(3 if j!=1 or s==1 else 1):box(0,s*.53,.84+i*.19,1.88,.092,.16,'ac7546')
   for t in [-1,1]:box(.81*t,s*.54,.97,.09,.12,.77,bark)
   if j!=1:box(1.51,s*.4,.56,2.12,.1,.11,bark,.17,'Y')
   for i in range(12):
    a=i*pi/6;x=.51*cos(a);z=.51*sin(a);box(x,s*.73,.55+z,.094,.15,.285,bark,-a,'Y');rod((0,s*.73,.55),(x,s*.73,.55+z),.034,end,n=5)
  rod((0,-.88,.55),(0,.88,.55),.116,iron)
  for i in range(3):box(-.9,0,.84+i*.19,.1,1.05,.16,wood)
  if j==2:lump(0,0,1.11,1.67,1.02,.91,cloth)
 elif k in ('Fence','BrokenFence'):
  l=1.28+.21*j
  for s in [-1,1]:
   box(l*s,0,.52,.18,.19,1.36,bark);rod((l*s,0,1.17),(l*s,0,1.34),.134,end,.04,4)
  for i in range(2+(j==2)):
   z=.39+i*(.31 if j==2 else .51)
   if k=='BrokenFence' and i==j%2:
    box(-l*.54,.13,z*.61,l,.092,.14,wood,.23+.1*j,'Y');box(l*.75,.13,z,l*.57,.1,.15,wood,-.11,'Y')
   else:box(0,.13,z,l*2+.21,.095,.159,wood)
   for s in [-1,1]:rod((l*s,.17,z),(l*s,.21,z),.036,iron)
  if j==1 and k=='Fence':box(0,-.14,.62,2*l,.072,.1,end,.22,'Y')
 elif k=='Sign':
  box(0,0,.82,.145,.145,1.95,bark)
  for i in range(j+1):
   s=(-1)**(i+j);z=1.58-i*.31;box(s*.15,.105,z,1.16,.1,.25,wood);box(s*.72,.105,z,.181,.098,.181,wood,pi/4,'Y');box(s*.23,.166,z,.58,.02,.04,end)
   for t in [-1,1]:box(s*.46,.166,z+t*.044,.16,.024,.037,end,s*t*.6,'Y')
 elif k=='Milestone':
  h=.81+.18*j;rod((0,0,-.16),(0,0,h),.425,stone,.299,6);rod((0,0,h-.03),(0,0,h+.13),.34,'c2b5a1',.19,6)
  for i in range(1+j):box((i-j*.5)*.094,.29,h*.72,.039,.05,.184,dark)
 elif k in ('Wall','Curb'):
  for i in range(1 if k=='Curb' else 3+j):
   for t in range(4):
    x=(t-1.5+.26*(i%2))*.69;box(x,.025*sin(t+j),i*.224+.063,.668,.395 if k=='Wall' else .27,.218 if k=='Wall' else .163,[stone,'b3a695','8c8176'][(t+i+j)%3],.04*sin(i+t+j))
 if o is None:
  m=b.data.meshes.new(ID);m.from_pydata(vs,[],fs);m.update();o=b.data.objects.new(ID,m);b.context.collection.objects.link(o);attr=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
  for f,c in zip(m.polygons,cs):
   for i in f.loop_indices:attr.data[i].color=rgb(c) if isinstance(c,str) else c
  mat=b.data.materials.new(cat+'_PBR');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.76;vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Pigment';nt.links.new(vc.outputs[0],bs.inputs[0]);m.materials.append(mat)
  b.context.view_layer.objects.active=o;o.select_set(True);mod=o.modifiers.new('Weighted','WEIGHTED_NORMAL');mod.keep_sharp=True;b.ops.object.modifier_apply(modifier=mod.name)
 o.name=ID;o.data.name=ID;return o

def bounds(o):
 ar=np.array([(u.co.x,u.co.z,-u.co.y) for u in o.data.vertices]);return ar.min(0),ar.max(0)
def save():
 global ID,cat
 out=[]
 for cat,ks in groups.items():
  for k in ks.split():
   for j in range(3):
    ID=f'{k}_{j+1:02}';d=L/cat/k;d.mkdir(exist_ok=True,parents=True);p=d/(ID+'.glb');bl=p.with_suffix('.blend');b.ops.wm.read_factory_settings(use_empty=True);b.context.preferences.filepaths.save_version=0
    if not p.exists() or k in sys.argv[2:]:
     o=build(k,j);b.context.view_layer.update()
     for im in b.data.images:
      if im.type=='IMAGE' and im.size[0]>0:
       if not im.packed_file:im.pack()
       im.filepath_raw='//'+im.name.split('/')[-1]+'.png'
     b.context.scene.render.filepath='//';b.ops.wm.save_as_mainfile(filepath=str(bl.resolve()),compress=True);b.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',export_animations=False,export_yup=True,export_vertex_color='ACTIVE')
    b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=str(p.resolve()));o=b.context.active_object;lo,hi=bounds(o);sz=hi-lo;tri=sum(len(f.vertices)-2 for f in o.data.polygons);assert len(b.context.scene.objects)==1 and np.allclose(o.matrix_world, np.eye(4)) and all(im.size[0]>0 for im in b.data.images if im.type=='IMAGE');assert o.name==ID,(o.name,ID)
    out.append(dict(master_id=ID,category=cat,glb=p.as_posix(),blend=bl.as_posix(),icon=p.with_suffix('.png').as_posix(),bbox_m=sz.round(6).tolist(),min_m=lo.round(6).tolist(),max_m=hi.round(6).tolist(),triangle_count=tri,material_id='+'.join(m.name for m in o.data.materials),recommended_scale_range=[.85,1.12],recommended_tint_shift={'hue_deg':[-3,3],'value':[-.08,.08]},south_foreground_safe=bool(sz[1]<=.55),blank_reload=True))
 (L/'prop_library_catalog.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),encoding='utf8');(L/'PROP_LIBRARY_MANIFEST.md').write_text('# Reforge 05 | Master pool\n\nXYZ Godot 米，地表原点。每ID缓存Mesh，同名材质按ID去重。实例 yaw [0,360)，等比 .85–1.12，HSV ΔH±3°、ΔV±8%。南侧另验变换后最高点。源入口 Reforge05/a05.py build，仅空目录或指定类型重出，手修另存。\n\nID | XYZ m | tris | material | south\n---|---|---|---|---\n'+'\n'.join(' | '.join(str(x[k]) for k in ('master_id','bbox_m','triangle_count','material_id','south_foreground_safe')) for x in out),encoding='utf8');print('RELOAD',len(out))
if __name__=='__main__':save()
