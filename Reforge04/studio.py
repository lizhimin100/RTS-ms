from forge import *
from PIL import Image,ImageDraw
import numpy as np
Q=R/'QA';Q.mkdir(exist_ok=True)
def clear():
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.max_bounces=3;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=7;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.world=b.data.worlds.new('Sky');s.world.color=(.54,.68,.93);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.46
 for v,p,c in [((5,4,8),3.6,(1,.855,.69)),((-4,-5,4),1.75,(.84,.92,1))]:
  b.ops.object.light_add(type='SUN');o=b.context.object;o.rotation_euler=V(v).to_track_quat('Z','Y').to_euler();o.data.energy=p;o.data.color=c;o.data.angle=.15
 b.ops.object.camera_add();s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.clip_end=500;return s
def load(p):
 old=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(p.resolve()));return list(set(b.data.objects)-old)
def shot(p,w,h,az,el,span=None,target=(0,0,0),samples=8):
 s=b.context.scene;cam=s.camera;a,e=map(radians,[az,el]);v=V((sin(a)*cos(e),cos(a)*cos(e),sin(e)));q=v.to_track_quat('Z','Y');cam.rotation_euler=q.to_euler();s.cycles.samples=samples
 if not span:
  pts=np.array([tuple(q.inverted()@(o.matrix_world@u.co)) for o in s.objects if o.type=='MESH' for u in o.data.vertices]);span=max(np.ptp(pts[:,:2],0))/.85;target=q@V((pts.min(0)+pts.max(0))/2)
 cam.data.ortho_scale=span;cam.location=V(target)+v*120;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.filepath=str(p.resolve());b.ops.render.render(write_still=True)
def icons(names):
 for name in names:
  p=A/name/(name+'.glb');clear();load(p);shot(p.with_suffix('.png'),384,384,34,28,samples=12);im=Image.open(p.with_suffix('.png'));im.resize((256,256),Image.Resampling.LANCZOS).save(p.with_suffix('.png'))
def sheet():
 files=sorted(A.glob('*/*.png'),key=lambda p:main.index(p.stem) if p.stem in main else 9);cols=3 if len(files)<=6 else 5;im=Image.new('RGB',(cols*276,342*ceil(len(files)/cols)),'#16120F')
 for i,p in enumerate(files):
  tile=Image.open(p);x=i%cols*276+10;y=i//cols*342;im.paste(tile,(x,y),tile);sm=tile.resize((64,64),Image.Resampling.LANCZOS);im.paste(sm,(x+96,y+256),sm)
 im.save(Q/'AUDIT_BUILDING_ICONS_SHEET.png')
if __name__=='__main__':
 icons(sys.argv[1:] or [p.stem for p in A.glob('*/*.glb') if not p.with_suffix('.png').exists()]);sheet()
