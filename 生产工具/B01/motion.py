from common import *
import bpy
from math import sin,cos,pi,radians,acos,atan2
from mathutils import Vector,Matrix,Quaternion,Euler
def build_rigs(lock,df,ct):
 global rest
 points={'root':((0,0,0),(0,0,.34)),'hips':((0,0,.68),(0,0,.808)),'spine':((0,0,.808),(0,0,.97)),'chest':((0,0,.97),(0,0,1.158)),'neck':((0,0,1.158),(0,0,1.218)),'head':((0,0,1.218),(0,0,1.558))}
 for s,l in [(1,'R'),(-1,'L')]:
  x=s*.352;y=s*.132
  for names,pts in [(('shoulder','upperarm','forearm','hand'),[(s*.122,0,1.09),(x,0,1.09),(x,0,.87),(x,.238,.754),(x,.302,.721)]),(('thigh','shin','foot','toe'),[(y,0,.68),(y,0,.395),(y,0,.11),(y,.105,.06),(y,.169,.06)])]:
   for i,name in enumerate(names):points[name+'_'+l]=(pts[i],pts[i+1])
  points['weapon_'+l]=((x,.238,.754),(x,.238,.916))
 points['shield']=points['weapon_L']
 rigs=[]
 for flag,col in [(False,df),(True,ct)]:
  name='CONTROL_RIG' if flag else 'DEFORM_RIG'
  arm=bpy.data.armatures.new(name);o=bpy.data.objects.new(name,arm);col.objects.link(o)
  rigs.append(o);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
  def add(n,p,q,parent):
   b=arm.edit_bones.new(n);b.head=p;b.tail=q;b.use_deform=not flag
   if parent:b.parent=arm.edit_bones[parent]
  for n,parent in lock['tree'].items():add(n,*points[n],parent)
  if flag:
   for l in ['L','R']:
    for end,chain in [('hand','forearm'),('foot','shin')]:
     pos=points[end+'_'+l][0];add('IK_'+end+'_'+l,pos,Vector(pos)+Vector((0,.13,0)),None)
    add('GRIP_'+l,*points['weapon_'+l],'hand_'+l)
  bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
 D,C=rigs
 def copy(b,target,n):
  c=b.constraints.new('COPY_TRANSFORMS');c.target=target;c.subtarget=n
 for b in D.pose.bones:copy(b,C,b.name)
 for l in ['L','R']:
  copy(C.pose.bones['weapon_'+l],C,'GRIP_'+l)
  for end,chain in [('hand','forearm'),('foot','shin')]:
   c=C.pose.bones[chain+'_'+l].constraints.new('IK');c.target=C;c.subtarget='IK_'+end+'_'+l;c.chain_count=2;c.use_stretch=False;c.influence=0
   c.name='IK • 0 FK / 1 IK'
 copy(C.pose.bones['shield'],C,'weapon_L')
 rest={b.name:b.matrix_local.to_quaternion() for b in C.data.bones}
 return D,C
def smooth(t):
 u=max(0,min(1,t));return u*u*(3-2*u)
def ramp(u,a,b):return smooth((u-a)/(b-a))
def animate(C,lock,ac):
 sc=bpy.context.scene
 C.animation_data_create();ad=C.animation_data
 for name,N in lock['actions'].items():
  act=bpy.data.actions.new(name);act.use_fake_user=True;ad.action=act
  tier='TIER_SHARED_CORE' if name in ('idle','walk','hurt','death') else 'TIER_WEAPON_STYLE'
  act['tier']=tier;ac[name]=tier
  for f in range(N+1):
   u=f/N;phase=2*pi*u
   guard=float(name.startswith('guard'))
   if name=='guard_raise':guard=ramp(u,.06,.9)
   if name=='guard_lower':guard=1-ramp(u,.1,.94)
   walk=name.endswith('walk');death=name.endswith('death')
   a,b=(ramp(u,0,.29)-ramp(u,.29,.49),ramp(u,.29,.49)-ramp(u,.56,1)) if name.endswith('attack') else (0,0)
   hurt=(ramp(u,0,.32)-ramp(u,.35,1)) if name.endswith('hurt') else 0
   fall=ramp(u,.13,.79) if death else 0
   slump=(ramp(u,0,.18)-ramp(u,.18,.54)) if death else 0
   breath=sin(phase*2) if name.endswith('idle') else 0
   swing=sin(phase) if walk else 0
   pitch=5*hurt+8*a-14*b-18*slump-5*guard+1.1*breath
   yaw=-36*a+31*b+11*hurt+5*swing+6*guard
   h=.68-.049*guard-.035*b-.045*hurt-.103*slump-.005*abs(breath)
   step=.162-.043*guard
   if walk:h-=.031+.009*cos(phase*2)
   h+=(.211-h)*fall
   def key(n,x=0,y=0,z=0,loc=None):
    p=C.pose.bones[n];q=rest[n]
    if loc is not None:
     p.location=q.inverted()@Vector(loc);p.keyframe_insert('location',frame=f)
    p.rotation_quaternion=q.inverted()@Euler(tuple(map(radians,(x,y,z))),'XYZ').to_quaternion()@q
    p.keyframe_insert('rotation_quaternion',frame=f)
   key('hips',loc=(0,-.497*fall,h-.68))
   key('spine',pitch*.4+89*fall,0,yaw*.42)
   key('chest',pitch*.6,0,yaw*.58)
   key('head',-pitch*.55+5*hurt-9*fall,3*breath,-.69*yaw)
   for l,sign in [('L',-1),('R',1)]:
    R=l=='R'
    t=(u+(.5 if R else 0))%1
    d=(step*(1-4*t) if t<.5 else step*(-1+2*smooth(2*t-1))) if walk else 0
    lift=.092*sin(2*pi*(t-.5))**2 if walk and t>=.5 else 0
    boot=math.radians(61*fall)
    sole=max(.11*cos(boot)+.168*sin(boot),.065*cos(boot)+.1745*sin(boot))
    dz=h-sole-lift;dist=math.hypot(d+.497*fall,dz)
    theta=math.degrees(atan2(d+.497*fall,dz));bend=math.degrees(acos(min(1,dist/.57)))
    key('thigh_'+l,theta+bend);key('shin_'+l,-2*bend);key('foot_'+l,bend-theta+61*fall)
    if R:
     arm=9*guard-12*a+23*b+12*swing-22*hurt+65*fall
     fore=4*guard+31*a-50*b-6*swing+9*hurt+1.7*breath-37*fall
     roll=-45*a-14*b-38*fall
     arm+=(0-arm)*fall;fore+=(-56-fore)*fall;roll+=(-50-roll)*fall
     key('upperarm_R',arm,roll,-28*a+5*b)
     key('forearm_R',fore)
     key('GRIP_R',(-8*a-24*b-9*guard+7*a*guard+9*b*guard)*(1-fall)+15*fall,56*a+4*b+97*fall,0)
    else:
     arm=48*guard+18*a-26*b-11*swing-12*hurt+64*fall
     fore=7*guard-7*a+9*b+6*hurt+1.5*breath-54*fall
     arm+=(2-arm)*fall;fore+=(-52-fore)*fall
     key('upperarm_L',arm,(4*guard+17*b)*(1-fall)+51*fall,(22*guard-17*b)*(1-fall))
     key('forearm_L',fore)
     key('GRIP_L',(-arm-fore+8*guard-12*hurt)*(1-fall)-9*fall,-4*guard,-35*guard*(1-fall)+10*b-19*fall)
  ad.action=None
 ad.action=bpy.data.actions['idle'];sc.frame_set(0)

