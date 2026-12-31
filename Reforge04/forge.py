import bpy as b,bmesh,random,sys
from mathutils import Vector as V, Matrix as M
from math import *
from pathlib import Path as P
R=P('Reforge04');A=R/'建筑/联盟';src=R/'A';src.mkdir(exist_ok=True)
colors=dict(team='265392',team_trim='D9B55C',slate='344254',blue='475970',ridge='263448',pine='71422c',oak='935935',walnut='482c21',wheat='c8883d',straw='e7af54',limestone='c4b399',cream='e9d8b4',mortar='8a806e',char='30242a',iron='414253',silver='98a6ac',shadow='16120F',leaf='8f9e43',red='a14129',fire='ff7024',clay='9b704a')
main='兵营 农场 哨塔 铁匠铺 伐木场 靶场'.split()
def prism(verts,n,c):
 i=len(vs);vs.extend(verts);fs.extend([list(range(i,i+n))[::-1],list(range(i+n,i+2*n))]+[[i+k,i+(k+1)%n,i+n+(k+1)%n,i+n+k] for k in range(n)]);ids.extend([list(colors).index(c)]*(n+2))
def block(x,y,z,w,d,h,c,rot=None,t=1):
 q=rot if rot is not None else M.Identity(3);prism([V((x,y,z))+q@V((i*w*s/2,j*d*s/2,k*h/2)) for k,s in [(-1,1),(1,t)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],4,c)
def rx(a):return M.Rotation(a,3,'X')
def ry(a):return M.Rotation(a,3,'Y')
def rod(a,b,w,c,d=None):
 a,b=V(a),V(b);block(*((a+b)/2),w,d or w,(b-a).length,c,(b-a).to_track_quat('Z','Y').to_matrix())
def cyl(x,y,z,r,h,c,axis='Z',n=12,t=1):
 q={'Z':M.Identity(3),'Y':rx(-pi/2),'X':ry(pi/2)}[axis];prism([V((x,y,z))+q@V((r*s*cos(k*tau/n),r*s*sin(k*tau/n),h*j*.5)) for j,s in [(-1,1),(1,t)] for k in range(n)],n,c)
def shield(x,y,z,s):
 for c,f,u in [('team_trim',1,0),('team',.82,.055)]:
  prism([(x+i*s*f,y+a+u,z+j*s*f) for a in [0,.06] for i,j in [(-.45,.51),(.45,.51),(.38,-.18),(0,-.56),(-.38,-.18)]],5,c)
 block(x,y+.135,z,.29*s,.06,.29*s,'team_trim',ry(pi/4))
def flag(x,y,z,h=1.5):
 cyl(x,y,z+h/2,.05,h,'walnut');cyl(x,y,z+h,.095,.19,'team_trim',t=.1);block(x+.407,y,z+h-.31,.78,.075,.52,'team');block(x+.42,y+.043,z+h-.31,.23,.035,.23,'team_trim',ry(.785));block(x+.8,y,z+h-.31,.05,.08,.52,'team_trim')
def roof(x,y,z,w,d,r,hay=False):
 a=atan2(r,w/2);L=hypot(w/2,r);N=ceil(d/.63);K=ceil(L/.54)
 for s in [-1,1]:
  q=ry(s*a);o=V((x,y,z+r));block(*(o+q@V((s*L/2,0,-.09))),L,d,.18,'walnut',q)
  for j in range(K):
   f=L/K;u=0
   for k in range(N+j%2):
    m=d/N*(.5 if j%2 and k in [0,N] else 1);c=random.choice(['wheat','straw','wheat'] if hay else ['blue','slate','slate','ridge']);block(*(o+q@V((s*(j+.5)*f,-d/2+u+m/2,.056))),f+.014,m-.008,.122,c,q@ry(-s*.085));u+=m
  for v in [-1,1]:block(*(o+q@V((s*L/2,v*(d/2+.035),0))),L+.1,.13,.25,'oak' if hay else 'pine',q)
  block(x+s*w/2,y,z-.06,.16,d+.2,.2,'walnut')
 block(x,y,z+r+.09,.27,d+.26,.23,'pine' if hay else 'ridge')
 for v in [-1,1]:block(x,y+v*(d/2+.08),z+r+.1,.3,.1,.26,'team_trim')
def hall(x,y,w,d,e,r,hay=False,open=False):
 if not open:
  block(x,y,(e+.19)/2,w,d,e-.19,'limestone' if name=='兵营' else 'cream');prism([(x+i,y+v*d/2,z) for v in [-1,1] for i,z in [(-w/2,e),(0,e+r-.16),(w/2,e)]],3,'oak')
 for v in [-1,1]:
  Y=y+v*d/2;block(x,Y,e-.1,w+.26,.2,.22,'walnut');block(x,Y,e+r*.36,.16,.18,r*.76,'walnut')
  for s in [-1,1]:
   X=x+s*w/2;block(X,Y,(e+.16)/2,.2,.22,e-.16,'pine');block(X,y,e-.1,.22,d,.25,'walnut');rod((X,Y,e-.7),(X-s*.55,Y,e-.14),.14,'oak');block(X,Y,.42,.36,.36,.48,'mortar');block(X,Y,.69,.39,.39,.1,'limestone')
   if not open:
    for j in range(1,5 if name=='兵营' else 2):block(X,Y,.63+.32*j,.35 if j%2 else .44,.44 if j%2 else .35,.31,'limestone' if j%2 else 'cream')
  if not open:
   block(x,Y,.42,w,.16,.39,'mortar');block(x,Y,.68,w,.19,.13,'pine')
   for j in [-1,1]:
    X=x+v*w/2;u=y+j*d*.21;Z=e*.55;block(X,u,Z,.08,.68,.85,'shadow');block(X+v*.065,u,Z,.1,.07,.81,'oak');block(X+v*.066,u,Z+.11,.1,.68,.07,'oak');block(X+v*.08,u,Z-.46,.24,.86,.13,'limestone')
 if not open:
  Y=y+d/2;h=min(2,e-.39);block(x,Y+.04,.2+h/2,1.4,.17,h,'shadow')
  for j in range(6):block(x+(j-2.5)*.18,Y+.135,.19+h*.47,.17,.06,h*.93,'pine' if j%2 else 'oak')
  for s in [-1,1]:
   block(x+s*.68,Y+.15,.2+h/2,.16,.28,h,'walnut')
   for a in [.28,.75]:block(x+s*.36,Y+.19,.2+h*a,.42,.065,.09,'iron')
  block(x,Y+.14,h+.22,1.65,.32,.2,'walnut');block(x,Y+.36,.25,1.66,.61,.16,'limestone')
 if name=='伐木场':
  for i in range(12):block(x-1.65+.3*i,y,e+1.03-.084*i,.295,d+.64,.18,'pine' if i%3 else 'oak',ry(.273))
  for s in [-1,1]:
   rod((x-1.85,y+s*1.7,e+1.07),(x+1.84,y+s*1.7,e+.04),.18,'walnut');rod((x-1.48,y+s*1.32,e+.88),(x+1.48,y+s*1.32,e+.04),.19,'pine')
  for i in [-1,1]:block(x-1.45,y+i*d/2,e+.43,.18,.18,.94,'walnut')
  block(x,y+d/2+.14,e-.29,1.25,.1,.7,'team');shield(x,y+d/2+.21,e-.32,.63)
 else:
  roof(x,y,e,w+.65,d+.65,r,hay);shield(x,y+d/2+.16,e+r*.29,min(1,r*.75))
 if name=='靶场':
  for i in range(5):block(x+(i-2)*.62,y+d/2+.71,e-.24,.61,.84,.12,'team' if i%2==0 else 'cream',rx(-.38))
  for i in [-1,1]:rod((x+i*1.48,y+d/2,e-.93),(x+i*1.48,y+d/2+1.04,e-.48),.092,'oak')
def fence(x,y,w):
 for i in [-1,0,1]:block(x+i*w/2,y,.65,.13,.14,.96,'pine');block(x+i*w/2,y,1.15,.17,.18,.1,'oak')
 for j in [.53,.88]:block(x,y+.07,j,w,.09,.12,'oak')
def build():
 block(0,0,-.03,5.54,5.34,.34,'mortar',t=.98);block(0,0,.16,5.41,5.21,.1,'clay' if name in ['农场','靶场','伐木场'] else 'limestone')
 if name=='酒馆内部':
  for j in range(13):block(0,(j-6)*.38,.23,5.22,.37,.07,'oak' if j%3 else 'pine')
  block(0,-2.37,1.68,5.22,.21,2.87,'cream')
  for s in [-1,1]:
   block(s*2.51,-.82,1.68,.2,3.22,2.87,'limestone');block(s*2.51,1.58,.65,.2,1.64,.81,'limestone')
   for y in [-2.31,.79,2.33]:block(s*2.51,y,1.73 if y<2 else .75,.25,.25,3.04 if y<2 else 1.05,'walnut')
   for y in [-2.31,.79]:rod((s*2.51,y,2.39),(s*1.79,y,3.09),.17,'pine')
   block(s*1.39,1.22,.62,.48,.55,.71,'pine');block(s*1.39,1.22,1.03,1.06,1.52,.16,'oak');block(s*1.39,1.22,1.12,.42,1.48,.045,'team');cyl(s*1.39,1.41,1.16,.18,.06,'cream');cyl(s*1.61,.83,1.25,.1,.26,'team_trim')
   for i in [-1,1]:
    for j in [-1,1]:cyl(s*1.39+.78*i,1.22+.43*j,.48,.16,.49,'walnut');cyl(s*1.39+.78*i,1.22+.43*j,.77,.23,.11,'oak')
   cyl(s*1.78,-1.73,.82,.45,1.1,'pine');
   for z in [.42,1.19]:cyl(s*1.78,-1.73,z,.466,.1,'iron')
  for y in [-2.31,.79]:block(0,y,3.14,5.35,.2,.22,'walnut')
  for i in range(12):block((i-5.5)*.29,-.71,.77,.28,.66,1,'pine' if i%2 else 'oak')
  block(0,-.71,1.34,3.74,.82,.16,'walnut');block(0,-2.19,2.17,1.52,.11,1.7,'team');shield(0,-2.09,2.21,1.13)
  for x in [-1.31,-1.02,.81,1.34]:cyl(x,-.74,1.59,.104,.34,'leaf');cyl(x,-.74,1.82,.049,.14,'leaf')
 elif name=='兵营':
  hall(0,-.4,3.92,3.44,2.99,1.72)
  for s in [-1,1]:
   X=1.55*s;block(X,1.47,1.93,.58,.16,1.77,'team');block(X,1.47,1.03,.58,.18,.11,'team_trim');shield(X,1.59,2.18,.58)
   for j in range(3):block(X,1.91,.38+.36*j,.71,.69,.346,'cream' if j==2 else 'mortar')
   block(X,1.91,1.32,.81,.8,.17,'limestone');cyl(X,1.91,1.53,.25,.28,'iron',t=1.25);cyl(X,1.91,1.82,.18,.36,'fire',t=.12)
  flag(-1.89,-1.7,3.04,2.07)
 elif name=='农场':
  hall(-.89,-.68,2.62,2.75,2.08,1.06,True);fence(1.68,2.14,1.5);fence(1.68,-1.9,1.5)
  for x in [1.12,1.68,2.24]:
   block(x,.16,.28,.42,3.55,.17,'pine',t=.74)
   for j in range(8):
    y=-1.28+.41*j;h=random.uniform(.45,.8);cyl(x,y,.32+h/2,.114,h,'leaf',n=6,t=.68);cyl(x,y,.41+h,.132,.38,'straw',n=6,t=.35)
  for i in range(2):
   x=-2.16+i*.81;cyl(x,1.82,.59,.38,.95,'straw','Y');
   for y in [1.56,2.08]:cyl(x,y,.59,.391,.08,'pine','Y')
  flag(.54,-1.78,1.7)
 elif name=='哨塔':
  for i in range(9):
   w=3.39-i*.119;block(0,0,.44+.467*i,w,w,.46,'limestone' if i%3 else 'mortar',t=(w-.119)/w)
   for s in [-1,1]:
    for v in [-1,1]:block(s*(w/2-.13),v*(w/2-.13),.44+.467*i,.36,.36,.45,'cream')
  for i in [0,1,2]:block(0,0,4.45+.17*i,2.82+i*.54,2.82+i*.54,.18,'walnut' if i!=1 else 'oak')
  for k in range(4):
   q=M.Rotation(k*pi/2,3,'Z');block(*(q@V((0,1.78,5.16))),3.64,.2,.53,'pine',q);block(*(q@V((0,1.78,5.43))),3.7,.24,.1,'oak',q)
   for i in range(-2,3):
    X=i*.71;block(*(q@V((X,1.78,5.67))),.45,.29,.42,'walnut',q);block(*(q@V((X,1.78,5.9))),.49,.35,.1,'oak',q)
    rod(q@V((X*.72,1.12,3.61)),q@V((X,1.81,4.75)),.19,'pine')
   block(*(q@V((0,1.375,2.95))),.24,.12,.86,'shadow',q)
  flag(-.39,0,4.89,2.02);block(0,2.01,4.36,1.08,.1,2,'team');block(0,2.01,3.39,1.08,.12,.12,'team_trim');shield(0,2.1,4.56,.83);block(0,1.62,1.13,1.05,.17,1.83,'walnut')
 else:
  smith=name=='铁匠铺';mill=name=='伐木场';hall(-.77,-.82,2.94,2.66,2.41,1.14 if mill else 1.04,False,True);flag(-1.02 if mill else -2.28,-1.87,2.86 if mill else 2.19,.99 if mill else 1.38)
  for j in range(3):block(-.75,-2.14,.62+.51*j,2.81,.12,.46,'pine' if j%2 else 'oak')
  if smith:
   x=1.52;y=-.91;block(x,y,1.08,1.61,1.69,1.74,'mortar');block(x,y,2.44,1.69,1.73,1.04,'limestone',t=.58)
   for j in range(4):block(x,y,3.09+.27*j,1,1,.26,'mortar' if j%2 else 'limestone')
   block(x,y,4.12,1.22,1.22,.24,'iron');block(x,y,4.247,.82,.82,.025,'shadow');block(x,0,1.17,1.16,.15,1.08,'shadow');block(x,.1,.97,.9,.07,.54,'fire');block(x,.26,.66,1.62,.95,.27,'iron')
   for i in range(8):cyl(x+random.uniform(-.51,.51),random.uniform(.27,.58),.84,.11,.21,'fire' if i%2 else 'char',n=6)
   cyl(.32,1.63,.54,.45,.68,'pine');block(.32,1.63,1.07,.62,.47,.41,'iron',t=.62);block(.32,1.63,1.37,.94,.52,.21,'iron');cyl(.97,1.63,1.37,.16,.4,'silver','X',t=.1)
   fence(-1.59,1.27,1.33)
   for j in range(3):
    X=-2.03+.45*j;block(X,1.41,1.06,.15,.08,1.41,'silver');block(X,1.41,1.77,.38,.15,.11,'team_trim');block(X,1.41,2.01,.1,.1,.38,'walnut')
  elif mill:
   for j in range(3):
    for i in range(4-j):
     X=1.02+.43*i+.215*j;Z=.43+.38*j;cyl(X,-.31,Z,.214,3.86,'pine','Y');cyl(X,1.63,Z,.177,.04,'straw','Y');cyl(X,1.658,Z,.09,.025,'oak','Y')
   for X in [-2.09,-.52]:
    for Y in [1.32,1.91]:block(X,Y,.61,.18,.19,.83,'pine')
   block(-1.31,1.61,1.07,2.11,.96,.18,'oak');cyl(-1.31,1.61,1.18,.63,.1,'silver','Y',20);cyl(-1.31,1.61,1.18,.18,.16,'iron','Y')
   for i in range(12):
    a=i*pi/12;block(-1.31+.65*cos(a),1.61,1.18+.65*sin(a),.15,.09,.15,'silver',ry(-a+.52))
  else:
   for X,Y in [(-1.81,1.46),(-.21,1.46),(1.69,.17)]:
    for s in [-1,1]:rod((X+s*.43,Y,.21),(X,Y,1.83),.126,'oak')
    for j,c in enumerate(['wheat','cream','red','cream','red']):cyl(X,Y+.12+.048*j,1.46,.67-.137*j,.21 if j==0 else .073,c,'Y',20)
   for X in [1.25,1.91]:
    cyl(X,-1.52,.63,.31,.83,'pine',t=1.23);cyl(X,-1.52,1.01,.4,.12,'team')
    for j in range(5):
     a=tau*j/5;u=X+.24*cos(a);v=-1.52+.24*sin(a);cyl(u,v,1.51,.031,1.1,'oak',n=6);block(u,v,1.89,.14,.05,.31,'cream')
 if name=='哨塔':
  for i in range(5):block((i-2)*.19,1.739,1.12,.18,.09,1.78,'pine' if i%2 else 'oak')
  for s in [-1,1]:
   for j in range(5):block(.63*s,1.64,.42+j*.38,.25,.39,.353,'cream')
  for z in [.61,1.58]:block(0,1.81,z,1,.08,.12,'iron')
  block(0,1.64,2.25,1.69,.48,.25,'cream');block(0,1.87,1.14,.16,.09,.16,'team_trim',ry(.78))
 if name=='靶场':
  for s in [-1,1]:block(2.17*s,-1.86,1.59,.1,.18,2.73,'pine')
  for i in range(6):block(1.43,-1.79,.37+.3*i,1.52,.17,.28,'oak')
def save():
 mesh=b.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update();o=b.data.objects.new(name,mesh);b.context.collection.objects.link(o);b.context.view_layer.objects.active=o;o.select_set(True)
 for c,h in colors.items():
  m=b.data.materials.new(c);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');rgba=[((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(h)]+[1];bs.inputs['Base Color'].default_value=rgba;m.diffuse_color=rgba;metal=c in ['team_trim','silver','iron'];bs.inputs['Metallic'].default_value=.66 if metal else 0;bs.inputs['Roughness'].default_value=.38 if metal else .78
  if c=='fire':bs.inputs['Emission Color'].default_value=rgba;bs.inputs['Emission Strength'].default_value=2.3
  mesh.materials.append(m)
 for f,i in zip(mesh.polygons,ids):f.material_index=i;f.use_smooth=True
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(mesh);bm.free();m=o.modifiers.new('Hand cut','BEVEL');m.width=.024;m.segments=1;m.use_clamp_overlap=False;m.harden_normals=True;m=o.modifiers.new('Facets','WEIGHTED_NORMAL');m.keep_sharp=True
 b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((src/(name+'.blend')).resolve()));p=A/name;p.mkdir(exist_ok=True,parents=True);b.ops.export_scene.gltf(filepath=str((p/(name+'.glb')).resolve()),export_apply=True,export_animations=False,export_yup=True)
if __name__=='__main__':
 for name in sys.argv[1:] or main:
  b.ops.wm.read_factory_settings(use_empty=True);random.seed(421);vs=[];fs=[];ids=[];build();save()
