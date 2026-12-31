"""Re-read exported GLBs from project root: .forge/Scripts/python -Xutf8 -B Reforge04R/B/studio.py [unit_id ...]"""
from meshio04 import *
import bpy,sys,os
from math import radians,sin,cos
from mathutils import Vector,Matrix
from PIL import Image,ImageFilter,ImageEnhance
for folder in ['blend','close','measure']:(work/folder).mkdir(exist_ok=True)
def setup(path):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=6;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.render.fps=30;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.render.filepath='//';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.14
 sc.world=bpy.data.worlds.new('Cold sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.74,1,1);bg.inputs[1].default_value=.65
 for pos,power,col in [((4,6,6),3.3,(1,.86,.716)),((-4,3,3),1.65,(.65,.81,1)),((-1,-3,4),3,(1,.84,.59))]:
  bpy.ops.object.light_add(type='SUN',location=pos);o=bpy.context.object;o.rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler();o.data.energy=power;o.data.angle=.35;o.data.color=col
 bpy.ops.object.camera_add(location=(0,15,0));sc.camera=bpy.context.object;sc.camera.data.sensor_width=36
 bpy.ops.import_scene.gltf(filepath=str(path.resolve()),bone_heuristic='BLENDER');arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');mesh=next(o for o in sc.objects if o.type=='MESH' and len(o.vertex_groups));arm.animation_data.use_nla=False;arm.animation_data.action=None
 for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 arm.animation_data.action=next(a for a in bpy.data.actions if a.name=='idle' or a.name.startswith('idle_') and not a.name[5].islower());sc.frame_set(0);bpy.context.view_layer.update();return sc,mesh

def shoot(sc,o,u,out,close):
 cam=sc.camera;c=cam.data;az=(1 if u in ('militia','spearman') else -1)*({'spearman':27,'archer':22}.get(u,10) if close else 35);a,e=map(radians,(az,1));v=Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)));rot=v.to_track_quat('Z','Y');cam.rotation_euler=rot.to_euler();R=np.array(rot.to_matrix())
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;pts=np.array([q.co[:] for q in m.vertices]);ids=np.array([o.vertex_groups[q.groups[0].group].name for q in m.vertices]);head=pts[np.isin(ids,['skull','jaw','head','r_helm'])];target=(head.max(0)+head.min(0))*.5;fill,top=(.925,.037) if close else (.708,.036);z=(head-target)@R;lo=z[:,2].max()+.001;hi=25.;c.type='PERSP';c.lens=85
 for j in range(32):
  dist=(lo+hi)/2;p=z[:,:2]*85/36/(dist-z[:,2:3]);w,h=np.ptp(p,0)
  if h>fill or w>(.954 if close else .86):lo=dist
  else:hi=dist
 cam.location=Vector(target)+float(dist)*v;c.shift_y=p[:,1].max()-.5+top;c.shift_x=(p[:,0].min()+p[:,0].max())/2+(0 if close else np.sign(az)*min(.06,max(0,.45-w/2)))
 sc.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True);sc.render.filepath='//';im=Image.open(out).convert('RGBA');im=ImageEnhance.Color(im).enhance(1.14);im=ImageEnhance.Contrast(im).enhance(1.09)
 if not close:
  rim=Image.new('RGBA',im.size,(28,20,16,0));rim.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(7)));rim.alpha_composite(im);im=rim.resize((256,256),Image.Resampling.LANCZOS)
 im.save(out);return dict(width=float(w),height=float(h),az=az,alpha=im.getchannel('A').getextrema())
for name,path in units.items():
 gl=Asset(path);u=gl.unit
 if sys.argv[1:] and u not in sys.argv[1:]:continue
 out=dst/path.relative_to(src);sc,o=setup(out);icon=out.with_name(out.stem+'_图标.png');stats={'id':u,'path':out.as_posix(),'icon':icon.as_posix(),'bones':len(gl.bones),'animations':[a['name'] for a in gl.j['animations']],'tris':len(o.data.polygons),'materials':[m.name for m in o.data.materials]};stats['icon_camera']=shoot(sc,o,u,icon,False)
 bpy.context.preferences.filepaths.save_version=0
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str((work/'blend'/(u+'.blend')).resolve()),relative_remap=False,compress=True)
 stats['face_camera']=shoot(sc,o,u,work/'close'/(u+'.png'),True);(work/'measure'/(u+'.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8');print(name,flush=True)
