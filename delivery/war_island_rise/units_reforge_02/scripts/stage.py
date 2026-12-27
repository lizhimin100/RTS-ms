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
 sc.render.fps=30;sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True;sc.cycles.max_bounces=2
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):sc.cycles.device='GPU'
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
def snap(r):
 dg=bpy.context.evaluated_depsgraph_get()
 return [(bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg),o.matrix_world.copy()) for o in r[1]]
def stage(mes,x,y,ang=25,pitch=12,scale=None,fit=.87,shift=(0,0),center=None):
 R=Matrix.Rotation(radians(-pitch),4,'X')@Matrix.Rotation(radians(ang),4,'Z')
 pts=[]
 for m,M in mes:
  v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);A=np.asarray(R@M);pts.append(v.reshape(-1,3)@A[:3,:3].T+A[:3,3])
 pts=np.concatenate(pts);lo=pts.min(0);hi=pts.max(0);c=(lo+hi)/2 if center is None else R@Vector(center)
 s=scale or fit/max((hi-lo)[[0,2]])
 tr=Matrix.Translation((-x+shift[0],0,-y+shift[1]))@Matrix.Scale(s,4)@Matrix.Translation(-Vector(c))@R
 os=[]
 for m,M in mes:
  o=bpy.data.objects.new('Study',m);sc.collection.objects.link(o);o.matrix_world=tr@M;os.append(o)
 return os
def render(cols,rows,px,samples=4,save=None):
 sc.camera.location=(-(cols-1)*.5,20,-(rows-1)*.5);sc.camera.data.ortho_scale=max(cols,rows)
 sc.render.resolution_x=cols*px;sc.render.resolution_y=rows*px;sc.render.resolution_percentage=100;sc.cycles.samples=samples
 p=Path(save or 'audit/_tile%d.png'%os.getpid());sc.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
 im=Image.open(p).convert('RGBA')
 if not save:p.unlink()
 return im
def font(size):return ImageFont.truetype('arialbd.ttf',size)
def board(im,cols,rows,labels,px):
 bg=Image.new('RGB',im.size,'#232328');draw=ImageDraw.Draw(bg)
 for i,label in enumerate(labels):
  x=i%cols*px;y=i//cols*px
  draw.rectangle((x+1,y+1,x+px-2,y+px-2),fill='#383a40' if i%2 else '#34363c')
  draw.text((x+5,y+3),label,fill='#f6d999',font=font(max(11,int(px*.058))))
 bg.paste(im,mask=im.getchannel('A'));return bg
def remove(objs):
 for o in objs:
  m=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if not m.users:bpy.data.meshes.remove(m)
if __name__=='__main__':
 for i in range(0,len(roster),7):
  reset();labels=[]
  for y,(u,v) in enumerate(list(roster.items())[i:i+7]):
   r=bring(v['path']);print(u,[a.name for a in r[2]],flush=True)
   for x,(a,t) in enumerate([('idle',0),('walk',.26),('attack',.24),('attack',.48),('attack',.68),('death',1)]):
    if a=='attack' and u=='crossbowman':a='shoot'
    A=next((k for k in r[2] if k.name.split('_')[0].split('.')[0]==a),None)
    f=round(A.frame_range[0]+t*(A.frame_range[1]-A.frame_range[0])) if A else 0
    if A:r[0].animation_data.action=A
    sc.frame_set(f);stage(snap(r),x,y,[15,80,25,80,30,55][x],14,fit=.79,shift=(0,-.04))
    labels.append(u if not x else a+' '+str(f))
  board(render(6,7,180,3),6,7,labels,180).save('audit/legacy_%d.jpg'%i,quality=92)
