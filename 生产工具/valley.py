from pathlib import Path
import bpy,sys,json,math,re
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'公共组件与材质'))
from sunvale import *
tag,=sys.argv[sys.argv.index('--')+1:];assert re.fullmatch('[a-zA-Z0-9_-]+',tag)
src,out,img,log=[root/x/tag for x in ['生产源','候选交付','预览场景','批次记录']]
for p in (src,out,img,log):p.mkdir(exist_ok=False)
bpy.ops.wm.open_mainfile(filepath=str(root/'生产源/F00B/River.blend'));s=bpy.context.scene;stats=json.loads((root/'批次记录/F00B/geometry.json').read_text());rig,lib,land,trees,rocks,crew,dressing=list(s.collection.children);lib.hide_viewport=lib.hide_render=False;bpy.context.view_layer.update()
for i,n in enumerate(NAMES):
    o=bpy.data.objects[n];old=o.data;me=renew_tree(o,n) if i<2 else stone(i-2);objects=[a for a in s.objects if a.data==old]
    for ob in objects:ob.data=me;ob['stage']=tag+' / Sunvale';ob['seed']=71682+i if i<2 else 35041+i-2
    stats[n].update(seed=o['seed'],instances=len(objects)-1,bounds=[list(map(fn,zip(*(v.co[:] for v in me.vertices)))) for fn in (min,max)],tri=sum(len(f.vertices)-2 for f in me.polygons),materials=len(me.materials));print(n,stats[n],flush=True)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.context.view_layer.update()
    assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_yup=True,export_animations=False,export_extras=True,export_image_format='AUTO')
(log/'geometry.json').write_text(json.dumps(stats,indent=2));bpy.ops.object.select_all(action='DESELECT');lib.hide_viewport=lib.hide_render=True
# Use the old datum and shoreline. Vertex paint passes continuously from warm turf to damp soil.
def river(y):return (4.7*sin(.236*y)+1.45*sin(.49*y))*(1-math.exp(-.042*y*y))
def half(y):return 2.69+.36*sin(y*.6)+.64*(1-cos(.36*y))+.13*sin(y*2.32)
def track(x):return (1-math.exp(-max(0,abs(x)-4)**2*.055))*(3.2*sin(.33*x-1.63)+.19*x)
def distance(x,y):return abs(x-river(y))-half(y)
def smooth(x):v=sat(x);return v*v*(3-2*v)
def N(x,y,k):return noise.noise(V((x*k,y*k,2.42)))
def palette(h):return color(h)
from mathutils.kdtree import KDTree
anchors=[]
for ob in list(trees.objects)+list(rocks.objects):
    x,y,z=ob.location;tree=ob.name.startswith(('Oak','Fir'));anchors.append((x,y,(1.78 if tree else 1.45)*ob.scale.x,tree))
kdt=KDTree(len(anchors))
for i,(x,y,*_) in enumerate(anchors):kdt.insert((x,y,0),i)
kdt.balance()
woods=palette('59804B');lawn=palette('84A94B');light=palette('BBBF5D');soil=palette('8F7844');dust=palette('D6AB72');shallows=palette('65BEA0');deep=palette('217F88');gravel=palette('AE905D')
# A fine core grid, expanding at distance. The surface stays flat at playable height.
g=Geo(2892);u=g.u;land.hide_render=land.hide_viewport=True;pad=bpy.data.collections.new('07 | Living ground');s.collection.children.link(pad)
for obj in crew.objects:
    if obj.name.startswith('Guide') and abs(obj.location.z-.004)<.001:obj.location.z=0
axis=[i*.147 for i in range(170)]+[25+i*.39 for i in range(57)]+[47.5+i*.86 for i in range(26)];axis=[-x for x in axis[:0:-1]]+axis
for y in axis:
    l=river(y)-half(y);r=river(y)+half(y)
    # strips in ascending x, with exact bank and water samples
    xs=[l-.55-(68+l-.55)*f/68 for f in axis[len(axis)//2:][::-1]]+[l-.33,l-.14,l]+[l+(r-l)*(j/44) for j in range(1,44)]+[r,r+.14,r+.33]+[r+.55+(68-r-.55)*f/68 for f in axis[len(axis)//2:]]
    row=[]
    for x in xs:
        d=max(l-x,x-r);a=N(x,y,.31);b=N(x,y,1.21);c=N(x,y,4.2);n=.51*a+.30*b+.19*c
        if d<.001:
            z=-.2;col=deep.lerp(shallows,smooth((d+1.33+.41*a+.28*b)/1.33))*(1+.21*n)
        else:
            z=-.2*(1-smooth(d/.54));col=woods.lerp(light,sat(.54+.93*n+.12*b)).lerp(lawn,.32)
            _,idx,ds=kdt.find((x,y,0));_,_,radius,tree=anchors[idx];fr=ds/max(radius,.22)+.26*n+.13*b
            col=col.lerp(woods,smooth((1.41-fr)*1.16)*.75);col=col.lerp(soil,smooth((.79-fr)*2.1)*.84)
            col=col.lerp(gravel,smooth((.52-d+.25*b+.15*c)*2.52))
            road=abs(y-track(x))+.22*b+.18*c+.14*a
            if abs(x)>3.85:col=col.lerp(dust*(.96+.27*n+.075*sin(road*7)),smooth((1.19-road)*2.12))
        row.append(g.vert(V((x,y,z)),col))
    if y!=axis[0]:
        for j in range(len(row)-1):g.face((prev[j],prev[j+1],row[j+1],row[j]))
    prev=row
# subtle high frequency washes in world units
ma=mat('C_Watermeadow');nt=ma.node_tree;ntn=nt.nodes;link=nt.links.new;tex=ntn.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=6.1;tex.inputs['Detail'].default_value=2.5;pos=ntn.new('ShaderNodeNewGeometry');link(pos.outputs[0],tex.inputs[0]);ramp=ntn.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.62,.62,.58,1);ramp.color_ramp.elements[1].color=(1,1,1,1);link(tex.outputs[0],ramp.inputs[0]);mix=ntn.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.8;link(next(t for t in ntn if t.type=='VERTEX_COLOR').outputs[0],mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],ntn.get('Principled BSDF').inputs['Base Color']);pos.location=(-1020,-225);tex.location=(-770,-225);ramp.location=(-540,-225);mix.location=(-160,120)
def output(g,name,ma):
    me=bpy.data.meshes.new(name);me.from_pydata(g.p,[],g.f);me.update();me.materials.append(ma);ca=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',[a for v in g.tint for a in v]);me.color_attributes.active_color=ca;o=bpy.data.objects.new(name,me);pad.objects.link(o);return o
output(g,'Meadow | shallow ford and worn path',ma)
g=Geo(971);u=g.u
# Young leaves fringe the roots, tufts follow damp soil and path margins.
def tuft(x,y,size,shrub=False):
    d=distance(x,y)
    if d<.18 or abs(y-track(x))<.84 and abs(x)>3.8:return
    z=-.2*(1-smooth(d/.54));c=color(g.r.choice(['698E32','8DA638','A6B847','59803F'] if not shrub else ['598838','739833','668830','508145']))
    for j in range(8 if shrub else 6):
        h=u(.45,1.13)*size;v=radial(j*2.4+u(-.44,.44));side=Z.cross(v)*h*(.194 if shrub else .108);p=V((x,y,z-.024))+v*.042;q=p+h*(Z*.69+v*.37);r=q+h*(v*u(.17,.66)+Z*u(.12,.53));a=len(g.p);g.vert(p,c*.41);g.vert(q-side,c*.9);g.vert(q+Z*.018,c*1.12);g.vert(q+side,c*.93);g.vert(r,c*1.42);g.face((a,a+1,a+2));g.face((a,a+2,a+3));g.face((a+1,a+4,a+2));g.face((a+2,a+4,a+3))
for x,y,r,tree in anchors:
    if r<.52 or max(abs(x),abs(y))>36:continue
    for j in range(13 if tree else 9):
        v=radial(u(0,tau))*u(.29,.83)*r
        for i in range(4):tuft(x+v.x+u(-.2,.2),y+v.y+u(-.2,.2),u(.149,.46)*min(1,r),i<2)
for i in range(1500):
    a=g.r.choice([-1,1]);x=u(-33,33);y=u(-33,33)
    if i<800:x=river(y)+a*(half(y)+u(.24,.93))
    else:y=track(x)+a*u(.92,1.6)
    if N(x,y,.61)>.025:tuft(x,y,u(.15,.48) if i<800 else u(.09,.23))
output(g,'Sorrel | woodland margins, sedges',mat('C_Sorrel'))
# Keep the bridge clear across both old and new undergrowth. Rotate the hero outcrop off its tip-on view.
from clearing import trim
trim(s)
s.cycles.samples=10;s.cycles.transparent_max_bounces=48;s.camera=bpy.data.objects['Bay_48_40'];s.render.filepath='//preview.png'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.camera=s.camera
bpy.ops.wm.save_as_mainfile(filepath=str(src/'River.blend'))
