import sys,json,re,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'公共组件与材质'))
from resident import *
tag,job=sys.argv[sys.argv.index('--')+1:];assert re.fullmatch('[A-Za-z0-9_-]+',tag)
src,out,img,log=[root/x/tag for x in ['生产源','候选交付','预览场景','批次记录']];base='HUMAN_BASE_01'
def studio():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.max_bounces=4;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.resolution_percentage=100;sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.16
    sc.world=bpy.data.worlds.new('Skylight');sc.world.color=(.42,.5,.64)
    for name,loc,size,power,col in [('Window',(-3,-4,5),3.5,520,(1,.847,.675)),('Edge',(2,2,4),2,600,(1,.84,.62)),('Fill',(2,-3,2),3,140,(.8,.93,1))]:
        l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;l.color=col;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
def cam(yaw=0,el=0,width=2.04,target=(0,0,.9),name='Studio'):
    c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=width;c.sensor_fit='HORIZONTAL';o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);a=radians(yaw);e=radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));o.location=V(target)+d*12;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.camera=o;return o
def snap(p,x=1024,y=1024):
    sc.render.resolution_x=x;sc.render.resolution_y=y;sc.render.filepath=str(p)+'.png';bpy.ops.render.render(write_still=True)
def save(p):
    assert not p.exists()
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='VERTEX';v.region_3d.view_perspective='CAMERA';v.camera=sc.camera;v.region_3d.view_location=(0,0,.9);v.region_3d.view_distance=3
    bpy.ops.wm.save_as_mainfile(filepath=str(p))
def bbox(objs):
    pts=[o.matrix_world@v.co for o in objs for v in o.data.vertices];lo=list(map(min,zip(*pts)));hi=list(map(max,zip(*pts)));return dict(min=lo,max=hi,size=list(V(hi)-V(lo)))
def geometry(obs):
    stats=bbox(obs);stats.update(tris=0,degenerate=0,badNormals=0,materials=sorted(set(m.name for o in obs for m in o.data.materials)))
    for o in obs:
        me=o.data;me.calc_loop_triangles();stats['tris']+=len(me.loop_triangles);stats['degenerate']+=sum(t.area<1e-12 for t in me.loop_triangles);stats['badNormals']+=sum(abs(n.vector.length-1)>1e-4 for n in me.corner_normals)
    return stats
def load():
    bpy.ops.import_scene.gltf(filepath=str(out/(base+'.glb')));return [o for o in sc.objects if o.type=='MESH' and o.name.startswith(base)]
if job=='draft':
    studio();palette();make('B');cam(18,4,.47,(0,-.04,1.623));snap(root/'批次记录'/(tag+'_face'),700,700);cam(0);snap(root/'批次记录'/(tag+'_front'),850,850);cam(90);snap(root/'批次记录'/(tag+'_side'),850,850)
if job=='build':
    assert not any(p.exists() for p in (src,out,img,log))
    for p in (src,out,img,log):p.mkdir()
    report={}
    for k in 'ACB':
        studio();palette();vis,ref,loc=make(k);sc['status']='H-'+k+' | candidate only';sc['face']='-Y';bpy.context.view_layer.update();obs=list(vis.objects);data=report[k]=geometry(obs);data['anchors']={o.name:list(o.location) for o in loc.objects};data['pieces']={o.name:bbox([o]) for o in obs};data['headCount']=1.8/(1.8-data['pieces']['10 | Head · jaw & nose']['min'][2]);print(k,data['size'],data['headCount'],data['tris'],data['degenerate'],data['badNormals'],flush=True)
        for o in obs:
            bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges);bm.free()
        cam(25,6);sc.render.resolution_x=sc.render.resolution_y=1024;save(src/(base+'_H-'+k+'.blend'))
        if k=='B':
            bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=obs[0]
            for o in obs:o.select_set(True)
            bpy.ops.object.join();ob=bpy.context.object;ob.name=base;ob.data.name='H-B | assembled';ob['status']='H-B candidate · no rig';ob['facing']='+Z glTF';ob['origin']='between soles'
            bpy.ops.export_scene.gltf(filepath=str(out/(base+'.glb')),export_format='GLB',export_yup=True,export_animations=False,use_selection=True,export_extras=True,export_vertex_color='ACTIVE')
    (log/'cut.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
if job=='sheets':
    for k in 'BAC':
        bpy.ops.wm.open_mainfile(filepath=str(src/(base+'_H-'+k+'.blend')));sc=bpy.context.scene
        for name,yaw,el in [('front',0,0),('side',90,0),('high',24,48)]+([('back',180,0),('quarter',37,6)] if k=='B' else []):
            cam(yaw,el,1.55 if name=='high' else 1.47,(0,0,.86 if name=='high' else .9));snap(log/(k+'_'+name),750,800 if name=='high' else 1020)
        if k=='B':
            sc.cycles.samples=16;cam(21,4,.474,(0,-.035,1.612));snap(img/'05_Head',1120,1120);cam(-17,10,1.48,(0,0,1.085));snap(img/'06_Linen',1600,1000)
if job=='read':
    studio();obs=load();bpy.context.view_layer.update();data=geometry(obs);ref=json.loads((log/'cut.json').read_text(encoding='utf8'))['B'];data['maxBoundError']=max(abs(a-b) for key in ['min','max'] for a,b in zip(data[key],ref[key]));raw=(out/(base+'.glb')).read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);pr=g['meshes'][0]['primitives'];data.update(primitives=len(pr),textures=len(g.get('textures',[])),embedded=all('uri' not in b for b in g['buffers']),colors=all('COLOR_0' in x['attributes'] for x in pr),origin=list(obs[0].location),skins=len(g.get('skins',[])),bytes=len(raw));print(data,flush=True);(log/'readback.json').write_text(json.dumps(data,indent=2));assert data['colors'] and data['embedded'] and data['maxBoundError']<1e-5 and not data['badNormals'] and not data['degenerate'] and data['tris']==ref['tris']
    cam(28,7,2.02);sc.render.resolution_x=sc.render.resolution_y=1024;save(src/'Readback.blend');sc.cycles.samples=14;snap(out/base);cam(-36,13,1.61);snap(img/'10_Readback',1050,1280)
if job=='bay':
    for env in ['F00C']:
        bpy.ops.wm.open_mainfile(filepath=str(root/'生产源'/env/'River.blend'));sc=bpy.context.scene;crew=bpy.data.collections['05 | Travellers + span'];guides=sorted([o for o in crew.objects if o.name.startswith('Guide.')],key=lambda x:x.name);assert len(guides)==5
        ob,=load();crew.objects.link(ob) if crew not in ob.users_collection else None
        for c in list(ob.users_collection):
            if c!=crew:c.objects.unlink(ob)
        anchors=[]
        for j,guide in enumerate(guides):
            guy=ob if not j else ob.copy()
            if j:crew.objects.link(guy)
            guy.rotation_mode='XYZ';guy.matrix_world=guide.matrix_world.copy();bpy.context.view_layer.update();assert abs(guy.matrix_world.to_euler().z-guide.matrix_world.to_euler().z)<1e-5;guide.hide_render=guide.hide_viewport=True;anchors.append([*guy.location,guy.matrix_world.to_euler().z]);guy.name='Settler %02d'%(j+1)
            if j:
                for slot in guy.material_slots:
                    name=slot.name
                    if not name.startswith(('02 ','03 ')):continue
                    m=slot.material.copy();slot.link='OBJECT';slot.material=m;vc=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'];color=vc.links[0].from_socket;mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=([(1.48,1.27,1.1,1),(.47,.57,.59,1),(1.6,1.8,1.4,1),(.78,.7,.66,1)] if name.startswith('02 ') else [(.62,.72,.78,1),(.96,.85,.7,1),(.72,.83,.71,1),(.87,.71,.62,1)])[j-1];m.node_tree.links.new(color,mix.inputs[1]);m.node_tree.links.new(mix.outputs[0],vc)
        (log/(env+'.json')).write_text(json.dumps(anchors,indent=2));sc.cycles.samples=6;cam(6,39,16.8,(-1.04,.32,.91),'Arrival');save(src/(env+'_Five.blend'));snap(img/'07_Five',1920,1080)
        if env=='F00C':
            for width in [40,64,80]:sc.camera=bpy.data.objects['Bay_48_'+str(width)];snap(img/('08_'+str(width)),1600,900)
            # temporary metric frame at the west abutment; not saved in River
            q=Pattern();q.fn=lambda p:V(p)*1000
            for a,b in [((-8,-2,.022),(-4,-2,.022)),((-4,-2,.022),(-4,2,.022)),((-4,2,.022),(-8,2,.022)),((-8,2,.022),(-8,-2,.022))]:q.cord([a,b],.023,'01 Skin','fff4bc',6,(0,0,1))
            x=q.finish('4m frame',crew);m=bpy.data.materials.new('Ruler');m.diffuse_color=(1,.88,.5,1);x.data.materials[0]=m;cam(24,40,19.7,(-4,1.65,1.81),'Scale');snap(img/'09_Scale',1920,1200)
