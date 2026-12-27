import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
import studio as st
from studio import reset,imp,lights,camera,pose,render
def pic(key,yaw,pitch,width,px=640,z=.86,y=0,n=8):
 cam=camera(yaw,pitch,width,(0,y,z));render(rec/(key+'.png'),px,px,n);bpy.data.objects.remove(cam,do_unlink=True)
def start(path):
 reset();arm,objs=imp(path);lights();pose(arm);return arm
if 'actions' in args:
 arm=start(out/'Blocky_Infantry.glb')
 for name,f in [('attack',6),('attack',11),('guard_attack',12),('guard_idle',0),('death',30),('guard_death',40),('guard_walk',7),('hurt',3),('walk',6),('guard_hurt',4),('idle',0),('guard_lower',8),('guard_raise',9),('attack',17),('death',16),('guard_attack',7)]:
  pose(arm,name,f)
  pic(name+str(f),42,33,2.95 if 'death' in name else 2.55,500,.73,-.55 if 'death' in name else .10,7)
if 'views' in args:
 for name in ['Infantry','Militia_Proof']:
  arm=start(out/('Blocky_'+name+'.glb'))
  camera(26,17,2.23);render(out/('Blocky_'+name+'.png'),1024,1024,20)
  pic(name,27,12,2.18,820,n=14)
  if name=='Infantry':
   for k,y in [('front',0),('side',90),('back',180),('quarter',-32)]:pic(k,y,6 if k!='quarter' else 23,2.16,760,n=14)
   pic('face',14,6,.744,560,1.466,.035,14)
 arm=start(legacy[0]);pic('legacy',27,12,2.18,820,n=14)
 bpy.ops.wm.open_mainfile(filepath=str(master.resolve()));st.sc=bpy.context.scene
 st.sc.render.engine='CYCLES';st.sc.cycles.device='GPU';st.sc.render.film_transparent=True;st.sc.render.image_settings.color_mode='RGBA'
 st.sc.world=bpy.data.worlds.new('Sky');st.sc.world.use_nodes=True;st.sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.56,.68,1)
 st.sc.view_settings.look='AgX - Medium High Contrast';lights()
 k=bpy.data.collections['Kit_Infantry'];k.hide_render=True
 pic('base',27,12,2.18,720)
 rig=bpy.data.objects['DEFORM_RIG']
 save(rec/'rig.json',{b.name:[list(b.head_local),list(b.tail_local)] for b in rig.data.bones})
 k.hide_render=False;bpy.data.collections['BaseBody'].hide_render=True
 pic('kit',27,12,2.18,720)
 k.hide_render=True;bpy.data.collections['Kit_Militia_Proof'].hide_render=False
 pic('light',27,12,2.18,720)
if 'pair' in args:
 reset()
 for file,x in [(legacy[0],.91),(out/'Blocky_Infantry.glb',-.91)]:
  arm,objs=imp(file);pose(arm)
  for o in objs:
   if o.name not in bpy.context.scene.objects or o.name.startswith('Icosphere') or o.hide_render:continue
   data=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
   static=bpy.data.objects.new('Stand',data);st.sc.collection.objects.link(static)
   static.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(math.radians(25),4,'Z')@o.matrix_world
   o.hide_render=True
 lights();camera(0,9,3.8,at=(0,0,.89))
 bpy.ops.mesh.primitive_plane_add(size=100);g=bpy.context.object
 m=bpy.data.materials.new('sand');m.diffuse_color=(.39,.362,.324,1);g.data.materials.append(m)
 render(rec/'pair.png',1800,1070,20)

