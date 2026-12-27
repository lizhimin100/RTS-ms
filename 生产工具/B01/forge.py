import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
from math import sin,cos,pi,radians
from motion import build_rigs,animate
lock=load(rec/'lock.json')[0]
assert len(lock['tree'])==25 and len(lock['actions'])==12
if master.exists():raise FileExistsError(master)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=108
def coll(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
base,df,ct,inf,mil,ac,mt=map(coll,['BaseBody','DeformRig_25','ControlRig','Kit_Infantry','Kit_Militia_Proof','12_Actions','Shared_PBR_Mats'])
D,C=build_rigs(lock,df,ct)
def lin(c):return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
pal={'ink':'16120F','strap':'412922','boot':'58382B','oak':'8F5434','hide':'AE7042','skin':'DE9966','beard':'522F22','felt':'333845','hem':'5E5660','linen':'C9B899','iron':'445368','mail':'293240','steel':'8294A3','edge':'C1CFD4','blade':'A4BACA','team':'305DA5','team_trim':'D9B55C'}
mats={}
for n,m,r in [('Forged',.78,.35),('Hide_Oak',.025,.58),('Matte',0,.84),('team',0,.79),('team_trim',.32,.48)]:
 ma=bpy.data.materials.new(n);ma.use_nodes=True;t=ma.node_tree;s=t.nodes.get('Principled BSDF')
 s.inputs['Metallic'].default_value=m;s.inputs['Roughness'].default_value=r
 if n in pal:
  s.inputs['Base Color'].default_value=lin(pal[n]);ma.diffuse_color=lin(pal[n])
 else:
  node=t.nodes.new('ShaderNodeVertexColor');node.layer_name='Enamel';node.location=(-420,220)
  t.links.new(node.outputs[0],s.inputs['Base Color'])
 mats[n]=ma
def mat(k):return k if k in mats else 'Forged' if k in ['iron','steel','mail','edge','blade'] else 'Hide_Oak' if k in ['boot','strap','oak','hide'] else 'Matte'
class Piece:
 def __init__(self,n,c,b):
  self.n=n;self.c=c;self.b=b;self.v=[];self.f=[];self.ks=[];self.w=[];self.pivot=Vector((0,0,0));self.R=Matrix.Identity(3)
 def transform(self,p,ang=(0,0,0)):
  self.pivot=Vector(p);self.R=Euler(tuple(map(radians,ang))).to_matrix()
 def solid(self,rings,k,sharp=False):
  n=len(rings[0]);start=len(self.v)
  def face(idx,color):
   self.f.append(idx);self.ks.append(color)
  for row in rings:
   self.v.extend([self.pivot+self.R@Vector(z) for z in row]);self.w.extend([self.b]*n)
  face(list(reversed(range(start,start+n))),k if isinstance(k,str) else k[0])
  for j in range(len(rings)-1):
   o=start+j*n
   for i in range(n):
    h=(i+1)%n;col=k if isinstance(k,str) else k[j+1]
    face([o+i,o+h,o+h+n,o+i+n],col if isinstance(col,str) else col[i%len(col)])
  face(list(range(len(self.v)-n,len(self.v))),k if isinstance(k,str) else k[-1])
 def loft(self,x,y,levels,k,c=.04):
  rings=[]
  for row in levels:
   z,w,d,*off=row;u=w/2;v=d/2;a=min(c,u*.7,v*.7);dx,dy=(off+[0,0])[:2]
   pts=[(-u+a,-v),(u-a,-v),(u,-v+a),(u,v-a),(u-a,v),(-u+a,v),(-u,v-a),(-u,-v+a)] if a else [(-u,-v),(u,-v),(u,v),(-u,v)]
   rings.append([(x+dx+i,y+dy+j,z) for i,j in pts])
  self.solid(rings,k)
 def box(self,x,y,z,w,d,h,k,c=0,e=0):
  lo=z-h/2;hi=z+h/2
  self.loft(x,y,[(lo,w-2*e,d-2*e),(lo+e,w,d),(hi-e,w,d),(hi,w-2*e,d-2*e)] if e else [(lo,w,d),(hi,w,d)],k,c)
 def badge(self,pts,y,d,k,bevel=0):
  if sum(x*z1-z*x1 for (x,z),(x1,z1) in zip(pts,pts[1:]+pts[:1]))>0:pts=pts[::-1]
  x0,z0=np.mean(pts,0)
  def row(y,f):return [(x0+(x-x0)*f,y,z0+(z-z0)*f) for x,z in pts]
  self.solid([row(y,1),row(y+d,1)] if not bevel else [row(y,1),row(y+d-bevel,1),row(y+d,.92)],k)
 def finish(self):
  me=bpy.data.meshes.new(self.n);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(self.n,me);self.c.objects.link(ob)
  keys=list(dict.fromkeys(map(mat,self.ks)))
  for name in keys:me.materials.append(mats[name])
  colors=me.color_attributes.new(name='Enamel',type='FLOAT_COLOR',domain='CORNER')
  for face,k in zip(me.polygons,self.ks):
   face.material_index=keys.index(mat(k));face.use_smooth=True
   for l in face.loop_indices:colors.data[l].color=lin(pal[k])
  # Area weighting confines the highlight to narrow chamfers
  norm=[Vector((0,0,0)) for v in self.v]
  for f in me.polygons:
   for i in f.vertices:norm[i]+=f.normal*f.area**1.3
  me.normals_split_custom_set([(norm[me.loops[l].vertex_index].normalized()*.68+f.normal*.32).normalized() if .16<f.normal.dot(norm[me.loops[l].vertex_index].normalized())<.91 else f.normal for f in me.polygons for l in f.loop_indices])
  for bone in sorted(set(self.w)):
   g=ob.vertex_groups.new(name=bone);g.add([i for i,k in enumerate(self.w) if k==bone],1.,'REPLACE')
  if self.c!=base:
   # Copy rigid region weights directly from the base source groups
   for g in ob.vertex_groups:
    if g.name in body.vertex_groups:
     srcg=body.vertex_groups[g.name];w=next(x.weight for v in body.data.vertices for x in v.groups if x.group==srcg.index)
     g.add([i for i,k in enumerate(self.w) if k==g.name],w,'REPLACE')
  mod=ob.modifiers.new('Skin','ARMATURE');mod.object=D;ob.parent=D
  ob['socket_groups']=', '.join(sorted(set(self.w)))
  return ob
P=Piece('Mesh_BlockyBase',base,'hips')
P.loft(0,0,[(.56,.46,.30),(.695,.405,.29),(.76,.38,.275)],'felt')
P.b='spine';P.box(0,0,.795,.365,.263,.23,'felt',.036)
P.b='chest';P.loft(0,0,[(.825,.357,.264),(1.11,.49,.308),(1.17,.38,.26)],'felt')
P.b='neck';P.box(0,0,1.192,.22,.215,.167,'strap',.03)
P.b='head';P.loft(0,.012,[(1.215,.31,.275),(1.28,.394,.345),(1.54,.405,.352),(1.607,.34,.31)],'skin',.049)
P.loft(0,-.039,[(1.268,.4,.237),(1.517,.409,.268),(1.611,.316,.2)],'beard',.035)
P.badge([(-.169,1.331),(-.115,1.291),(-.067,1.307),(.067,1.307),(.115,1.291),(.169,1.331),(.15,1.233),(0,1.185),(-.15,1.233)],.176,.019,'beard')
P.box(0,.198,1.359,.06,.052,.075,'skin',.01)
P.box(0,.198,1.292,.075,.009,.012,'ink')
for s,l in [(1,'R'),(-1,'L')]:
 P.b='head';P.box(.081*s,.190,1.39,.029,.013,.045,'ink')
 P.badge([(s*.042,1.412),(s*.124,1.436),(s*.13,1.456),(s*.039,1.439)],.189,.015,'strap')
 x=.132*s;P.b='thigh_'+l;P.box(x,0,.526,.204,.233,.322,'felt',.032)
 P.b='shin_'+l;P.loft(x,0,[(.089,.17,.191),(.31,.205,.214),(.406,.19,.205)],'boot',.027)
 P.box(x,0,.324,.218,.235,.06,'oak',.025)
 P.b='foot_'+l;P.loft(x,0,[(0,.218,.336),(.045,.229,.349),(.115,.222,.326),(.158,.18,.226,0,-.029)],['ink','ink','boot','boot','boot'],.033)
 x=s*.352;P.b='shoulder_'+l;P.box(x,0,1.089,.193,.221,.167,'felt',.035)
 P.b='upperarm_'+l;P.box(x,0,.989,.171,.192,.275,'felt',.028)
 P.b='forearm_'+l;P.transform((x,0,.87),(64,0,0));P.box(0,0,-.074,.158,.16,.216,'boot',.025)
 P.box(0,0,-.16,.172,.179,.038,'oak',.02)
 P.transform((0,0,0));P.b='hand_'+l;P.box(x,.238,.754,.176,.184,.177,'strap',.03)
 P.box(x-s*.075,.267,.793,.066,.114,.077,'boot',.01)
body=P.finish()
P=Piece('Halfplate • Dawn watch',inf,'chest')
P.loft(0,0,[(.795,.373,.30),(.831,.413,.33),(1.07,.526,.398),(1.147,.507,.357),(1.182,.379,.32)],['mail','steel','iron','steel','blade','iron'],.066)
P.badge([(-.114,1.148),(.114,1.148),(.10,.946),(0,.841),(-.10,.946)],.194,.016,'team')
P.badge([(-.09,1.094),(0,1.046),(.09,1.094),(.09,1.06),(0,1.005),(-.09,1.06)],.209,.008,'team_trim')
P.box(0,0,1.172,.372,.328,.055,'mail',.071)
P.b='hips';P.box(0,0,.761,.436,.336,.092,'strap',.033)
P.box(0,.178,.759,.138,.026,.086,'team_trim',.009)
P.box(0,.193,.759,.087,.012,.045,'boot')
for s,l in [(1,'R'),(-1,'L')]:
 x=s*.35;P.b='shoulder_'+l
 P.loft(x,0,[(.977,.221,.259),(.999,.262,.313),(1.082,.229,.29)],['mail','steel','iron','iron'],.04)
 P.loft(x,0,[(1.048,.266,.34),(1.077,.292,.362),(1.107,.288,.357),(1.2,.257,.319,-s*.019),(1.237,.18,.245,-s*.038)],['mail','mail','team_trim','team','team','team'],.052)
 P.b='forearm_'+l;P.transform((x,0,.87),(64,0,0))
 P.loft(0,0,[(-.171,.178,.194),(-.145,.188,.204),(-.04,.196,.215),(-.021,.189,.211)],['mail','steel','iron','blade','mail'],.032)
 P.transform((0,0,0));P.b='thigh_'+l
 P.loft(s*.133,0,[(.506,.221,.291,0,.012),(.535,.232,.307,0,.012),(.716,.186,.327)],['mail','steel','iron','mail'],.033)
 P.b='shin_'+l;P.box(s*.132,.092,.395,.19,.094,.164,'iron',.026,.017)
 P.b='foot_'+l;P.box(s*.132,.111,.104,.228,.142,.072,'iron',.029)
P.finish()
P=Piece('Helm • High tide',inf,'head')
P.loft(0,0,[(1.429,.475,.443),(1.55,.454,.428),(1.642,.36,.343),(1.671,.242,.23)],['mail','iron','steel','iron','steel'],.074)
P.loft(0,.004,[(1.439,.502,.496),(1.465,.519,.509),(1.504,.475,.458)],['mail','team_trim','iron','steel'],.065)
for s in (-1,1):
 P.badge([(s*.237,1.491),(s*.154,1.454),(s*.143,1.356),(s*.106,1.258),(s*.194,1.215),(s*.226,1.256)],.102,.109,'iron',.015)
 P.box(s*.208,-.022,1.369,.054,.292,.244,'iron',.018)
 P.box(s*.192,.214,1.405,.035,.014,.035,'team_trim',.008)
P.box(0,-.176,1.354,.407,.09,.22,'mail',.034)
P.badge([(-.05,1.524),(.05,1.524),(.026,1.457),(0,1.43),(-.026,1.457)],.238,.029,'team_trim')
P.loft(0,0,[(1.51,.094,.454),(1.646,.087,.359),(1.69,.079,.261)],'team_trim',.012)
P.loft(0,0,[(1.598,.098,.301),(1.694,.13,.39,0,-.021),(1.755,.097,.315,0,-.074)],'team',.024)
P.finish()
P=Piece('Kite • North star',inf,'shield')
P.transform((-.352,.238,.754),(0,0,23))
P.box(0,.048,.025,.063,.16,.244,'boot',.012)
shape=[(-.265,.349),(-.182,.401),(0,.437),(.182,.401),(.265,.349),(.236,-.072),(.157,-.196),(0,-.318),(-.157,-.196),(-.236,-.072)]
def esc(f):return [(x*f,.075+(z-.075)*f) for x,z in shape]
P.badge(shape,.091,.074,'oak')
P.badge(esc(1.025),.139,.059,'steel',.013)
P.badge(esc(.91),.197,.009,'mail')
P.badge(esc(.862),.205,.009,'team')
P.badge([(-.211,.322),(0,.373),(.211,.322),(.211,.287),(0,.335),(-.211,.287)],.213,.006,'team_trim')
P.badge([(0,.305),(.042,.147),(.178,.098),(.05,.065),(0,-.16),(-.05,.065),(-.178,.098),(-.042,.147)],.214,.014,'team_trim')
P.badge([(0,.154),(.041,.103),(0,.013),(-.041,.103)],.227,.012,'iron')
for s in (-1,1):
 P.box(s*.182,.222,-.015,.022,.015,.022,'team_trim')
P.finish()
P=Piece('Sword • Broadleaf',inf,'weapon_R')
P.transform((.352,.238,.754),(-19,14,-16))
P.box(0,0,0,.059,.068,.302,'oak',.012)
P.box(0,0,-.153,.097,.094,.075,'team_trim',.021)
P.badge([(-.162,.088),(-.145,.155),(0,.174),(.145,.155),(.162,.088),(.09,.121),(-.09,.121)],-.04,.08,'team_trim',.012)
P.box(0,0,.149,.107,.093,.091,'iron',.015)
P.box(0,.048,.153,.051,.015,.048,'team_trim')
rings=[]
for z,w,d in [(.174,.05,.021),(.232,.079,.032),(.729,.053,.026),(.879,.003,.003)]:
 rings.append([(w*i,d*j,z) for i,j in [(-1,0),(-.62,-.67),(0,-1),(.62,-.67),(1,0),(.62,.67),(0,1),(-.62,.67)]])
P.solid(rings,['iron']+[['edge','steel','blade','edge','edge','steel','blade','edge']]*3+['edge'])
P.finish()
P=Piece('Watch cap',mil,'head')
P.loft(0,0,[(1.467,.448,.42),(1.561,.453,.424),(1.666,.399,.366,.016,-.026),(1.722,.275,.257,.04,-.054)],['strap','oak','team','team','team'],.068)
P.box(0,.025,1.491,.465,.483,.069,'boot',.067)
P.box(0,.273,1.493,.072,.018,.051,'team_trim')
P.finish()
P=Piece('Jerkin',mil,'chest')
P.loft(0,0,[(.804,.409,.315),(1.112,.521,.349),(1.17,.401,.292)],['strap','oak','hide','oak'],.043)
P.box(0,0,1.159,.416,.359,.082,'team',.059)
P.b='hips';P.box(0,0,.757,.439,.34,.093,'strap',.044)
P.box(0,.17,.768,.099,.037,.073,'team_trim')
for s,l in [(-1,'L'),(1,'R')]:
 P.b='shoulder_'+l;P.box(.342*s,0,1.107,.219,.276,.148,'team',.034,.024)
 P.b='thigh_'+l;P.box(.131*s,0,.628,.21,.269,.164,'oak',.024)
P.finish()
P=Piece('Hatchet',mil,'weapon_R')
P.transform((.352,.238,.754),(-15,18,0))
P.box(0,0,.145,.06,.067,.597,'hide',.012)
P.badge([(-.058,.337),(.047,.34),(.196,.282),(.211,.481),(.06,.429),(-.058,.429)],-.041,.082,'iron',.01)
P.badge([(.166,.291),(.196,.282),(.211,.481),(.18,.469)],-.043,.086,'edge')
P.finish()
mil.hide_viewport=mil.hide_render=True
for c in (inf,mil,base):print(c.name,sum(len(o.data.loop_triangles) for o in c.objects))
animate(C,lock,ac)
D.hide_set(True);C.show_in_front=False
for o in [C,D]:o.data.display_type='OCTAHEDRAL'
for o in [C,*mats.values()]:
 if o!=C:o.use_fake_user=True
mt['palette']=json.dumps(pal);mt['materials']=','.join(mats)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_location=(0,0,.88);a.spaces.active.region_3d.view_distance=3.22
  a.spaces.active.region_3d.view_rotation=Euler((1.3,0,2.79)).to_quaternion()
  a.spaces.active.shading.color_type='VERTEX'
  a.spaces.active.overlay.show_overlays=False
from sockets import install
install(sc,D,C,ct)
bpy.ops.wm.save_as_mainfile(filepath=str(master.resolve()),relative_remap=True)

