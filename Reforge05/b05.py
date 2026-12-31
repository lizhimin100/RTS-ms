"""From art project root: .forge/Scripts/python -B -Xutf8 Reforge05/b05.py [兵营 城镇大厅 哨塔 箭塔 master]. Save hand edits separately."""
import bpy as b, bmesh, sys, json, struct, numpy as np
from pathlib import Path as P
from math import *
from mathutils import Matrix as M,Vector as V
R=P('Reforge05');S=R/'B';S.mkdir(exist_ok=True);Q=R/'QA';assert P('PREFLIGHT_REFORGE_05_AUDIT.md').is_file()
names='兵营 城镇大厅 哨塔 箭塔'.split();sign=(-1,1)
def target(n):return R/('建筑' if n in names[:2] else '单位')/'联盟'/n/(n+'.glb')
colors=dict(a='bfae94',h='e4cfa8',s='968776',d='655e58',p='f2dcad',k='221d23',w='8f5030',l='b87540',b='563025',m='75432b',n='182e4a',r='2c4a65',u='426181',t='265392',g='d9b55c',i='48515c',j='bbcdd2',e='ffc568')
def linear(c):return [((u/255+.055)/1.055)**2.4 for u in bytes.fromhex(colors[c])]+[1.]
def reset():
 global geom,group,ang,off,mats,ids
 b.ops.wm.read_factory_settings(use_empty=True);b.context.preferences.filepaths.save_version=0;b.context.scene.render.fps=30
 geom={};group='Root';pose();mats=[];ids={}
 for title,pal,rough,met in [('Masonry_Oak','ahsdpkwlbmnru',.81,0),('team','t',.73,0),('team_trim','g',.45,.37),('Forged','ij',.39,.62),('Lantern','e',.4,0)]:
  ma=b.data.materials.new(title);ma.use_nodes=True;bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=met
  if len(pal)==1:bs.inputs['Base Color'].default_value=linear(pal)
  else:
   vc=ma.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Pigment';ma.node_tree.links.new(vc.outputs[0],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
  if pal=='e':bs.inputs['Emission Color'].default_value=(1,.44,.055,1);bs.inputs['Emission Strength'].default_value=.48
  for c in pal:ids[c]=len(mats)
  mats.append(ma)
def pose(k=0,x=0,y=0):
 global ang,off
 ang=M.Rotation(k*pi/2,3,'Z');off=V((x,y,0))
def prism(lo,hi,c,e=0):
 vs,fs,cs=geom.setdefault(group,{}).setdefault(round(e,3),([],[],[]));n=len(lo);a=len(vs);vs.extend((ang@V(p))+off for p in lo+hi);fs.extend([list(range(a,a+n))[::-1],list(range(a+n,a+2*n))]+[[a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i] for i in range(n)]);cs.extend([c]*(n+2))
def box(x,y,z,w,d,h,c,e=.019,t=1):
 def ring(u,v):return [(x+i*w*u*.5,y+j*d*u*.5,z+h*v*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 prism(ring(1,-1),ring(t,1),c,min(e,.18*min(w,d,h)))
def beam(a,d,r,c,n=4,t=1):
 a=V(a);d=V(d);q=(d-a).to_track_quat('Z','Y');L=[q@V((r*cos(u)/cos(pi/n),r*sin(u)/cos(pi/n),0)) for u in [(2*i+1)*pi/n for i in range(n)]];prism([a+p for p in L],[d+p*t for p in L],c,.012 if n==4 and r>.065 else 0)
def post(x,y,z,r,h,c,n=8,t=1):beam((x,y,z),(x,y,z+h),r,c,n,t)
def disc(x,y,z,r,h,c,n=10):beam((x,y,z),(x,y+h,z),r,c,n)
def front(x,y,z,pts,d,c,e=0):prism(*[[(x+i,a,z+j) for i,j in pts] for a in [y-d,y]],c,e)
def badge(x,y,z,s):
 for h,w,c in [(0,1,'g'),(.043,.81,'t')]:front(x,y+h,z,[(i*s*w,j*s*w) for i,j in [(-.46,.46),(-.39,-.15),(0,-.53),(.39,-.15),(.46,.46)]],.071,c,.011)
 front(x,y+.08,z,[(i*s,j*s) for i,j in [(-.25,.11),(-.11,.01),(0,.21),(.11,.01),(.25,.11),(.175,-.12),(-.175,-.12)]],.052,'g')
def flag(x,y,z,h,s=1,rich=True):
 post(x,y,z-.08,.046,h+.11,'b');post(x,y,z+h-.05,.085,.216,'g',6,.1)
 for i in range(7):
  def point(j,v):
   t=j/7;return (x+s*1.23*t,y+.102*sin(tau*t),z+h-.113-.092*sin(pi*t)+.062*t-v*abs(s)*(1-.3*t))
  for a,d,c in ([(0,.055,'g'),(.055,.49,'t'),(.49,.55,'g')] if rich else [(0,.52,'t'),(.52,.56,'g')]):
   p=[point(i,a),point(i+1,a),point(i+1,d),point(i,d)];prism(p,[(x1,y1-.029,z1) for x1,y1,z1 in p],c)
def gate(x,y,z,r,h):
 q=h-r
 for j,c in enumerate(['b','k']):
  R1=r+.14*(1-j);front(x,y+.042+j*.018,z,[(-R1,0),(R1,0)]+[(R1*cos(u*pi/12),q+R1*sin(u*pi/12)) for u in range(13)],.099,c)
 for j in range(8):
  a=(j-4)*r/4+.01;d=(j-3)*r/4-.01;front(x,y+.095,z,[(a,0),(d,0),(d,q+sqrt(r*r-d*d)),(a,q+sqrt(r*r-a*a))],.05,'mwwm'[j%4],.005)
 for i in sign:
  for j in range(4):box(x+i*(r+.122),y+.072,z+q*(j+.5)/4,.239,.25,q/4-.008,'ahaa'[j])
  for v in [.27,.85]:
   box(x+i*r*.57,y+.132,z+q*v,.815*r,.071,.117,'i',.011)
   for p in [.28,.79]:disc(x+i*r*p,y+.163,z+q*v,.026,.026,'g',6)
  disc(x+i*.116,y+.093,z+.56*q,.081,.067,'i');disc(x+i*.116,y+.153,z+.56*q,.052,.054,'g')
 for j in range(11):
  t=j*pi/11+.012;u=(j+1)*pi/11-.012;R1=r+(.318 if j==5 else .246);front(x,y+.22,z+q,[(w*cos(a),w*sin(a)) for a,w in [(t,r),(u,r),(u,R1),(t,R1)]],.258,'g' if j==5 else 'hah'[j%3],.013)
def window(x,y,z,w=.45,h=.72):
 for v,W,H,c in [(0,w+.15,h+.19,'b'),(.061,w+.05,h+.07,'k'),(.094,w,h,'e'),(.116,.052,h,'m')]:box(x,y+v,z,W,.065,H,c,.008)
 box(x,y+.121,z+.092,w,.067,.049,'w',0);box(x,y+.05,z-h*.5-.101,w+.25,.26,.13,'h')
def slit(x,y,z):
 box(x,y,z,.37,.12,.94,'s');box(x,y+.055,z,.212,.081,.79,'k',.011);box(x,y+.056,z-.458,.452,.21,.113,'h');box(x,y+.051,z+.45,.432,.197,.122,'h')
def hip(x,y,z,w,d,h,a=.24,f=.24,rows=5):
 def ring(t,e=0):return [(x+i*((w+(a-w)*t)/2+e),y+j*((d+(f-d)*t)/2+e),z+t*h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 box(x,y,z-.114,w,d,.24,'b');box(x,y,z-.009,w+.068,d+.068,.068,'g')
 for j in range(rows):prism(ring(j/rows,.061),ring((j+1)/rows),'trturt'[j%6],.015)
 for A,B in zip(ring(0,.061),ring(1,.036)):beam(A,B,.059,'n')
 box(x,y,z+h,a+.133,f+.133,.12,'g')
def parapet(x,y,z,w,d,n,m):
 for j,(delta,hh,c) in enumerate([(.07,.128,'b'),(.146,.207,'t'),(.181,.065,'g'),(.14,.108,'h')]):
  box(x,y,z+hh/2,w+delta,d+delta,hh+.012,c);z+=hh
 for k in range(4):
  pose(k,x,y);W,D,N=(w,d,n) if k%2==0 else (d,w,m);Y=D/2-.105
  box(0,Y,z+.093,W,.255,.226,'a');box(0,Y,z+.214,W+.013,.27,.064,'s',.01)
  for i in range(0 if k%2==0 else 1,N if k%2==0 else N-1):
   X=(W-.33)*(i/(N-1)-.5);L=min(.56,(W-.28)/N*.72+.06)
   box(X,Y,z+.397,L,.306,.323,'a');box(X,Y,z+.567,L+.05,.358,.085,'d',.013)
 pose()
def barracks():
 global group
 group='Foundation';box(0,0,-.036,5.64,5.7,.328,'d',.058,.979);box(0,0,.134,5.53,5.59,.113,'a');box(0,1.98,.193,5.44,1.575,.057,'s')
 for j in range(3):box(-.28,1.46+.257*j,.29-.029*j,1.83+.11*j,.32,.21-.049*j,'h' if j!=1 else 'a')
 group='Keep';box(-.14,-.664,1.105,4.55,3.61,1.904,'a',.051);box(-.14,-.664,.421,4.71,3.77,.42,'s');box(-.14,-.664,.646,4.757,3.811,.097,'h');box(-.14,-.664,2.419,4.576,3.64,.987,'p');box(-.14,-.664,1.981,4.699,3.752,.148,'b')
 for k in range(4):
  pose(k,-.14,-.664);W,D=(4.55,3.61) if k%2==0 else (3.61,4.55);Y=D/2
  for i in range(5):box((i-2)*(W-.13)/4,Y,2.435,.113,.136,.909,'b',.01)
  for i in sign:
   beam((i*(W/2-.1),Y,2.045),(i*(W/2-.745),Y,2.825),.051,'m');window(i*W*.134,Y,2.453,.283,.452)
   if k!=0 or i<0:slit(i*W*.296,Y,1.292)
  for X in [-W*.5+.122,W*.5-.122]+([0] if k%2==1 else []):
   for j in range(5):box(X,Y+.061,.403+j*.333,.331,.37-j*.032,.333,'ahahh'[j])
 pose();parapet(-.14,-.664,2.838,4.749,3.791,7,6)
 for j in range(9):box(-.14,-2.047+.345*j,3.361,4.202,.338,.05,'asa'[j%3],.006)
 group='Gate';gate(-.28,1.14,.385,.667,1.677);badge(-.28,1.482,2.54,.853)
 for x in [-1.748,.959]:
  box(x,1.308,2.521,.536,.047,.79,'t');box(x,1.316,2.182,.542,.058,.059,'g');box(x,1.307,2.937,.69,.091,.063,'m');badge(x,1.383,2.581,.426)
 group='RightTurret';X=1.953;Y=1.023
 box(X,Y,1.971,1.228,1.387,3.601,'a',.049);box(X,Y,.567,1.445,1.541,.731,'s');box(X,Y,.932,1.475,1.576,.138,'h');box(X,Y,2.062,1.343,1.481,.12,'h');window(X,1.735,1.528,.394,.701);badge(X,1.802,2.905,.796)
 for i in sign:
  for j in range(4):box(X+i*.5,1.691,.39+j*.334,.239,.203,.322,'haaa'[j]);
 pose(-1,X,Y);window(0,.611,2.801,.355,.743);pose();parapet(X,Y,3.741,1.355,1.479,3,3)
 group='Yard';flag(-1.275,-.557,3.397,1.602,1.016);flag(1.897,1.064,4.274,.756,.565)
 for s in sign:
  x=-1.956 if s<0 else 1.949
  for j in range(4):
   u=x+(j-1.5)*.224;v=1.769+.14*(j%2);post(u,2.147,.255,.034,v,'m');post(u,2.147,v+.237,.081,.263,'j',4,.047);post(u,2.147,v+.166,.056,.099,'g')
  for h in [.418,1.173]:box(x,2.217,h,1.092,.178,.138,'w')
  for i in sign:box(x+.469*i,2.18,.747,.121,.204,1.07,'b')
  badge(x,2.351,.932,.892)
  for i in sign:box(x+i*.546,2.636,.571,.144,.142,.726,'m');box(x+i*.546,2.636,.928,.161,.16,.088,'i')
  for h in [.43,.705]:box(x,2.639,h,1.148,.103,.089,'w',.009)
def hall():
 global group
 group='Terrace';box(0,-.314,-.043,5.861,5.292,.314,'d',.058);box(0,-.318,.158,5.788,5.263,.178,'s');box(0,-1.131,.269,5.684,3.613,.146,'a')
 for j in range(3):
  for i in range(7):box((i-3)*.797,.952+j*.483,.27,.784,.47,.137,'aahaaha'[(i+j)%7],.011)
 for j in range(4):
  h=.354-.087*j;box(0,2.247+.194*j,h*.5-.027,2.174+.124*j,.291,h+.048,'h' if j%2==0 else 'a')
 for j in range(3):box(0,1.208+.232*j,.398-j*.029,1.88+j*.109,.283,.21-j*.06,'h')
 group='Wings';Y=-1.15
 for i in sign:
  x=i*1.871;box(x,Y,1.615,1.516,2.95,2.648,'p');box(x,Y,.526,1.665,3.128,.366,'s');box(x,Y,.73,1.693,3.177,.102,'h');box(x,Y,1.74,1.647,3.057,.121,'b');window(x,.329,1.23,.595,.664);window(x,.329,2.362,.595,.752)
  for dx in sign:
   box(x+dx*.688,.315,1.795,.193,.199,2.286,'m');box(x+dx*.688,.324,2.779,.251,.245,.22,'h')
  pose(-i,x,Y)
  for j in [-.89,0,.89]:
   for h in [1.225,2.346]:window(j,.766,h,.402,.627)
  for j in [-1.397,-.45,.45,1.397]:box(j,.754,1.732,.115,.115,2.237,'m')
  pose();hip(x,Y,2.971,1.956,3.422,.972,.196,1.707,4)
 group='Clockhouse';box(0,-.818,2.245,2.393,3.478,3.884,'h',.042);box(0,-.818,.662,2.543,3.642,.617,'s');gate(0,.922,.491,.669,1.776)
 for s in sign:
  x=s*1.062;box(x,.954,1.596,.239,.314,2.325,'a');box(x,.951,.672,.345,.414,.501,'h');box(x,.951,2.497,.37,.442,.215,'h');box(x,.974,3.487,.247,.244,1.431,'a');box(x,1.112,3.476,.182,.055,1.113,'t')
 for h,z,c,w in [(.164,2.701,'m',2.641),(.099,2.826,'g',2.706),(.176,4.133,'t',2.646)]:box(0,-.804,z,w,3.823,h,c)
 for y,r,c in [(.912,.648,'b'),(1.016,.58,'g'),(1.087,.491,'p')]:disc(0,y,3.472,r,.109,c,20)
 for i in range(12):disc(.398*cos(i*pi/6),1.192,3.472+.398*sin(i*pi/6),.038 if i%3==0 else .024,.037,'m',6)
 for x,z in [(.278,.184),(-.178,.129)]:beam((0,1.224,3.472),(x,1.224,3.472+z),.038,'b')
 disc(0,1.238,3.472,.054,.05,'g');hip(0,-.831,4.273,2.838,4.032,1.228,.463,1.416,6);flag(-.113,-.438,5.532,.847,.927)
 group='Forecourt'
 for s in sign:
  x=s*1.568;X=s*2.568
  for h,c,w in [(.532,'a',1.165),(.762,'h',1.233)]:box(s*2.071,2.007,h,w,.202,.349 if c=='a' else .105,c)
  for h,c in [(.532,'a'),(.762,'h')]:box(X,1.221,h,.19,1.588,.354 if c=='a' else .106,c)
  for a in [x,X]:
   box(a,2.007,.616,.367,.36,.652,'a');box(a,2.007,.932,.413,.408,.127,'h');box(a,2.007,1.029,.259,.251,.091,'g')
  post(x,2.007,1.064,.071,.549,'i');post(x,2.007,1.553,.172,.095,'g');post(x,2.007,1.643,.146,.308,'e');post(x,2.007,1.951,.201,.185,'i',8,.21)
  post(X,2.007,1.023,.042,1.607,'m');post(X,2.007,2.591,.082,.251,'g',6,.071);a=X-s*.228;box(a,2.007,2.509,.711,.08,.084,'g');box(a,2.007,1.927,.539,.059,1.139,'t');box(a,2.011,1.382,.551,.065,.084,'g');badge(a,2.092,2.021,.51)

def bake(n,parts,tower=False):
 bm=bmesh.new();layer=bm.verts.layers.int.new('PartID');keys=list(colors)
 for j,part in enumerate(parts):
  for e,(vs,fs,cs) in geom[part].items():
   vv=[bm.verts.new((x,y if tower else -y,z)) for x,y,z in vs];new=[]
   for v in vv:v[layer]=j
   for face,c in zip(fs,cs):
    f=bm.faces.new([vv[i] for i in face]);f.material_index=keys.index(c);new.append(f)
   bmesh.ops.recalc_face_normals(bm,faces=new);bm.normal_update()
   if e>.003:
    ed=list({u for f in new for u in f.edges if u.calc_face_angle(0)>.42});bmesh.ops.bevel(bm,geom=ed,offset=e,segments=1,affect='EDGES',clamp_overlap=True)
 bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001);bm.normal_update()
 me=b.data.meshes.new(n);bm.to_mesh(me);bm.free();ob=b.data.objects.new(n,me);b.context.collection.objects.link(ob);b.context.view_layer.objects.active=ob;ob.select_set(True)
 for ma in mats:me.materials.append(ma)
 a=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER');col=np.ones((len(me.loops),4),dtype=np.float32);lc={k:np.array(linear(k)) for k in colors}
 for f in me.polygons:
  c=keys[f.material_index];f.material_index=ids[c];f.use_smooth=True
  if c not in 'tge':
   for i in f.loop_indices:
    v=me.vertices[me.loops[i].vertex_index].co;col[i,:3]=lc[c][:3]*(.81+.19*min(1,max(0,v.z))+.046*sin(v.x*3+v.y*4+v.z*2))
 a.data.foreach_set('color',col.ravel());me.update();me.set_sharp_from_angle(angle=1.483)
 wn=ob.modifiers.new('EdgeNormals','WEIGHTED_NORMAL');wn.weight=80;wn.keep_sharp=True;b.ops.object.modifier_apply(modifier=wn.name)
 for j,k in enumerate(parts):
  ix=[i for i,d in enumerate(ob.data.attributes['PartID'].data) if d.value==j];ob.vertex_groups.new(name=k).add(ix,1.,'REPLACE');assert ix
 ob.data.attributes.remove(ob.data.attributes['PartID']);b.context.view_layer.update();return ob

def emit(n):
 reset();tower=n in names[2:]
 if tower:towers(n)
 else:(barracks if n=='兵营' else hall)()
 ob=bake(n,list(geom),tower);bounds=np.array(ob.bound_box);print(n,bounds.min(0),bounds.max(0));assert abs(bounds[:,2].min()+.2)<.001
 if n=='兵营':assert max(abs(bounds[:,:2]).flatten())<=2.9 and 4.6<bounds[:,2].max()<5.4
 if n=='城镇大厅':assert max(abs(bounds[:,:2]).flatten())<=3.
 if tower:rig(n,ob)
 out=target(n);out.parent.mkdir(parents=True,exist_ok=True);b.ops.wm.save_as_mainfile(filepath=str((S/(n+'.blend')).resolve()),compress=True)
 b.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',export_vertex_color='ACTIVE',export_yup=True,export_animations=tower,export_animation_mode='ACTIONS',export_anim_single_armature=True,export_extras=True)
 data=out.read_bytes();doc=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]]);print('EXPORT',n,[m['name'] for m in doc['materials']], [a['name'] for a in doc.get('animations',[])],sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives']))

H=4.34
def towers(n):
 global group
 ar=n=='箭塔';group='Tier_1_Plinth'
 box(0,0,-.016,3.59,3.59,.368,'d',.046,.973);box(0,0,.214,3.493,3.493,.188,'s',.042);box(0,0,.362,3.442,3.442,.151,'h',.026)
 group='Tier_2_Shaft'
 for j in range(9):
  w=3.231-.109*j;z=.634+.423*j;box(0,0,z,w,w,.422,'asaahaasa'[j],.012,(w-.109)/w)
  for i in sign:
   for v in sign:box(i*(w*.5-.15),v*(w*.5-.15),z,.367 if j%2 else .41,.41 if j%2 else .367,.413,'hahaahhah'[j])
 for j in range(4):
  pose(j);box(0,1.277,2.974,.381,.15,.915,'s',.009);box(0,1.351,2.975,.204,.108,.739,'k',.008);box(0,1.333,2.521,.478,.212,.122,'h');box(0,1.254,3.409,.429,.206,.112,'h')
 pose();gate(0,1.493,.397,.433,1.691);box(0,0,4.218,2.524,2.524,.244,'s');box(0,0,4.285,2.645,2.645,.11,'h')
 group='Crown'
 for j,w in enumerate([2.786,3.229,3.756]):box(0,0,H+.073+j*.149,w,w,.151,'bwb'[j])
 for j in range(4):
  pose(j)
  for i in range(-2,3):
   x=.717*i;beam((x*.691,1.13,3.632),(x,1.786,4.691),.092 if not ar else .127,'m' if not ar else 'w')
   if ar:box(x,1.729,4.592,.256,.285,.219,'i');disc(x,1.845,4.594,.045,.077,'g',6)
  box(0,1.783,4.981,3.597,.211,.426,'m');box(0,1.805,5.196,3.639,.249,.109,'l')
  if not ar:
   for i in range(-2,3):
    X=i*.733;box(X,1.785,5.433,.443,.282,.439,'b');box(X,1.785,5.654,.491,.336,.112,'w')
  else:
   for i in sign:
    box(i*1.663,1.67,5.511,.282,.297,1.506,'m');box(i*1.663,1.733,5.142,.322,.354,.347,'i');disc(i*1.663,1.914,5.141,.057,.046,'g',6)
    beam((i*1.663,1.717,5.324),(i*1.208,1.717,6.192),.092,'w')
   box(0,1.687,6.126,3.587,.279,.329,'m');box(0,1.721,5.57,2.653,.18,.791,'w');box(0,1.741,5.248,3.535,.221,.163,'b')
   for x in [-.837,0,.837]:
    box(x,1.803,5.621,.359,.078,.576,'b');box(x,1.856,5.621,.237,.051,.457,'k',.012);box(x,1.859,5.379,.448,.126,.107,'l')
   for x in [-.421,.421]:box(x,1.819,5.627,.125,.161,.847,'m')
  if j%2==0:
   box(0,1.947,4.331,.939,.079,1.627,'t');box(0,1.951,3.561,.956,.088,.106,'g');badge(0,2.035,4.466,.781);box(0,1.966,5.126,1.072,.119,.084,'g')
 pose()
 if ar:
  hip(0,0,6.311,4.059,4.059,1.164,.522,.522,5)
  for i in sign:
   x=i*1.302;post(x,1.991,4.459,.18,.597,'b',8,1.1)
   for z in [4.538,4.996]:post(x,1.991,z,.201,.083,'i')
   for j in range(4):
    a=x+(j-1.5)*.081;v=a+(j-1.5)*.054;h=5.662+.096*(j%2);beam((a,2,4.908),(v,2.045,h),.021,'l',6);beam((v,2.045,h-.221),(v,2.045,h),.047,'h',4,.73);post(v,2.045,h,.023,.066,'m',6)
 else:
  for j in range(10):box((j-4.5)*.329,0,4.789,.32,3.33,.076,'mww'[j%3],.008)
  box(-.367,0,4.903,.378,.381,.219,'i')
 group='Pennant';flag(-.061 if ar else -.367,0,7.487 if ar else 4.925,1.465 if ar else 1.91,1.181 if ar else 1.,ar)

def rig(n,o):
 ar=n=='箭塔';arm=b.data.armatures.new('Tower');ob=b.data.objects.new(n+'_Rig',arm);b.context.collection.objects.link(ob);b.context.view_layer.objects.active=ob;ob.select_set(True);b.ops.object.mode_set(mode='EDIT')
 def bone(k,a,p=None):
  u=arm.edit_bones.new(k);u.head=a;u.tail=V(a)+V((0,0,.253))
  if p:u.parent=arm.edit_bones[p]
 bone('Root',(0,0,0));bone('Tier_1_Plinth',(0,0,0),'Root');bone('Tier_2_Shaft',(0,0,.417),'Root');bone('Tier_3_Crown_Socket',(0,0,H),'Tier_2_Shaft');bone('Crown',(0,0,H),'Tier_3_Crown_Socket');bone('Pennant',(-.061 if ar else -.367,0,7.487 if ar else 4.925),'Crown');bone('Muzzle',(0,2.159,5.621 if ar else 5.84),'Crown')
 b.ops.object.mode_set(mode='OBJECT');o.parent=ob;o.modifiers.new('Bind','ARMATURE').object=ob;ob.animation_data_create()
 for k,seq in {'idle':[(0,0,0,0,0),(15,0,0,-3,0),(30,0,0,1,0),(45,0,0,3,0),(60,0,0,0,0)],'attack':[(0,0,0,0,0),(6,0,-1.7,-3,0),(9,0,1.2,2,0),(12,0,4.2,7,-.103),(18,0,-.76,-2,0),(24,0,0,0,0)],'hurt':[(0,0,0,0,0),(3,1.9,3.2,7,-.094),(7,-.81,-1.4,-4,0),(12,0,0,0,0)],'death':[(0,0,0,0,0),(6,1.3,-1,-4,0),(12,-2.8,3,4,-.15),(23,-5.3,12,21,-1.4),(31,-3.6,24,32,-4.67),(36,-3.7,28,30,-4.89)]}.items():
  a=b.data.actions.new(k);a.use_fake_user=True;ob.animation_data.action=a
  for f,lean,pitch,wave,sink in seq:
   for key,rot,loc in [('Tier_2_Shaft',(0,0,lean),(0,sink,0)),('Crown',(pitch,0,0),(0,sink*.32,0)),('Pennant',(0,wave,wave*.84),(0,0,0))]:
    u=ob.pose.bones[key];u.rotation_mode='XYZ';u.rotation_euler=tuple(map(radians,rot));u.location=loc;u.keyframe_insert('rotation_euler',frame=f);u.keyframe_insert('location',frame=f)
 ob.animation_data.action=b.data.actions['idle'];b.context.scene.frame_start=0;b.context.scene.frame_end=60;b.context.scene.frame_set(0)

def master():
 reset();towers('哨塔');bake('Tier_1_Plinth',['Tier_1_Plinth'],True);bake('Tier_2_Shaft',['Tier_2_Shaft'],True)
 socket=b.data.objects.new('Tier_3_Crown_Socket',None);b.context.collection.objects.link(socket);socket.location.z=H;socket.empty_display_type='CIRCLE';socket['elevation_m']=H;socket['reserved_only']='炮塔 / 法塔 (interface only)';socket['forward_gltf']='-Z'
 for n in names[2:]:
  if n=='箭塔':geom.clear();towers(n)
  crown=bake('Crown_'+n,['Crown','Pennant'],True);crown.data.transform(M.Translation((0,0,-H)));crown.parent=socket;crown.hide_render=n=='箭塔';crown.hide_set(n=='箭塔')
 b.ops.wm.save_as_mainfile(filepath=str((S/'Tower_Modular_Master.blend').resolve()),compress=True)

if __name__=='__main__':
 for n in sys.argv[1:] or names+['master']:
  if n=='master':master()
  else:emit(n)
