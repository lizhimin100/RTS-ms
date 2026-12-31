"""Run at project root with .forge/Scripts/python -Xutf8 -B Reforge05/d05.py [--replace] [--audit].
Use --replace only on unedited layouts. Cameras, readback props and armies never enter terrain GLB.
"""
from pathlib import Path
import bpy as b,sys,math,random,json,os,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,tau
from d05soil import terrain
from PIL import Image,ImageDraw,ImageFont
work=Path('Reforge05');library=Path('PropLibrary/prop_library_catalog.json');catalog={i['master_id']:i for i in json.loads(library.read_text(encoding='utf8'))}

def clear():
    b.ops.wm.read_factory_settings(use_empty=True);b.context.preferences.filepaths.save_version=0

def load(path):
    before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(path.resolve()),import_pack_images=True);return list(set(b.data.objects)-before)

def studio():
    s=b.context.scene;s.unit_settings.system='METRIC';s.world=b.data.worlds.new('Daylight');s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.59,.74,1,1);bg.inputs[1].default_value=.79
    light=b.data.lights.new('Afternoon','SUN');light.energy=2.98;light.angle=.18;light.color=(1,.891,.72);sun=b.data.objects.new('Sun',light);s.collection.objects.link(sun);sun.rotation_euler=Vector((-.73,-.46,1)).to_track_quat('Z','Y').to_euler();sun.location=(0,0,38)
    cam=b.data.cameras.new('Ortho 45');o=b.data.objects.new('South 45',cam);s.collection.objects.link(o);cam.type='ORTHO';cam.clip_end=220;cam.ortho_scale=69;o.rotation_euler=(pi/4,0,0);o.location=(0,-71.8,77);s.camera=o
    s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.max_bounces=2;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=5
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.31;s.render.resolution_x=1680;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.filepath='//'
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='TEXTURE'
    return s

def garden(canyon,ground):
    rng=random.Random(15213+int(canyon));u=rng.uniform;pick=rng.choice;result=[]
    def at(x,y):return ground.ray_cast(Vector((x,y,50)),Vector((0,0,-1)))[0].z
    def put(k,x,y,a=None,j=None,s=None,lower=0):
        key=f'{k}_{j or rng.randint(1,3):02}';item=catalog[key];a=(u(0,tau) if a is None else a)%tau;s=round(u(.86,1.108) if s is None else s,5)
        zpix=[-s*(sx*sin(a)-sz*cos(a))-y for sx in (item['min_m'][0],item['max_m'][0]) for sz in (item['min_m'][2],item['max_m'][2])]
        if y>0:y+=max(0,max(zpix)+9.11)
        else:
            y-=max(0,9.11-min(zpix));assert item['south_foreground_safe'],key
            s=min(s,round(.546/item['bbox_m'][1],5));assert s>=.85
        h=at(x,y)-lower
        if y>0 and k in ('Cliff','Ledge','Rock','Log','Uprooted','BrokenLog','Shrub'):
            # Seat the visible side of each terrace, not just the invisible centre.
            radius={'Cliff':1.92,'Ledge':1.24,'Rock':.76,'Shrub':.28}.get(k,.42)*s
            h=min(h,at(x,y-radius)-.025,at(x-.8*radius,y-.8*radius),at(x+.8*radius,y-.8*radius))
        val=u(.966,1.034);tint=[round(val+u(-.011,.011),4) for _ in range(3)]
        result.append(dict(master_id=key,pos=[round(x,5),round(h,5),round(-y,5)],rot=[0,round(a,7),0],yaw_deg=round(math.degrees(a),5),scale=[s]*3,tint_shift=tint))
    if canyon:
        # An eroded escarpment in three benches. The western and eastern gates remain open.
        for i,(x,y,j) in enumerate([(-35,18,1),(-28.6,17.7,2),(-22,18.4,3),(-15.6,17.2,2),(-9,18.6,1),(-2.8,19.05,1),(3.5,17.9,2),(10.1,17.3,3),(16.6,18.5,2),(23.2,18,1),(29.35,16.7,2),(35,18.2,1)]):
            put('Cliff',x,y,u(-.27,.27),j,u(.96,1.1))
        for x,y,j in [(-32,21.55,2),(-26,21.3,3),(-20,21.6,2),(-14,21.35,1),(5,21.3,2),(11.8,21.3,3),(18.2,21.65,2),(32,21.8,1)]:put('Cliff',x,y,u(-.22,.22),j,u(.975,1.1))
        for x0,n in [(-36,4),(-19.7,3),(-5,2),(4,5),(26,4)]:
            for j in range(n):put('Ledge',x0+3.3*j,u(13.86,14.5),u(-.34,.32),pick([2,3]),u(.97,1.11))
        for x in [-33,-27,-22.5,-16,-11,-3,1,7,13,17,22,27,30,34]:
            put('Rock',x,u(11.4,12.83),u(-.45,.55));put('Talus',x+u(-.95,1.41),u(10.6,11.7),u(-.4,.42))
        trees=[(-35,14),(-31,12),(-24,14),(-21,12.7),(-17.8,12.2),(-9.3,14.1),(-6.1,12.45),(2.1,13.5),(5.5,12.1),(10.8,12.5),(20.7,13.9),(24.5,13.65),(32.4,12.3),(35.4,13.55),(-35,23),(-11,23.7),(-7,22.6),(-3.1,23.8),(23.8,22.65),(27.2,22.3)]
        for i,(x,y) in enumerate(trees):put('Oak' if i in (5,10,15,18) else 'Fir',x,y,s=u(.86,1.03),lower=.055)
        for i in range(19):put('Shrub',u(-37,37),u(10.5,13))
        for x in [-35,-29,-21,-16,-7,-3,6,11,20,23,31,35]:put('Talus',x,u(-18,-11.5),u(-.5,.5))
    else:
        trees=[(-36,16.5),(-32,20),(-30,15.3),(-27,18.4),(-24,22.6),(-22,16),(-18.5,19.4),(-13.8,22),(-9,15.4),(-6,18.6),(-3,21.7),(1,22.1),(6.7,16.3),(10,20.7),(14,16.9),(17.6,21.5),(21.9,22.9),(24,17.2),(28,16.1),(30.6,20),(32,23.9),(34,14.9),(35.2,19.6),(37.8,22.75)]
        for i,(x,y) in enumerate(trees):put('Oak',x,y,s=u(.87,1.105),lower=.04)
        for x,y in trees:
            for i in range(2):put('Shrub',x+u(-1.5,1.48),y-u(1.16,2.4))
        for x,y,j in [(-31,11,2),(-27.7,11.15,3),(-24.4,11.33,2),(-13,11.94,2),(-9.8,11.89,3),(-6.25,11.66,3),(-2.93,11.5,2),(7,11.08,3),(10.25,11.46,2),(13.35,11.36,2),(25,11.1,3),(28.32,11.22,2),(31.1,11.12,1)]:put('BrokenFence' if x in [-24.4,-13,-2.93,7,31.1] else 'Fence',x,y,pi+u(-.1,.12),j,1)
        for x,j in [(-22,2),(-.66,3),(23,1)]:put('Sign',x,10.46,pi+u(-.25,.31),j,1.11)
        for x in [-34,-25.7,-12.43,2.2,11.62,20.2,31.44]:put('Milestone',x,9.88,pi+u(-.3,.3))
        put('Cart',-17.76,11.38,-.28,2,1.12);put('Crate',-19.81,10.8,.22,2);put('Barrel',-20.34,11.92);put('Sack',-18.38,10.09,-.31,2);put('Barrel',-15.94,10.86);put('Crate',-15.38,12.22,-.16,3)
        put('Campfire',17.1,10.85,s=1.12);put('Firewood',18.63,11.67,-.3,2);put('Stump',15.23,10.8);put('Log',17,12.47,.06);put('Sack',19.3,10.35,.29,1)
        for x,y in [(-33,13),(-24,13.8),(-2.51,14.56),(4.38,11.35),(20.74,14.1),(34.65,11.18)]:put(pick(['Log','BrokenLog','Uprooted']),x,y,u(-.35,.42));put('Stump',x-2.5,y-.41)
        for x0 in [-32,-25,-8,6,24,35]:
            for i in range(2):put('Rock',x0+i*1.72,u(13.6,15.75))
    for side in (-1,1):
        for i in range(60 if canyon else 24):put('Rubble',u(-38,38),side*u(9.86,13 if side==1 else 20))
        for i in range(47 if canyon else 106):
            x0=u(-38,38);y0=side*u(9.7,(13.4 if canyon else 17.6) if side==1 else 21)
            for j in range(rng.randint(3,6)):
                k=pick(['Scrub','Scrub','Grass'] if canyon else ['Grass','Grass','Wildflower']);put(k,x0+u(-1.23,1.23),y0+u(-.79,.74),lower=.012 if side>0 else 0)
    return result

def validate(o,rows):
    pts=np.array([v.co[:] for v in o.data.vertices]);assert len(o.data.color_attributes)==2
    assert np.all(pts[np.abs(pts[:,1])<=9,2]==0)
    objs=[o for o in b.context.scene.objects if 'master_id' in o];assert len(objs)==len(rows)
    peak=0;tris=0;meshset={};mats=set();files=set()
    for obj in objs:
        key=obj['master_id'];r=rows[int(obj['row'])];item=catalog[key];assert r['master_id']==key
        assert obj.data.library and obj.data.library.filepath.startswith('//') and Path(b.path.abspath(obj.data.library.filepath)).exists()
        files.add(obj.data.library.filepath);meshset[key]=obj.data;assert obj.data.name==key
        mats.update(m.name for m in obj.data.materials);tris+=item['triangle_count']
        corners=np.array([(obj.matrix_world@Vector(p))[:] for p in obj.bound_box]);lo=corners.min(axis=0);hi=corners.max(axis=0)
        assert hi[1]<-9 or lo[1]>9,(key,lo,hi)
        if hi[1]<-9:peak=max(peak,hi[2]);assert hi[2]<=.55 and hi[2]-lo[2]<=.55 and item['south_foreground_safe']
        assert np.allclose((obj.location.x,obj.location.z,-obj.location.y),r['pos'],atol=1e-5)
    assert len(meshset)==len(files) and all(im.size[0] and im.packed_file for im in b.data.images if im.type=='IMAGE')
    tree_count=sum(r['master_id'].startswith(('Oak_','Fir_')) for r in rows)
    return dict(instance_count=len(rows),unique_prop_meshes=len(meshset),unique_prop_material_ids=len(mats),blend_linked_material_blocks=len({m for mesh in meshset.values() for m in mesh.materials}),terrain_materials=3,terrain_triangles=len(o.data.polygons),instance_triangles=tris,combined_triangles=tris+len(o.data.polygons),south_peak_m=round(float(peak),6),tree_count=tree_count,clearance_60x18=True)

def build(name):
    folder=work/'Scenes'/name;folder.mkdir(exist_ok=True,parents=True);p=folder/(name+'_Terrain.glb');layout=folder/(name+'_Layout.json');blend=folder/(name+'_MasterPreview.blend')
    if (blend.exists() or layout.exists()) and '--replace' not in sys.argv:raise RuntimeError('Protect hand edits; build in a fresh copy')
    canyon=name.endswith('Canyon');clear();total,inlays=terrain(p,canyon);o,=load(p);assert len(o.data.polygons)==total
    ground=BVHTree.FromPolygons([v.co for v in o.data.vertices],[f.vertices[:] for f in o.data.polygons],all_triangles=True)
    scene=studio();scene.name=name;rows=garden(canyon,ground);masters={};groups={}
    for key in sorted({r['master_id'] for r in rows}):
        src=Path(catalog[key]['blend'])
        with b.data.libraries.load(str(src.resolve()),link=True) as (source,dest):dest.meshes=[key]
        mesh=dest.meshes[0];assert mesh is not None,key;masters[key]=mesh
        assert sum(len(f.vertices)-2 for f in mesh.polygons)==catalog[key]['triangle_count'],key
    for i,r in enumerate(rows):
        key=r['master_id'];x,h,z=r['pos'];grp=('South' if z>9 else 'North')+' | '+catalog[key]['category']
        if grp not in groups:groups[grp]=b.data.collections.new(grp);scene.collection.children.link(groups[grp])
        inst=b.data.objects.new(key,masters[key]);groups[grp].objects.link(inst);inst['master_id']=key;inst['row']=i;inst['tint_shift']=r['tint_shift'];inst.color=(*r['tint_shift'],1)
        inst.location=(x,-z,h);inst.scale=r['scale'];inst.rotation_euler.z=r['rot'][1]
    for lib in b.data.libraries:lib.filepath='//'+Path(os.path.relpath(lib.filepath,blend.parent)).as_posix()
    for im in b.data.images:
        if im.type=='IMAGE' and not im.library and im.packed_file:
            im.filepath='//'+im.name+'.png';im.packed_files[0].filepath=im.filepath
    b.context.view_layer.update();b.ops.object.select_all(action='DESELECT');b.ops.wm.save_as_mainfile(filepath=str(blend.resolve()),relative_remap=False,compress=True)
    clear();b.ops.wm.open_mainfile(filepath=str(blend.resolve()),load_ui=False);stats=validate(b.context.scene.objects[p.stem],rows)
    stats['flush_stone_inlays']=inlays;print(name,stats,flush=True)
    data=dict(scene=name,catalog=Path(os.path.relpath(library,folder)).as_posix(),terrain=p.name,axes='Godot m; +X east, +Y up, +Z south; rot XYZ radians; tint_shift linear RGB multiplier',clear_bounds_xz=[-30,-9,30,9],performance=stats,instances=rows)
    layout.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')

def armies():
    u=next(Path('Reforge04R/单位/联盟').rglob('*步兵.glb'))
    for side in (-1,1):
        squad=load(u);arm=next(o for o in squad if o.type=='ARMATURE');arm.animation_data.use_nla=False
        arm.animation_data.action=next(t.strips[0].action for t in arm.animation_data.nla_tracks if t.name.startswith('idle'));b.context.scene.frame_set(1);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get()
        for part in squad:
            if part.type!='MESH' or (part.parent is None and part.name.startswith('Icosphere')):continue
            m=b.data.meshes.new_from_object(part.evaluated_get(deps))
            if side==1:
                for mat in m.materials:
                    if mat and mat.name.split('.')[0]=='team':
                        bs=mat.node_tree.nodes.get('Principled BSDF').inputs[0]
                        for link in list(bs.links):mat.node_tree.links.remove(link)
                        bs.default_value=(.82,.04,.014,1)
            for j in range(4):
                for k in range(-3,4):
                    loc=(side*(4.75+j*2.06),k*1.97+.27*(j%2),0);soldier=b.data.objects.new('QA | west' if side<0 else 'QA | east',m);b.context.scene.collection.objects.link(soldier);soldier.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(side*pi/2,4,'Z')@part.matrix_world
        for obj in squad:b.data.objects.remove(obj,do_unlink=True)

def proof():
    path=work/'QA/AUDIT_04_THREE_BATTLEFIELDS_SIDE_BY_SIDE_45DEG.png';w,h=1680,960;pad=18;head=66
    image=Image.new('RGB',(w*3+pad*4,h+head+pad),(22,30,32));draw=ImageDraw.Draw(image);font=ImageFont.truetype('arialbd.ttf',27);small=ImageFont.truetype('arial.ttf',21)
    for i,kind in enumerate(('Clearing','Canyon','Trail')):
        name='Battle_Forest_'+kind;clear()
        if i==0:load(Path('Reforge04/C')/name/(name+'.glb'));s=studio()
        else:b.ops.wm.open_mainfile(filepath=str((work/'Scenes'/name/(name+'_MasterPreview.blend')).resolve()),load_ui=False);s=b.context.scene
        armies();s.render.filepath=str(path.resolve());b.ops.render.render(write_still=True)
        with Image.open(path) as pic:image.paste(pic,(pad+(w+pad)*i,head))
        x=pad+(w+pad)*i;draw.text((x+5,16),f'0{i+1}    {kind.upper()}    /    '+['FROZEN 04','STRATIFIED PASS','WESTERN TRADE ROAD'][i],fill='#eddfb6',font=font)
        draw.text((x+w-5,32),'W   ALLIES      /      45 DEG   +   ORTHO      /      HOSTILES   E',fill='#bdd4cb',anchor='rm',font=small)
    image.save(path)

if __name__=='__main__':
    if '--proof-only' not in sys.argv:
        for label in ('Canyon','Trail'):build('Battle_Forest_'+label)
    if '--audit' in sys.argv or '--proof-only' in sys.argv:proof()
