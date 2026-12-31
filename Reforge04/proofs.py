from studio import *
from mathutils import Matrix
U=R/'单位/联盟'
def tile(x,y,w,d,z,c):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z-.025));o=b.context.object;o.dimensions=(w,d,.05);m=b.data.materials.get(c) or b.data.materials.new(c);m.diffuse_color=(.85,.65,.28,1) if c=='wire' else (.23,.315,.158,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color;o.data.materials.append(m)
def grid(x,y):
 for k in [-3.5,3.5]:tile(x+k,y,.045,7,.04,'wire');tile(x,y+k,7,.045,.04,'wire')
def move(objs,x,y,a=0):
 for o in objs:
  if o.parent is None:o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')@o.matrix_world
 b.context.view_layer.update()
def inf(x,y,a,enemy=False):
 path=next(U.rglob('*步兵.glb'),None) or next(P('delivery/war_island_rise/units_reforge_04/单位/联盟').rglob('*步兵.glb'));obs=load(path);arm=next(o for o in obs if o.type=='ARMATURE');ac=next((t for t in arm.animation_data.nla_tracks if t.name.startswith('idle')),None)
 if ac:arm.animation_data.action=ac.strips[0].action;arm.animation_data.use_nla=False
 for o in obs:
  if o.type=='MESH':
   if not o.parent and o.name.startswith('Icosphere'):o.hide_render=True
   for m in o.data.materials:
    if enemy and m and m.name.split('.')[0]=='team':
     pin=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
     for link in list(pin.links):m.node_tree.links.remove(link)
     pin.default_value=(.8,.028,.012,1)
 b.context.scene.frame_set(1);move(obs,x,y,a);return obs
def join(ps,p):
 imgs=[Image.open(j).convert('RGBA') for j in ps];im=Image.new('RGB',(max(i.width for i in imgs),sum(i.height for i in imgs)+6*(len(imgs)-1)),'#16120F');y=0
 for i in imgs:im.paste(i,(0,y),i);y+=i.height+6
 im.save(p)
def lineup():
 names=main+[p.stem for p in A.glob('*/*.glb') if p.stem not in main];ps=[]
 for j in range(0,len(names),6):
  for k in [0,1]:
   clear();tile(0,0,72,24,0,'turf')
   for i,n in enumerate(names[j:j+6]):
    x=(i-2.5)*8.3;grid(x,0);move(load(A/n/(n+'.glb')),x,0,-.34 if k else pi*.91);inf(x+3,-2.55,pi)
   p=Q/f'row{j}_{k}.png';shot(p,1600,356,180,45 if not k else 35,50,(0,0,1.85),5);ps.append(p)
 join(ps,Q/'AUDIT_BUILDINGS_TURNTABLE_AND_45DEG.png')
def scene(n):
 clear();load(R/'C'/n/(n+'.glb'));camp=n=='Planning_Camp'
 if camp:
  for j,names in enumerate([['靶场','铁匠铺','兵营','哨塔','伐木场'],['农场','民兵营','骑士营','礼拜堂']]):
   for i,name in enumerate(names):
    x=(i-(len(names)-1)/2)*8.3;y=(.5-j)*8.3;grid(x,y);move(load(A/name/(name+'.glb')),x,y,pi)
 else:
  for s in [-1,1]:
   obs=inf(s*4.6,0,s*pi/2,s>0);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();meshes=[]
   for o in obs:
    if o.type=='MESH' and not o.hide_render:meshes.append((b.data.meshes.new_from_object(o.evaluated_get(dg)),o.matrix_world.copy()))
   for k in range(4):
    for j in range(-3,4):
     if k==j==0:continue
     for m,M0 in meshes:
      o=b.data.objects.new('squad',m);b.context.collection.objects.link(o);o.matrix_world=Matrix.Translation((s*k*2.1,j*1.94+.2*(k%2),0))@M0
 p=Q/('AUDIT_SCENE_PLANNING_CAMP_45DEG.png' if camp else n+'.png');shot(p,1600,900,180,45,50 if camp else 66,(0,2,0),6);return p
for mode in sys.argv[1:]:
 if mode=='line':lineup()
 elif mode=='camp':scene('Planning_Camp')
 elif mode=='battle':join([scene('Battle_Forest_'+s) for s in ['Clearing','Canyon','Trail']],Q/'AUDIT_SCENES_BATTLE_3VARIANTS_45DEG.png')
 else:scene(mode)
