from pathlib import Path
import sys,struct,json,math,bpy,hashlib
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1];tag=sys.argv[sys.argv.index('--')+1]
src,out,img,log=[root/x/tag for x in ['生产源','候选交付','预览场景','批次记录']]
ref=json.loads((log/'source.json').read_text())['models'];checks={}
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;items={}
for name,r in ref.items():
    p=out/(name+'.glb');raw=p.read_bytes();magic,ver,n,l,k=struct.unpack_from('<4s4I',raw);assert (magic,ver,n,k)==(b'glTF',2,len(raw),0x4E4F534A)
    j=json.loads(raw[20:20+l]);assert not any(j.get(x) for x in ('images','textures','skins','animations')) and not any('uri' in b for b in j['buffers'])
    assert len(j['nodes'])==1 and not any(x in j['nodes'][0] for x in ('matrix','translation','scale','rotation'))
    prim=j['meshes'][0]['primitives'];a=[j['accessors'][c['attributes']['POSITION']] for c in prim];low=[min(t) for t in zip(*(v['min'] for v in a))];high=[max(t) for t in zip(*(v['max'] for v in a))]
    lo=r['min'];hi=r['max'];assert max(abs(x-y) for x,y in zip(low+high,[lo[0],lo[2],-hi[1],hi[0],hi[2],-lo[1]]))<.00001
    assert all('NORMAL' in c['attributes'] for c in prim)
    assert all(m.get('alphaMode','OPAQUE')=='OPAQUE' for m in j['materials'])
    bpy.ops.object.select_all(action='DESELECT');assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(p));o,=bpy.context.selected_objects;items[name]=o;me=o.data
    assert o.location.length<.00001 and len(me.polygons)==r['triangles'] and set(m.name for m in me.materials)==set(r['materials'])
    coords=[tuple(o.matrix_world@v.co) for v in me.vertices];err=max(abs(x-y) for x,y in zip([min(t) for t in zip(*coords)]+[max(t) for t in zip(*coords)],lo+hi));assert err<.00001
    bad=sum(v.area<1e-10 or not .999<v.normal.length<1.001 for v in me.polygons);assert not bad
    # Match geometric edges rather than vertex IDs across flat normal and material seams.
    from collections import Counter
    edges=Counter();volume=0
    for f in me.polygons:
        a,b,c=[coords[i] for i in f.vertices];edges.update([(a,b),(b,c),(c,a)]);volume+=V(a).dot(V(b).cross(V(c)))/6
    unpaired=sum(n-edges[y,x] for (x,y),n in edges.items() if n>edges[y,x]);assert volume>0
    checks[name]=dict(sha256=hashlib.sha256(raw).hexdigest(),bytes=n,glTF_min=low,glTF_max=high,roundtrip_max_error_m=err,triangles=len(me.polygons),materials=len(me.materials),primitives=len(prim),bad_faces=bad,unpaired_directed_edges=unpaired,signed_volume_sum=volume,textures=0,skins=0,animations=0)
    print(name,checks[name],flush=True)
(log/'readback.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.38
w=s.world=bpy.data.worlds.new('Soft sky');w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.69,.8,1,1)
bpy.ops.object.light_add(type='SUN',location=(-7,-8,11));sun=bpy.context.object;sun.data.energy=3.4;sun.data.color=(1,.86,.69);sun.data.angle=.19;sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=s.camera=bpy.context.object;cam.data.type='ORTHO';cam.data.sensor_fit='HORIZONTAL'
def look(el,yaw,point=(0,0,0)):
    e=math.radians(el);a=math.radians(yaw);d=V((math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)));cam.location=V(point)+d*45;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
def draw(p):
    if not p.exists():s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
s.render.resolution_x=s.render.resolution_y=1024
for name,o in items.items():
    for other,m in items.items():m.hide_render=name!=other
    el,yaw={'Guide':(13,23),'Rock':(28,32),'Bridge':(32,37),'Oak':(21,29)}[name];look(el,yaw);M=cam.matrix_world.inverted();v=[M@o.matrix_world@x.co for x in o.data.vertices];ax,ay=[(min(t),max(t)) for t in list(zip(*v))[:2]];cam.data.ortho_scale=1.14*max(ax[1]-ax[0],ay[1]-ay[0]);cam.location+=cam.rotation_euler.to_matrix()@V((sum(ax)/2,sum(ay)/2,0));draw(out/(name+'.png'))
s.render.resolution_x=1600;s.render.resolution_y=900;s.render.film_transparent=False
for name,p in dict(Oak=(-6.1,1,0),Rock=(-3,-.19,0),Guide=(-1.16,-.46,0),Bridge=(4.2,0,0)).items():
    o=items[name];o.hide_render=False;o.location=p
bpy.ops.mesh.primitive_cube_add(location=(0,0,-1.07),scale=(90,90,.08));base=bpy.context.object;m=bpy.data.materials.new('Limestone');m.diffuse_color=(.45,.49,.46,1);base.data.materials.append(m)
for x,u in [(-4.055,4.855),(8.38,.59)]:
    bpy.ops.mesh.primitive_cube_add(location=(x,0,-.495),scale=(u,3,.495));bpy.context.object.data.materials.append(m)
look(21,13,(0,0,1.88));cam.data.ortho_scale=20.1
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
if not (src/'Readback.blend').exists():bpy.ops.wm.save_as_mainfile(filepath=str(src/'Readback.blend'))
draw(img/'08_Readback.png')
