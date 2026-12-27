from batch_bake_export_units import *
import batch_bake_export_units as env
import forms
from kits import *
from math import sin,cos,pi
forms.pal.update({'自发光':'FFBE58','主体':'293643','主体_透明':'409ECF','jade':'56BE96','sea':'237B99','ice':'A6EBEA','sun':'FFDE91','magma':'FE8953','rock':'656B79','grass':'91BE5E','nut':'673E2B'})
def bone(n,p,parent='root'):
 B[n]=(Vector(p),parent)
def slime(u):
 bone('gel',(0,0,0));bone('core',(0,.1,.4),'gel');bone('crest',(0,0,.62),'gel')
 leaf='leaf' in u;rock='rock' in u;boss='boss' in u
 n=3 if boss else 2 if 'large' in u else 1 if 'medium' in u else 0
 body,deep,light=('85BB42','28633D','DBFA83') if leaf else ('80667B','403950','FF9F44') if rock else ('26D8AE','17506D','FFDC6A') if boss else ('22ACEC','12548C','83FFFF')
 forms.pal.update(pool=deep,foam=light,lake=body)
 forms.pal['主体_透明']=body
 P=Piece('Tide glass',model,'gel')
 def dome(levels,k,phase=0):
  rings=[]
  for j,(z,r) in enumerate(levels):
   row=[]
   for i in range(16):
    t=2*pi*(i+.5)/16;f=1 if j==0 else 1+(.047 if j in [1,2] else .018)*sin(5*t+phase)
    row.append((r*f*sin(t)+.044*z*z,r*f*cos(t)-.078*z*z,z+.018*r*sin(3*t)*j if j else z))
   rings.append(row[::-1])
  P.solid(rings,k)
 dome([(0,.369),(.053,.462),(.144,.489),(.281,.414),(.49,.373),(.59,.299),(.638,.185)],['pool','pool','lake','pool','lake','lake','foam','lake'])
 dome([(.011,.392),(.063,.511),(.157,.535),(.318,.494),(.553,.434),(.7,.343),(.755,.215),(.774,.107)],'主体_透明',.35)
 for s in [-1,1]:
  P.transform((s*.193,.417,.392),(10,-s*(n*6-4),-s*19))
  P.box(0,0,0,.116,.078,.193,'ink',.031,.014)
  P.box(-s*.008,.042,-.009,.036,.015,.067,'foam',.006)
  P.box(.024,.053,.038,.037,.014,.037,'ivory')
  P.transform((0,0,0))

  for j in range(3):
   h=.208+j*.147
   P.box(s*(.42-j*.038),.195,h,.045,.052,.05,'foam',.014,.009)
  P.box(s*.289,.126,.63,.061,.088,.032,T,.011)
  P.box(s*.29,.132,.646,.052,.07,.016,G,.01)
 P.b='core'
 P.loft(0,-.085,[(.284,.09,.09),(.446,.257,.246),(.594,.083,.084)],['pool','lake','foam','lake'],.04)
 P.b='crest'
 if boss:
  for j in range(8):
   a=j*pi/4;P.loft(.24*sin(a),.24*cos(a)-.035,[(.665,.191,.112),(.755,.182,.118),(.907+.088*(j%2),.022,.031,.092*sin(a),.092*cos(a))],['oak','gold','gold','ivory'],.021)
  star(P,0,.253,.751,.092,'wine')
 else:
  for j in range(-n,n+1):
   P.transform((.112*j,-.095,.702),(15,j*16,0))
   h=.146-.045*abs(j)+.106*n
   P.loft(0,0,[(0,.061,.084),(.114,.149,.146),(h,.022,.033,0,-.068)],['pool','pool' if rock else 'lake','foam' if not leaf else 'grass','foam'],.042)
   if rock:P.box(0,0,.104,.157,.152,.122,'iron',.026,.014)
   if leaf:rod(P,(0,.073,.077),(0,-.033,h-.025),.018,'foam')
 for q,b in zip(P.v,P.w):
  if b=='gel':
   q.x*=1+(.15-.092*n)*(1-q.z)**2
   q.z*=1.12 if n==0 else .98 if n==1 else .92
  if b=='crest':q.z+=.08 if n==0 else -.013 if n==1 else -.05
 P.finish()
def golem():
 bone('hips',(0,0,1.39));bone('chest',(0,0,1.894),'hips');bone('skull',(0,0,3.38),'chest')
 forms.pal.update(marble='E3D4AC',sand='B19B79',chalk='FFF1CD',basalt='303042')
 P=Piece('Votive bastion',model,'hips')
 P.box(0,0,1.535,1.426,.904,.47,'iron',.131,.075)
 P.box(0,0,1.691,1.488,.988,.147,G,.096)
 P.b='chest'
 P.loft(0,0,[(1.73,1.08,.82),(2.33,1.236,.91),(2.72,1.665,1.15),(3.184,1.724,1.143),(3.4,1.284,.86)],['iron','basalt','sand','marble','chalk','iron'],.17)
 for j in range(3):P.box(0,.445,1.883+.164*j,.872+j*.082,.162,.112,'sand',.042,.026)
 for i in [-1,1]:
  P.badge([(i*x,z) for x,z in [(.051,2.303),(.764,2.82),(.754,3.254),(.364,3.206),(.044,2.85)]],.438,.191,'marble',.048)
  P.badge([(i*x,z) for x,z in [(.27,2.711),(.632,3.064),(.632,3.195),(.379,2.994)]],.63,.024,G)
 for r,y,k in [(.493,.57,'basalt'),(.408,.662,G),(.341,.722,'mail'),(.261,.763,T)]:
  P.badge([(0,2.845+r),(r,2.845),(0,2.845-r),(-r,2.845)],y,.102 if r>.48 else .064,k,.015)
 star(P,0,.83,2.845,.245,'ice')
 P.box(0,0,3.118,1.947,.364,.278,'basalt',.084,.044)
 for i in [-1,1]:P.box(i*.896,0,3.118,.089,.395,.329,G,.047,.038)
 P.b='skull'
 P.loft(0,.14,[(3.22,.69,.63),(3.44,.92,.86),(3.99,1.03,.94),(4.16,.73,.76)],['basalt','iron','sand','marble',G],.14)
 P.loft(0,.566,[(3.292,.29,.22),(3.53,.68,.244),(3.924,.734,.195)],'basalt',.065)
 for i in [-1,1]:
  P.badge([(i*x,z) for x,z in [(.012,3.732),(.425,3.867),(.405,4.006),(.105,4.088),(.012,4.061)]],.585,.154,'marble',.021)
  P.badge([(i*x,z) for x,z in [(.045,3.627),(.281,3.709),(.281,3.774),(.045,3.704)]],.692,.029,'ice')
  P.badge([(i*x,z) for x,z in [(.145,3.284),(.394,3.361),(.462,3.794),(.335,3.736)]],.51,.19,'sand',.025)
  P.box(i*.448,.25,3.71,.15,.525,.446,G,.055,.034)
 P.badge([(0,3.738),(.084,3.923),(0,4.12),(-.084,3.923)],.733,.045,G,.009)
 P.b='chest'
 for i in [-1,1]:
  P.loft(.612*i,-.245,[(3.12,.52,.7),(3.61,.5,.66),(3.868,.35,.49,.056*i)],['iron','sand','marble',G],.084)
  P.box(i*.707,.081,3.533,.1,.049,.417,G,.014)
  P.box(i*.707,.112,3.55,.036,.02,.251,'ice')
 for i,l in [(-1,'L'),(1,'R')]:
  x=i*.432
  bone('thigh'+l,(x,0,1.51),'hips');bone('hock'+l,(x,0,.843),'thigh'+l);bone('paw'+l,(x,0,.171),'hock'+l)
  P.b='thigh'+l;P.box(x,0,1.138,.59,.646,.907,'iron',.086)
  P.b='hock'+l;P.box(x,0,.65,.691,.773,.843,'sand',.104,.058)
  P.b='knee'+l
  P.box(x,.364,.839,.571,.211,.542,'marble',.064,.054)
  P.box(x,0,.449,.736,.824,.117,G,.055)
  P.b='paw'+l;P.box(x,0,.189,.767,1.081,.378,'basalt',.126,.069)
  P.b='toe'+l
  P.box(x,.271,.248,.717,.654,.264,'marble',.093,.052)
  x=1.498*i;bone('arm'+l,(x,0,3.121),'chest');bone('wrist'+l,(x,.07,2.29),'arm'+l)
  P.b='arm'+l;P.box(x,0,2.726,.615,.661,1.077,'iron',.119,.046)
  P.loft(x,0,[(2.827,.792,.949),(2.963,.916,1.178),(3.417,.893,1.15),(3.886,.692,.935)],['mail',G,'marble','chalk','sand'],.142)
  for part,z,parent in [('seal',3.3,'arm'),('fist',1.81,'wrist'),('knee',.84,'hock'),('toe',.25,'paw'),('thumb',1.72,'fist'),('digits',1.5,'fist')]:
   bone(part+l,(x if part not in ('knee','toe') else i*.432,0,z),parent+l)
  P.b='seal'+l
  P.box(x,0,3.427,.263,1.186,.947,T,.05,.033)
  P.box(x,0,3.913,.356,.441,.061,G,.079)
  P.box(x,0,3.949,.244,.288,.022,'ice',.049)
  for h,k in [(.217,G),(.149,'basalt'),(.091,'ice')]:
   P.badge([(x,3.39+h),(x+h,3.39),(x,3.39-h),(x-h,3.39)],.595+(.217-h)*.42,.043,k,.006)
  P.b='wrist'+l;P.box(x,.146,1.949,.925,.99,.947,'marble',.13,.076)
  for z,k in [(2.301,'iron'),(1.834,G)]:P.box(x,.146,z,.955,1.028,.128,k,.082,.025)
  P.b='fist'+l
  P.box(x,.241,1.455,.939,.951,.82,'basalt',.129,.076)
  P.b='digits'+l
  for j in [-1,0,1]:P.box(x+.287*j,.689,1.419,.263,.31,.681,'sand',.045,.041)
  P.b='thumb'+l
  P.box(x-.34*i,.39,1.712,.254,.449,.437,'marble',.064,.045)
 P.finish()
def gnoll(u):
 scout='scout' in u;chief='chief' in u;shaman='shaman' in u;staff=shaman or 'sentinel' in u;raider='raider' in u
 sent='sentinel' in u;heavy=u=='gnoll';fur='pelt';mane='ruff'
 forms.pal.update(zip(('pelt','ruff','cloth'),('514756','302436','863ACE') if shaman else ('969EA5','444956','667382') if sent else ('AF6037','5A3327','677381') if heavy else ('B35526','69291C','713717') if raider else ('DDA956','714028','31755D') if scout else ('4F3540','211C29','A12732')))
 T='cloth';G='bone' if shaman else 'edge' if sent or heavy else 'gold' if chief else 'hide'
 wide=1.24 if heavy else 1.11 if chief else .94 if staff or scout else .98
 bone('hips',(0,-.08,.807));bone('chest',(0,-.08,.978),'hips');bone('skull',(0,.116,1.484),'chest');bone('jaw',(0,.31,1.41),'skull');bone('tail',(0,-.18,.83),'hips')
 P=Piece('Prowler',model,'hips')
 P.loft(0,-.071,[(.622,.511,.38),(.874,.464,.383),(.97,.422,.364)],'strap')
 P.box(0,-.041,.88,.545,.434,.127,'boot',.066)
 P.badge([(-.176,.872),(.186,.872),(.116,.604),(0,.54),(-.118,.634)],.171,.025,T)
 P.box(0,.199,.792,.131,.031,.11,'team',.018);star(P,0,.219,.792,.052,'team_trim')
 P.b='tail';P.loft(0,0,[(.364,.084,.102,0,-.596),(.507,.164,.165,0,-.504),(.72,.183,.16,0,-.416),(.858,.149,.167,0,-.206)],['ink',mane,fur,fur,'strap'])
 P.b='chest';P.loft(0,0,[(.911,.396,.361,0,-.052),(1.225,.641,.478),(1.414,.745,.493,0,.04),(1.553,.471,.343,0,.066)],['strap','boot',fur,fur,mane],.081)
 rod(P,(-.275,.255,1.386),(.202,.233,1.021),.108,'strap',.04)
 P.box(0,.277,1.184,.164,.077,.159,G,.023,.017)
 P.box(0,.316,1.184,.089,.018,.088,'iron')
 for j in range(4):
  P.loft(0,-.155+j*.077,[(1.19+j*.117,.295,.229),(1.293+j*.117,.388,.275),(1.474+j*.115,.179,.028,0,-.221) ],mane,.067)
 if shaman or scout or chief:
  P.loft(0,-.224,[(.641 if not scout else 1.04,.687,.154,0,-.226),(1.322,.886,.314),(1.588,.586,.339)],['strap',T,T,G],.052)
  P.loft(0,.064,[(1.132,.401,.481),(1.424,.815,.623),(1.528,.688,.573)],['strap',T,T,G],.077)
  for i in range(-2,3):P.loft(i*.115,.383,[(1.18+.048*abs(i),.019,.02),(1.41,.084,.062)],G,.016)
 for v,b in zip(P.v,P.w):
  if b=='chest':v.x*=wide
 P.b='skull';P.loft(0,.203,[(1.359,.344,.358),(1.522,.491,.462),(1.734,.455,.427),(1.794,.344,.315)],fur,.068)
 P.loft(0,.456,[(1.39,.248,.356),(1.53,.284,.373),(1.591,.286,.225,0,-.057)],['strap','hide',fur,'oak'],.039)
 P.box(0,.637,1.481,.233,.124,.12,'ink',.028,.016)
 for s in (-1,1):
  P.loft(.191*s,.125,[(1.704,.148,.147),(1.824,.168,.118,.044*s),((1.879 if staff else 1.968),.014,.034,.097*s,-.045)],mane,.023)
  P.badge([(.156*s,1.773),(.264*s,1.858),(.271*s,1.807)],.187,.015,'oak')
  P.box(.164*s,.42,1.606,.129,.06,.074,'ink',.01)
  P.box(.163*s,.451,1.607,.069,.024,.038,'自发光')
  P.badge([(.064*s,1.605),(.236*s,1.652),(.228*s,1.711),(.087*s,1.656)],.396,.074,mane)
  P.loft(.118*s,.561,[(1.317,.018,.019), (1.432,.046,.042)],'bone',.006)
  for j in range(2):P.loft(.221*s,.196-j*.112,[(1.277+j*.02,.029,.062,.061*s), (1.558,.144,.16)],mane,.024)
 if shaman:
  P.loft(0,.102,[(1.451,.578,.433),(1.779,.582,.533),(1.892,.372,.411)],T,.079)
  P.box(0,.389,1.799,.201,.12,.172,'bone',.038,.02)
  for i in [-1,1]:P.box(.051*i,.452,1.81,.051,.018,.052,'ink')
 if chief:
  for j in range(-2,3):P.loft(j*.083,.388,[(1.712,.11,.112),(2.163-.089*abs(j),.022,.045,.029*j)],'gold',.015)
 if chief or shaman:
  P.box(0,.196,1.707,.493,.469,.06,G,.065)
  for s in [-1,1]:P.loft(.219*s,.328,[(1.681,.11,.114),(1.89,.094,.095,.099*s),(2.038,.016,.016,.069*s)],'bone')
 P.b='jaw';P.box(0,.431,1.341,.203,.319,.094,'strap',.038);P.box(0,.43,1.384,.21,.306,.047,'ink',.034)
 for i in [-1,1]:
  l='L' if i<0 else 'R';x=(.218 if heavy else .143 if staff else .185)*i
  bone('thigh'+l,(x,-.08,.79),'hips');bone('hock'+l,(x,.094,.465),'thigh'+l);bone('paw'+l,(x,-.083,.132),'hock'+l)
  P.b='thigh'+l;rod(P,(x,-.083,.834),(x,.097,.439),.259,fur,.245,.049)
  P.b='hock'+l;rod(P,(x,.085,.482),(x,-.091,.12),.165,mane,.179,.033)
  P.box(x,.079,.468,.205,.209,.165,'boot',.034)
  P.b='paw'+l;P.box(x,0,.096,.214,.334,.192,mane,.039,.019)
  for k in [-1,0,1]:P.box(x+.061*k,.164,.051,.044,.088,.069,'bone',.009)
  x=(.466*wide+.025)*i;bone('arm'+l,(x,.02,1.35),'chest');bone('wrist'+l,(x,.077,1.038),'arm'+l)
  P.b='arm'+l;P.box(x,.051,1.214,.206*wide,.255*wide,.422,fur,.038,.02)
  if heavy or chief or shaman or (sent and i<0):
   r=.426 if heavy else .324
   P.loft(x,0,[(1.211,r,.407),(1.29,r+.04,.488),(1.493,r,.431),(1.57,r-.117,.305)],['mail',G,T,T,G],.064)
   if heavy:
    P.box(x,0,1.344,.481,.508,.072,'iron',.071)
    for j in [-1,1]:P.box(x+j*.131,.229,1.416,.055,.049,.055,'edge',.012)
  elif scout or sent:P.box(x,0,1.309,.223,.295,.109,T,.039)
  if raider:
   for j in range(3):P.loft(x*.62,-.11+j*.1,[(1.332,.166,.168),(1.646+.06*j,.038,.037,.115*i,-.293)],mane,.032)
  if chief:
   for j in [-1,0,1]:P.loft(x,j*.11,[(1.397,.11,.088),(1.647,.011,.013,.143*i)],'bone' if chief else 'steel',.01)
  P.b='wrist'+l;rod(P,(x,.068,1.042),(x,.333,.903),.193,'boot',.187,.025)
  P.box(x,.322,.92,.191,.212,.207,mane,.026)
  if raider and i<0:
   for j in range(3):P.loft(x,.13+j*.07,[(.944,.104,.078),(1.103,.016,.019,-.159)],'steel',.013)
  if shaman and i<0:P.transform((x,0,0));disk(P,.108,.366,'cloth',1.091);star(P,0,.418,1.091,.084,'ice')
  P.transform((0,0,0))
  n='axe' if i>0 else 'buckler';bone(n,(x,.322,.92),'wrist'+l)
  P.b=n;P.transform((x,.322,.92),(-8,7*i,90 if chief and i>0 else 0))
  if i>0 and staff:
   h=1.34 if shaman else 1.701
   P.box(0,0,(h-.722)/2,.069,.066,h+.722,'hide',.015)
   P.loft(0,0,[(h-.26,.076,.084),(h-.106,.203,.136),(h+.078,.025,.025)],['strap',G,'verdigris' if shaman else 'blade','edge'])
   if shaman:
    P.box(0,0,h-.13,.282,.202,.279,'bone',.053,.032)
    for k in [-1,1]:
     P.box(.063*k,.101,h-.117,.087,.026,.081,T,.016)
     P.loft(.122*k,0,[(h-.128,.095,.086),(h+.083,.082,.071,.107*k),(h+.172,.013,.018,.08*k)],'bone',.014)
    star(P,0,.121,h-.207,.061,'ice')
  elif i<0 and not scout:
   if not staff and not raider:
    r=.334 if heavy else .303
    P.box(0,.073,0,.067,.162,.158,'boot',.013)
    for f,y,k,d in [(1,.116,'iron',.078),(.884,.19,T,.032),(.7,.221,'strap',.022),(.424,.24,G,.034),(.301,.27,'iron',.04)]:disk(P,r*f,y,k,0,d)
    for j in range(8):P.box(.26*cos(j*pi/4),.222,.26*sin(j*pi/4),.045,.039,.046,G,.008)
  else:
   P.box(0,0,.113,.075,.071,.541,'hide',.01)
   if scout:
    P.loft(0,0,[(.189,.123,.071),(.307,.118,.06),(.556,.009,.01,.081)],'blade',.01)
   elif chief:
    P.box(0,0,.436,.075,.082,1.345,'oak')
    for side in [-1,1]:P.badge([(0,.825),(.201*side,.709),(.19*side,1.127),(0,1.047)],-.046,.092,'steel',.015)
   else:
    P.transform((x,.322,.92),(-9,4,90))
    H=.87 if raider else .673
    P.box(0,0,H*.49,.081,.081,H+.112,'oak',.012)
    P.badge([(-.103,H-.154),(.121,H-.143),(.251,H-.27),(.301,H+.094),(.08,H+.032),(-.103,H+.025)],-.054,.108,'iron',.014)
    P.badge([(.251,H-.27),(.301,H+.094),(.36,H+.107),(.366,H-.085),(.306,H-.31)],-.049,.098,'edge',.009)
    P.box(0,0,H-.068,.105,.135,.11,G,.014)
  P.transform((0,0,0))
 P.finish()
