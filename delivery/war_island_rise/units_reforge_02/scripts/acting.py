from batch_bake_export_units import *
import batch_bake_export_units as env
def animate(u,v,C,model):
 gel=u.startswith('slime');horse=u=='knight';giant=u=='golem';gn=u.startswith('gnoll')
 C.animation_data_create()
 pts={}
 for o in model.objects:
  for q in o.data.vertices:pts.setdefault(o.vertex_groups[q.groups[0].group].name,[]).append(tuple(q.co))
 pts={k:np.array(p) for k,p in pts.items()}
 for name in v['required']:
  A=bpy.data.actions.new(name);A.use_fake_user=True;C.animation_data.action=A
  N=dict(walk=24 if horse else 28,attack=24 if gel else 30 if giant else 26 if horse else 22 if 'scout' in u else 28,death=34 if gel else 48,hurt=14,idle=72,roar=38,cast=36,attack_alt=32,dash=20,guard_idle=54,guard_raise=14,guard_lower=14)[name]
  for f in range(N+1):
   t=f/N;ph=2*pi*t;walk=name in ('walk','dash');attack=name.startswith('attack') or name=='cast'
   idle=sin(ph*2) if 'idle' in name else 0
   hit=pulse(t,.29,.5,.57,1) if attack else 0
   wind=pulse(t,0,.29,.29,.5) if attack else 0
   hurt=pulse(t,0,.24,.33,1) if name=='hurt' else 0
   death=mix(t,.09,.81) if name=='death' else 0
   slump=pulse(t,0,.17,.21,.51) if name=='death' else 0
   howl=pulse(t,0,.34,.64,.99) if name=='roar' else 0
   stride=sin(ph) if walk else 0;bounce=sin(ph)**2 if walk else 0
   guard=1 if name=='guard_idle' else mix(t) if name=='guard_raise' else 1-mix(t) if name=='guard_lower' else 0
   transforms={}
   def add(n,x=0,y=0,z=0,d=(0,0,0),s=(1,1,1)):
    b=C.data.bones[n];p=b.head_local
    transforms[n]=transforms.get(b.parent.name,Matrix.Identity(4))@tr(d)@tr(p)@rot(x,y,z)@Matrix.Diagonal((*s,1))@tr(-p)
   if gel:
    launch=sin(pi*mix(t,.18,.84)) if walk else 0
    squish=pulse(t,0,.15,.17,.29)+pulse(t,.72,.86,.87,1) if walk else 0
    squash=.23*squish-.172*launch+.243*wind+.29*hurt+.829*death+.056*idle-.16*slump+.128*hit
    y=.398*hit-.093*wind-.068*hurt
    add('gel',d=(0,y,.354*launch+.114*hit),s=(1+.54*squash,1+.39*squash+.24*hit,max(.126,1-squash)))
    add('core',d=(0,0,.021*idle+.019*stride))
    add('crest',-7*idle+14*hit-11*wind+8*stride,4*idle,0)
   elif horse:
    add('barrel',-4*hit+5*wind+9*guard+4*hurt+1.8*stride-9*slump,87*death,0,(0,.13*hit-.078*hurt,.065*bounce-.04*wind-.49*death))
    add('neck',-7*hit+6*hurt+2*idle+3*stride-17*death);add('horse_head',-6*hit+3*idle-6*stride+7*guard,z=4*idle)
    add('tail',12*bounce+8*hit,10*stride+5*idle)
    add('saddle',-3*stride);add('r_chest',-14*hit+9*wind+13*hurt+2*idle-28*death,0,11*hit)
    add('r_helm',6*hit-7*hurt-2*idle,0,-8*hit)
    for s,l in [(-1,'L'),(1,'R')]:
     for j,k in [(1,'fore'),(-1,'hind')]:
      n=k+l;sw=s*j*stride;lift=max(0,s*j*cos(ph)) if walk else 0
      add(n,25*sw+18*lift+22*guard*(j>0)+26*death)
      add(n+'_shin',-39*lift-43*death-46*guard*(j>0))
      add(n+'_hoof',-25*sw+17*lift+19*death)
     add('r_boot'+l,-4*stride+7*hit)
     add('r_arm'+l,14*hit-8*wind+17*guard*(s<0),-9*s*hit)
    add('lance',-46*hit+15*wind-25*guard-15*death,-6*hit,0);add('buckler',-12*hit-14*guard,0,-16*guard)
   else:
    alt=name=='attack_alt';spell=name=='cast' or 'shaman' in u
    add('hips',77*death,-4*hurt,0,(.039*stride,.133*hit-.073*wind,-.081*wind-.059*hit+.043*bounce-.112*slump-.475*death))
    add('chest',-14*hit+9*wind+13*hurt+1.9*idle+17*howl+18*death-19*slump,4*stride,(-13*wind+14*hit)*(-1 if alt else 1)+6*stride)
    add('skull',7*hit-7*wind-5*hurt-2*idle+11*howl-10*death,2*idle,-9*hit+5*idle)
    if gn:
     add('jaw',-27*howl-13*hit-3*(idle+1));add('tail',9*hit+11*stride-88*death,19*stride+7*idle)
    for s,l in [(-1,'L'),(1,'R')]:
     sw=stride*s;lift=max(0,cos(ph)*s) if walk else 0
     add('thigh'+l,19*sw+19*lift+14*wind+12*hit+42*death)
     add('hock'+l,-33*lift-24*wind-21*hit-89*death)
     add('paw'+l,-19*sw+14*lift+10*wind+9*hit+-18*death)
     a=hit if (s>0)!=alt else 0;w=wind if (s>0)!=alt else 0
     add('arm'+l,-13*sw+(81 if giant else 27)*a-17*w+14*howl+5*hurt+1.8*idle,-s*(8*w+17*a+44*death+14*howl))
     add('wrist'+l,5*sw+18*w-8*a+11*howl)
     if gn:
      if s>0:add('axe',26*w-(38 if spell else 98)*a-79*death,7*w+32*death+11*howl)
      else:add('buckler',8*wind-8*hit-14*death)
   # Ground the lowest vertex after the body roll. Preserve airborne hop height.
   if not gel:
    lowest=min((vs@np.array(transforms[n])[2,:3]).min()+transforms[n][2][3] for n,vs in pts.items())
    for n in transforms:transforms[n][2][3]-=float(lowest)
   world={n:m@C.data.bones[n].matrix_local for n,m in transforms.items()}
   targets(C,world,f)
 C.animation_data.action=bpy.data.actions['idle']
