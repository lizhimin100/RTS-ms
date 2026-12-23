"""H01B | shared H-B pattern. Additional pieces, reversible poses, F00C-only."""
import sys, json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import human as t
from resident import *
from mathutils import Matrix as M
src,out,img,log=t.src,t.out,t.img,t.log
names=['HUMAN_BASE_01','Field','Smith','Scout','Courier']
# head yaw, pitch, shoulder roll, weight transfer, step, left & right shoulder swing and elbow flexion
poses=[(-10,3,3,29,46,(-6,16),(8,10)),(14,6,-4,-34,-70,(-9,24),(3,12)),(-14,-3,-3,-25,55,(10,12),(-7,41)),(19,-6,4,34,96,(-9,36),(12,17)),(-6,8,2,21,-86,(4,19),(-5,53))]
def R(a,ax):return M.Rotation(radians(a),3,ax)
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def build(i):
    t.studio();palette();vis,ref,loc=make('B');pins={o.name:o.location.copy() for o in loc.objects};q=Pattern()
    if i==1:
        def brim(p,a,j):
            x,y,z=p;return x,y,z+(sin(3*a)*7+6*sin(a)+9*cos(a))*max(0,1-j/5)
        q.lathe([(1696,228,236,0,-10),(1703,235,242,0,-10),(1713,231,238,0,-10),(1736,147,156,0,-10),(1741,137,140,0,-10),(1803,114,121,0,-10),(1828,96,105,0,-10),(1837,69,74,0,-10)],L,lambda k,j:['875324','c28a40','e1b355','f0c971','dbac56','e7ba68','efc975'][k],32,1,brim)
        q.lathe([(1742,140,145,0,-10),(1767,132,137,0,-10)],D,'82452a',28);q.finish('40 | Straw hat',vis)
    if i in [1,2]:
        q=Pattern();c='77422b' if i==2 else '657c4b';rows=[]
        for z,w,d,f in [(686,184,131,21),(710,185,136,12),(806,182,168,0),(902,164,154,0),(989,142,143,0),(1053,136,142,0),(1110,139,148,0),(1270,117,157,0),(1295,112,156,0)][:9 if i==2 else 5]:
            rows.append([(w*x,-d+48*x*x,z+f*x*x) for x in [-1,-.75,-.5,-.25,0,.25,.5,.75,1]])
        q.shell(rows,D if i==2 else P,c,join=False,cap=False)
        if i==2:
            for s in [-1,1]:
                q.cord([(93*s,-137,1262),(103*s,-133,1353),(124*s,-84,1417),(138*s,0,1431),(131*s,97,1401),(85*s,139,1274),(53*s,131,1030)],[(17,6)]*7,D,'603728',8,(s,0,0));q.orb((93*s,-139,1277),(8,5,8),F,'daa65e')
        q.lathe([(855,86,17,12,-165),(869,98,21,12,-165),(934,99,22,12,-158),(945,98,23,12,-158)],D,'9e6539' if i==2 else '926337',12,.54)
        apron=q.finish('41 | Work apron',vis);mod=apron.modifiers.new('Thickness','SOLIDIFY');mod.thickness=.005;mod.use_even_offset=False;bpy.context.view_layer.objects.active=apron;bpy.ops.object.modifier_apply(modifier=mod.name)
    if i==2:
        q=Pattern();q.lathe([(1673,122,138,0,-9),(1707,125,141,0,-9),(1727,129,142,0,-7),(1789,120,124,-8,5),(1819,90,95,-24,16),(1826,51,54,-38,20)],P,lambda k,j:'823e2c' if k<2 else 'a15136',22);q.finish('40 | Felt cap',vis)
    if i==3:
        for o in vis.objects:
            if o.name.startswith('20 |'):
                for f in o.data.polygons:
                    if f.center.z>1.05:
                        for idx in f.loop_indices:o.data.color_attributes['Tint'].data[idx].color=rgba('608963')
        # Keep the front clear for the blue scarf. Back cape hangs from the shoulders.
        q=Pattern();q.lathe([(832,258,30,0,201),(864,251,34,0,199),(1140,218,47,0,169),(1350,202,55,0,116),(1415,153,50,0,68)],P,lambda j,k:'394c35' if j==0 else '496447',24,.81);q.finish('42 | Ranger mantle',vis);q=Pattern();q.lathe([(1677,118,139,0,-8),(1712,136,152,-1,-8),(1750,141,147,-7,0),(1804,111,123,-21,7),(1835,70,84,-51,35),(1829,22,29,-97,42)],P,lambda k,j:'334531' if k==0 else '46634b',20);q.finish('40 | Trail cap',vis)
    if i==4:
        q.cord([(-165,-94,962),(-105,-121,1053),(0,-153,1183),(109,-143,1331),(137,-86,1416),(136,0,1430),(117,98,1397),(0,153,1235),(-162,91,971)],(19,7),D,'804a2a');q.lathe([(776,110,44,-124,-153),(796,126,52,-124,-153),(945,124,52,-124,-143),(964,107,42,-124,-143)],D,'935427',16,.48);q.lathe([(886,123,54,-124,-151),(955,129,57,-124,-147),(974,115,51,-124,-147)],D,'b4773c',16,.5);q.orb((-124,-211,898),(13,6,13),F,'d5a458');q.finish('43 | Dispatch pouch',vis)
    yaw,pitch,roll,shift,step,left,right=poses[i];C=V((0,0,1.02));neck=V((0,0,1.48));lean=R(roll,'Y');tilt=R(yaw,'Z')@R(pitch,'X')@R(-roll*.55,'Y');offset=V((shift*.001,0,-.005));obs=list(vis.objects)
    for o in obs:
        name=o.name;kind=int(name[:2]);sg=1 if name.endswith('.L') else -1;side='L' if sg==1 else 'R';a,b=left if sg==1 else right
        # hand-placed shell refinements before the reversible pose
        for v in o.data.vertices:
            x,y,z=v.co
            if kind==31:
                k=smooth((z-.705)/.095);v.co.x-=sg*.014*k;v.co.y*=1-.19*k
            if kind==41 and z>1.015 and y<0:v.co.y-=.026*smooth((z-1.015)/.075)
            if kind==12 and i in (2,3):v.co.y*=1-.13*smooth((z-1.64)/.048)
            if kind==42:v.co.z-=.106*smooth(-y/.14);v.co.x*=1.12
            if kind==21:v.co.x*=1.09;v.co.y*=1.12;v.co.z-=.026*smooth((1.4-z)/.13)
            if kind==23:v.co.z-=.028*smooth((z-1.28)/.14)*smooth((abs(x)-.133)/.122)
            if kind==20:
                ang=math.atan2(x,-y);f=.019*sin(8*ang+3*z)+.011*sin(5*ang-5*z);v.co.y*=1+f;v.co.x*=1+f*.6
            if kind==11 and z<1.564:v.co.z-=(.001+i*.0007)*smooth(abs(x)/.027)
        # local tint, exportable as COLOR_0
        tint=o.data.color_attributes['Tint'];changes={H:[(.84,.78,.75),(1.38,1.2,.9),(.42,.48,.5),(.69,.52,.43),(1.41,.84,.65)][i],S:[(1,.94,.89),(.85,.72,.63),(.74,.61,.52),(.94,.9,.87),(1,.86,.8)][i],L:[(1,.96,.88),(.97,.8,.53),(.45,.55,.67),(.7,.79,.66),(.89,.55,.36)][i]}
        for f in o.data.polygons:
            m=o.data.materials[f.material_index].name
            if m in changes and kind<40:
                for k in f.loop_indices:
                    u=tint.data[k];u.color=tuple(x*y for x,y in zip(u.color,changes[m]))+(1,)
        o.shape_key_add(name='Basis');key=o.shape_key_add(name='At ease');key.value=1
        for v in key.data:
            p=v.co.copy()
            if kind in (31,32):
                blend=smooth((p.z-.22)/.65);p.x+=offset.x*blend;p.z+=offset.z*blend;p.y+=sg*step*.001*(1-blend);v.co=p;continue
            if kind in (10,11,12,40):p=neck+tilt@(p-neck)
            if kind in (23,30):
                sh=pins['Shoulder.'+side];el=pins['Elbow.'+side];w=smooth((sh.z-p.z+.035)/.161);f=smooth((el.z-p.z+.06)/.12);p=el+R(-b*f,'X')@(p-el);p=sh+R(-a*w,'X')@R((18 if i!=3 else 14)*sg*w,'Y')@(p-sh)
            v.co=C+lean@(p-C)+offset
    t.cam(17,7,1.96);t.sc.render.resolution_x=t.sc.render.resolution_y=1024;t.sc['pattern']='H-B / 6.15 / 1.80 m';t.sc['instructions']='All At ease keys to 0 = neutral. 40-43 = optional kit.';bpy.context.view_layer.update();t.save(src/(names[i]+'.blend'))
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=obs[0]
    for o in obs:o.select_set(True)
    bpy.ops.object.join();ob=bpy.context.object;ob.name=names[i];ob.data.name='H-B '+names[i];ob.data.shape_keys.key_blocks[1].value=1
    bpy.ops.export_scene.gltf(filepath=str(out/(names[i]+'.glb')),export_format='GLB',export_yup=True,use_selection=True,export_animations=False,export_morph=True,export_vertex_color='ACTIVE')

def read(i):
    file=out/(names[i]+'.glb');raw=file.read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);pr=g['meshes'][0]['primitives'];assert all('COLOR_0' in a['attributes'] and len(a['targets'])==1 for a in pr)
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(file));o=next(o for o in bpy.context.selected_objects if o.type=='MESH');key=o.data.shape_keys.key_blocks[1];assert key.value>.99
    d=t.geometry([o]);d['pose']=key.name;d['weight']=key.value;d['posedBounds']=[list(map(min,zip(*(v.co for v in key.data)))),list(map(max,zip(*(v.co for v in key.data))))];d['bytes']=len(raw);print(names[i],d,flush=True);assert d['degenerate']==d['badNormals']==0 and abs(d['posedBounds'][0][2])<.0001
    return o,d
if t.job=='make':
    for p in (src,out,img,log):p.mkdir(exist_ok=False)
    for i in range(5):build(i)
if t.job=='check':
    report={}
    for i,n in enumerate(names):
        t.studio();o,report[n]=read(i);t.cam(15,7,2.05,(0,0,.91));t.snap(out/n)
        if not i:
            t.sc.render.resolution_x=t.sc.render.resolution_y=1024;t.save(src/'Readback.blend');o.data.shape_keys.key_blocks[1].value=0;t.snap(img/'Neutral')
    (log/'check.json').write_text(json.dumps(report,indent=2))
if t.job=='river':
    bpy.ops.wm.open_mainfile(filepath=str(t.root/'生产源/F00C/River.blend'));sc=t.sc=bpy.context.scene;cs=bpy.data.collections;assert len(cs['03 | Canopy'].objects)==115 and len(cs['04 | Outcrops'].objects)==111 and not cs['07 | Living ground'].hide_render and cs['02 | Meadow + ford'].hide_render
    crew=cs['05 | Travellers + span'];guides=sorted([o for o in crew.objects if o.name.startswith('Guide.')],key=lambda o:o.name);assert len(guides)==5
    for i,g in zip([0,1,2,3,4],guides):
        o,_=read(i);o.matrix_world=g.matrix_world.copy();g.hide_render=g.hide_viewport=True
        if crew not in o.users_collection:crew.objects.link(o)
        for c in list(o.users_collection):
            if c!=crew:c.objects.unlink(o)
        bpy.context.view_layer.update();assert abs(g.matrix_world.to_euler().z-o.matrix_world.to_euler().z)<1e-4
    sc.cycles.samples=6;sc['source']='F00C | 115 trees / 111 outcrops';t.cam(-5,42,17.1,(-1,.34,.89),'Arrival');t.save(src/'F00C_Five.blend');t.snap(img/'07_Five',1920,1080)
    for w in (40,64,80):sc.camera=bpy.data.objects['Bay_48_'+str(w)];t.snap(img/('08_'+str(w)),1600,900)
    t.cam(20,29,8.8,(-6.8,1.35,1.52),'Grove');t.snap(img/'Grove',1600,960)
    t.cam(5,17,5,(0,0,1.15),'Meeting');t.snap(img/'Meeting',1440,900)
    q=Pattern();q.fn=lambda p:V(p)*1000
    for a,b in [((-8,-2,.022),(-4,-2,.022)),((-4,-2,.022),(-4,2,.022)),((-4,2,.022),(-8,2,.022)),((-8,2,.022),(-8,-2,.022))]:q.cord([a,b],.023,S,'fff4bc',6,(0,0,1))
    x=q.finish('4m frame',crew);m=bpy.data.materials.new('Ruler');m.diffuse_color=(1,.88,.5,1);x.data.materials[0]=m;t.cam(24,40,20.8,(-4.5,1.65,1.81),'Scale');t.snap(img/'09_Scale',1920,1200)
