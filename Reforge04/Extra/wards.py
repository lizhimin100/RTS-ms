"""Rebuild from project root: .forge/Scripts/python -Xutf8 -B Reforge04/Extra/wards.py [name ...]. Save edits to separate copies."""
from pathlib import Path
from math import *
import bpy,bmesh,sys,json,struct
from mathutils import Vector as V, Matrix as M
import numpy as np
root=Path('Reforge04'); work=root/'Extra'
# Ash, lime, chestnut, slate, tin and warm brass. Colour references are sRGB.
colors=dict(s='938981',a='b4a89a',h='e2cda9',p='ebdaaf',d='544f53',w='8c5033',l='b57542',b='5b332a',k='322531',r='244568',u='37638a',n='193455',i='54606d',j='b0c5cd',c='bb6539',f='d48a49',e='ffb04f',v='6ed6df',t='265392',g='d9b55c')
def lin(k):return [((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(colors[k])]+[1.]
def reset():
 global geom
 bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0;geom={}
def raw(points,faces,col,edge):
 vs,fs,cs=geom.setdefault(edge,([],[],[])); offset=len(vs); vs.extend(points);fs.extend([[j+offset for j in f] for f in faces]);cs.extend([col]*len(faces))
def prism(a,b,col,edge=.018):
 n=len(a);raw(a+b,[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],col,edge)
def box(x,y,z,w,d,h,c,edge=.025,angle=0):
 rot=M.Rotation(angle,3,'Z');q=[V((x,y,z))+rot@V((i*w/2,j*d/2,-h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]];prism(q,[p+V((0,0,h)) for p in q],c,min(edge,min(w,d,h)*.20))
def beam(A,B,r,c,side=0,n=4,rt=None,edge=.009):
 A=V(A);B=V(B);Q=(B-A).to_track_quat('Z','Y');
 def ring(o,r):return [o+Q@V((r*cos(t)/cos(pi/n),(side or r)*sin(t)/cos(pi/n),0)) for t in [(2*j+1)*pi/n for j in range(n)]]
 prism(ring(A,r),ring(B,rt if rt!=None else r),c,0 if rt is not None and min(rt,r)<.042 else min(edge,r*.18,(A-B).length*.16))
def cyl(x,y,z,r,h,c,top=None,n=12,edge=.014):beam((x,y,z),(x,y,z+h),r,c,n=n,rt=top,edge=edge)
def disc(x,y,z,r,d,c,n=16):beam((x,y,z),(x,y+d,z),r,c,n=n)
def front(x,y,z,path,depth,c,e=.012):prism(*[[(x+i,q,z+j) for i,j in path] for q in (y,y-depth)],c,e)
def studs(x,y,z,r):
 for i in (-1,1):disc(x+i*r,y,z,.031,.035,'g',8)
def base(w,d,x=0,y=0):
 box(x,y,-.055,w,d,.29,'d',.072);box(x,y,.101,w+.07,d+.07,.13,'s',.036)
 for s in (-1,1):
  for i in range(7):box(x+(i-3)*w/7,y+s*(d/2-.105),.149,w/7-.016,.25,.13,'aasahsa'[i])
  for i in range(5):box(x+s*(w/2-.105),y+(i-2)*(d-.5)/5,.149,.25,(d-.5)/5-.016,.13,'sahaa'[i])
def steps(y,w,z=.42,x=0):
 for i in range(3):box(x,y+.13+.21*i,(z-(i*.13))*.5-.01,w+.14*i,.36,z-i*.13+.04,'ash'[i])
def house(x,y,w,d,h,mat='p',post='b',bottom=.17):
 box(x,y,(h+bottom)/2,w,d,h-bottom,mat,.048)
 for z,dh,c,p in [(bottom+.1,.27,'s',.17),(bottom+.29,.11,'a',.21),(h-.16,.19,post,.11),(h-.035,.10,'l' if post=='b' else 'h',.17)]:box(x,y,z,w+p,d+p,dh,c)
 for i in (-1,1):
  for j in (-1,1):
   a=x+i*(w/2-.06);b=y+j*(d/2-.06);box(a,b,(bottom+h)/2,.27,.27,h-bottom,post)
   for z,c in [(bottom+.16,'a'),(h-.2,'l' if post=='b' else 'h')]:box(a,b,z,.35,.35,.26,c)
   if post=='b':
    for ax,ay in [(i*min(.72,w/3),0),(0,j*min(.72,d/3))]:beam((a,b,h-.9),(a-ax,b-ay,h-.16),.091,'w')
def hip(x,y,w,d,z,h,a=.12,b=.12,rows=5):
 box(x,y,z-.08,w-.03,d-.03,.2,'b');box(x,y,z+.01,w+.015,d+.015,.074,'g',.012)
 def ring(t,k=0):return [(x+i*((w+(a-w)*t)/2+k),y+j*((d+(b-d)*t)/2+k),z+t*h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for i in range(rows):prism(ring(i/rows,.048),ring((i+1)/rows),'tnrurt'[i%6] if i!=rows-1 else 't',.019)
 for A,B in zip(ring(0,.035),ring(1,.022)):beam(A,B,.048,'n')
 box(x,y,z+h,a+.13,b+.13,.13,'f')
def spire(x,y,z,r,h,n=8):
 cyl(x,y,z-.13,r,.19,'b',n=n);cyl(x,y,z,r+.035,.084,'g',n=n)
 for j in range(5):cyl(x,y,z+.06+j*h/5,r*(1-j*.19)+.037,h/5,'trurt'[j],r*(.81-j*.19),n)
 cyl(x,y,z+h,.092,.24,'g',.018,8)
def lamp(x,y,z):
 box(x,y-.11,z+.12,.08,.3,.075,'i');cyl(x,y,z-.17,.1,.28,'e',n=6);cyl(x,y,z-.21,.13,.05,'i',n=6);cyl(x,y,z+.105,.15,.12,'g',.035,6)
def pennon(x,y,z,h=1.2):
 cyl(x,y,z-.10,.035,h+.10,'w',n=8);cyl(x,y,z+h-.05,.075,.17,'g',.012,8)
 for i in range(6):
  a=i/6;b=(i+1)/6
  def p(t,d):return (x+.92*t,y+.104*sin(t*tau),z+h-.11-.095*sin(t*pi)-d*(1-.6*t))
  for d,e,c in [(0,.38,'t'),(.38,.445,'g')]:
   r=[p(a,d),p(b,d),p(b,e),p(a,e)];prism(r,[(X,Y-.025,Z) for X,Y,Z in r],c,0)
def crest(x,y,z,s=1):
 for off,m,col in [(0,1,'g'),(.052,.81,'t')]:front(x,y+off,z,[(a*m*s,b*m*s) for a,b in [(-.43,.43),(-.35,-.14),(0,-.48),(.35,-.14),(.43,.43)]],.09,col)
 front(x,y+.086,z,[(i*s,j*s) for i,j in [(0,.29),(-.135,.056),(0,-.23),(.135,.056)]],.048,'g')
def door(x,y,z,w,h,gate=False):
 r=w/2;q=h-r
 for i,c in [(0,'b'),(1,'k')]:
  R=r+.155*(1-i);front(x,y+.055+i*.024,z,[(-R,0),(R,0)]+[(R*cos(j*pi/12),q+R*sin(j*pi/12)) for j in range(13)],.116,c)
 for j in range(8):
  a=(j+.5)/4-1;hh=q+r*sqrt(max(0,1-(abs(a)+.12)**2))-.018;box(x+r*a,y+.088,z+hh/2,r*.239,.04,hh,('bw' if gate else 'wl')[j%2],.006)
 for i in (-1,1):
  for j in range(5):box(x+i*(r+.135),y+.085,z+q*(j+.5)/5,.248,.22,q/5-.012,'ahaaa'[j])
  for p in (.24,.81):box(x+i*r*.56,y+.137,z+q*p,r*.82,.074,.086,'i',.01);studs(x+i*r*.56,y+.17,z+q*p,r*.28)
  disc(x+i*.118,y+.133,z+q*.54,.076,.066,'g',8)
 for j in range(11):
  t=j*pi/11+.014;u=(j+1)*pi/11-.014;R=r+(.31 if j==5 else .255);front(x,y+.208,z+q,[(i*cos(a),i*sin(a)) for i,a in [(r,t),(R,t),(R,u),(r,u)]],.236,'g' if j==5 else 'aha'[j%3])
def win(x,y,z,w=.5,h=.86,side=0,tint='e'):
 def part(dx,dy,dz,W,D,H,c):box(x+(dy*side if side else dx),y+(dx if side else dy),z+dz,D if side else W,W if side else D,H,c,.014)
 part(0,.031,0,w+.13,.13,h+.16,'b');part(0,.109,0,w,.06,h,'k');part(0,.137,0,w-.075,.04,h-.073,tint)
 part(0,.168,0,.05,.055,h,'w');part(0,.168,h*.09,w,.055,.06,'w');part(0,.096,-h*.5-.07,w+.25,.24,.12,'h')
def bake(name):
 bm=bmesh.new();keys=list(colors); buckets={}
 for e,groups in geom.items():buckets.setdefault(round(e,3),[]).append(groups)
 for bevel,groups in buckets.items():
  new=[]
  for verts,faces,cols in groups:
   vv=[bm.verts.new(v) for v in verts]
   for f,c in zip(faces,cols):
    face=bm.faces.new([vv[i] for i in f]);face.material_index=keys.index(c);new.append(face)
  bmesh.ops.recalc_face_normals(bm,faces=new);bm.normal_update()
  if bevel>.002:
   edges=list({e for f in new for e in f.edges if e.calc_face_angle(0)>.43});bmesh.ops.bevel(bm,geom=edges,offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
 bmesh.ops.dissolve_degenerate(bm,dist=.00006,edges=list(bm.edges));bm.normal_update()
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY');bmesh.ops.dissolve_degenerate(bm,dist=.000012,edges=list(bm.edges));bm.normal_update()
 cap={'箭塔':6.45,'城镇大厅':5.9,'礼拜堂':6.15,'骑士营':6.10,'驻军堡':5.92}.get(name)
 if cap:
  factor=cap/max(v.co.z for v in bm.verts)
  for v in bm.verts:
   if v.co.z>0:v.co.z*=factor
  bm.normal_update()
 me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.select_set(True);bpy.context.view_layer.objects.active=ob
 slot={}
 for idx,(title,palette,rough,metal) in enumerate([('主体','sahpdwlbkrun',.84,0),('锻铁','ijcf',.43,.55),('team','t',.71,0),('team_trim','g',.4,.51),('自发光','ev',.32,0)]):
  ma=bpy.data.materials.new(title);ma.use_nodes=True;nodes=ma.node_tree.nodes;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
  if len(palette)==1:bs.inputs['Base Color'].default_value=lin(palette)
  else:
   vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='Tint';ma.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
   if idx==4:bs.inputs['Emission Color'].default_value=(.85,.32,.04,1) if name!='神秘圣地' else (.02,.56,.81,1);bs.inputs['Emission Strength'].default_value=.39
  for k in palette:slot[k]=idx
  me.materials.append(ma)
 attr=me.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER');col=np.ones((len(me.loops),4),dtype=np.float32);lc={k:np.array(lin(k)) for k in colors}
 for p in me.polygons:
  k=keys[p.material_index];p.material_index=slot[k];p.use_smooth=True
  if k not in 'tg':
   for n in p.loop_indices:
    v=me.vertices[me.loops[n].vertex_index].co;col[n,:3]=lc[k][:3]*(.77+.22*min(1,max(0,v.z/.95))+.05*sin(v.x*5+v.y*2+v.z*3))
 attr.data.foreach_set('color',col.ravel());me.update();me.set_sharp_from_angle(angle=1.49)
 wn=ob.modifiers.new('磨边保形','WEIGHTED_NORMAL');wn.weight=80;wn.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=wn.name)
 bpy.context.view_layer.update();bb=np.array(ob.bound_box);size=np.ptp(bb,axis=0);assert abs(bb[:,2].min()+.20)<.001 and max(abs(bb[:,:2]).flatten())<=2.90,(name,bb)
 target=root/'建筑'/'联盟'/name;target.mkdir(exist_ok=True,parents=True);glb=target/(name+'.glb')
 bpy.ops.wm.save_as_mainfile(filepath=str((work/(name+'.blend')).resolve()),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format='GLB',export_vertex_color='ACTIVE',export_yup=True,export_animations=False)
 data=glb.read_bytes();doc=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]]);assert {'team','team_trim'}<={m['name'] for m in doc['materials']}
 def read(k):
  ac=doc['accessors'][k];b=doc['bufferViews'][ac['bufferView']];return np.frombuffer(data,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[ac['componentType']],offset=b.get('byteOffset',0)+28+struct.unpack_from('<I',data,12)[0],count=ac['count']*{'SCALAR':1,'VEC3':3,'VEC4':4}[ac['type']]).reshape(ac['count'],-1)
 vv=[];bad=0;assert all(not (set(o)&{'matrix','rotation','translation','scale'}) for o in doc['nodes'])
 for p in doc['meshes'][0]['primitives']:
  v=read(p['attributes']['POSITION']);vv.append(v);u=v[read(p['indices']).reshape(-1,3)];bad+=int((np.linalg.norm(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]),axis=1)<1e-10).sum());assert np.allclose(np.linalg.norm(read(p['attributes']['NORMAL']),axis=1),1,rtol=.001)
  m=doc['materials'][p['material']];k=m['name'];
  if k in ('team','team_trim'):assert np.allclose(lin('t' if k=='team' else 'g'),m['pbrMetallicRoughness']['baseColorFactor'])
 v=np.vstack(vv);assert np.allclose(np.ptp(v,axis=0),size[[0,2,1]])
 assert all('COLOR_0' in prim['attributes'] for mesh in doc['meshes'] for prim in mesh['primitives']);print('DONE',name,size.round(3),sum(doc['accessors'][p['indices']]['count']//3 for mesh in doc['meshes'] for p in mesh['primitives']),'degenerate',bad,flush=True)
def lanterns(y,z,dx,x=0):
 for i in (-1,1):lamp(x+i*dx,y+.24,z)

def tent(level):
 w,d,h=[(2.64,2.87,2.12),(3.44,3.6,2.85),(4.29,4.05,3.61)][level];z=.11+level*.045;Y=d/2;k=.11+level*.58;P=h-k;X=w/2
 box(0,0,(z-.2)/2,w+.07,d+.12,.2+z,'b',.045)
 for j in range(13):box((j-6)*w/13,.094,z,w/13-.01,d+.3,.08,'wlw'[j%3],.014)
 if level:box(0,Y+.24,z*.45,1.6,.34,z*.96,'l')
 def curve(s,t,y):return (s*X*(.02+.98*t),y,h-P*(t+.091*sin(t*pi))-.079*cos(y*pi/d)*sin(pi*t))
 for s in (-1,1):
  if level:
   box(s*(X-.08),0,(z+k)/2,.125,d,k-z,'p');box(s*X,0,z+.14,.085,d,.24,'t');box(s*X,0,z+.285,.092,d,.056,'g')
   for a in range(5):box(s*(X-.01),(a/2-1)*Y,(z+k)/2,.085,.085,k-z,'w')
  for a in range(6):
   t=a/6;u=(a+1)/6
   for j in range(7):
    y=(2*j/7-1)*Y;b=y+d/7;pts=[curve(s,i,r) for i,r in [(t,y),(t,b),(u,b),(u,y)]];prism(pts,[(x,q,e-.052) for x,q,e in pts],('ttppptt' if level==2 else 'tpppppt' if level else 'ttppptt')[j] if level or a!=5 else 't',.006)
   for y in (-Y,Y):beam(curve(s,t,y),curve(s,u,y),.04,'g')
  for j in range(8):
   y=(j/4-1)*Y
   if j in (0,7,4):
    peg=(s*(X+.54),y*1.185,.11);beam(curve(s,.79,y),peg,.023,'l',n=6);cyl(*peg[:2],-.13,.051,.36,'b',n=6)
   if level and j<7:
    y+=d/14;A=(s*X,y,k-.26);beam((s*X,y-d/14,k),A,.031,'g');beam((s*X,y+d/14,k),A,.031,'g')
    prism(*[[(x,y-d/14,k),(x,y+d/14,k),(x,y,k-.26)] for x in (s*X,s*(X+.044))],'t',.008)
  box(s*X,0,k,.084,d+.1,.123,'t');box(s*X,0,k+.073,.095,d+.11,.043,'g')
  a=.58+level*.14;front(0,Y+.015,0,[(0,h-.16),(s*(X-.095),k),(s*(X-.095),z),(s*a,z),(s*a*.77,.87)],.078,'h')
  beam((s*a,Y+.083,z),(s*a*.76,Y+.083,.88),.062,'t');beam((s*a*.76,Y+.083,.88),(0,Y+.083,h-.13),.052,'t')
  cyl(0,s*(Y+.05),z,.06,h-z+.19,'w',n=8);cyl(0,s*(Y+.05),h+.15,.093,.17,'g',.022,8)
 front(0,-Y+.12,0,[(-X,z),(0,h-.08),(X,z)],.11,'h');front(0,Y-.12,0,[(-.86,z),(0,h-.07),(.86,z)],.08,'k');box(0,0,h,.135,d+.4,.138,'t');lamp(0,Y+.23,h-.39)
 if level:pennon(0,-Y,h+.05,.67+level*.12)
 if level==2:
  for s in (-1,1):
   cyl(s*1.12,2.69,.02,.064,1.94,'w');cyl(s*1.12,2.69,1.93,.084,.23,'g',.01);beam((s*1.12,2.69,1.89),(s*1.12,Y-.013,2.46),.061,'g')
  prism(*[[(x,2,2.46),(x,2.75,1.92),(x,2.75,1.834),(x,2,2.368)] for x in (-1.14,1.14)],'t');box(0,2.72,1.83,2.4,.112,.13,'g');crest(0,Y+.11,2.88,.68)

def town():
 base(5.19,3.97,y=-.28);house(0,-.39,4.68,3.23,3.16);hip(0,-.39,5.14,3.76,3.16,1.38,3.41,.18)
 for i in (-1,1):
  for y in (-1.39,-.38,.63):
   for z in (1.17,2.38):win(i*2.34,y,z,.46,.69,i)
  for z in (1.17,2.38):win(i*1.77,1.23,z,.5,.72)
 house(0,1.11,2.05,1.52,4.57,'h','s');door(0,1.88,.45,1.18,1.9);steps(1.99,1.54);lanterns(1.91,2.15,.87)
 for z,h,c,w,d in [(2.71,.23,'w',2.26,1.72),(2.86,.13,'g',2.35,1.81),(4.44,.31,'t',2.24,1.74)]:box(0,1.11,z,w,d,h,c)
 for c,y,r in [('b',1.89,.61),('g',1.96,.543),('p',2.03,.46)]:disc(0,y,3.61,r,.09,c)
 for j in range(12):
  t=j*pi/6;disc(.38*cos(t),2.12,3.61+.38*sin(t),.027,.034,'b',6)
 for a,z in [(-.24,.15),(.163,.31)]:beam((0,2.16,3.61),(a,2.16,3.61+z),.041,'b')
 disc(0,2.152,3.61,.065,.074,'g');hip(0,1.11,2.55,2.06,4.59,1.38,.42,.42);pennon(0,1.11,6.02)

def militia():
 base(5.22,4.79);house(-.55,-.84,3.41,2.44,2.17);hip(-.55,-.84,3.89,2.92,2.19,1.19,2.03,.24)
 door(-.79,.398,.42,1.12,1.37);steps(.49,1.4,.39,-.79);win(.56,.393,1.26,.48,.63);lamp(-1.84,.603,1.71);pennon(-1.37,-.84,3.43,1.05)
 for i in range(6):
  y=-1.91+.443*i;cyl(2.15,y,.15,.192,1.54,'w' if i%2 else 'l',n=8);cyl(2.15,y,1.66,.195,.45,'l',.03,8)
 for z in (.45,1.24):box(2.15,-.78,z,.48,2.72,.14,'b')
 for j in range(3):
  x=1.28+j*.31;cyl(x,.72,.17,.041,2.18,'w');cyl(x,.72,2.32,.106,.32,'j',.007,6)
 box(1.62,.72,.55,1.14,.2,.18,'i');box(1.62,.72,1.47,1.18,.18,.17,'b');crest(1.64,.95,1.1,1.19)
 for x,y in [(-1.81,1.62),(.74,1.84)]:
  cyl(x,y,.16,.117,1.53,'w');beam((x-.49,y,1.31),(x+.49,y,1.31),.073,'w');disc(x,y+.074,1.16,.396,.113,'l');disc(x,y+.186,1.16,.32,.054,'h');disc(x,y+.244,1.16,.235,.035,'t');disc(x,y+.278,1.16,.114,.04,'g')

def chapel():
 base(4.28,4.52,y=-.39);house(0,-.35,2.87,3.83,3.31,'h','a');hip(0,-.35,3.29,4.24,3.31,1.81,.135,3.64)
 for s in (-1,1):
  for y in (-1.84,-.72,.4,1.45):
   box(s*1.56,y,1.34,.39,.37,2.37,'a');box(s*1.56,y,2.46,.45,.45,.15,'h');beam((s*1.56,y,2.51),(s*1.56,y,2.98),.234,'r',rt=.036)
  for y in (-1.28,-.16,.96):win(s*1.44,y,1.91,.49,1.59,s,'v')
  box(s*.992,1.67,2.38,.42,.52,4.45,'a');spire(s*.992,1.67,4.56,.431,1.09)
 house(0,1.35,1.91,1.37,4.75,'p','s');door(0,2.04,.43,1.18,1.96);steps(2.1,1.58);lanterns(2.02,2.41,.88)
 for y,r,c in [(2.06,.78,'s'),(2.14,.68,'g'),(2.225,.58,'n')]:disc(0,y,3.58,r,.09,c)
 for j in range(8):
  a=j*pi/4;disc(.376*cos(a),2.312,3.58+.376*sin(a),.134,.045,'v',8)
 disc(0,2.32,3.58,.19,.09,'e');spire(0,1.35,4.8,1.24,2.38);cyl(0,1.35,7.3,.059,.77,'g');beam((-.27,1.35,7.78),(.27,1.35,7.78),.057,'g')

def sanctuary():
 for r,z,h,c in [(2.59,-.2,.29,'d'),(2.54,.09,.15,'a'),(2.3,.24,.17,'s'),(2.13,.41,.125,'g'),(2.06,.535,.12,'n'),(1.19,.655,.37,'a'),(1.26,1.025,.12,'g'),(1.18,1.145,.28,'t'),(1.02,1.425,.12,'g'),(.86,1.545,.18,'v')]:cyl(0,0,z,r,h,c,n=16)
 for j in range(12):
  a=j*pi/6;x=1.66*cos(a);y=1.66*sin(a);box(x,y,.68,.36,.17,.043,'g',.01,a)
 for j in (0,3,4,5,6,7):
  a=(j+.5)*tau/8;x=2.09*cos(a);y=2.09*sin(a);h=2.1-1.15*sin(a)
  cyl(x,y,.19,.426,.55,'h',.35,8);cyl(x,y,.74,.352,.17,'g',n=8);cyl(x,y,.91,.29,h,'a',.23,8);cyl(x,y,.91+h,.33,.19,'t',n=8);cyl(x,y,1.1+h,.36,.12,'g',n=8);cyl(x,y,1.22+h,.218,.54,'v',.01,6)
  for s in (-1,1):cyl(x+s*.25,y,1.19+h,.06,.56,'g',.01,6)
 for r,a,c in [(1.55,0,'g'),(1.35,1.12,'t'),(1.15,-1.09,'g')]:
  def pos(j):return V((r*cos(a)*cos(j*pi/12),r*sin(a)*cos(j*pi/12),3.26+r*sin(j*pi/12)))
  for j in range(24):
   beam(pos(j),pos(j+1),.053,c,n=6)
   if j%6==0:
    x,y,z=pos(j);cyl(x,y,z-.095,.118,.19,'v',n=8)
 cyl(0,0,2.1,.013,1.41,'v',.513,6);cyl(0,0,3.51,.513,.73,'v',.013,6);cyl(0,0,3.47,.53,.09,'g',n=6)

def arrow():
 for z,r,h,c,R in [(-.2,1.61,.46,'d',1.61),(.26,1.54,.23,'h',1.54),(.49,1.46,1.04,'s',1.12),(1.53,1.24,.16,'a',1.24),(1.69,1.12,2.83,'a',.96),(4.52,1.16,.19,'h',1.16),(4.71,1.15,.58,'s',1.58),(5.29,1.7,.25,'b',1.7),(5.54,1.65,.4,'t',1.65),(5.94,1.72,.12,'g',1.72)]:cyl(0,0,z,r,h,c,R,8)
 door(0,1.39,.42,.86,1.44);steps(1.54,1.05);lamp(.73,1.42,1.41)
 for j in range(8):
  a=j*pi/4;x=cos(a);y=sin(a)
  for z,r in [(2.37,1.087),(3.79,1.017)]:
   box(r*x,r*y,z,.089,.17,.813,'k',.018,a);box((r+.04)*x,(r+.04)*y,z,.054,.37,.117,'k',.008,a)
  a+=pi/8;x=cos(a);y=sin(a);beam((1.09*x,1.09*y,4.08),(1.75*x,1.75*y,5.35),.102,'w');box(1.63*x,1.63*y,6.49,.21,.22,1.27,'w',.028,a)
 spire(0,0,7.04,1.97,1.74);pennon(0,0,8.89,.86)
 for y in (.68,1.02):box(0,y,6.42,1.47,.12,.109,'w')
 box(0,.87,6.24,.39,.38,.49,'i');beam((0,-.2,6.54),(0,2.28,6.54),.056,'w');beam((0,2.24,6.54),(0,2.62,6.54),.129,'j',rt=.008)
 for s in (-1,1):
  beam((0,1.2,6.55),(s*.82,1.13,6.55),.073,'b');beam((s*.82,1.13,6.55),(s*1.37,.58,6.55),.073,'w');beam((s*1.37,.58,6.55),(0,.24,6.55),.024,'h')
 crest(0,1.814,5.72,.91)

def wheel(x,y,z,r):
 disc(x,y,z,r,.18,'i');disc(x,y+.12,z,r*.79,.085,'b');disc(x,y+.16,z,r*.66,.089,'c');disc(x,y+.22,z,r*.29,.14,'g');disc(x,y+.35,z,r*.17,.07,'i',8)
 for j in range(12):
  a=pi*j/6;beam((x+.91*r*cos(a),y+.086,z+.91*r*sin(a)),(x+1.18*r*cos(a),y+.086,z+1.18*r*sin(a)),r*.131,'i');disc(x+.49*r*cos(a),y+.23,z+.49*r*sin(a),r*.082,.065,'b',8)
def steam():
 base(5.26,4.52,y=-.29);house(-.63,-.44,3.32,3.47,2.81,'s');hip(-.63,-.44,3.78,3.92,2.82,1.04,.34,3.48)
 door(-.79,1.3,.46,1.91,1.88,True);steps(1.49,2.23,.43,-.79);lanterns(1.29,2.09,1.27,-.79);wheel(-.79,1.52,2.92,.47)
 for i in range(2):
  x=1.41+i*.51;y=-1.39+i*.85;h=4.65+i*1.02
  cyl(x,y,.19,.57,1.72,'b',n=12);cyl(x,y,1.91,.46,h-1.91,'c',.328)
  for z,r in [(2.27,.486),(3.53,.443),(h-.41,.383),(h,.417)]:cyl(x,y,z,r,.118,'i')
  cyl(x,y,h+.087,.43,.31,'f',.52);cyl(x,y,h+.39,.532,.071,'i');cyl(x,y,h+.46,.41,.013,'k')
 x=1.773;y=.833;cyl(x,y,.19,.794,2.39,'c');cyl(x,y,2.58,.796,.432,'f',.493);cyl(x,y,2.99,.498,.26,'i')
 for z in (.27,.74,2.04,2.49):cyl(x,y,z,.83,.146,'i')
 wheel(x,1.589,1.48,.618);beam((x,y,3.24),(x,y,3.91),.146,'c',n=10);beam((x,y,3.84),(x,-.654,3.84),.151,'f',n=10)
 for s in (-1,1):
  beam((x+s*.592,1.41,.37),(x+s*.592,1.41,2.31),.061,'f',n=8);beam((x+s*.592,1.41,2.24),(x,1.41,2.24),.062,'c',n=8)
 box(-.78,.006,3.94,.74,1.95,.35,'b');box(-.78,.006,4.145,.83,2.07,.13,'t')
 for y in (-.64,0,.64):box(-.38,y,3.97,.043,.48,.16,'e')

def fort():
 base(5.4,4.41,y=-.24);house(0,-.83,3.84,2.63,3.96,'a','s');house(0,1.06,4.18,1.37,2.43,'s','a');door(0,1.755,.422,1.39,1.77,True);steps(1.86,1.76);crest(0,1.916,2.63,.95)
 for y,w,d,z in [(-.83,4.09,2.82,3.94),(1.06,4.25,1.44,2.43)]:
  box(0,y,z,w,d,.21,'h');box(0,y,z-.18,w+.08,d+.08,.15,'t')
  for i in range(7):
   for s in (-1,1):box((i-3)*.612,y+s*(d/2-.17),z+.26,.38,.33,.49,'a')
  for s in (-1,1):
   for j in (-1,0,1):box(s*(w/2-.19),y+j*d/5,z+.26,.35,.32,.49,'a')
 for s in (-1,1):
  win(s*.85,.5,3.24,.44,.55);win(s*1.92,-1.25,2.63,.36,.93,s);win(s*1.92,-.34,2.63,.36,.93,s)
  x=s*1.84;y=1.24
  for z,r,h,c in [(.18,.81,.34,'d'),(.52,.747,2.72,'a'),(3.24,.81,.14,'h'),(3.38,.84,.32,'t'),(3.7,.872,.13,'g')]:cyl(x,y,z,r,h,c,n=10)
  for j in range(10):
   a=.2*pi*j;box(x+.709*cos(a),y+.709*sin(a),4.02,.267,.257,.51,'a',.023,a)
   if j%2:box(x+.754*cos(a),y+.754*sin(a),2.39,.062,.14,.74,'k',.012,a)
  lamp(x,2.134,1.21)
 house(0,-1,1.86,1.66,4.91,'a','s',3.94);hip(0,-1,2.32,2.1,4.94,1.12,.56,.45);pennon(0,-1,6.13,1.03)

def knights():
 base(5.33,4.39,y=-.37);house(-.49,-.586,3.75,3.24,2.64);hip(-.49,-.586,4.16,3.7,2.64,1.58,.19,3.16)
 house(-.59,1.06,2.54,1.28,2.88,'h');hip(-.59,1.06,2.91,1.75,2.89,1.27,.14,1.5);door(-.59,1.712,.44,1.49,1.87);steps(1.83,1.81,.42,-.59);lanterns(1.73,2,1.12,-.59)
 x=1.643;y=-.42
 for z,r,h,c in [(.16,.974,.46,'s'),(.62,.823,3.52,'a'),(4.14,.927,.27,'h'),(4.41,.952,.42,'t'),(4.83,.99,.117,'g')]:cyl(x,y,z,r,h,c,n=8)
 spire(x,y,4.95,1.18,1.93);pennon(x,y,7.02,.93)
 for j in range(8):
  a=pi*j/4;box(x+.825*cos(a),y+.825*sin(a),3.34,.072,.254,.83,'k',.021,a);box(x+.873*cos(a),y+.873*sin(a),2.92,.19,.44,.125,'h',.018,a)
 for i in (-1,1):
  X=1.766+i*.47;cyl(X,1.277,.17,.058,3.06,'w');cyl(X,1.277,3.19,.118,.47,'j',.011,6)
  for j in range(5):cyl(X,1.277,1.13+j*.379,.072,.193,'t')
 box(1.766,1.28,.578,1.29,.43,.31,'b');box(1.766,1.28,1.87,1.297,.232,.128,'l');crest(1.766,1.61,1.43,1.31)
 # Gilt stallion silhouette above the stable doors.
 disc(-.59,1.86,3.01,.55,.127,'g');disc(-.59,1.957,3.01,.48,.09,'t');front(-.59,2.125,3.01,[(-.29,-.32),(-.15,.011),(-.32,-.085),(-.417,.054),(-.143,.24),(-.124,.419),(.01,.32),(.218,.267),(.341,.021),(.35,-.314)],.13,'g');disc(-.668,2.121,3.161,.037,.033,'b',8)

makers={'初级帐篷':lambda:tent(0),'中等帐篷':lambda:tent(1),'豪华帐篷':lambda:tent(2),'城镇大厅':town,'民兵营':militia,'礼拜堂':chapel,'神秘圣地':sanctuary,'箭塔':arrow,'蒸汽车坊':steam,'驻军堡':fort,'骑士营':knights}
if __name__=='__main__':
 for name in sys.argv[1:] or makers:
  reset();makers[name]();bake(name)
