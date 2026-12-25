"""Blender 5.2, -- G01A bake / make / stage / render / icons"""
import sys,json,math,random,struct,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import ground_field as f, human as h
import numpy as np
from mathutils import Vector as V
from math import sin,cos,tau,pi
src,out,img,log=h.src,h.out,h.img,h.log
job=h.job
names=['Fan','Clover','Rush','Oat','Star']
def river_scene():
    bpy.ops.wm.open_mainfile(filepath=str(h.root/'生产源/F00C/River.blend'));s=bpy.context.scene;h.sc=s;return s
if job=='bake':
    for d in [src,out,img,log]:d.mkdir(exist_ok=False)
    s=river_scene();anchors=[]
    for c,tree in [('03 | Canopy',True),('04 | Outcrops',False)]:
        for o in bpy.data.collections[c].objects:
            x,y,z=o.location
            if -24<x<16 and abs(y)<20 and z>-.1:anchors.append([x,y,max(.27,o.scale.x*(1.68 if tree else 1.21)),tree])
    (log/'anchors.json').write_text(json.dumps(anchors));f.bake(out,anchors)

def material(kind):
    m=bpy.data.materials.new('G01 | '+kind);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');add=nt.nodes.new;wire=nt.links.new
    if kind=='Leaf':
        a=add('ShaderNodeVertexColor');a.layer_name='Wash';a.location=(-340,210);wire(a.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.86;return m
    for suffix,y in [('Base',320),('ORM',-30)]:
        n=add('ShaderNodeTexImage');n.location=(-690,y);n.image=bpy.data.images.load(str(out/((kind if suffix=='Base' or kind!='Facets' else 'Field')+'_'+suffix+'.png')),check_existing=True);n.extension='EXTEND'
        if suffix=='Base':wire(n.outputs[0],bs.inputs[0])
        else:
            n.image.colorspace_settings.name='Non-Color';sp=add('ShaderNodeSeparateColor');sp.location=(-345,y);wire(n.outputs[0],sp.inputs[0]);wire(sp.outputs[1],bs.inputs['Roughness']);wire(sp.outputs[2],bs.inputs['Metallic'])
        if not n.image.packed_file:n.image.pack()
    return m

def mesh(name,pts,faces,m,col=None,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(pts,[],faces);me.update();me.materials.append(m)
    if col:
        a=me.color_attributes.new(name='Wash',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.asarray(col,'f').ravel());me.color_attributes.active_color=a
    if uv is not None:
        a=me.uv_layers.new();idx=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',idx);a.data.foreach_set('uv',np.asarray(uv,'f')[idx].ravel())
    o=bpy.data.objects.new(name,me);h.sc.collection.objects.link(o);return o

def surface(name):
    big=name=='Field';size=32 if big else 4
    axis=np.linspace(0,size,257 if big else 2);x,y=np.meshgrid(axis+(f.X if big else -2),axis+(f.Y if big else -2));z=f.z_at(x,y) if big else x*0
    v=np.stack([x,y,z],-1).reshape(-1,3);n=len(axis);faces=[(a,a+1,a+1+n,a+n) for j in range(n-1) for a in range(n*j,n*j+n-1)]
    o=mesh(name,v.tolist(),faces,material(name),uv=(v[:,:2]-v[0,:2])/size);o.data.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));return o

def leaf(index,m):
    r=random.Random(5314+index);u=r.uniform;pts=[];cs=[];polys=[];up=V((0,0,1));wind=V((1,.3,0));dir=lambda a:V((cos(a),sin(a),0))
    def color(s):return V(tuple((int(s[j:j+2],16)/255)**2.2 for j in (0,2,4)))
    def point(p,c):pts.append(tuple(p));cs.append((*c,1));return len(pts)-1
    def blade(p,a,ht,len_,width,c,wide=False):
        d=dir(a);side=up.cross(d)*width;end=p+d*len_+up*ht+wind*ht*.24;mid=p.lerp(end,.54)+up*len_*.29-d*ht*.067
        i=point(p-side*.22,c*.38);point(p+side*.22,c*.43);point(mid-side,c*.95);point(mid+up*.006,c*1.25);point(mid+side,c*.89)
        polys.extend([(i,i+2,i+3,i+1),(i+1,i+3,i+4)])
        if wide:
            point(end-side*.56,c*1.27);point(end+side*.56,c*1.39);point(end+d*width*.61+up*.007,c*1.49);polys.extend([(i+2,i+5,i+3),(i+3,i+5,i+7),(i+3,i+7,i+6),(i+3,i+6,i+4)])
        else:point(end,c*1.5);polys.extend([(i+2,i+5,i+3),(i+3,i+5,i+4)])
    def stem(p,q,w,c):
        i=len(pts)
        for z in (p,q):
            for j in range(3):point(z+dir(tau*j/3)*w,c*(.55 if z==p else 1.22))
        for j in range(3):a=i+j;b=i+(j+1)%3;polys.append((a,b,b+3,a+3))
    ht=(.145,.094,.19,.29,.084)[index];reach=(.13,.106,.09,.145,.084)[index];width=(.018,.028,.013,.017,.018)[index]
    for j in range((10,9,13,12,7)[index]):
        a=j*2.4+u(-.36,.36);p=dir(a)*u(.005,.055)-up*.009;scale=u(.65,1.12)
        tint=color(r.choice([['86AA3E','A4B548','759739'],['58933E','77A83E','81AE52'],['5B9645','78AC44','99B74B'],['829F39','B2B54B','92A43A'],['659339','7CAB42']][index]))
        blade(p,a,ht*scale*(1.16-.043*j),reach*u(.42,1.22),width*scale,tint,index in (1,4))
    if index in (3,4):
        for j in range(3 if index==3 else 2):
            a=j*2.4;p=dir(a)*.034-up*.009;q=p+up*(.331+.049*j if index==3 else .14+.047*j)+wind*.043+dir(a)*.037
            stem(p,q,.004,color('81953A'))
            if index==3:
                d=V((.026,.005,.072));stem(q,q+d,.008,color('C9AD4D'))
                for k in range(5):blade(q+d*(k/6),k*2.4,.044,.015,.009,color('DEBD64'))
            else:
                for k in range(6):
                    v=dir(k*tau/6);w=up.cross(v)*.011;c=color('FFF2D1');i=point(q,c*.79);point(q+v*.023-w+up*.008,c);point(q+v*.034+up*.014,c);point(q+v*.023+w+up*.008,c*.94);polys.append((i,i+1,i+2,i+3))
                i=point(q+up*.013,color('FFD257'))
                for k in range(6):point(q+dir(k*tau/6)*.013+up*.004,color('E8A32B'))
                for k in range(6):polys.append((i,i+1+k,i+1+(k+1)%6))
    return mesh(names[index],pts,polys,m,cs)

def cut(m):
    v=[];faces=[];cols=[]
    for j,(d,c) in enumerate([(0,(.21,.32,.068)),(-.07,(.16,.19,.036)),(-.1,(.19,.106,.051)),(-.34,(.26,.139,.067)),(-.44,(.15,.084,.048))]):
        for a in range(4):
            v.append(([-2,2,2,-2][a],[-2,-2,2,2][a],d));cols.append((*c,1))
            if j:
                i=j*4+a;b=j*4+(a+1)%4;faces.append((i,b,b-4,i-4))
    faces.append((19,18,17,16));return mesh('Cutaway',v,faces,m,cols)

def export(name,obs):
    file=out/(name+'.glb');assert not file.exists();bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.context.view_layer.update();assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_yup=True,export_animations=False,export_extras=True,export_image_format='AUTO')

def make():
    h.studio();m=material('Leaf');lib=[leaf(i,m) for i in range(5)];fields=[surface(k) for k in ['Grass','Dry','Wet','Field']];side=cut(m)
    for o in lib+fields:export(o.name,[o])
    export('Slice',[fields[0],side]);fields[-1].data.materials.append(material('Facets'))
    for i,o in enumerate(lib):o.location=((i-2)*.6,0,0)
    for i,o in enumerate(fields):o.hide_render=o.hide_viewport=True
    side.hide_render=side.hide_viewport=True;h.cam(20,28,3.4,(0,0,.14));h.save(src/'Nursery.blend')
if job=='make':make()

def load(n):
    before=set(h.sc.objects);bpy.ops.import_scene.gltf(filepath=str(out/(n+'.glb')));return sorted(set(h.sc.objects)-before,key=lambda o:o.name)

def camera(target,width,el=48,yaw=24):
    o=h.cam(yaw,el,width,target,'G01');o.location=V(target)+(o.location-V(target)).normalized()*51;o.data.clip_end=150;return o

def icons():
    h.studio();s=h.sc;s.cycles.samples=5;s.render.use_persistent_data=True;report={}
    for n in names+['Dry','Wet','Grass','Slice','Field']:
        raw=(out/(n+'.glb')).read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);obs=load(n);st=h.geometry(obs);report[n]=st;st.update(bytes=len(raw),images=len(g.get('images',[])))
        assert not st['degenerate'] and not st['badNormals'] and not g.get('skins') and all(o.location.length<.00001 for o in obs),st
        center=(V(st['max'])+V(st['min']))*.5;w=max(st['size']);z=st['min'][2]
        if n in names:
            assert -.012<z<0 and st['images']==0 and 'COLOR_0' in g['meshes'][0]['primitives'][0]['attributes'] and g['materials'][0]['doubleSided'];camera(center,w*1.51,25)
        else:
            assert st['images']==2 and all('bufferView' in im for im in g['images']);assert abs(w-(32 if n=='Field' else 4))<1e-5
            for ob in obs:
                for m in ob.data.materials:
                    for a in m.node_tree.nodes:
                        if a.type=='TEX_IMAGE':assert a.image.size[0]==(2048 if n=='Field' else 512)
            camera(center,w*1.46,44 if n=='Slice' else 53)
            if n=='Field':
                me=obs[0].data;uv=me.uv_layers.active.data;idx=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',idx);p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3);coords=np.empty(len(idx)*2,'f');uv.foreach_get('uv',coords);err=float(np.max(abs((p[idx,:2]-[f.X,f.Y])/32-coords.reshape(-1,2))))
                st['uvResidual']=err;st['uniqueXY']=len(np.unique(p[:,:2],axis=0));st['minFaceZ']=min(v.normal.z for v in me.polygons);assert err<1e-6 and st['uniqueXY']==len(p)==257**2 and st['minFaceZ']>.4 and abs(z+.2)<1e-6
        print(n,st,flush=True);h.snap(out/n,1024,1024)
        for ob in obs:ob.hide_render=True
    (log/'audit.json').write_text(json.dumps(report,indent=2))
if job=='icons':icons()

# Standalone readback diorama. All grass placements are linked mesh instances.
people=[(-7.81,-.76,0,71,'Talk',['ClothCap','Apron'],1),(-6.28,-.4,0,-53,'Idle',['Pack'],2),(-7.12,.66,0,12,'LookAround',['FieldHat'],3),(-11.85,-.15,0,123,'Walk',['Pack','FieldHat'],0),(-5.77,2.02,0,29,'LookUpDown',[],1),(-1.8,-.21,.186,90,'Walk',['Pack'],2),(2.45,.42,.186,-52,'Idle',['ClothCap'],0)]

def townsfolk(s):
    import island_review as a
    a.out=h.root/'候选交付/H01B_05';a.log=h.root/'批次记录/H01B_05'    r,parts,_=a.read(h.base);w,ward,_=a.read('Wardrobe');body=parts['Resident'];res=[]
    for i,(x,y,z,ang,action,wear,color) in enumerate(people):
        rig=r.copy();s.collection.objects.link(rig);rig.name='G01.%02d.%s'%(i,action);rig.animation_data_clear();act=bpy.data.actions[action];strip=rig.animation_data_create().nla_tracks.new().strips.new(action,-(11*i%a.clips[action]),act);strip.repeat=12
        rig.rotation_mode='XYZ';rig.rotation_euler.z=math.radians(ang);rig.location=(x,y,z)
        if action=='Walk':
            for j in [0,60]:
                rig.location=(x+sin(math.radians(ang))*1.1*j/30,y-cos(math.radians(ang))*1.1*j/30,z);rig.keyframe_insert(data_path='location',frame=j)
            for fc in rig.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
        for orig in [body]+[ward[n] for n in wear]:
            ob=orig.copy();s.collection.objects.link(ob);ob.parent=rig;ob.modifiers[0].object=rig
            if orig==body:a.dye(ob,color);res.append(ob)
    for ob in [r,w,body]+list(ward.values()):bpy.data.objects.remove(ob,do_unlink=True)
    return res

def scatter(s):
    rng=random.Random(f.SEED);u=rng.uniform;roll=rng.random;anchors=json.loads((log/'anchors.json').read_text());lib={n:load(n)[0] for n in names}
    for o in lib.values():o.hide_render=o.hide_viewport=True;o.data.materials[0]=lib['Fan'].data.materials[0]
    cs=[];result=[];occupied={}
    for n in ['I','II','III']:
        c=bpy.data.collections.new('G01 '+n);s.collection.children.link(c);cs.append(c)
    def plant(x,y,level,tall=False):
        if not (-19.78<x<11.78 and abs(y)<15.8):return
        d=f.distance(x,y);dt=f.track(x,y)-f.radius(x)
        if d<.48 or dt<.02 or (abs(x)<4.67 and abs(y)<1.49):return
        if any((x-px)**2+(y-py)**2<.25 for px,py,*_ in people):return
        key=int(math.floor(x*6)),int(math.floor(y*6))
        if key in occupied:return
        occupied[key]=1;k=roll();n='Star' if k<.041 else 'Oat' if k<(.165 if tall else .06) and dt>.29 else 'Rush' if d<1.22 or k<.32 else 'Clover' if k<.56 else 'Fan'
        o=lib[n].copy();cs[level].objects.link(o);o.hide_render=o.hide_viewport=False;o.location=(x,y,float(f.z_at(x,y)));o.rotation_euler.z=u(-1.36,1.36);sc=u(.63,1.22)*(1 if tall else .82);o.scale=(sc,sc,sc*u(.83,1.15));result.append([level,n,*o.location,o.rotation_euler.z,*o.scale])
    for level,scale in enumerate([.34,.66,1.36]):
        def patch(x,y,tall):
            for j in range(rng.randint(3,8)):
                plant(x+rng.gauss(0,.255),y+rng.gauss(0,.174),level,tall)
        for i in range(int(scale*145)):
            x=u(-19.9,11.9);y=u(-15.9,15.9);side=rng.choice([-1,1]);k=roll()
            if k<.32:y=f.path(x)+side*(f.radius(x)+u(.18,1.03))
            elif k<.55:x=f.river(y)+side*(f.half(y)+u(.56,1.22))
            elif sin(.72*x-.35*y)+cos(1.6*y+.4*x)<.13:continue
            patch(x,y,k<.55 and k>.3)
        for x,y,r,tree in anchors:
            for _ in range(int(scale*3.6+.2)):
                a=u(0,tau);dist=u(.69,1.32)*r;patch(x+cos(a)*dist,y+sin(a)*dist,True)
        for x,y in [(-9.02,-1.32),(-6.38,-2.31),(-5.14,1.34),(-10.33,-.81),(-6.96,-2.52),(-11.41,-2.55)][:2+level*2]:patch(x,y,False)
    cs[-1].hide_render=cs[-1].hide_viewport=True
    (log/'instances.json').write_text(json.dumps(result));print('Grass increments:',[len(c.objects) for c in cs],flush=True)

def stage():
    s=river_scene();s.render.fps=30;s.frame_start=0;s.frame_end=59;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.cycles.samples=5
    bpy.data.collections['07 | Living ground'].hide_viewport=bpy.data.collections['07 | Living ground'].hide_render=True
    for o in list(s.objects):
        if o.name.startswith(('Guide.','Sedges +','Icosphere')):o.hide_viewport=o.hide_render=True
        if o.type=='MESH' and not (-20<o.location.x<12 and abs(o.location.y)<16):o.hide_render=o.hide_viewport=True
    ground=load('Field')[0];ground.data.materials.append(material('Facets'));crew=townsfolk(s);scatter(s);s.frame_set(22);bpy.context.view_layer.update()
    for a in bpy.data.images:
        if a.type=='IMAGE' and a.size[0] and not a.packed_file:a.pack()
    camera((-7.6,-.18,.48),18.4);s.render.resolution_x=1760;s.render.resolution_y=990
    if not (src/'Meadow.blend').exists():h.save(src/'Meadow.blend')
    s.cycles.samples=3;h.snap(log/'test',960,540)
if job=='stage':stage()

def render():
    bpy.ops.wm.open_mainfile(filepath=str(src/'Meadow.blend'));s=bpy.context.scene;h.sc=s;s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.max_bounces=3
    ground=s.objects['Field'];rigs=sorted([o for o in s.objects if o.type=='ARMATURE'],key=lambda o:o.name);assert len(rigs)==7
    feet=[]
    for j in range(60):
        s.frame_set(j);dg=bpy.context.evaluated_depsgraph_get();zs=[]
        for i,o in enumerate(rigs):
            ob=next(a for a in o.children if a.name.startswith('Resident')).evaluated_get(dg);me=ob.data;p=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',p);pts=p.reshape(-1,3)@np.asarray(ob.matrix_world)[:3,:3].T+np.asarray(ob.matrix_world)[:3,3];low=pts[:,2].min();zs.append(low-people[i][2]);assert abs(zs[-1])<.005,(j,i,low)
            if i<5:assert f.distance(*pts[np.argmin(pts[:,2]),:2])>.55
        feet.append(zs)
    s.frame_set(22);camera((-7.6,-.18,.48),18.4);s.render.resolution_x=1760;s.render.resolution_y=990;bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as proj
    def xy(x,y,z):
        p=proj(s,s.camera,V((x,y,z)));return np.array([p.x*1760,p.y*990])
    px=lambda *v:float(np.linalg.norm(xy(*v)-xy(0,0,0)))
    measurements=dict(minZ=min(map(min,feet)),maxZ=max(map(max,feet)),samples=420,x4=px(4,0,0),y4=px(0,4,0),height180=px(0,0,1.8));print('Contact',measurements,flush=True);(log/'contact.json').write_text(json.dumps(measurements,default=float))
    def shot(dest,target,width,w=1440,ht=900,el=48,yaw=24):
        camera(target,width,el,yaw);print('SHOT',dest.name,flush=True);h.snap(dest,w,ht)
    shot(img/'01_Meadow',(-7.6,-.18,.48),18.4,1760,990)
    shot(img/'04_Boots',(-7.14,-.55,.83),5.28,1440,960,22,16)
    shot(log/'Lane',(-12.74,-1.39,.1),6.6,960,850)
    shot(log/'Bank',(-3.47,-2.11,.04),5.3,960,850)
    shot(img/'05_Bay',(-4.5,.06,.63),22.6,1760,990)
    s.cycles.samples=4
    for ang in [34,62]:shot(log/('Pitch'+str(ang)),(-7.6,-.18,.48),18.4,1056,594,ang)
    for k in [2,1,3]:
        for j,sub in enumerate(['I','II','III']):bpy.data.collections['G01 '+sub].hide_render=j>=k
        shot(log/('Density'+str(k)),(-8.5,-1.12,.33),9.9,780,840)
    bpy.data.collections['G01 III'].hide_render=True
    ground.data.materials[0]=ground.data.materials[1];shot(log/'Flat',(-7.6,-.18,.48),18.4,1760,990)
    bpy.ops.wm.open_mainfile(filepath=str(src/'Meadow.blend'));s=bpy.context.scene;h.sc=s;s.cycles.samples=3;s.render.use_persistent_data=True
    for o in s.objects:
        if o.type=='MESH':o.hide_render=o.name!='Field'
    shot(log/'Plan',(-4,0,0),32,1280,1280,90,0);shot(out/'Field',(-4,0,-.1),46.72,1024,1024,53)
    s.objects['Field'].hide_render=True
    for k in ['Grass','Dry','Wet','Slice']:
        obs=load(k);shot(out/k,(0,0,-.2 if k=='Slice' else 0),5.91,1024,1024,43)
        if k=='Slice':
            for i,(x,y) in enumerate([(-1.43,1),(-1.08,.93),(-1.22,1.4),(-1.39,.73),(.86,-1.2),(1.25,-1.38),(1.39,-.99),(.88,-1.53),(-1.43,1.34),(-.31,-1.22)]):
                o=s.objects[names[i%5]].copy();s.collection.objects.link(o);o.hide_render=o.hide_viewport=False;o.location=(x,y,0);o.rotation_euler.z=i*1.71
            shot(out/'Mini',(0,0,-.14),5.88,1024,1024,43)
        for o in obs:o.hide_render=True
if job=='render':render()
if job=='life':
    bpy.ops.wm.open_mainfile(filepath=str(src/'Meadow.blend'));s=bpy.context.scene;h.sc=s;s.render.use_persistent_data=True;s.cycles.samples=3;s.cycles.max_bounces=2;camera((-8.25,.28,.69),11.9,36)
    for j in range(0,60,3):s.frame_set(j);h.snap(log/('Walk%02d'%j),800,450)
