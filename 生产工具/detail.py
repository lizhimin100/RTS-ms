import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1];tag=sys.argv[sys.argv.index('--')+1];src=root/'生产源'/tag;img=root/'预览场景'/tag
bpy.ops.wm.open_mainfile(filepath=str(src/'River.blend'));s=bpy.context.scene
# Extra framing without moving vegetation or altering master.
def angle(name,target,yaw,pitch,w):
    o=s.camera.copy();o.data=s.camera.data.copy();o.name=name;s.collection.objects.link(o);o.data.ortho_scale=w
    a=math.radians(yaw);e=math.radians(pitch);d=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));o.location=V(target)+100*d;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();return o
shots=[angle('07b_Span',(0,0,.67),-13,31,13.9),angle('06b_Grove',(-9,2,2.91),12,22,17.2)]
def save(name):
    p=src/(name+'.blend');assert not p.exists()
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.camera=s.camera
    bpy.ops.wm.save_as_mainfile(filepath=str(p))
def draw(o):
    s.camera=o;s.render.filepath=str(img/(o.name+'.png'));bpy.ops.render.render(write_still=True)
s.camera=shots[0];save('Details')
for o in shots:draw(o)
# One identical tree/rock group, full size and 1:4 collection. Keep the person full size.
for c in s.collection.children:
    if not c.name.startswith('00'):c.hide_render=c.hide_viewport=True
c=bpy.data.collections.new('Display | 1.0 vs 0.25');s.collection.children.link(c)
def add(n,p,k):
    o=bpy.data.objects[n].copy();c.objects.link(o);o.location=p;o.scale=(k,)*3;return o
for x,k in [(-3,1),(3,.25)]:
    for n,a,b,u in [('Oak',0,.35,1),('Rock',1.15,-1.06,.65),('Shelf',-1.23,-.83,.47)]:add(n,(x+a*k,b*k,0),u*k)
for x in [.28,4.76]:add('Guide',(x,0,0),1)
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(bpy.data.materials['WI_699743']);s.camera=angle('10_Mini',(0,0,2.67),9,23,14.6);save('Mini');draw(s.camera)
