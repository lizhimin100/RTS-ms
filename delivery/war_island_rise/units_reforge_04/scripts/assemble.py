from creatures import *
import creatures as cr
from acting import animate
from mount import horse
def build(u,v,p):
 bpy.ops.wm.read_factory_settings(use_empty=True);env.setup();cr.B={'root':(Vector((0,0,0)),None)};cr.model=env.col('Model')
 arm=bpy.data.armatures.new('DEFORM_RIG');C=bpy.data.objects.new('DEFORM_RIG',arm);env.sc.collection.objects.link(C);forms.D=C
 if u=='knight':horse(cr.model,cr.bone)
 elif u.startswith('gnoll'):gnoll(u)
 elif u=='golem':golem()
 else:slime(u)
 vs=np.array([q.co[:] for o in cr.model.objects for q in o.data.vertices])
 scale=Vector(np.array(v['build_bbox'])[[0,2,1]]/np.ptp(vs,0))
 if u.startswith('gnoll') or u=='golem':scale=Vector((v['build_bbox'][1]/vs[:,2].max(),)*3)
 if u=='knight':scale=Vector((.93,.89,2.82/vs[:,2].max()))
 for ob in cr.model.objects:
  ob.data.transform(Matrix.Diagonal((*scale,1)));ob.data.update()
 bpy.context.view_layer.objects.active=C;C.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for n,(pos,parent) in cr.B.items():
  b=arm.edit_bones.new(n);b.head=pos*scale;b.tail=b.head+Vector((0,0,.16))
  if parent:b.parent=arm.edit_bones[parent]
 bpy.ops.object.mode_set(mode='OBJECT')
 animate(u,v,C,cr.model)
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.region_3d.view_location=(0,0,v['build_bbox'][1]/2);sp.region_3d.view_distance=v['build_bbox'][1]*2.1;sp.region_3d.view_rotation=Euler((1.27,0,2.7)).to_quaternion();sp.shading.color_type='VERTEX';sp.overlay.show_overlays=False
 env.save(p)
