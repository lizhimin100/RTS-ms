import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
from math import radians,sin,cos,pi
def reset():
 global sc
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
 try:
  pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
  for d in pref.devices:d.use=d.type=='OPTIX'
  if any(d.use for d in pref.devices):sc.cycles.device='GPU'
 except:pass
 sc.render.fps=30;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
 sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.68,.88,1)
 sc.world.node_tree.nodes['Background'].inputs[1].default_value=.58
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def point(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(x,y,z,power,size,color):
 bpy.ops.object.light_add(type='AREA',location=(x,y,z));o=bpy.context.object;point(o,(0,0,.83));o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
def lights():
 light(3,3.1,4.7,365,3.3,(1,.846,.681));light(-3,1.3,2.8,185,2.7,(.66,.81,1));light(-1,-2.6,3.3,390,2.4,(1,.867,.724))
def camera(yaw,pitch,w,at=(0,0,.86)):
 a=radians(yaw);b=radians(pitch);bpy.ops.object.camera_add(location=Vector(at)+Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b)))*12)
 o=bpy.context.object;sc.camera=o;point(o,at);o.data.type='ORTHO';o.data.ortho_scale=w;return o
def render(path,w,h,s=8):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100;sc.cycles.samples=s
 sc.render.filepath=str(path.resolve());bpy.ops.render.render(write_still=True)
def imp(file):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(file.resolve()),bone_heuristic='BLENDER')
 objs=[o for o in bpy.data.objects if o not in before]
 return next((o for o in objs if o.type=='ARMATURE'),None),[o for o in objs if o.type=='MESH']
def pose(arm,name=None,f=0):
 ad=arm.animation_data
 if ad:
  ad.use_nla=False
  ad.action=None
 for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
 if name:
  ad.action=next(a for a in bpy.data.actions if a.name.split('_DEFORM')[0]==name or a.name==name)
 sc.frame_set(f);bpy.context.view_layer.update()
if __name__=='__main__':
 reset();arm,meshes=imp(out/'Blocky_Infantry.glb')
 print([a.name for a in bpy.data.actions]);print(arm.name,[o.name for o in meshes])
 pose(arm);lights();camera(26,17,2.18);render(rec/'proof.png',720,720)

