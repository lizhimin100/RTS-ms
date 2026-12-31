"""Run with project .forge Python. 0..3 selects scene. Use --replace for regeneration only on unedited outputs."""
import bpy,sys,os,json,random,math,numpy as np,time
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parent.parent;sys.path.insert(0,str(base))
from soil import bake
from kit import props
names=['Planning_Camp','Battle_Forest_Clearing','Battle_Forest_Canyon','Battle_Forest_Trail']
slots=[((j-(n-1)/2)*8.3,y) for n,y in [(5,4.15),(4,-4.15)] for j in range(n)]
cells=json.loads((root/'批次记录/R01A/cells.json').read_text(encoding='utf-8-sig'))

def smooth(x):
    a=max(0,min(1,x));return a*a*(3-2*a)

def terrain(x,y):
    wave=sin(x*.35+y*.47)+.55*cos(.93*x-.47*y)+.34*sin(x*1.65+y*.73)
    if k==0:
        return smooth((y-10.5)/3.8)*(.91+.22*wave)+smooth((y-15)/3)*(1.31+.23*wave)+smooth((abs(x)-21)/3.5)*smooth((y+7.4)/4)*(.91+.23*wave)
    if k==2:
        return smooth((y-11.6)/3.1)*(2.82+.59*wave)+smooth((y-15.3)/3.2)*(1.56+.31*wave)+smooth((abs(x)-31)/3.6)*smooth((y+8.8)/5.5)*(1.9+.52*wave)
    return smooth((y-10)/6.8)*((1.6 if k==3 else 1.1)+.42*wave)+smooth((y-17)/7)*(.98+.4*wave)

def height(x,y):
    a=math.floor(x*2)*.5;b=math.floor(y*2)*.5;u=(x-a)*2;v=(y-b)*2
    if u+v<1:return (1-u-v)*terrain(a,b)+u*terrain(a+.5,b)+v*terrain(a,b+.5)
    return (u+v-1)*terrain(a+.5,b+.5)+(1-u)*terrain(a,b+.5)+(1-v)*terrain(a+.5,b)

def surface():
    bake(root,out,k,W,D,slots,roots)
    m=bpy.data.meshes.new('Ground');v=[];f=[];n=4*W+1
    for j in range(4*D+1):
        y=-D+j*.5
        for i in range(n):
            x=-W+i*.5;a=len(v);v.append((x,y,terrain(x,y)))
            if i<n-1 and j<4*D:f.extend([(a,a+1,a+n),(a+n,a+1,a+n+1)])
    m.from_pydata(v,[],f);m.update();uv=m.uv_layers.new(name='Ground_UV')
    uv.data.foreach_set('uv',[c for tri in f for a in tri for c in ((v[a][0]+W)/(W*2),(v[a][1]+D)/(D*2))]);m.polygons.foreach_set('use_smooth',[True]*len(f))
    mat=bpy.data.materials.new('G01A | '+name);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    for part in ['Base','ORM']:
        image=bpy.data.images.load(str(out/('Ground_'+part+'.png')));image.name=name+'_'+part
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image;tex.location=(-830,230 if part=='Base' else -120)
        if part=='Base':nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
        else:
            image.colorspace_settings.name='Non-Color';sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-485,-140);nt.links.new(tex.outputs[0],sep.inputs[0]);nt.links.new(sep.outputs[1],bs.inputs['Roughness']);nt.links.new(sep.outputs[2],bs.inputs['Metallic'])
        image.pack();image.filepath='//Ground_'+part+'.png';image.packed_files[0].filepath=image.filepath
    m.materials.append(mat);o=bpy.data.objects.new('Terrain',m);layers['Terrain'].objects.link(o)

def export(path,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_texcoords=True,export_normals=True,export_yup=True,export_animations=False,export_lights=False,export_cameras=False,export_extras=False,export_vertex_color='ACTIVE')

def put(item,x,y,s=1,rot=None,z=0,group=None):
    if group is None:group='South' if y<-8 else 'North' if y>=9 else 'Flanks'
    if rot is None:rot=U(-pi,pi)
    sx,sy,sz=s if isinstance(s,tuple) else (s,s,s)
    if item in ['Crown','Strike','Shoal']:
        for idx,dx,dy,dz,yaw,sz0 in cells['layouts'][item]['rows']:
            put(cells['kinds'][idx],x+sx*dx*cos(rot)-sy*dy*sin(rot),y+sx*dx*sin(rot)+sy*dy*cos(rot),(sx*sz0,sy*sz0,sz*sz0),rot+math.radians(yaw),z+dz*sz,group)
        return
    if item in ['Fir','Oak']:z-=.107*sz
    elif item in ['ROCK_A','ROCK_B','ROCK_C']:z-=.036*sz
    o=bpy.data.objects.new(item,bank[item]);layers[group].objects.link(o)
    o.location=(x,y,z+height(x,y));o.rotation_euler[2]=rot;o.scale=(sx,sy,sz)
    if item in herb:grasses[group].append(o)
    else:
        r={'Fir':1.18,'Oak':1.35,'ROCK_A':1.71,'ROCK_B':1.64,'ROCK_C':1.51,'Chip':.4,'Flake':.3,'Hazel':.53}.get(item,.61)
        roots.append((x,y,r*sx))
    placements.append([group,item,round(x,5),round(y,5),round(o.location.z,5),round(rot,5),round(sx,5),round(sy,5),round(sz,5)])

def plant():
    for j in range(3):
        x=-W+2+U(0,2)
        while x<W-1:
            y=[14.4,18.2,22][j]+1.21*sin(.35*x+j*2)+U(-.72,.74)
            prob=[.53,.56,.84,.69][k]
            fir=R.random()<prob;s=U(.66,1.03)+.105*j
            if k==2:y+=2.89 if j==0 else 1.21
            if k==0 and j==0:y+=.51
            if k==1 and j==0 and -7<x<3:y+=1.16
            if k==3 and j==0 and 6<x<14:y+=1.38
            if R.random()>.10:put('Fir' if fir else 'Oak',x,y,(s,s,s*U(.9,1.19)))
            x+=U(2.5,4.31) if j==0 else U(2.15,3.95)
    if k==0:
        for sign in [-1,1]:
            for j,y in enumerate([-4.9,-1,2.8,6.5,10]):put('Fir' if j%2==0 else 'Oak',sign*U(23.4,24.8),y,U(.66,.96))
            for j in [0,1,2,4,5]:put('Fence',sign*(2.71+j*3.03),9.65+U(-.12,.12),1,U(-.071,.071))
            for j in [0,1,2,4]:put('Fence',sign*21.25,7.79-j*3.03,.97,pi/2+U(-.04,.04))
            for x,y in [(1.11,9.41),(19.6,9.18),(20.77,-1.42)]:put('Pennon',x*sign,y,1.12,-.12*sign)
            for x,y in [(18.3,-4.41),(19.35,-4.44),(18.87,-5.52),(10.24,9.19)]:put('ProvisionBox',x*sign,y,.97,U(-.18,.18))
            for x,y in [(17.45,-5),(19.73,-5.55),(11.21,9.12),(11,10)]:put('Cask',x*sign,y,U(.88,1.03))
            for x,y in [(23.4,-3.7),(23.5,5.7),(20.9,12)]:put('Crown',x*sign,y,U(.76,1.15))
            put('Strike',sign*10.9,12.53,1.16)
        put('FallenAlder',-5.4,11.58,1,.21)
    if k==1:
        for x,y,s,t in [(-28,11.81,1.15,'Strike'),(-19,12.3,1.23,'Crown'),(-7.6,11.55,.86,'Shoal'),(9.11,12.6,1.52,'Strike'),(23,12.71,1.24,'Crown'),(30,11.21,.74,'Strike')]:put(t,x,y,s)
        for x,y,a in [(-23.1,10.97,.26),(-3.6,11.24,-.29),(17.5,10.89,.19)]:put('FallenAlder',x,y,1.12,a)
        for x in [-31,-12.4,2.29,14.46,27.53]:put('Oak',x,12.1,U(.7,.86))
    if k==2:
        x=-35
        while x<36:
            s=U(1.14,1.74);y=14.41+U(-.53,.77)+.46*sin(x*.49)
            put('Crown' if R.random()<.52 else 'Strike',x,y,(s,s*.85,s*1.24),U(-pi,pi),-.12)
            put('ROCK_B',x+1.68,y-1.2,(U(1.12,1.88),1.21,U(1.06,2.91)),U(-pi,pi),-.19)
            if R.random()>.25:put(R.choice(['ROCK_A','ROCK_C']),x,U(11.21,12.44),(U(.72,1.42),.93,U(.57,1.86)),U(-pi,pi))
            x+=U(3.11,5.6)
        for sign in [-1,1]:
            for j in range(4):put('Crown' if j<2 else 'Strike',sign*(33.44+.26*j),8-j*4.47,(1.19,1.12,1.68-j*.27),U(-.2,.2))
    if k==3:
        for x in [-30,-28,-17,-6,8,14,23,31]:put('Milestone',x,U(9.92,10.49),U(.71,1.12))
        for x in [-22.24,3.75,26.21]:
            put('Waypost',x,10.1,1.13,U(-.17,.23));put('SplitFence',x+2.33,10.92,.99,U(.05,.26));put('Fence',x+5.41,11.14,1,U(-.1,.3))
        for x in [-31,-15,1,15,22]:put('Strike',x,U(11.57,12.25),.92)
        for x in [-10,10]:put('FallenAlder',x,11.17,.96,U(-.26,.26))
    for i in range(40 if k!=2 else 17):
        x=U(-W+1,W-1);y=U(11.06,13.42)
        if k==0 and abs(abs(x)-11)<2:continue
        put('Hazel',x,y,U(.55,1.33))
    for j in range(2):
        for i in range([24,31,43,33][k]):
            x=U(-W+1.54,W-1.54);y=U(-22,-10.14) if j==0 else U(10.11,12.13)
            if j==0 and i%4==0:put('ROCK_A',x,y,(U(.68,1.14),.69,U(.31,.49)),U(-.32,.32))
            for q in range(R.randint(3,7)):
                put(R.choice(['Chip','Flake']),x+U(-1.03,1.03),y+U(-.55,.55),U(.23,.89))
        for i in range(125):
            x=U(-W+1,W-1);y=U(-22,-10.07) if j==0 else U(10.09,13.36)
            for q in range(R.randint(3,7)):
                t=R.choice(['Fan','Fan','Clover','Rush','Star','Oat']);s=U(.45,.86) if j==0 and t=='Oat' else U(.73,1.9)
                put(t,x+U(-.57,.57),y+U(-.54,.54),s)

def setup():
    scene.world=bpy.data.worlds.new('Sky');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.69,.81,1,1);bg.inputs[1].default_value=.81
    sun=bpy.data.lights.new('Late Summer','SUN');sun.energy=2.35;sun.color=(1,.896,.718);sun.angle=.21
    lum=bpy.data.objects.new('Evening',sun);scene.collection.objects.link(lum);lum.rotation_euler=Vector((.56,.49,-1)).to_track_quat('-Z','Y').to_euler();lum.location=(0,0,22)
    for a in [40,50,45]:
        c=bpy.data.cameras.new(str(a));cam=bpy.data.objects.new('Ref_South_'+str(a),c);scene.collection.objects.link(cam);t=math.radians(a);cam.location=(0,-75*cos(t),75*sin(t));cam.rotation_euler=(pi/2-t,0,0);c.type='ORTHO';c.ortho_scale=50 if k==0 else 66;c.clip_end=170;scene.camera=cam
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.render.engine='CYCLES';scene.cycles.samples=4;scene.cycles.max_bounces=2;scene.cycles.use_denoising=True
    scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.filepath='//South_45.png';scene.render.threads_mode='FIXED';scene.render.threads=5
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.shading.color_type='TEXTURE'

def check():
    bpy.context.view_layer.update();lims=[.6,.5,.55,.5];report={};minx,miny=[20.1,7.65] if not k else [30,9]
    for g,l in layers.items():
        total=0;mins=[];maxs=[];intersect=[];zmax=-100;examples=[]
        for o in l.objects:
            m=o.data;total+=sum(len(p.vertices)-2 for p in m.polygons)
            vs=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',vs);M=np.array(o.matrix_world,dtype='f');p=vs.reshape(-1,3)@M[:3,:3].T+M[:3,3];lo=p.min(axis=0);hi=p.max(axis=0);mins.append(lo);maxs.append(hi)
            if g=='Terrain':
                core=p[(abs(p[:,0])<=minx+.5)&(abs(p[:,1])<=miny+.5)];assert abs(core[:,2]).max()==0
            elif any(lo[0]<=a+dx and hi[0]>=a-dx and lo[1]<=b+dy and hi[1]>=b-dy for a,b,dx,dy in ([(a,b,3.5,3.5) for a,b in slots] if k==0 else [(0,0,30,9)])):intersect.append((o.name,lo.tolist(),hi.tolist()))
            below=p[p[:,1]<-miny];
            if len(below):zmax=max(zmax,float(below[:,2].max()))
        if len(mins):
            report[g]=dict(objects=len(l.objects),triangles=total,min_xyz=np.min(mins,axis=0).tolist(),max_xyz=np.max(maxs,axis=0).tolist(),core_overlaps=intersect,south_peak=None if zmax==-100 else zmax)
            print(g,report[g],flush=True);assert not intersect and zmax<=lims[k],g
    info=dict(scene=name,units='Blender m XYZ; GLTF x,z,-y',core_half_extents=[minx,miny],south_limit=lims[k],slots=slots if k==0 else [],groups=report,total_triangles=sum(v['triangles'] for v in report.values()),order='module asset x y z yawRad sx sy sz',placements=placements)
    (out/'Layout.json').write_text(json.dumps(info,ensure_ascii=False),encoding='utf-8')

def build():
    global scene,R,U,roots,placements,layers,bank,herb,grasses,W,D
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    W,D=(30,32) if k==0 else (40,36);scene=bpy.context.scene;scene.name=name;scene.unit_settings.system='METRIC';R=random.Random(6453+k);U=R.uniform;roots=[];placements=[]
    layers={};grasses={};bank=props();herb=['Fan','Rush','Star','Oat','Clover']
    for key in ['Terrain','North','South','Flanks']:
        l=bpy.data.collections.new(key);scene.collection.children.link(l);layers[key]=l;grasses[key]=[]
    for grp,choices in [('G01A',herb),('F00C',['Oak','Fir']),('R01A',cells['kinds'])]:
        for item in choices:
            bpy.ops.import_scene.gltf(filepath=str(root/'候选交付'/grp/(item+'.glb')),import_pack_images=True)
            o=bpy.context.selected_objects[0];bank[item]=o.data
            if item in herb:o.data.materials[0]=bank['Fan'].materials[0]
            if item=='Fir':o.data.materials[0]=bank['Oak'].materials[0]
            bpy.data.objects.remove(o,do_unlink=True)
    if k==0:
        d=base/'Props';d.mkdir(exist_ok=True)
        for item,m in bank.items():
            o=bpy.data.objects.new(item,m);scene.collection.objects.link(o);export(d/(item+'.glb'),[o]);bpy.data.objects.remove(o,do_unlink=True)
    plant();print('Planted',len(placements),flush=True)
    for g,arr in grasses.items():
        if not arr:continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in arr:o.select_set(True)
        o=arr[0];o.data=o.data.copy();bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o.name=g+'_Meadow';bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    surface();setup();check()
    for g,l in layers.items():
        if len(l.objects):
            from roots import normalize
            target=out/'modules'/(g+'.glb');export(target,list(l.objects));normalize(target)
    allmesh=[o for o in scene.objects if o.type=='MESH'];o=bpy.data.objects.new(name,None);scene.collection.objects.link(o)
    for ob in allmesh:ob.parent=o
    bpy.context.view_layer.update();export(out/(name+'.glb'),allmesh+[o]);bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),relative_remap=False,compress=True)
    print('READY',name,flush=True)
    if '--render' in sys.argv:bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    for k in [int(x) for x in sys.argv[1:] if x.isdigit()] or range(4):
        name=names[k];out=base/name
        if (out/(name+'.blend')).exists() and '--replace' not in sys.argv:raise RuntimeError('Use a fresh C branch to protect edits')
        (out/'modules').mkdir(parents=True,exist_ok=True);build()
