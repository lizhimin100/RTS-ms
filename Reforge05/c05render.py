from c05 import *
import bpy,os
from mathutils import Matrix,Vector
from PIL import Image,ImageFont,ImageDraw,ImageFilter
A=D/'QA'/'AUDIT_03_ENEMY_GARRISON_UNITS_AND_ICONS.png'
def start():
 global sc
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
 sc.frame_start=0;sc.frame_end=60;sc.render.fps=30;sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.samples=7;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.file_format='PNG';sc.render.resolution_percentage=100
 sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True;b=sc.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.68,.78,1,1);b.inputs[1].default_value=.74;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 for p,w,c in [((4,5,7),3.6,(1,.84,.65)),((-4,3,3),1.42,(.65,.81,1)),((-1,-3,4),3.3,(1,.84,.59))]:
  bpy.ops.object.light_add(type='SUN',location=p);o=bpy.context.object;o.rotation_euler=Vector(p).to_track_quat('Z','Y').to_euler();o.data.energy=w;o.data.angle=.33;o.data.color=c
 bpy.ops.object.camera_add();sc.camera=bpy.context.object;sc.camera.data.type='ORTHO'
def bring(p):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p.resolve()),bone_heuristic='BLENDER');objects=list(set(bpy.data.objects)-old);arm=next(o for o in objects if o.type=='ARMATURE');mesh=next(o for o in objects if o.type=='MESH' and o.vertex_groups)
 arm.animation_data.use_nla=False;arm.animation_data.action=None
 for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 sc.frame_set(0);bpy.context.view_layer.update();return arm,mesh
def points(m):
 ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.zeros(3*len(ev.data.vertices),'f');ev.data.vertices.foreach_get('co',a);W=np.array(ev.matrix_world);return a.reshape(-1,3)@W[:3,:3].T+W[:3,3]
def view(yaw,elev):
 q=Vector((sin(rad(yaw))*cos(rad(elev)),cos(rad(yaw))*cos(rad(elev)),sin(rad(elev)))).to_track_quat('Z','Y');sc.camera.rotation_euler=q.to_euler();return np.array(q.to_matrix())
def render(p,w,h):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);return Image.open(p).convert('RGBA')
def hero(i):
 p=path(i);start();arm,m=bring(p);assert set(bpy.data.actions.keys())=={'idle','attack','hurt','death'};assert 'Root' in arm.pose.bones
 if i<2:assert 'Muzzle' in arm.pose.bones
 for action in bpy.data.actions:
  action.use_fake_user=True;arm.animation_data.action=None
  for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
  arm.animation_data.action=action;lo=[];P=None;delta=0
  for f in range(round(action.frame_range[-1])+1):
   sc.frame_set(f);Q=points(m);assert np.isfinite(Q).all();lo.append(Q[:,2].min());P=Q if P is None else P;delta=max(delta,np.abs(Q-P).max())
  print(names[i],action.name,len(lo),round(min(lo),5),round(delta,5),flush=True);assert delta>.002
  if i>=2:assert min(lo)>-.0001
  if action.name!='death':assert np.abs(P-Q).max()<.0001
 arm.animation_data.action=None
 for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
 arm.animation_data.action=bpy.data.actions['idle'];sc.frame_set(0);V=view(24 if i<2 else 11,26 if i<2 else 19);coords=points(m)@V;sc.camera.data.ortho_scale=np.ptp(coords,axis=0)[:2].max()*1.11;sc.camera.location=V@((coords.min(0)+coords.max(0))*.5+[0,0,14]);bpy.context.view_layer.objects.active=arm;arm.select_set(True);sc.render.resolution_x=sc.render.resolution_y=768;sc.render.filepath='//'+names[i]+'.png'
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str(p.with_suffix('.blend').resolve()),compress=True);im=render(p.with_suffix('.png'),704,704);print('image',im.getbbox(),flush=True);im=im.crop(im.getbbox())
 for n,marg,t in [(512,.922,p.with_suffix('.png')),(256,.935,p.with_name(p.stem+'_图标.png'))]:
  dst=Image.new('RGBA',(n,n));pic=im.resize(tuple(round(x*n*marg/max(im.size)) for x in im.size),Image.Resampling.LANCZOS);dst.alpha_composite(pic,((n-pic.width)//2,(n-pic.height)//2));dst.save(t)
def qa():
 start();V=view(26,45);right=V[:,0];W=2240;H=820;scale=101;sc.camera.data.ortho_scale=W/scale;sc.camera.location=V@[0,2.33,33]
 def add(p,x,h=None):
  arm,m=bring(p);q=points(m);s=1. if h is None else h/np.ptp(q,axis=0)[2];arm.scale=[s]*3;arm.location=right*((x-W/2)/scale)-np.array([0,0,(0 if p in [path(0),path(1)] else q[:,2].min())*s])
 add(path(0),292);add(path(1),862);add(next((base/'联盟').glob('*步兵/*.glb')),1216,1.75)
 for i in range(2,5):
  x=1453+(i-2)*298;add(parent(i),x-52);add(path(i),x+52)
 bpy.ops.mesh.primitive_plane_add(size=250);g=bpy.context.object;bpy.context.view_layer.update();M=bpy.data.materials.new('Slate');M.use_nodes=True;M.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.046,.039,.032,1);g.data.materials.append(M);sc.cycles.samples=5;ex=render(A,W,H)
 out=Image.new('RGB',(2320,1660),'#16120F');dr=ImageDraw.Draw(out);fg='#F4E9D5';gold='#E6B970';muted='#B6A898';font=os.path.join(os.environ['WINDIR'],'Fonts','msyh.ttc')
 def txt(x,y,s,n,col=fg,anchor='lm'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=col,anchor=anchor)
 def line(y):dr.line((44,y,2275,y),fill='#635040',width=2)
 txt(49,62,'03    /    敌方固守单位与微型史莱姆',45);txt(2270,62,'REFORGE   05      •      45° 正交     /     同比例     /     1.75 m 步兵',26,gold,'rm');out.paste(ex,(40,124),ex)
 for x,s in [(292,'野蛮石塔   5.95 m'),(862,'黑铁之塔   6.56 m'),(1216,'步兵'),(1453,'岩石 · 小型 / 微型'),(1751,'树叶 · 小型 / 微型'),(2049,'水 · 小型 / 微型')]:txt(40+x,987,s,25,fg,'mm')
 txt(2270,1030,'高度自地平面起计    /    双塔另埋深 0.20 m',19,muted,'rm');line(1064);txt(52,1110,'模型实渲    /    256 px 原图 + 64 px 缩略图',29,gold);txt(2270,1110,'idle    •    attack    •    hurt    •    death',25,muted,'rm')
 for i,n in enumerate(names):
  x=270+445*i;pic=Image.open(path(i).with_name(n+'_图标.png')).convert('RGBA');out.paste(pic,(x-128,1160),pic);small=pic.resize((64,64),Image.Resampling.LANCZOS);out.paste(small,(x-32,1461),small);txt(x,1578,n,28,fg,'mm')
 out.save(A)
if __name__=='__main__':
 for i in range(5):
  if not sys.argv[1:] or str(i) in sys.argv:hero(i)
 if not sys.argv[1:] or 'qa' in sys.argv:qa()
