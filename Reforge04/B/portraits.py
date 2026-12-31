"""From project root: .forge/Scripts/python -Xutf8 -B Reforge04/B/portraits.py [unit_id ...]. Regenerates B models only. Save hand edits separately."""
from meshio04 import *
from PIL import Image,ImageDraw,ImageColor
from math import pi,sin,cos
import sys

def rgb(k):return np.array(ImageColor.getrgb('#'+k))
def linear(k):
 s=rgb(k)/255.;return [*np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4),1.]
ink='231B20';brass='E5AE51';steel='899DB4';blade='D1DFE6';iron='3A485C';leather='643728';beard='57342C'
palette={'archer':('D99A68','341E20'),'spearman':('DB915C','52271C'),'farmer':('D78E50','803D21'),'militia':('F7BE89','623627'),'musketeer':('E5A56D','A24725'),'crossbowman':('CC8154','342027'),'infantry':('DE996E','482724'),'knight':('5D7691','152032'),'spellbreaker':('294361','91D8F7'),'golem':('505669','C89A47')}
limits={'knight':(.23,2.17,2.69),'spellbreaker':(.27,1.225,1.69),'golem':(.56,3.3,4.32)}
def paint(u):
 rng=np.random.default_rng(440+list(palette).index(u));w,b,t=limits.get(u,(.216,1.19,1.615));z,x=np.mgrid[t:b:512j,-w:w:512j];v=(z-b)/(t-b);q=x/w
 def g(x0,z0,a,h):return np.exp(-((x-x0)/a)**2-((z-z0)/h)**2)
 def noise(n):return np.asarray(Image.fromarray(rng.standard_normal((n,n)).astype('float32')).resize((512,512),Image.Resampling.BICUBIC))
 grain=noise(46)*2+noise(12)*2.1+noise(192)*1.8;metal=u in limits
 ao=1-.13*q**4-.15*np.maximum(0,v-.5);c=rgb(palette[u][0])*ao[:,:,None]+grain[:,:,None];m=np.zeros_like(z);r=185+grain
 if metal:
  r=126+grain*2;m[:]=196 if u!='golem' else 78
  c+=(20*np.cos(q*8+v*2)-45*(1-v)**2+9*noise(6)+grain)[:,:,None]
  for k in range(15):
   X,Z=rng.uniform(-w,w),rng.uniform(b,t);scratch=g(X,Z,.017*w,.048*(t-b));c+=scratch[:,:,None]*40;r-=scratch*42
  if u=='golem':
   seam=abs(np.abs(q)-.36-.11*np.sin(v*17))<.013;c[seam]=[190,137,61];m[seam]=228
 else:
  cheek=g(.116,1.338,.065,.033)+g(-.116,1.338,.065,.033);strength={'militia':1.2,'farmer':.53}.get(u,.58)
  c+=cheek[:,:,None]*[11,-46*strength,-29*strength];r-=cheek*15
  shade=g(.08,1.404,.065,.039)+g(-.08,1.404,.065,.039)+g(0,1.316,.044,.015);c-=shade[:,:,None]*[38,44,31];ao-=shade*.08
  if u in ('infantry','farmer'):
   zone=z<1.273+abs(q)**2*.088+.009*noise(12);c[zone]*=.68 if u=='infantry' else .89
   c[zone]+=noise(128)[zone,None]*(8 if u=='infantry' else 3)
  if u in ('militia','archer','farmer'):
   for s in [-1,1]:
    for j in range(8):c-=g(s*rng.uniform(.081,.137),rng.uniform(1.325,1.352),.003,.0026)[:,:,None]*[48,64,39]
 def png(a):
  f=io.BytesIO();Image.fromarray(a.clip(0,255).astype('uint8')).save(f,format='PNG');return f.getvalue()
 return png(c),png(np.stack([ao*255,r,m],axis=2))

def make(name,path):
 gl=Asset(path);u=gl.unit;chunks=list(gl.chunks());scale={'farmer':1.62/1.701,'musketeer':1.42/1.701}.get(u,1.)
 slots={m['name']:i for i,m in enumerate(gl.j['materials'])};F=slots['Forged'];M=slots['Matte'];T=slots['team'];G=slots['team_trim'];H=slots.get('Hide_Oak',M)
 gl.j['materials'][G]['pbrMetallicRoughness']['baseColorFactor']=linear('D9B55C');P=gl.slot('Portrait_'+u,1.,1.);E=gl.slot('Rune',.06,.31,[.09,.55,1.]) if u in ('spellbreaker','golem') else None
 cut={i:set() for i in range(len(gl.p))};base=palette[u][0];hair=palette[u][1];w,b,t=limits.get(u,(.216,1.19,1.615));oldfaces=sum(len(p['_idx']) for p in gl.p)
 def uv(v):return [.5+v[0]/(scale*w*2),(t-v[1]/scale)/(t-b)]
 def swap(n,slot,col,shape=lambda p:p):
  out=gl.p[slot];attrs=out['_a'];batches=[]
  if slot==P:attrs.setdefault('TEXCOORD_0',np.empty((0,2)))
  for i,k in chunks[n][1]:
   srcp=gl.p[i];index=srcp['_idx'][k];cut[i].add(k);d={key:arr[index] for key,arr in srcp['_a'].items()};d['POSITION']=np.array([shape(v.copy()) for v in d['POSITION']]);d['COLOR_0'][:]=linear(col)
   if slot==P:d['TEXCOORD_0']=np.array([uv(v) for v in d['POSITION']])
   a1,a2,a3=d['POSITION'];normal=np.cross(a2-a1,a3-a1);d['NORMAL'][:]=normal/np.linalg.norm(normal);batches.append(d)
  off=len(attrs['POSITION']);out['_idx']=np.vstack([out['_idx'],np.arange(off,off+3*len(batches)).reshape(-1,3)])
  for k in attrs:attrs[k]=np.vstack([attrs[k],*(d[k] for d in batches)])
 def remove(*ids):
  for n in ids:
   for i,k in chunks[n][1]:cut[i].add(k)
 pending={}
 def face(pts,center,col,m):
  a=np.array(pts,float);n=np.cross(a[1]-a[0],a[2]-a[0]);n/=np.linalg.norm(n)
  if (a.mean(0)-center)@n<0:n=-n;a=a[::-1]
  points,tri=pending.setdefault(m,([],[]));off=len(points)
  color=linear(col if m not in (T,G,P) else 'FFFFFF');
  for x,y,z in a:points.append([x*scale,z*scale,-y*scale,n[0],n[2],-n[1],*color]);
  for j in range(2,len(a)):tri.append([off,off+j-1,off+j])
 def shell(rings,col,m):
  center=np.array(rings).mean((0,1));face(rings[0],center,col,m);face(rings[-1],center,col,m)
  for front,back in zip(rings,rings[1:]):
   for j in range(len(front)):face([front[j-1],front[j],back[j],back[j-1]],center,col,m)
 def badge(poly,y,d,col,m=M):shell([[(x,f,z) for x,z in poly] for f in (y-d,y)],col,m)
 def rect(x,y,z,width,depth,height,col,m=M,lean=0):badge([(x+s*width*.5,z+v*height*.5+s*lean*.5) for s,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],y,depth,col,m)
 def disc(x,y,z,r,d,col,m=M,n=8):badge([(x+r*cos((j+.5)*2*pi/n),z+r*sin((j+.5)*2*pi/n)) for j in range(n)],y,d,col,m)
 def loft(rings,col,m=M):
  allrings=[]
  for x,y,z,dx,dy in rings:
   c=min(dx,dy)*.19;X=dx/2;Y=dy/2;allrings.append([(x+a,y+b,z) for a,b in [(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)]])
  shell(allrings,col,m)
 def mirror(s,poly,y,d,col,m=M):badge([(x*s,z) for x,z in poly],y,d,col,m)
 if u not in limits:
  a=4 if u=='archer' else 1
  def jaw(v):
   g=np.clip((1.364-v[1]/scale)/.149,0,1);v[0]*=1+{'archer':-.244,'militia':-.066,'spearman':.19,'musketeer':.12,'infantry':.086}.get(u,0)*g;return v
  swap(a,P,'FFFFFF',jaw);swap(a+1,M,hair)
  remove(*range(a+2,a+7));remove(*({'archer':[12,13],'musketeer':[8,9,10,11,12,13]}.get(u,[8,9])))
  if u=='archer':
   for n,c in [(0,'1C4A3E'),(1,'32664D'),(2,'214939'),(3,'214939')]:swap(n,M,c)
   loft([(0,0,1.159,.319,.36),(0,.025,1.204,.423,.425),(0,.035,1.254,.4,.393)],'204138');loft([(0,.034,1.229,.42,.402),(0,.032,1.274,.4,.389)],'37644E')
   badge([(-.148,1.226),(-.049,1.118),(.135,1.239)],.236,.038,'285343');disc(-.151,.239,1.223,.028,.031,brass,F)
  if u=='infantry':
   badge([(-.032,1.461),(.032,1.461),(.018,1.355),(0,1.344),(-.018,1.355)],.247,.051,steel,F);badge([(-.006,1.442),(.006,1.442),(.004,1.363),(0,1.355),(-.004,1.363)],.249,.006,blade,F)
   for j in range(5):rect((j-2)*.025,.184,1.26-abs(j-2)*.002,.008,.016,.012,hair,M,.003)
  if u=='spearman':
   loft([(0,-.024,1.692,.077,.109),(0,-.065,1.812,.11,.198),(0,-.136,1.878,.094,.25)],'',T);loft([(0,0,1.702,.12,.112),(0,0,1.762,.135,.13)],brass,G)
   rect(0,.189,1.245,.166,.034,.022,'47291D',H);rect(0,.197,1.245,.046,.018,.029,brass,F)
  if u=='crossbowman':
   rect(0,.284,1.564,.303,.071,.036,'563526',H)
  if u=='militia':
   for s in (-1,1):
    for j in range(3):rect(s*(.08+.034*j),.27,1.485,.016,.012,.006,'D39754',H,s*.006)
  if u=='farmer':
   for s in (-1,1):mirror(s,[(.153,1.462),(.224,1.464),(.209,1.349),(.182,1.372)],.156,.116,hair)
  nose={'musketeer':.045,'crossbowman':.037,'militia':.022,'archer':.021}.get(u,.03)
  loft([(0,.196,1.32,nose*1.45,.039),(0,.207,1.337,nose*2,.06),(0,.184,1.396,nose*.99,.039)],{'militia':'F1A674','musketeer':'C66D4D'}.get(u,base))
  for s in (-1,1):
   if u=='spearman':
    mirror(s,[(.132,1.453),(.232,1.481),(.228,1.258),(.148,1.222),(.118,1.246)],.21,.25,steel,F);mirror(s,[(.121,1.266),(.154,1.264),(.149,1.223),(.118,1.244)],.219,.05,iron,F);disc(.174*s,.22,1.405,.023,.015,brass,F)
    mirror(s,[(.005,1.322),(.051,1.322),(.089,1.293),(.032,1.298),(.004,1.305)],.218,.041,hair)
   if u=='crossbowman':
    loft([(.195*s,.032,1.234,.057,.147),(.209*s,.044,1.409,.082,.242),(.205*s,.051,1.482,.093,.214)],'653A25',H);disc(s*.2,.168,1.403,.032,.03,brass,F)
    for rad,y,col,slot in [(.081,.281,'382325',H),(.069,.295,'BE854C',F),(.053,.301,'264853',F)]:disc(.091*s,y,1.571,rad,.082,col,slot,10)
    rect(.091*s,.303,1.583,.068,.007,.012,'81D4D8',F,.032)
   if u in ('crossbowman','musketeer'):
    m=u=='musketeer';L=1.124 if m else 1.184;hcol='BE5928' if m else '482720'
    mirror(s,[(0,1.285),(.179,1.35),(.157,L+.073),(.042,L),(0,L+.019)],.223,.11,hair)
    mirror(s,[(.011,1.329),(.071,1.335),(.156,1.273),(.074,1.279),(.014,1.305)],.248,.065,hcol)
    mirror(s,[(.023,1.257),(.109,1.254),(.089,L+.027),(.041,L+.002)],.235,.042,hcol)
    if m:rect(s*.064,.245,1.176,.083,.06,.032,brass,G);rect(s*.064,.246,1.182,.075,.007,.009,'FFE4AF',F)
   eye={'militia':.052,'archer':.019,'musketeer':.027,'infantry':.037}.get(u,.036);lean={'archer':.014,'infantry':.011,'spearman':.006,'militia':-.004}.get(u,.003);xx={'archer':.071,'infantry':.073}.get(u,.08)
   rect(s*xx,.196,1.379,.055,.02,eye,ink,M,s*lean);rect(s*xx,.198,1.375,.047,.009,eye*.72,'FFE7B4',M,s*lean)
   rect(s*(xx-.002),.201,1.378,.027,.01,eye*.94,'241921',M,s*lean*.5);rect(s*(xx-.002)+.005,.203,1.38+eye*.12,.008,.006,.008,'FFF0CD')
   thick={'crossbowman':.033,'militia':.026,'archer':.018,'musketeer':.029}.get(u,.024);raiseB={'militia':-.006,'infantry':.024,'archer':.018,'crossbowman':.014,'farmer':-.006}.get(u,.011);h=1.41+(.012 if u=='militia' else 0)
   mirror(s,[(xx-.043,h-thick*.38),(xx-.043,h+thick*.58),(xx+.037,h+thick*.5+raiseB),(xx+.059,h-thick*.47+raiseB)],.208,.029,hair)
   if u not in ('crossbowman','musketeer'):
    smile={'farmer':.011,'militia':.013,'archer':-.001,'infantry':-.004}.get(u,0);rect(.025*s,.194,1.291+smile/2,.051,.016,.009,'6E342D',M,s*smile)
 elif u=='knight':
  swap(3,P,'FFFFFF');remove(*range(4,13));badge([(-.198,2.461),(.198,2.461),(.18,2.385),(0,2.368),(-.18,2.385)],.178,.053,'090E17')
  badge([(-.036,2.5),(.036,2.5),(.017,2.312),(0,2.28),(-.017,2.312)],.207,.071,brass,G)
  for s in [-1,1]:
   mirror(s,[(0,2.467),(.218,2.49),(.214,2.46),(0,2.432)],.19,.091,brass,G);mirror(s,[(0,2.374),(.203,2.394),(.177,2.237),(0,2.195)],.187,.09,'FFFFFF',P)
   mirror(s,[(0,2.373),(.207,2.397),(.205,2.382),(0,2.355)],.193,.061,brass,G)
   for i in range(3):rect(s*(.056+.042*i),.19,2.29+i*.009,.021,.008,.074-i*.006,'131720',M,-s*.017)
   disc(s*.197,.199,2.465,.017,.018,blade,F)
 elif u=='spellbreaker':
  remove(*range(3,12),17,18);swap(19,P,'FFFFFF')
  for s in [-1,1]:
   mirror(s,[(.014,1.419),(.206,1.476),(.182,1.397),(.02,1.36)],.288,.066,'101426');mirror(s,[(.022,1.404),(.183,1.447),(.158,1.408),(.029,1.373)],.294,.027,'49BEFF',E)
   mirror(s,[(.017,1.346),(.208,1.392),(.174,1.28),(0,1.233)],.29,.117,'264372',F);mirror(s,[(.017,1.336),(.208,1.389),(.185,1.359),(.016,1.313)],.3,.037,brass,G)
   mirror(s,[(.21,1.46),(.236,1.52),(.329,1.752),(.283,1.495)],.137,.057,blade,F)
 else:
  swap(4,P,'FFFFFF');remove(6,9)
  for s in (-1,1):
   mirror(s,[(.046,3.842),(.335,3.938),(.279,3.807),(.07,3.749)],.763,.084,'62E4FF',E)
   mirror(s,[(.059,3.717),(.205,3.757),(.197,3.703),(.059,3.656)],.726,.069,brass,G)
   mirror(s,[(.044,3.573),(.174,3.655),(.167,3.611),(.044,3.507)],.733,.07,'419CEC',E)
  for y,r,col,mat in [(.749,.135,brass,G),(.769,.096,'163343',F),(.789,.074,'64D5FF',E)]:badge([(0,3.635+r),(r*.59,3.635),(0,3.635-r),(-r*.59,3.635)],y,.101,col,mat)
 for i,p in enumerate(gl.p):
  if cut[i]:p['_idx']=np.delete(p['_idx'],list(cut[i]),axis=0)
  if i not in pending:continue
  pts,faces=pending[i];a=np.array(pts);d=p['_a'];n=len(a);p['_idx']=np.vstack([p['_idx'],np.array(faces)+len(d['POSITION'])]);ins={'POSITION':a[:,:3],'NORMAL':a[:,3:6],'COLOR_0':a[:,6:],'JOINTS_0':np.tile([gl.b,0,0,0],(n,1)),'WEIGHTS_0':np.tile([1.,0,0,0],(n,1))}
  if i==P:ins['TEXCOORD_0']=np.array([uv(v) for v in a])
  for k,v in ins.items():d[k]=np.vstack([d[k],v])
 out=dst/path.relative_to(src);newfaces=sum(len(p['_idx']) for p in gl.p);gl.save(out,*paint(u));other=Asset(out);prev=Asset(path)
 assert all(other.j[k]==prev.j[k] for k in ['skins','animations','nodes']);assert all(np.array_equal(prev.read(s[k]),other.read(s[k])) for a in prev.j['animations'] for s in a['samplers'] for k in ('input','output'));assert np.array_equal(prev.read(0),other.read(0))
 print(out,oldfaces,newfaces,gl.bones[gl.b],len(gl.bones),len(gl.j['animations']))
if __name__=='__main__':
 for name,path in units.items():
  if not sys.argv[1:] or Asset(path).unit in sys.argv[1:]:make(name,path)
