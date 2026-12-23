# Blender -b --factory-startup --python-exit-code 1 -P build.py -- <new_tag>
from pathlib import Path
import sys,json,re
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'公共组件与材质'))
from forms import *
tag=sys.argv[sys.argv.index('--')+1];assert re.fullmatch('[A-Za-z0-9_-]+',tag)
src,out,img,log=[root/x/tag for x in ['生产源','候选交付','预览场景','批次记录']]
assert not any(p.exists() for p in (src,out,img,log)), 'Choose a NEW version; never overwrite a blend'
for p in (src,out,img,log):p.mkdir()
meta={'blender':bpy.app.version_string,'python':sys.version,'seed':42317,'models':{},'views':{}}
def col(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def init():
    global s,rig
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;rig=col('00 | DAYLIGHT + CAMERAS');s.unit_settings.system='METRIC'
    s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=True
    s.render.resolution_percentage=100;s.render.resolution_x=1600;s.render.resolution_y=900;s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.34
    w=s.world=bpy.data.worlds.new('Overcast skylight');w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.66,.81,1,1);bg.inputs[1].default_value=.76
    sun=bpy.data.lights.new('Honey sunlight','SUN');sun.energy=3.55;sun.angle=.175;sun.color=(1,.88,.692);o=bpy.data.objects.new('Sun',sun);rig.objects.link(o);o.location=(-9,-6,12);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def cam(name,p,w,el=48,yaw=24):
    c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=w;c.sensor_fit='HORIZONTAL';c.clip_end=400
    o=bpy.data.objects.new(name,c);rig.objects.link(o);a=math.radians(yaw);e=math.radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));o.location=V(p)+100*d;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();s.camera=o
    corners=c.view_frame(scene=s);width=max(v.x for v in corners)-min(v.x for v in corners);height=max(v.y for v in corners)-min(v.y for v in corners);assert abs(width-w)<1e-4 and abs(height/w-9/16)<1e-5
    meta['views'][name]=dict(target=p,yaw=yaw,pitch=el,width=width,height=height,ground_depth=height/sin(e));return o
def save(p):
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_perspective='CAMERA';sp.camera=s.camera
    bpy.ops.wm.save_as_mainfile(filepath=str(p))
def dims(o):
    a=[tuple(v.co) for v in o.data.vertices];lo=[min(t) for t in zip(*a)];hi=[max(t) for t in zip(*a)];return lo,hi,[y-x for x,y in zip(lo,hi)]
def place(o,c,p,scale=1,rz=0):
    a=o.copy();c.objects.link(a);a.location=p;a.scale=(scale,)*3;a.rotation_euler.z=rz;return a
def texture(h,light,k):
    m=mat(h);nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexNoise');t.location=(-750,160);t.inputs['Scale'].default_value=k;t.inputs['Detail'].default_value=2.4
    g=nt.nodes.new('ShaderNodeNewGeometry');g.location=(-980,160);nt.links.new(g.outputs['Position'],t.inputs['Vector']);r=nt.nodes.new('ShaderNodeValToRGB');r.location=(-505,160);r.color_ramp.elements[0].position=.24;r.color_ramp.elements[1].position=.76
    for i,v in enumerate([h,light]):r.color_ramp.elements[i].color=rgb(v)
    nt.links.new(t.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
def strip(q,rows,colors):
    b=len(q.v);n=len(colors)+1
    for i,row in enumerate(rows):
        q.v.extend(row)
        if i:
            for j,h in enumerate(colors):
                a=b+(i-1)*n+j;q.face([a,a+1,a+n+1,a+n],h)
init();lib=col('01 | SOURCE at origin - hidden');assets={}
for name,shape in [('Guide',person()),('Oak',tree(0)),('Fir',tree(1)),('Rock',rock(0)),('Spire',rock(1)),('Shelf',rock(2)),('Bridge',span())]:
    o=assets[name]=shape.obj(name,lib);o['stage']='ART_FOUNDATION_00A / BLOCKOUT';o['axis']='Blender -Y = south / glTF +Z';o['reference']='bank level 0' if name=='Bridge' else 'footprint'
    if name not in ['Guide','Rock','Oak','Bridge']:continue
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.context.view_layer.update();lo,hi,size=dims(o)
    meta['models'][name]=dict(min=lo,max=hi,xyz=size,triangles=sum(len(p.vertices)-2 for p in o.data.polygons),materials=[m.name for m in o.data.materials]);assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_extras=True)
bpy.ops.object.select_all(action='DESELECT');lib.hide_render=lib.hide_viewport=True
land=col('02 | Meadow + ford');plants=col('03 | Canopy');stones=col('04 | Outcrops');crew=col('05 | Travellers + span');dressing=col('06 | Ripples reeds wildflowers')
def river(y):return (4.7*sin(.236*y)+1.45*sin(.49*y))*(1-math.exp(-.042*y*y))
def half(y):return 2.69+.36*sin(y*.6)+.64*(1-cos(.36*y))+.13*sin(y*2.32)
def bank(y,a):return river(y)+a*half(y)
def track(x):return (1-math.exp(-max(0,abs(x)-4)**2*.055))*(3.2*sin(.33*x-1.63)+.19*x)
texture('699743','A8BA54',.159);texture('BB905B','DFBA7F',.83);texture('237F83','46B6AC',.29)
q=Shape();ys=[j*.25 for j in range(-256,257)];rows=[]
for y in ys:
    l,r=bank(y,-1),bank(y,1);z=-.2
    rows.append([(-68,y,0),(l-.52,y,0),(l-.24,y,-.055),(l,y,-.2),(l+.32,y,z),(l+.77,y,z),(r-.77,y,z),(r-.32,y,z),(r,y,z),(r+.24,y,-.055),(r+.52,y,0),(68,y,0)])
strip(q,rows,['699743','92A04D','AB885B','72BD9D','4CAFA1','237F83','4CAFA1','72BD9D','AB885B','92A04D','699743']);q.obj('Banks | datum 0.00 | water -0.20',land)
q=Shape()
for a in [-1,1]:
    rows=[]
    for j in range(241):
        x=a*(3.89+j*.25);y=track(x);k=.94+.12*sin(x*1.2)+R.uniform(-.09,.09);rows.append([(x,y+a*d,.004) for d in [-k-.118,-k,k,k+.118]])
    strip(q,rows,['B5A15E','BB905B','B5A15E'])
q.obj('Ochre footpath',land)
place(assets['Bridge'],crew,(0,0,0))
for x,y,z,a in [(-.84,.21,.186,1.27),(.95,-.32,.186,-1.23),(-6.05,-.15,.004,.85),(-7.75,1.59,0,.43),(5.64,-.25,.004,-.77)]:place(assets['Guide'],crew,(x,y,z),1,a)
# Main 40 x 40 m staging; sparse continuation outside the core for wide lenses.
groups=[(-10,4.4,0,1),(-14,6,1,1.09),(-16,3,0,.76),(-11,9.6,1,.81),(-15,11,0,1.12),(-18,8,1,.91),(-17,-8,1,.96),(-13.3,-10,0,.94),(-19,-12,1,1.11),(-10,-13,1,.76),(9,7,1,1),(12.7,6.1,0,.98),(13.6,10,1,.91),(17,8.4,1,1.15),(18,4.8,0,.79),(7.7,-6.2,0,.86),(11.6,-8.5,1,1.1),(14,-6.3,1,.82),(16,-10,0,1.02),(6.2,-11.1,1,.74),(-4,13,0,.9),(-7,16,1,.89)]
for _ in range(76):
    x,y=R.uniform(-42,42),R.uniform(-36,36)
    if max(abs(x),abs(y))<19:continue
    for j in range(R.randrange(2,6)):
        u,v=x+R.uniform(-4,4),y+R.uniform(-4,4)
        if abs(u-river(v))>half(v)+1.67 and abs(track(u)-v)>2.5 and all((u-X)**2+(v-Y)**2>9 for X,Y,*_ in groups):groups.append((u,v,R.randrange(2),R.uniform(.65,1.23)))
for x,y,i,k in groups:place(assets[['Oak','Fir'][i]],plants,(x,y,0),k,R.uniform(-pi,pi))
for x,y,i,k in [(-9,2.54,0,1),(-10.6,2.17,2,.55),(-8.7,3.78,1,.86),(-6,-4,2,.92),(6.2,3.37,0,.87),(7.5,3.74,1,1),(9,3.46,2,.64),(-13,-6,1,1.2),(11,-4,2,.96),(-2,8,1,1.5)]:place(assets[['Rock','Spire','Shelf'][i]],stones,(x,y,0),k,R.random()*pi)
for j in range(200):
    y=R.uniform(-34,34);a=R.choice([-1,1]);d=R.uniform(-.61,.85)
    if abs(y)>1.83 and sin(y*1.7+a)>.02:
        place(assets[R.choice(['Rock','Spire','Shelf'])],stones,(bank(y,a)+a*d,y,-.31 if d<.34 else -.12),R.uniform(.15,.62),R.random()*tau)
q=Shape()
for j in range(630):
    y=R.uniform(-38,38);x=river(y)+R.uniform(-1,1)*(half(y)-.19);t=R.uniform(.08,.61);u=(river(y+.1)-river(y-.1))*5;b=len(q.v);q.v.extend([(x-u*t*.5,y-t*.5,-.193),(x+.04,y,-.193),(x+u*t*.5,y+t*.5,-.193),(x-.012,y,-.193)]);q.face(range(b,b+4),R.choice(['99DBC1','67C7B8','61B8B1']))
q.obj('Water glints | static',dressing)
q=Shape()
for j in range(3600):
    x=R.uniform(-32,32);y=R.uniform(-28,28);dist=abs(x-river(y))-half(y)
    if dist<.42 or abs(track(x)-y)<1.15:continue
    near=dist<1.04
    if not near and sin(x*1.24)+sin(y*1.48)<.28:continue
    h=R.choice(['86AB3B','739535','ABBC49','A1B650']);k=R.uniform(.13,.32)*(1.7 if near else 1)
    for l in range(7):
        u=x+R.uniform(-.19,.19);v=y+R.uniform(-.19,.19);a=R.random()*tau;b=len(q.v);q.v.extend([(u-.043*cos(a),v-.043*sin(a),-.023),(u+.043*cos(a),v+.043*sin(a),-.023),(u+.137*sin(a),v-.137*cos(a),k*R.uniform(.38,1.14))]);q.face([b,b+1,b+2],h)
    if j%6==0:
        for l in range(3):q.gem((x+R.uniform(-.16,.16),y+R.uniform(-.16,.16),k*.67),(.058,.058,.058),'FFE4AB' if j%12 else 'FFC14E',.14,1)
q.obj('Sedges + meadow flecks',dressing)
for el,w in [(34,40),(62,40),(48,64),(48,80),(48,40)]:cam('Bay_%d_%d'%(el,w),(0,0,1),w,el)
cam('Trees',(-9,3,2.69),14.4,24,19);cam('Crossing',(0,0,.41),13,30,24);s.camera=bpy.data.objects['Bay_48_40'];save(src/'River.blend')
# Separate calibration stage; no measurement objects rendered in River.
init();stage=col('01 | SURFACES');guides=col('02 | GUIDES toggle eye + camera');props=col('03 | SCALE FIGURE');q=Shape();q.box((0,0,-.75),(120,120,.45),'D3D3BC');q.box((-2,0,-.245),(8,8,.49),'74935A');q.box((4,0,-.34),(4,8,.28),'3D9C9E');q.obj('Datum | 4 grass cells + 2 water cells',stage)
person().obj('Height 1.800 m',props).location=(-1.39,-.98,0);q=Shape();white='FFEDBC';ink='233F44'
for x in range(-6,3):q.box((x,0,.01),(.048 if (x+6)%4==0 else .014,8,.015),white,.002)
for y in range(-4,5):q.box((-2,y,.01),(8,.048 if y%4==0 else .014,.015),white,.002)
for j in range(8):q.box((j-5.5,-3.78,.039),(.993,.19,.044),white if j%2 else ink,.004)
for j in range(9):q.box((-2.03,-.98,.1+j*.2),(.078,.078,.2),white if j%2 else 'CA512F',.004)
for i,(x,y,z,h) in enumerate([(1.44,0,0,'CE4824'),(0,-1.55,0,'245480'),(0,0,1.42,'E1AB32')]):
    end=V((x,y,z));p=V((0,0,.052));q.rod(p,p+end,.024,.024,h);q.rod(p+end,p+end*1.16,.083,.003,h)
q.obj('Ticks 1m | height 0.2m steps | datum axes',guides)
for text,x,y,z,k in [('4 x 4 m',-4,2,.038,.57),('1 m',-5.5,-3.29,.044,.36),('0',-.29,.32,.04,.38),('+X  E',1.24,.38,.04,.30),('+Z  S',.1,-2.19,.04,.32),('Y  -0.20 m',4,0,-.186,.52),('Y   0.00 m',-4,-1.7,.05,.39),('1.80 m',-2.47,-.98,1.99,.28),('+Y',0,0,1.89,.32)]:
    f=bpy.data.curves.new(text,'FONT');f.body=text;f.align_x='CENTER';f.size=k;f.extrude=.004;f.materials.append(mat(white if z<1 else ink));o=bpy.data.objects.new(text,f);guides.objects.link(o);o.location=(x,y,z)
    if z>1:o.rotation_euler=(.62,0,.419)
cam('Datum',(0,0,.17),19.4,52);save(src/'Scale.blend')
(log/'source.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
