from pathlib import Path
import bpy as b, numpy as np, sys,json,math
from mathutils import Vector
from PIL import Image
root=Path(__file__).resolve().parents[1]
batch=sys.argv[1];assert batch.isidentifier()
src,out,view=[root/p/batch for p in ('生产源','候选交付','预览场景')]
for p in (src,out,view):p.mkdir(exist_ok=False)
def load():
 b.ops.wm.open_mainfile(filepath=str(root/'生产源/R01A/Crossing.blend'),use_scripts=False)
 return b.context.scene
s=load();m=s.objects['Oak.001'].data.copy();m.name='Leeward'
leaf={i for f in m.polygons if f.material_index==1 for i in f.vertices}
for v,c in zip(m.vertices,m.color_attributes['Tint'].data):
 x,y,z=v.co;t=min(1,max(0,(z-.35)/5.8));u=min(1,max(0,z/2))
 v.co=(x*(1+.105*u)+.84*t*t+.09*u*math.sin(2*z),y*(1-.12*u)+.19*t,z-.25*t+.13*x*u+.055*y*u)
 if v.index in leaf:
  a=np.array(c.color[:3]);k=max(0,1-a[1]/.42);c.color=(*np.clip(a*[.96,1,.98]+k*np.array([.025,.057,.032])+t*t*np.array([.035,.017,0]),0,1),1)
m.update();o=b.data.objects.new('LeeOak',m);s.collection.objects.link(o)
b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
file=out/'LeeOak.glb';b.ops.export_scene.gltf(filepath=str(file),use_selection=True,export_format='GLB',export_animations=False,export_yup=True,export_vertex_color='ACTIVE')
solo=b.data.scenes.new('LeeOak');solo.collection.objects.link(o);b.data.libraries.write(str(src/'LeeOak.blend'),{solo},fake_user=True)
b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=str(file));o=next(x for x in b.context.scene.objects if x.type=='MESH');m=o.data
q=dict(size=list(o.dimensions),origin=list(o.location),zmin=min(v.co.z for v in m.vertices),tri=len(m.loop_triangles),materials=len(m.materials),colors=len(m.color_attributes),badNormals=sum(not .99<v.normal.length<1.01 for v in m.vertices),degenerate=sum(f.area<1e-10 for f in m.polygons),textures=[(i.name,list(i.size)) for i in b.data.images if i.type=='IMAGE']);print(q,flush=True);assert q['colors'] and q['materials']==2
s=load();b.ops.import_scene.gltf(filepath=str(file));tree=next(x for x in b.context.selected_objects if x.type=='MESH');tree.hide_render=True
im=b.data.images['Bank_Base.png'];pix=np.empty(2048*2048*4,'f');im.pixels.foreach_get(pix);pix=pix.reshape(2048,2048,4)
for name in ('Oak.001','Oak.003','Oak.004'):
 x=s.objects[name];x.data=tree.data;cx,cy,_=x.location
 j,i=round((cx+20)*64),round((cy+16)*64);y,a=np.mgrid[-105:105,-105:105]/(64*x.scale.x);ang=np.arctan2(y,a);d=np.hypot(a,y)*(1+.14*np.sin(5*ang+.4)+.09*np.cos(8*ang));w=(.46*np.exp(-3*d*d)+.14*np.exp(-1.2*d*d))[:,:,None];patch=pix[i-105:i+105,j-105:j+105,:3];patch[:]=patch*(1-w)+w*[.51,.39,.21]
im.pixels.foreach_set(pix.ravel());im.update();im.filepath_raw=str(src/'Roots.png');im.file_format='PNG';im.save();im.pack()
s.frame_set(22);s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
cam=s.camera
def shot(path,target,width,pitch,w=1280,h=720):
 cam.rotation_euler=(math.radians(90-pitch),0,math.radians(24));cam.location=Vector(target)+cam.rotation_euler.to_matrix()@Vector((0,0,51));cam.data.ortho_scale=width;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(path)+'.png';b.ops.render.render(write_still=True)
b.ops.wm.save_as_mainfile(filepath=str(src/'Ford.blend'))
for p in (48,34,62):shot(view/str(p),(-8.08,.67,.8),18.4,p)
shot(view/'Grove',(-9.45,2.7,1.55),16,48,1440,1080)
Image.open(view/'Grove.png').crop((80,0,1440,1080)).save(view/'Grove_Frame.png')
shot(view/'Edge',(-10,4.4,2.7),11.9,23,1200,900)
for x in s.objects:
 if x.type not in ('LIGHT','CAMERA'):x.hide_render=True
tree.hide_render=False;shot(out/'LeeOak',(.5,0,3),8.3,22,1024,1024)
a=Image.open(out/'LeeOak.png');q['alpha']=a.getchannel('A').getbbox();a.resize((128,128),Image.Resampling.LANCZOS).save(view/'Small.png');print(q,flush=True);(src/'check.json').write_text(json.dumps(q,indent=2))
