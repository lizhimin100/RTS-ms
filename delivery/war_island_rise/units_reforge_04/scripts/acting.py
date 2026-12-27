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
  if name=='walk':N=38 if giant else 34 if u=='gnoll' else 20 if 'scout' in u else 22 if 'sentinel' in u else 26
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
    add('gel',d=(0,y,.399*launch+.163*hit),s=(1+.54*squash,1+.39*squash+.24*hit,max(.126,1-squash)))
    add('core',d=(0,0,.038*idle+.056*stride-.075*hit+.052*wind))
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
    alt=name=='attack_alt';sage='shaman' in u;raid='raider' in u;sentry='sentinel' in u;swift='scout' in u;heavy=u=='gnoll';king='chief' in u
    if sage and name=='cast':
     wind=pulse(t,0,.32,.4,.63);hit=pulse(t,.4,.62,.72,1)
    bend=-8 if giant else -31 if raid else -17 if sage else 6 if sentry else -13 if swift else -9 if heavy else -2
    tilt=sin(ph)*6 if sage else 2*idle
    advance=.39 if raid else .21 if swift else .128
    add('hips',68*death,-6*hurt,0,((.082 if giant else .042)*stride,advance*hit-.091*wind-.1*hurt,-.074*wind-.1*hit-.147*slump-.55*death))
    add('chest',bend+(11 if raid else -12)*hit+12*wind+14*hurt+tilt+19*howl+22*death-20*slump,(2 if giant else 4)*stride,(-14*wind+18*hit)*(-1 if alt else 1)+5*stride+tilt*(sage or swift))
    add('skull',-bend*.65+6*hit-6*wind-6*hurt-tilt+13*howl-9*death,2*idle,-12*hit+(22 if sentry else 7)*sin(ph)*('idle' in name))
    if gn:
     add('jaw',-32*howl-17*hit-3*(idle+1));add('tail',11*hit+15*stride-82*death,24*stride+8*idle)
    for s,l in [(-1,'L'),(1,'R')]:
     sw=stride*s;lift=max(0,cos(ph)*s) if walk else 0
     step=13 if giant else 24 if swift or raid else 17
     crouch=9 if heavy else 6 if raid else 0
     add('thigh'+l,step*sw+19*lift+12*wind+13*hit+38*death+crouch)
     add('hock'+l,-34*lift-24*wind-22*hit-86*death-2*crouch)
     add('paw'+l,-step*sw+15*lift+12*wind+9*hit-18*death+crouch)
     a=hit if (s>0)!=alt else 0;w=wind if (s>0)!=alt else 0
     if giant:
      add('arm'+l,9-11*sw+105*w+55*a+44*guard+17*death,-s*(3+6*w+19*death))
      add('wrist'+l,6+10*w-12*a+27*guard+9*hurt)
      for k in ['fist','digits','thumb','seal','toe','knee']:add(k+l,(9*guard+13*w) if k=='fist' else 0,s*death*24,d=(s*.23*death,0,0) if k=='seal' else (0,0,0))
     elif sage:
      cast=name=='cast'
      add('arm'+l,(23 if s<0 else 7)+((69 if cast else 43)*hit if s<0 else 39*wind+17*hit)+5*idle-6*sw+15*howl,-s*(11+14*wind+13*hit+35*death))
      add('wrist'+l,7*idle+14*wind-8*hit)
      if s>0:add('axe',-35*wind-(19 if cast else 65)*hit-46*death,16+12*wind)
      else:add('buckler',-28*hit)
     elif sentry and s>0:
      add('armR',12+39*hit-9*wind-6*sw,-9-13*hit-24*death)
      add('wristR',-8*hit+4*sw)
      add('axe',-15-107*hit-37*wind-57*death,5+8*wind)
     elif (raid or heavy or king) and s>0:
      add('armR',(19 if raid else 5)+56*w+39*a-7*sw+12*howl,-10-16*w-8*a-37*death)
      add('wristR',13*w-8*a+4*sw)
      add('axe',(-8 if not raid else 7)-13*w-(97 if raid else 112)*a-53*death,(25 if raid else 28 if king else 19)+9*w+14*death)
     else:
      liftarm=34 if sage and s<0 else -9 if raid and s>0 else 12 if sentry else 4
      add('arm'+l,liftarm-9*sw+(55 if raid else 42)*a+(64 if heavy else 14)*w+18*howl+7*hurt+2*idle,-s*(5+12*w+15*a+41*death+13*howl))
      add('wrist'+l,5*sw+9*w-7*a+9*howl+9*idle*sage)
      if s>0:add('axe',(26+114*a-21*w if raid else -42*a+17*w if sage else -117*a-18*w)-64*death+(-15 if sentry else 0),(15 if sage else 0)+7*w+21*death+9*howl)
      else:add('buckler',6*wind-11*hit-14*death)
   # Ground the lowest vertex after the body roll. Preserve airborne hop height.
   if not gel:
    lowest=min((vs@np.array(transforms[n])[2,:3]).min()+transforms[n][2][3] for n,vs in pts.items())
    for n in transforms:transforms[n][2][3]-=float(lowest)
   world={n:m@C.data.bones[n].matrix_local for n,m in transforms.items()}
   targets(C,world,f)
 C.animation_data.action=bpy.data.actions['idle']
