"""Blender 5.2 -- <fresh-tag> stone / groups / check / field / plates"""
import sys,json,struct,bpy,bmesh,math,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import types,ground_field as f,human as h,rock_form as r
# G01A source may lack a newline in townsfolk(). Do not rewrite the previous batch.
entry=Path(__file__).with_name('ground.py');g=types.ModuleType('ground');g.__file__=str(entry)
text=entry.read_text(encoding='utf-8-sig').replace("H01B_05'    r,parts,_=", "H01B_05'\n    r,parts,_=")
exec(compile(text,str(entry),'exec'),g.__dict__)
from mathutils import Vector as V
import numpy as np
src,out,img,log=h.src,h.out,h.img,h.log
names=r.names

def dump(n,data): (log/(n+'.json')).write_text(json.dumps(data,indent=2,default=float))
def lab():
    h.studio();s=h.sc;s.render.use_persistent_data=True;s.cycles.samples=6
    for ob in s.objects:
        if ob.type=='LIGHT':ob.data.energy*=.56
    return s

def stone():
    assert not any(p.exists() for p in (src,out,img,log))
    for p in (src,out,img,log):p.mkdir()
    s=lab();obs=[];stats={};g.out=src
    for k,name in enumerate(names):
        v,faces=r.sculpt(k);N=1024 if k<3 else 256
        base=np.full((N,N,3),145,'f');a=base.copy();orm=np.zeros_like(base);orm[...,0]=255;orm[...,1]=202
        for sl,xyz,n,i,uv,scale in r.facets(v,faces,N):
            a[sl],base[sl],rough=r.pigment(k,xyz,n,i);orm[sl+(1,)]=rough*255
        for suf,col in [('Base',base),('ORM',orm),('A_Base',a),('A_ORM',np.broadcast_to([255,202,0],a.shape))]:f.png(src/(name+'_'+suf+'.png'),col[::-1])
        mb=g.material(name);ma=g.material(name+'_A');mb.name='B | Weathered '+name;ma.name='A | Planes '+name;ma.use_fake_user=True
        ob=g.mesh(name,v.tolist(),faces,mb);me=ob.data;uvs=me.uv_layers.new(name='Bedding');uvs.data.foreach_set('uv',np.concatenate(uv).astype('f').ravel())
        ob['datum']='z=0 earth contact; glTF Y up';ob['height_m']=r.heights[k];ob['seed']=r.SEED+k
        bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold and e.is_contiguous for e in bm.edges);bm.free();obs.append(ob)
        stats[name]=dict(density=scale,faces=len(faces),points=len(v),**h.geometry([ob]));print(name,stats[name],flush=True)
    g.out=out
    for ob in obs:g.export(ob.name,[ob])
    for ob,(x,y) in zip(obs,[(-3.37,0),(0,0),(3.36,0),(-1.92,-1.3),(-1.05,-1.51)]):ob.location=(x,y,0)
    s.render.resolution_x=1680;s.render.resolution_y=800;g.camera((0,0,.62),11,26,8);h.save(src/'Outcrop.blend');dump('source',stats);h.snap(log/'source',1260,600)
if h.job=='stone':stone()

# Local x,y, burial offset, rotation (degrees about Z), uniform size. No gameplay data.
cells={
 'Shoal':[(0,-.64,.57,-.07,-21,.8),(2,1.06,-.58,-.19,161,.48),(3,-1.34,-.74,-.04,26,1.02),(4,-1.1,-1.19,-.03,17,.68),(3,.97,.85,-.045,70,.79),(4,1.42,1.05,-.06,19,.55),(4,.24,-.93,-.04,9,.53)],
 'Crown':[(1,-.16,.17,0,-12,1.04),(2,.94,-.19,-.12,18,.82),(0,-.91,-.87,-.13,-32,.61),(3,.24,-1.1,-.03,-56,.94),(4,.53,-1.39,-.04,21,.68),(3,-1.38,.52,-.08,4,1.03),(4,1.28,.82,-.02,57,.98)],
 'Strike':[(2,-.63,-.36,-.07,23,1.02),(0,1.00,.34,-.08,25,.64),(2,-.04,.88,-.18,67,.61),(4,1.16,-.44,-.01,33,.87),(3,-1.44,-1.2,-.04,2,.88),(4,-1.07,-1.54,-.035,18,.6),(3,1.58,1.19,-.02,48,.66)]}

def place(o,row,col):
    k,x,y,z,deg,sc=row;b=o.copy();col.objects.link(b);b.location=(x,y,z);b.rotation_mode='XYZ';b.rotation_euler=(0,0,math.radians(deg));b.scale=(sc,)*3;b.hide_render=b.hide_viewport=False;return b

def groups():
    s=lab();lib=[g.load(n)[0] for n in names];configs={}
    for o in lib:o.hide_render=o.hide_viewport=True
    for j,(key,rows) in enumerate(cells.items()):
        col=bpy.data.collections.new(key);s.collection.children.link(col);obs=[place(lib[row[0]],row,col) for row in rows];g.export(key,obs);box=h.bbox(obs)
        configs[key]=dict(rows=rows,box=box,overhang=[max(0,-2-box['min'][0]),max(0,box['max'][0]-2),max(0,-2-box['min'][1]),max(0,box['max'][1]-2)])
        for ob in obs:ob.location.x+=4.6*(j-1)
    dump('cells',dict(seed=r.SEED,units='m, Blender x east y north z up; Godot (x,z,-y), Y yaw same sign',reference=[-2,2],order=['kind','x','y','dz','yawDegrees','uniformScale'],kinds=names,layouts=configs));g.camera((0,0,.47),15.4,48,8);s.render.resolution_x=1800;s.render.resolution_y=820;h.save(src/'Cells.blend')
if h.job=='groups':groups()

def check():
    stats={};ref=json.loads((log/'source.json').read_text());layout=json.loads((log/'cells.json').read_text())['layouts']
    for name in names+list(cells):
        s=lab();raw=(out/(name+'.glb')).read_bytes();data=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);obs=g.load(name);bpy.context.view_layer.update();st=stats[name]=h.geometry(obs)
        st.update(bytes=len(raw),nodes=len(obs),images=len(data['images']),vertices=sum(len(o.data.vertices) for o in obs));print(name,st,flush=True)
        assert st['degenerate']==st['badNormals']==0 and not data.get('skins') and all('bufferView' in im for im in data['images'])
        assert all({'baseColorTexture','metallicRoughnessTexture'}<=set(m['pbrMetallicRoughness']) for m in data['materials']) and st['images']==2*len(data['materials'])
        rows=cells.get(name,[(names.index(name),0,0,0,0,1)] if name in names else []);assert len(obs)==len(rows)
        for k,x,y,z,a,sc in rows:
            ob=min(obs,key=lambda o:(o.location-V((x,y,z))).length);M=ob.matrix_world
            assert (M.translation-V((x,y,z))).length<1e-5 and (M.to_3x3()@V((1,0,0))-V((math.cos(math.radians(a)),math.sin(math.radians(a)),0))*sc).length<1e-5
            assert names[k] in ob.data.materials[0].name and ob.data.uv_layers.active and len(ob.data.materials)==1
            for node in ob.data.materials[0].node_tree.nodes:
                if node.type=='TEX_IMAGE':assert node.image.size[0]==(1024 if k<3 else 256)
            bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
            box=h.bbox([ob]);assert box['min'][2]<0<box['max'][2]
        expected=ref[name] if name in names else layout[name]['box'];assert max(abs(st[t][i]-expected[t][i]) for i in range(3) for t in ('min','max'))<2e-5
        assert st['tris']==sum(ref[names[row[0]]]['tris'] for row in rows)
        c=g.camera((0,0,0),5,32 if name in names else 48,18 if name in names else 24);basis=c.rotation_euler.to_matrix();pts=[basis.transposed()@(o.matrix_world@v.co) for o in obs for v in o.data.vertices];mid=(V(list(map(min,zip(*pts))))+V(list(map(max,zip(*pts)))))/2;c.location+=basis@mid;c.data.ortho_scale=2.32*max(max(abs((v-mid)[i]) for i in (0,1)) for v in pts)
        h.snap(out/name,1024,1024)
        if name in cells:
            g.camera((0,0,0),4.82,90,0);h.snap(log/('Top'+name),560,560)
        else:
            g.camera((0,0,.34*r.heights[names.index(name)]),max(st['size'])*1.51,22,163);h.snap(log/('Back'+name),600,536)
    dump('audit',stats)
if h.job=='check':check()

# Repaint only the two field maps, preserving the G01 mesh, UVs, light and cast.
pairs=[('Crown',-12.35,2.99),('Strike',-8.35,2.99),('Shoal',-10.82,-2.9)]
shore=[(0,-5.02,-3.14,-.125,39,.91),(3,-4.15,-2.47,-.035,18,1.09),(4,-3.57,-2.32,-.115,-14,.73),(2,-6.81,-4.37,-.17,42,.73),(4,-5.88,-4.56,-.25,21,.92),(3,-5.3,-4.02,-.25,21,.86),(0,-3.75,-3.46,-.338,11,.52),(3,-3.13,-1.69,-.21,-8,.84),(2,-2.42,3.27,-.28,33,.83),(0,-1.7,3.12,-.305,46,.49),(3,-2.63,2.28,-.035,-32,.76),(4,-2.08,2.46,-.23,-11,.71),(0,3.37,-2.5,-.14,-32,.69),(3,2.27,-2.08,-.08,32,.87),(2,4.91,1.78,-.22,-68,.68)]

def repaint(s,anchors):
    N=2048;axis=(np.arange(N,dtype='f')+.5)/64;rgb=np.empty((N,N,3),'f');orm=np.zeros_like(rgb);orm[:,:,0]=255
    for i in range(0,N,128):
        x,y=np.meshgrid(axis-20,16-axis[i:i+128]);rgb[i:i+128],rough=f.paint(x,y,anchors);orm[i:i+128,:,1]=255*rough
    me=s.objects['Field'].data
    if len(me.materials)>1:me.materials.pop(index=1)
    for node in me.materials[0].node_tree.nodes:
        if node.type!='TEX_IMAGE':continue
        isorm='ORM' in node.image.name;file=src/('Bank_ORM.png' if isorm else 'Bank_Base.png');f.png(file,orm if isorm else rgb);node.image=bpy.data.images.load(str(file));node.image.pack()
        if isorm:node.image.colorspace_settings.name='Non-Color'

def environment(s):
    s.cycles.samples=6;s.cycles.max_bounces=3;s.render.use_persistent_data=True;s.frame_set(22);s.render.resolution_x=1760;s.render.resolution_y=990
    for name in ['04 | Outcrops']:
        col=bpy.data.collections[name];col.hide_render=col.hide_viewport=True
    for o in s.objects:
        if o.name.startswith('Guide.'):o.hide_render=o.hide_viewport=True

def open_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path));h.sc=bpy.context.scene;environment(h.sc);return h.sc

def newcol(s,name):
    c=bpy.data.collections.new('R01 | '+name);s.collection.children.link(c);return c

def field():
    s=open_scene(h.root/'生产源/G01A/Meadow.blend');lib=[g.load(n)[0] for n in names];rng=random.Random(r.SEED);herbs=newcol(s,'Understories');rows=[];rocks=[]
    for ob in lib:ob.hide_viewport=ob.hide_render=True
    anchors=[a for a in json.loads((h.root/'批次记录/G01A/anchors.json').read_text()) if a[3]]
    for name,cx,cy in pairs+[('Bank',0,0)]:
        col=newcol(s,name)
        for k,lx,ly,z,ang,size in cells.get(name,shore):
            x=cx+lx;y=cy+ly;row=[k,x,y,z,ang,size];ob=place(lib[k],row,col);rocks.append(ob);rows.append(row)
            radius=[1.21,1.15,1.09,.39,.31][k]*size
            if f.distance(x,y)>.02:anchors.append([x,y,radius,False])
            if k>2:continue
            for j in range(5):
                t=rng.uniform(0,math.tau);px=x+radius*math.cos(t);py=y+radius*.9*math.sin(t)
                for _ in range(rng.randint(2,6)):
                    u=px+rng.gauss(0,.145);v=py+rng.gauss(0,.124);d=f.distance(u,v)
                    if d<.32 or f.track(u,v)<f.radius(u)*.83 or any((u-p.location.x)**2+(v-p.location.y)**2<.21 for p in s.objects if p.type=='ARMATURE'):continue
                    kind='Rush' if d<1 else rng.choice(['Fan','Fan','Clover','Rush','Oat','Star','Clover']);a=place(s.objects[kind],[0,u,v,float(f.z_at(u,v))-.004,rng.uniform(-95,95),rng.uniform(.73,1.24)],herbs)
    repaint(s,anchors);bpy.context.view_layer.update();checks=[]
    # Compare vertices to actual interpolated triangles of the ground, including submerged rock.
    from mathutils.bvhtree import BVHTree
    fieldmesh=BVHTree.FromObject(s.objects['Field'],bpy.context.evaluated_depsgraph_get());feet=[]
    for ob in rocks:
        pts=[ob.matrix_world@v.co for v in ob.data.vertices];diff=[v.z-fieldmesh.ray_cast((v.x,v.y,4),(0,0,-1))[0].z for v in pts];checks.append([ob.name,min(diff),max(diff)])
    # Reject planted stems buried inside the footprint, retaining low edge leaves.
    world=[];faces=[]
    for ob in rocks:
        faces.extend([[len(world)+i for i in p.vertices] for p in ob.data.polygons]);world.extend(ob.matrix_world@v.co for v in ob.data.vertices)
    shell=BVHTree.FromPolygons(world,faces);removed=0
    for col in [herbs,bpy.data.collections['G01 I'],bpy.data.collections['G01 II'],bpy.data.collections['G01 III']]:
        for ob in col.objects:
            hit=shell.ray_cast(ob.location+V((0,0,4)),(0,0,-1))[0]
            if hit is not None and hit.z>ob.location.z+.018:ob.hide_viewport=ob.hide_render=True;removed+=1
    print('Grass roots inside stones:',removed,flush=True)
    print('Contact',checks,flush=True);assert all(low<0<high for _,low,high in checks)
    for o in s.objects:
        if o.type=='ARMATURE':
            body=next(a for a in o.children if a.name.startswith('Resident')).evaluated_get(bpy.context.evaluated_depsgraph_get());low=min((body.matrix_world@v.co).z for v in body.data.vertices);feet.append([o.name,low-o.location.z]);assert abs(low-o.location.z)<.005
    dump('field',dict(pairs=pairs,rows=rows,anchors=anchors,contact=checks,feet=feet,plants=len(herbs.objects)))
    for a in bpy.data.images:
        if a.type=='IMAGE' and a.size[0] and not a.packed_file:a.pack()
    g.camera((-8.08,.67,.8),18.4);h.save(src/'Crossing.blend');s.cycles.samples=3;h.snap(log/'FieldTest',1104,621)
if h.job=='field':field()

def shot(dest,target,width,w,ht,el=48,yaw=24):
    g.camera(target,width,el,yaw);h.snap(dest,w,ht)

def plates():
    s=open_scene(src/'Crossing.blend');target=(-8.08,.67,.8)
    shot(img/'05_Crossing',target,18.4,1760,990)
    for pitch in (34,62):shot(log/('View'+str(pitch)),(-8.1,.63,.7),18.4,1120,630,pitch)
    shot(img/'05_Neighbours',(-10.26,2.42,.94),10.75,1680,1050,41,17)
    shot(log/'Water',(-5.37,-3.47,.18),6.33,970,840,43,21);shot(log/'Trail',(-10.68,-2.47,.22),6.36,970,840,48,11)
    shot(log/'BankB',(-10.29,2.4,.91),9.93,1200,720,42,17)
    with bpy.data.libraries.load(str(src/'Outcrop.blend'),link=False) as (a,b):b.materials=[m for m in a.materials if m.startswith('A | Planes')]
    alt={m.name.split()[-1]:m for m in b.materials}
    for name in names:s.objects[name].data.materials[0]=alt[name]
    shot(log/'BankA',(-10.29,2.4,.91),9.93,1200,720,42,17)
if h.job=='plates':plates()

def bench():
    s=open_scene(src/'Crossing.blend');rng=random.Random(r.SEED);crew=sorted([o for o in s.objects if o.type=='ARMATURE'],key=lambda o:o.name)
    for ob in s.objects:
        if ob.type=='MESH':ob.hide_render=True
    # Separate continuous grass swatch. Same world-coordinate procedure as G01A.
    N=1024;axis=(np.arange(N,dtype='f')+.5)*24/N-12;xx,yy=np.meshgrid(axis-6,axis[::-1]);rgb,rough=f.paint(xx,yy,[],'Grass');orm=np.zeros_like(rgb);orm[...,0]=255;orm[...,1]=rough*255
    f.png(log/'Lawn_Base.png',rgb);f.png(log/'Lawn_ORM.png',orm);g.out=log;mat=g.material('Lawn');g.out=out
    floor=g.mesh('Swatch',[(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],[(0,1,2,3)],mat,uv=[(0,0),(1,0),(1,1),(0,1)])
    for _ in range(82):
        x,y=rng.uniform(-7,7),rng.uniform(-4,4)
        if abs(y)<1.04:continue
        for j in range(rng.randint(2,5)):place(s.objects[rng.choice(['Fan','Clover','Star','Rush','Fan'])],[0,x+rng.gauss(0,.16),y+rng.gauss(0,.1),0,rng.randint(-90,90),rng.uniform(.55,.96)],s.collection)
    obs=[g.load(n)[0] for n in names];loc=[(-3.49,0),(0,0),(3.49,0),(-1.66,-.75),(-2.13,-1.05)]
    for ob,(x,y) in zip(obs,loc):ob.location=(x,y,0)
    for ob in obs[3:]:ob.hide_render=True
    shot(log/'Line',(0,0,.77),11.36,1920,780,29,6)
    for ob in obs:ob.hide_render=True
    for i,ob in enumerate(obs[:3]):
        ob.hide_render=False;ob.location=(0,0,0);shot(log/('Face'+str(i)),(0,0,[.36,1,.54][i]),[3.55,3.74,3.55][i],850,860,[32,23,29][i],[17,14,19][i]);ob.hide_render=True
    for i,x in [(1,-3.12),(4,1.04)]:
        rig=crew[i];rig.location=(x,-.28,0);rig.rotation_euler.z=math.radians(19 if i==1 else -29)
        for ob in rig.children:ob.hide_render=False
    for ob,(x,y) in zip(obs,[(-4.99,.13),(-.92,.13),(3.14,0),(4.98,-.13),(5.89,-.18)]):ob.location=(x,y,0);ob.hide_render=False
    shot(log/'Sizes',(-.11,0,.98),14.5,1980,680,13,1)
    for ob in obs:ob.hide_render=True
    for i in (1,4):
        for ob in crew[i].children:ob.hide_render=True
    for key in cells:
        group=g.load(key);shot(log/('Cell'+key),(0,0,.41),5.85,720,695)
        for o in group:o.hide_render=True
if h.job=='bench':bench()
