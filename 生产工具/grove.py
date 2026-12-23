from pathlib import Path
import bpy,sys,json,math,re
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'公共组件与材质'))
from woodland import *
tag,mode=sys.argv[sys.argv.index('--')+1:];assert re.fullmatch(r'[a-zA-Z0-9_-]+',tag)
src,out,img,log=[root/x/tag for x in ['生产源','候选交付','预览场景','批次记录']]
def bounds(me):return [list(map(fn,zip(*(v.co[:] for v in me.vertices)))) for fn in [min,max]]
def shoot(o,p):
    assert not p.exists();s.camera=o;s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
def focus(o,p,yaw,angle,w):
    d=radial(math.radians(yaw-90))*cos(math.radians(angle))+Z*sin(math.radians(angle));o.location=V(p)+d*90;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=w;bpy.context.view_layer.update()
if mode=='make':
    assert not (src/'River.blend').exists()
    for p in (out,img,log):p.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(root/'生产源/F00A/River.blend'));s=bpy.context.scene;stats={};lib=list(s.collection.children)[1];lib.hide_viewport=False;lib.hide_render=False;bpy.context.view_layer.update()
    for n in NAMES:
        o=bpy.data.objects[n];old=o.data;me,rec=produce(n,src);objects=[a for a in s.objects if a.data==old]
        for a in objects:
            a.data=me;a['stage']=tag+' / nature candidate';a['seed']=rec['seed'];a['reference']='ground zero / buried toe' if n not in NAMES[:2] else 'trunk base'
        rec.update(instances=len(objects)-1,bounds=bounds(me),tri=sum(len(f.vertices)-2 for f in me.polygons),materials=len(me.materials));stats[n]=rec;print(n,rec,flush=True)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.context.view_layer.update()
        assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_yup=True,export_animations=False,export_extras=True,export_image_format='AUTO')
    assert sum(st['instances'] for st in stats.values())==226
    bpy.ops.object.select_all(action='DESELECT');lib.hide_viewport=True;lib.hide_render=True
    for name,p,yaw,el,w in [('Forest',(-9,2,2.91),12,22,17.2),('Bank',(-8.99,2.46,.98),-14,23,6.85)]:
        o=s.camera.copy();o.data=s.camera.data.copy();o.name=name;list(s.collection.children)[0].objects.link(o);focus(o,p,yaw,el,w)
    s.cycles.transparent_max_bounces=44;s.cycles.samples=9;s.cycles.max_bounces=2;s.cycles.use_denoising=True;s.camera=bpy.data.objects['Bay_48_40'];s.render.filepath='//preview.png'
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.shading.color_type='VERTEX';a.spaces.active.camera=s.camera
    (log/'geometry.json').write_text(json.dumps(stats,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(src/'River.blend'))
elif mode=='render':
    bpy.ops.wm.open_mainfile(filepath=str(src/'River.blend'));s=bpy.context.scene
    for key,n in [('01_Grove','Forest'),('02_River','Bay_48_40'),('03_Stone','Bank')]:shoot(bpy.data.objects[n],img/(key+'.png'))
elif mode=='check':
    import struct,hashlib
    stats=json.loads((log/'geometry.json').read_text());items={}
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    for n in NAMES:
        p=out/(n+'.glb');data=p.read_bytes();hdr=struct.unpack_from('<4s4I',data);assert hdr[:3]==(b'glTF',2,len(data));j=json.loads(data[20:20+hdr[3]]);r=stats[n];lo,hi=r['bounds'];prim=j['meshes'][0]['primitives'];assert len(prim)==r['materials']
        assert all({'POSITION','NORMAL','COLOR_0'}<=set(q['attributes']) for q in prim);assert all('uri' not in q for q in j['buffers']+j.get('images',[]))
        if n in NAMES[:2]:
            mask=j['materials'][1];assert mask['alphaMode']=='MASK' and mask['doubleSided'] and abs(mask['alphaCutoff']-.42)<.001 and j['images'][0]['mimeType']=='image/png'
            assert 'TEXCOORD_0' in prim[1]['attributes'];assert j['accessors'][prim[1]['indices']]['count']==r['sprays']*6
        a=[j['accessors'][q['attributes']['POSITION']] for q in prim];gl=[min(t) for t in zip(*(v['min'] for v in a))]+[max(t) for t in zip(*(v['max'] for v in a))];assert max(abs(x-y) for x,y in zip(gl,[lo[0],lo[2],-hi[1],hi[0],hi[2],-lo[1]]))<1e-5
        bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(p));o,=bpy.context.selected_objects;items[n]=o;me=o.data;assert o.location.length<1e-6 and len(me.polygons)==r['tri'] and len(me.color_attributes)>0 and len(me.materials)==r['materials']
        err=max(abs(x-y) for x,y in zip(sum(bounds(me),[]),lo+hi));assert err<1e-5
        bad=sum(f.area<1e-11 for f in me.polygons);badnorm=sum(not .998<v.vector.length<1.002 for v in me.corner_normals)
        if n in NAMES[:2]:assert me.has_custom_normals and me.uv_layers and any(q.type=='TEX_IMAGE' and q.image.size[0]==256 for q in me.materials[1].node_tree.nodes)
        r.update(error_m=err,bad_faces=bad,bad_normals=badnorm,custom=me.has_custom_normals,embedded_images=len(j.get('images',[])),sha256=hashlib.sha256(data).hexdigest());print(n,err,bad,badnorm,flush=True);assert not bad and not badnorm
    (log/'readback.json').write_text(json.dumps(stats,indent=2))
    s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.transparent_max_bounces=44;s.cycles.max_bounces=2;s.cycles.use_denoising=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.resolution_x=s.render.resolution_y=1024;s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.38
    w=s.world=bpy.data.worlds.new('Dawn');w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.74,.86,1,1)
    bpy.ops.object.light_add(type='SUN',location=(-8,-6,11));sun=bpy.context.object;sun.data.energy=3.7;sun.data.color=(1,.9,.74);sun.data.angle=.17;sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();cam=s.camera=bpy.context.object;cam.data.type='ORTHO';cam.data.sensor_fit='HORIZONTAL'
    for n,o in items.items():
        for other,m in items.items():m.hide_render=n!=other
        focus(cam,O,18,19 if n in NAMES[:2] else 29,10);M=cam.matrix_world.inverted();v=[M@x.co for x in o.data.vertices];x,y=[(min(t),max(t)) for t in list(zip(*v))[:2]];cam.data.ortho_scale=1.115*max(x[1]-x[0],y[1]-y[0]);cam.location+=cam.rotation_euler.to_matrix()@V((sum(x)/2,sum(y)/2,0));shoot(cam,out/(n+'.png'))
    s.render.resolution_x=1600;s.render.resolution_y=900;s.render.film_transparent=False
    for n,pos in dict(Oak=(-4.4,.45,0),Fir=(-.37,1,0),Rock=(-1.6,-1.8,0),Spire=(2.23,-.5,0),Shelf=(4.93,-1.4,0)).items():items[n].location=pos;items[n].hide_render=False
    bpy.ops.mesh.primitive_plane_add(size=180);m=bpy.data.materials.new('Sage');m.diffuse_color=(.34,.39,.27,1);bpy.context.object.data.materials.append(m)
    focus(cam,(-.3,0,2.87),6,18,15.8);s.camera=cam
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='VERTEX'
    assert not (src/'Readback.blend').exists();bpy.ops.wm.save_as_mainfile(filepath=str(src/'Readback.blend'));shoot(cam,img/'04_Readback.png')
