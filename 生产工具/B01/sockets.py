import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
def install(sc,rig,ctrl,col):
 for n,b in {'SOCKET_HEAD':'head','SOCKET_SHOULDER.L':'shoulder_L','SOCKET_SHOULDER.R':'shoulder_R','SOCKET_TORSO':'chest','SOCKET_HAND_R':'weapon_R','SOCKET_HAND_L':'weapon_L','SOCKET_PELVIS':'hips'}.items():
  obj=bpy.data.objects.new(n,None);col.objects.link(obj)
  obj.empty_display_type='PLAIN_AXES';obj.empty_display_size=.064
  con=obj.constraints.new('COPY_TRANSFORMS');con.target=rig;con.subtarget=b
  if n.startswith('SOCKET_SHOULDER') and hasattr(con,'head_tail'):con.head_tail=1.0
  obj.hide_render=True
 for n in ('Shared_PBR_Mats','12_Actions'):
  c=bpy.data.collections[n];ref=bpy.data.objects.new('Index • '+n,None);c.objects.link(ref)
  ref.empty_display_size=.03;ref.hide_render=True
  for k in c.keys():ref[k]=c[k]
 sc['Contract']='B01 | 30 fps | +Y Blender front to -Z GLB | 1 m'
 bpy.context.view_layer.objects.active=ctrl;ctrl.select_set(True)
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(master.resolve()))
 assert 'SOCKET_HEAD' not in bpy.data.objects
 install(bpy.context.scene,bpy.data.objects['DEFORM_RIG'],bpy.data.objects['CONTROL_RIG'],bpy.data.collections['ControlRig'])
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(master.resolve()))
