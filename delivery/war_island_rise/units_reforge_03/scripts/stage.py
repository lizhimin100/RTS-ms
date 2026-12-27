from pathlib import Path
import os,sys,bpy,json,math
from mathutils import Vector,Matrix,Euler
import numpy as np
from math import sin,cos,pi,radians
D=Path(__file__).resolve().parents[1];os.chdir(D)
sys.path.append(str(D.parents[2]/'生产工具/lib'))
from PIL import Image,ImageDraw,ImageFont
roster=json.loads(Path('audit/roster.json').read_text('utf8'))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def reset():
 global sc
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 sc.render.fps=30;sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=2
 sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
 sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.74,1,1);bg.inputs[1].default_value=.63
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 for pos,power,col in [((4,4,7),3.3,(1,.86,.68)),((-4,3,3),1.65,(.65,.81,1)),((-1,-3,4),3,(1,.84,.59))]:
  bpy.ops.object.light_add(type='SUN',location=pos);o=bpy.context.object;o.rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler();o.data.energy=power;o.data.angle=.35;o.data.color=col
 bpy.ops.object.camera_add(location=(0,15,0));sc.camera=bpy.context.object;sc.camera.rotation_euler=Vector((0,1,0)).to_track_quat('Z','Y').to_euler();sc.camera.data.type='ORTHO'
def bring(p):
 prev=set(bpy.data.objects);acts=set(bpy.data.actions)
 bpy.ops.import_scene.gltf(filepath=str(Path(p).resolve()),bone_heuristic='BLENDER')
 objs=list(set(bpy.data.objects)-prev)
 arm=next(o for o in objs if o.type=='ARMATURE')
 for o in objs:o.hide_render=True
 if arm.animation_data:arm.animation_data.use_nla=False;arm.animation_data.action=None
 return arm,[o for o in objs if o.type=='MESH' and len(o.vertex_groups)],list(set(bpy.data.actions)-acts)
def pose(r,a,f):
 arm,meshes,acts=r
 if a:
  arm.animation_data.action=None
  for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
  arm.animation_data.action=next(k for k in acts if k.name==a or k.name.startswith(a+'_') and k.name[len(a)+1:][:1] not in 'abcdefghijklmnopqrstuvwxyz' or k.name.startswith(a+'.'))
 sc.frame_set(f);bpy.context.view_layer.update()
