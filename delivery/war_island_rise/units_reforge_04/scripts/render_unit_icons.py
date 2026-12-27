from stage import *
import stage as st
from forms import lin
from portable import portable
studio=Path('src/IconStudio_Reforge.blend')
Q=Path('qa_renders')

def setup():
 if not studio.exists():
  reset();sc=st.sc;sc.render.filepath='//';sc.cycles.samples=16
  sc.cycles.max_bounces=4
  sc.view_settings.exposure=.14
  sc.camera.data.sensor_width=36
  sc.render.resolution_x=sc.render.resolution_y=512
  sc.camera.data.ortho_scale=2.1
  sc.camera.location=(4,10,3.56);sc.camera.rotation_euler=Vector((4,10,2.66)).to_track_quat('Z','Y').to_euler()
  bpy.ops.wm.save_as_mainfile(filepath=str(studio.resolve()),compress=True,relative_remap=False)
  portable(studio)
 bpy.ops.wm.open_mainfile(filepath=str(studio.resolve()));sc=st.sc=bpy.context.scene
 pref=bpy.context.preferences.addons['cycles'].preferences
 try:
  pref.compute_device_type='OPTIX';pref.get_devices()
  for d in pref.devices:d.use=d.type=='OPTIX'
  if any(d.use for d in pref.devices):sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True
 except TypeError:pass
 return sc
def load(u):
 v=roster[u];r=bring(Path(v['path']))
 pose(r,'idle',0)
 for m in r[1][0].data.materials:
  if v['side']=='enemies' and m.name in ('team','team_trim'):
   slot=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
   for link in list(slot.links):m.node_tree.links.remove(link)
   slot.default_value=lin('BB342C' if m.name=='team' else '16120F')
 return r
def camera(u,portrait):
 if not portrait and u in ['archer','spearman']:return -26,12,0
 if not portrait:return (*dict(knight=(-56,14),gnoll_shaman=(-12,12),gnoll=(16,12),gnoll_scout=(8,13)).get(u,(22,14)),0)
 right=u in ('spearman','militia','gnoll_sentinel','gnoll_shaman','slime_small_leaf','slime_medium_water','slime_medium_rock','slime_large_leaf')
 sign=1 if right else -1
 return (22*sign,6,82) if u.startswith('slime') else ((30.1 if u.startswith('gnoll') else 35)*sign,1,85)
def shoot(u,r,portrait):
 sc=st.sc;cam=sc.camera;c=cam.data
 az,el,lens=camera(u,portrait);a,e=map(radians,(az,el));v=Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
 rot=v.to_track_quat('Z','Y');cam.rotation_euler=rot.to_euler()
 o=r[1][0];o.hide_render=False
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 pts=np.array([q.co[:] for q in m.vertices]);ids=np.array([o.vertex_groups[q.groups[0].group].name for q in m.vertices])
 R=np.array(rot.to_matrix());c.shift_x=c.shift_y=0
 if not lens:
  c.type='ORTHO';z=pts@R
  c.ortho_scale=max(2.05 if u in ("archer","spearman") else 0,max(np.ptp(z[:,:2],0))*1.06);cam.location=Vector(R@((z.min(0)+z.max(0))/2))+v*12
 else:
  gel=lens==82;c.type='PERSP';c.lens=lens
  if gel:
   base=pts[ids=='gel'];H=base[:,2].max();d=np.ptp(base[:,1]);target=np.array([0,.30*d,.62*H])
   head=pts[pts[:,2]>=.22*H]
   fill,top=.99,.032
  else:
   head=pts[np.isin(ids,['skull','jaw','head','r_helm'])]
   target=(head.max(0)+head.min(0))*.5
   fill,top=(.8,.022) if u in ['gnoll_shaman','gnoll_chief'] else (.708,.036)
  z=(head-target)@R
  lo=z[:,2].max()+.001;hi=25.
  for j in range(32):
   dist=(lo+hi)/2;p=z[:,:2]*lens/36/(dist-z[:,2:3])
   w,h=np.ptp(p,0)
   if h>fill or w>( .975 if gel else .86):lo=dist
   else:hi=dist
  cam.location=Vector(target)+float(dist)*v
  c.shift_y=p[:,1].max()-.5+top
  c.shift_x=(p[:,0].min()+p[:,0].max())/2+(0 if gel else np.sign(az)*min(.06,max(0,.45-w/2)))
 out=Path(roster[u]['icon']);out.parent.mkdir(exist_ok=True,parents=True)
 sc.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
 if portrait:
  from PIL import ImageFilter,ImageEnhance
  im=Image.open(out).convert('RGBA')
  rim=Image.new('RGBA',im.size,(28,20,16,0))
  rim.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(7)))
  im=ImageEnhance.Color(im).enhance(1.19)
  im=ImageEnhance.Contrast(im).enhance(1.13)
  rim.alpha_composite(im)
  rim.resize((256,256),Image.Resampling.LANCZOS).save(out)
def run(u):
 setup();r=load(u);shoot(u,r,True)
if __name__=='__main__':
 for u in roster:
  if 'all' in args or u in args:
   run(u)
