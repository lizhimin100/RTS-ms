from pathlib import Path
import sys,os,json,bpy,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kits import *
import pack
from math import radians,sin,cos,pi
from mathutils import Quaternion
D=Path(__file__).resolve().parents[1];os.chdir(D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
roster=json.loads(Path('src/roster.json').read_text('utf8'))
humans=[u for u,v in roster.items() if v['category']=='HUMAN_FOOT' or u=='musketeer']
src=Path('src');src.mkdir(exist_ok=True)
master=src/'BlockyHuman_Master.blend'
def path(u):return master if u in humans else src/('BlockyKnight_Mounted.blend' if u=='knight' else ('Enemy_' if roster[u]['side']=='enemies' else 'Alliance_')+u.title()+'.blend')
def setup():
 global sc
 bpy.context.preferences.filepaths.save_version=0
 sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=108;sc.render.filepath='//'
 forms.palette()
def save(p):
 sc.frame_set(0);bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),relative_remap=False,compress=True)
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
def mix(t,a=0.,b=1.):
 x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def pulse(t,a,b,c,d):return mix(t,a,b)-mix(t,c,d)
def rot(x=0,y=0,z=0):return Euler(tuple(map(radians,(x,y,z)))).to_matrix().to_4x4()
def tr(p):return Matrix.Translation(Vector(p))
def keys(pb,m,f):
 pb.matrix_basis=m
 for prop in ['location','rotation_quaternion','scale']:pb.keyframe_insert(prop,frame=f)
def basis(pb,world,parent):
 m=pb.bone.matrix_local.inverted()
 if pb.parent:m=m@pb.parent.bone.matrix_local@parent.inverted()
 return m@world
def targets(C,world,f):
 for n,m in world.items():
  p=C.pose.bones[n];keys(p,basis(p,m,world.get(p.parent.name,p.parent.matrix) if p.parent else None),f)
def solve(C,world,s,hand,R,grip=None,gripR=None):
 l='R' if s>0 else 'L';U,F,H,W=[C.pose.bones[x+'_'+l] for x in ['upperarm','forearm','hand','GRIP']]
 start=(world.get("shoulder_"+l,U.parent.matrix)@U.parent.bone.matrix_local.inverted())@U.bone.head_local;end=Vector(hand);axis=(end-start).normalized();L=(end-start).length
 pole=Vector((s*.53,-.52,-1));pole=(pole-axis*axis.dot(pole)).normalized()
 reach=max(.485,L);a=.22*reach/.485;b=.265*reach/.485
 along=(L*L+a*a-b*b)/(2*max(L,.01));el=start+axis*along+pole*math.sqrt(max(0,a*a-along*along))
 for bone,p,q in [(U,start,el),(F,el,end)]:
  v=q-p;B=bone.bone.matrix_local
  world[bone.name]=tr(p)@((bone.bone.tail_local-bone.bone.head_local).rotation_difference(v).to_matrix().to_4x4())@tr(-B.translation)@B@Matrix.Diagonal((1,max(.96,min(1.50,v.length/bone.bone.length)),1,1))
 def at(p,r,b):return tr(p)@r@tr(-b.bone.head_local)@b.bone.matrix_local
 world[H.name]=at(end,R,H)
 world[W.name]=at(grip if grip is not None else end,gripR if gripR is not None else R,W)
def baseaction(a):
 if a in bpy.data.actions:return a
 if a in ['carry_wood','carry_gold']:return 'walk'
 if a in ['cast','shoot']:return 'attack'
 return 'idle'
def clear(C):
 C.animation_data.action=None
 for b in C.pose.bones:b.matrix_basis=Matrix.Identity(4)
def author(u,a,C):
 clear(C)
 base=baseaction(a);srcact=bpy.data.actions[base];A=srcact.copy();A.name=u+'.'+a;A.use_fake_user=True
 C.animation_data.action=A
 ranged=u in ['archer','crossbowman','musketeer'];two=ranged or u=='spearman'
 N=int(A.frame_range[1])
 if a=='reload':N=42
 if ranged and a in ['attack','shoot','cast']:N=36 if u=='archer' else 32
 if a=='cast' and u=='spearman':N=24
 A['last']=N;A['unit']=u
 if not two and u not in ['infantry','militia','farmer','swordsman','blackiron','spellbreaker']:return
 for f in range(N+1):
  t=f/N;ph=2*pi*t;walk=a.endswith('walk') or a in ['carry_wood','carry_gold']
  guard=float(a.startswith('guard'))
  if a=='guard_raise':guard=mix(t,.06,.9)
  if a=='guard_lower':guard=1-mix(t,.1,.94)
  death=mix(t,.13,.79) if a.endswith('death') else 0
  hurt=pulse(t,0,.32,.35,1) if a.endswith('hurt') else 0
  attack=a.endswith('attack') or a in ['shoot','cast']
  wind=pulse(t,0,.29,.29,.49) if attack else 0
  hit=pulse(t,.29,.5,.55,1) if attack else 0
  wob=sin(ph) if walk else sin(2*ph)*.22 if a.startswith('idle') else 0
  world={}
  clear(C);C.animation_data.action=srcact;sc.frame_set(round(t*srcact.frame_range[1]));C.animation_data.action=A
  if not two:
   if u=='spellbreaker' and death:
    b=C.pose.bones['GRIP_R'];m=b.matrix@b.bone.matrix_local.inverted();pt=Vector((.352,.238,.754))
    world[b.name]=tr(m@pt)@rot(-12,15+41*death,0)@tr(-pt)@b.bone.matrix_local
   if u=='spellbreaker' and not death:
    solve(C,world,1,(.427+.114*wind+.054*hit,.279+.168*hit,.779+.211*wind+.12*hit+.06*guard+.018*wob-.065*hurt),rot(-63*hit+18*wind+9*guard,14+15*wind,59*hit-17*wind))
   if attack:
    p=C.pose.bones['GRIP_R'];k={'infantry':0,'militia':-5,'farmer':-17,'swordsman':-7,'blackiron':-12,'spellbreaker':8}[u]
    if u not in ('infantry','spellbreaker'):world[p.name]=p.matrix@rot(17*wind+k*hit,0,(74 if u=='spellbreaker' else 15)*hit)
    if a in ['attack','cast'] and u!='militia':
     p=C.pose.bones['upperarm_L'];world[p.name]=tr((0,.109*hit,0))@p.matrix
   if u in ('militia','blackiron','farmer') and not death:
    heavy=u=='blackiron'; tool=u=='farmer'
    lift=(.375 if heavy else .29)*wind
    solve(C,world,1,((.491 if heavy else .414)+.085*wind+.023*hit,.277-.066*wind+.224*hit+.032*wob,.791+lift+.106*hit+.031*wob+.072*guard-.046*hurt),rot(-9+43*wind-(83 if heavy else 68)*hit+5*wob,13+15*wind,0))
   if u in ('militia','blackiron','farmer') and death:
    b=C.pose.bones['GRIP_R'];m=b.matrix@b.bone.matrix_local.inverted();pt=Vector((.352,.238,.754))
    world[b.name]=tr(m@pt+Vector((.096 if u in ("blackiron","farmer") else 0,.052,.128*death)))@rot(-9-36*death,13+56*death+(19 if u=="farmer" else 0),0)@tr(-pt)@b.bone.matrix_local
    hand=C.data.bones['hand_R']
    world['hand_R']=world[b.name]@b.bone.matrix_local.inverted()@hand.matrix_local
   if u=='spellbreaker' and a=='cast':
    solve(C,world,1,(.449,.295+.127*hit,.781+.299*wind+.255*hit),rot(-21*hit,11,0))
    solve(C,world,-1,(-.384,.309+.153*hit,.82+.158*hit),rot(6*wind,0,0))
   if u=='farmer':
    carry=a.startswith('carry')
    if carry or a.startswith('idle_'):
     lift=pulse(t,0,.25,.72,1)
     h=Vector((-.219,.431,.804+.019*wob)) if carry else Vector((-.352,.238,.754)).lerp(Vector((-.322,.072+.034*sin(6*ph),1.293+.024*sin(5*ph))) if a.endswith('scratch') else Vector((-.51,.063,1.498+.031*sin(ph))),lift)
     solve(C,world,-1,h,rot(0,0,0))
    for key,active in [('GRIP_L',a=='carry_wood'),('shield','gold' in a)]:
     ctrl=C.data.bones[key]
     loc=h if active else C.pose.bones['hand_L'].head+Vector((.009 if key=='shield' else -.009,0,0))
     world[key]=tr(loc)@Matrix.Scale(1 if active else .002,4)@tr(-ctrl.head_local)@ctrl.matrix_local
   if death and u in ['farmer','blackiron','spellbreaker']:
    p=C.pose.bones['forearm_R'];world[p.name]=tr((0,0,.061*death))@p.matrix
   targets(C,world,f);continue
  if ranged and (attack or a in ['reload','idle_b','idle_alt']):
   clear(C);C.animation_data.action=bpy.data.actions['idle'];sc.frame_set(round(t*108));C.animation_data.action=A
   for n in ['hips','spine','chest','head','thigh_L','shin_L','foot_L','thigh_R','shin_R','foot_R']:
    world[n]=C.pose.bones[n].matrix.copy()
   aim=pulse(t,.01,.39,.58,.93) if attack else 0
   kick=pulse(t,.5,.57,.6,.79) if attack else 0
   pitch=-6*aim+9*kick if attack else -12*sin(pi*t)**2 if a=='reload' else 0
   yaw=-(21 if u=='archer' else 13)*aim+8*wob
   M=tr((0,0,.82))@rot(pitch,0,yaw)@tr((0,0,-.82))
   for n in ['spine','chest','head']:world[n]=M@world[n]
   world['head']=world['head']@rot(-pitch*.6,-yaw*.7,0)
   for n in ['shoulder_L','shoulder_R']:world[n]=M@C.pose.bones[n].matrix
  else:aim=kick=0
  release=mix(t,.105,.30) if a.endswith('death') else 0
  if u=='spearman':
   if attack:
    M=tr((0,0,.97))@rot(0,0,-66*hit+20*wind)@tr((0,0,-.97))
    for n in ['chest','shoulder_L','shoulder_R']:world[n]=M@C.pose.bones[n].matrix
    world['head']=M@C.pose.bones['head'].matrix@rot(0,48*hit,0)
   h=Vector((.109+.006*wind+.113*hit+.026*guard*(1-hit),.38+.021*wind+.041*hit+.022*guard,.812+.045*wind+.111*hit+.032*guard+.022*wob))
   R=rot(-6-18*wind-81*hit-12*guard*(1-hit)+4*wob,-16*(1-hit),27*hit)
   if a=='cast':
    h=Vector((.149,.39+.083*hit,.83+.19*wind+.08*hit));R=rot(-9-31*hit,-12,0)
   h=h.lerp(Vector((.643,-.481,.205)),death)
   R=R.to_quaternion().slerp(rot(-90,0,0).to_quaternion(),death).to_matrix().to_4x4()
   h.x+=.229*sin(pi*death)
   if a.endswith('death'):h.y+=.143*pulse(t,0,.14,.18,.39)
   L=h+(R.to_3x3()@Vector((0,0,.242-.023*hit)))
   solve(C,world,1,h,R);solve(C,world,-1,L.lerp(C.pose.bones['hand_L'].head,release),R)
  elif u=='archer':
   draw=pulse(t,.03,.49,.49,.55) if attack else 0
   h=Vector((-.147+.095*aim,.495+.154*aim,.836+.19*aim+.026*wob+.053*hurt))
   R=rot(-5-6*wob,18*(1-aim),23*(1-aim))
   h=h.lerp(Vector((-.614,-.362,.412)),death)
   R=R.to_quaternion().slerp(rot(-88,0,0).to_quaternion(),death).to_matrix().to_4x4()
   h.x-=.263*sin(pi*death)
   hand=h+R.to_3x3()@Vector((0,-.195-.085*draw,0))
   solve(C,world,-1,h,R)
   solve(C,world,1,(hand+Vector((.097,0,0))).lerp(C.pose.bones['hand_R'].head,release),R,hand+R.to_3x3()@Vector((.061,.259,0)),R)
   world['shield']=tr(h+R.to_3x3()@Vector((.062,.064-.085*draw,.056)))@R@tr((.352,-.238,-.754))@C.data.bones['shield'].matrix_local
  else:
   load=sin(pi*t)**2 if a=='reload' else 0
   h=Vector((.081,.388+.106*aim+.091*load-.021*kick+.013*wob,.821+.221*aim+.06*kick+.026*wob+.054*hurt))
   R=rot(9-9*aim+14*kick+12*load+3*wob,0,24*(1-aim)+3)
   h=h.lerp(Vector((.521,-.341,.35)),death)
   R=R.to_quaternion().slerp(rot(4,0,0).to_quaternion(),death).to_matrix().to_4x4()
   h.x+=.191*sin(pi*death)
   L=h+R.to_3x3()@Vector((-.103-.053*load,.164-.044*load,-.052+.111*load))
   solve(C,world,1,h,R);solve(C,world,-1,L.lerp(C.pose.bones['hand_L'].head,release),R)
   if u=='crossbowman':
    recoil=pulse(t,.47,.53,.7,.95) if attack else pulse(t,0,.17,.22,.71) if a=='reload' else 0
    world['GRIP_L']=tr(h+R.to_3x3()@Vector((0,.244*recoil,0)))@R@tr((-.352,-.238,-.754))@C.data.bones['GRIP_L'].matrix_local
   world['shield']=tr(h)@R@tr((-.352,-.238,-.754))@C.data.bones['shield'].matrix_local
  if ranged and 'shield' in world and ((attack and .5<=t<.88) or (u=='archer' and release>.05)):
   m=world['shield'];pt=Vector((-.352 if u=='archer' else .352,.238,.754));pivot=C.data.bones['shield'].matrix_local.inverted()@pt
   world['shield']=m@tr(pivot)@Matrix.Scale(.002,4)@tr(-pivot)
  targets(C,world,f)

def buildhuman():
 bpy.ops.wm.open_mainfile(filepath=str((D.parents[2]/'生产源/B01/BlockyHuman_Master.blend').resolve()))
 setup();forms.D=bpy.data.objects['DEFORM_RIG'];C=bpy.data.objects['CONTROL_RIG']
 bpy.data.collections['Kit_Militia_Proof'].name='Kit_Militia'
 for u in humans:
  n='Kit_'+u.title();c=bpy.data.collections.get(n) or col(n)
  foot(u,c);c.hide_viewport=c.hide_render=u!='infantry'
  for a in roster[u]['required']:
   if u!='infantry' or a=='attack':author(u,a,C)
  print('kit',u,flush=True)
 clear(C);C.animation_data.action=bpy.data.actions['idle']
 save(master)
def bake(u):
 rig=bpy.data.objects['DEFORM_RIG'];C=bpy.data.objects.get('CONTROL_RIG') or rig
 cols=['BaseBody','Kit_'+u.title()] if u in humans else ['Model']
 acts={};bones=[b.name for b in rig.data.bones];lock={'tree':{b.name:b.parent.name if b.parent else None for b in rig.data.bones}}
 if u in humans:C.pose.bones['shield'].constraints[0].mute=u in ['archer','crossbowman','farmer']
 for a in roster[u]['required']:
  act=bpy.data.actions.get(u+'.'+a) or bpy.data.actions[a]
  clear(C);C.animation_data.action=act;frames=[]
  for f in range(int(act.get('last',act.frame_range[1]))+1):
   sc.frame_set(f)
   poses={n:pack.convert(rig.pose.bones[n].matrix) for n in bones}
   frames.append([pack.trs(pack.local(poses,n,lock)) for n in bones])
  acts[a]=frames
 out=Path(roster[u]['path']);out.parent.mkdir(parents=True,exist_ok=True)
 pack.export(out,u,rig,cols,acts)
 import hashlib
 p=Path('attack_sync.json');a=json.loads(p.read_text('utf8'));a[u]['sha256']=hashlib.sha256(out.read_bytes()).hexdigest();p.write_text(json.dumps(a,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 new='build' in args
 for group in dict.fromkeys(path(u) for u in roster if u in args or 'all' in args or ('foot' in args and u in humans) or ('others' in args and u not in humans)):
  selected=[u for u in roster if path(u)==group and (u in args or any(k in args for k in ['all','foot','others']))]
  if new:
   if group.exists():raise FileExistsError(group)
   if group==master:buildhuman()
   else:
    from assemble import build
    build(selected[0],roster[selected[0]],group)
  bpy.ops.wm.open_mainfile(filepath=str(group.resolve()));setup()
  for u in selected:bake(u)
