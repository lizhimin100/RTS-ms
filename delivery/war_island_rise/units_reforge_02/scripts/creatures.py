from batch_bake_export_units import *
import batch_bake_export_units as env
import forms
from kits import *
from math import sin,cos,pi
forms.pal.update({'自发光':'FFBE58','主体':'293643','主体_透明':'409ECF','jade':'56BE96','sea':'237B99','ice':'A6EBEA','sun':'FFDE91','magma':'FE8953','rock':'656B79','grass':'91BE5E','nut':'673E2B'})
def bone(n,p,parent='root'):
 B[n]=(Vector(p),parent)
def slime(u):
 bone('gel',(0,0,0));bone('core',(0,0,.43),'gel');bone('crest',(0,0,.62),'gel')
 rock='rock' in u;leaf='leaf' in u;boss='boss' in u;big='large' in u or boss
 main,mid,light,base=('rock','iron','steel','主体_透明') if rock else ('grass','moss','sun','主体_透明') if leaf else ('jade','sea','ice','主体_透明') if boss else ('主体_透明','sea','ice','iron')
 P=Piece('Glaze',model,'gel')
 P.loft(0,0,[(0,.818,.826),(.069,.978,.98),(.183,1,1),(.512,.87,.884,0,-.014),(.639,.702,.728,0,-.024),(.696,.491,.506,0,-.032)], [base,base,mid,main,main,light,main],.16 if rock else .202)
 for s in [-1,1]:
  P.transform((s*.169,.457,.404),(9,(-18 if big else -9)*s,0))
  P.box(0,0,0,.139,.066,.126,'主体',.022,.009)
  P.box(-s*.018,.033,.002,.055,.019,.082,'自发光',.007)
  P.box(.019*s,.043,.035,.036,.012,.025,'ivory')
  P.transform((0,0,0))
  P.badge([(s*.234,.294),(s*.348,.301),(s*.292,.239)],.465,.014,light)
  if big:P.loft(.102*s,.489,[(.175,.018,.012),(.26,.05,.046)],'bone',.008)
 P.b='core';P.badge([(0,.341),(.083,.265),(0,.154),(-.083,.265)],.48,.042,mid,.01)
 P.badge([(0,.313),(.058,.262),(0,.19),(-.058,.262)],.522,.009,'自发光')
 P.b='crest'
 P.box(0,-.036,.683,.571,.48,.071,T,.102)
 P.box(0,-.035,.704,.507,.405,.047,G,.088)
 for s in [-1,1]:
  P.b='gel'
  P.badge([(s*.265,.578),(s*.351,.53),(s*.316,.405),(s*.266,.438)],.417,.029,T)
 P.b='crest'
 if boss:
  P.box(0,-.035,.705,.557,.49,.115,'gold',.093,.024)
  P.box(0,-.035,.724,.565,.498,.039,T,.087)
  for i in range(6):
   P.loft(.206*sin(i*pi/3),.182*cos(i*pi/3)-.033,[(.742,.147,.14),(.887,.024,.024)],'gold',.03)
  star(P,0,.214,.746,.079,'自发光')
 else:
  if leaf:
   for s in [-1,1]:
    P.transform((0,-.034,.713),(0,42*s,0))
    P.loft(0,0,[(0,.067,.048),(.145,.175,.119),(.31,.015,.021)],['moss','moss','grass','grass'],.033)
  if rock:
   for s in [-1,1]:
    P.transform((s*.292,-.02,.609),(0,17*s,0))
    P.box(0,0,.061,.136,.296,.166,'iron',.041,.02)
  for i in range(1 if leaf else 5 if big else 3):
   j=(0,1,-1,2,-2)[i];h=.876-.047*abs(j)
   P.transform((j*.14,-.047,.641),(9,j*19,0))
   P.loft(0,0,[(0,.119,.146),(.105,.117 if leaf else .182,.138),(h-.611,.02,.023,0,-.068)],['strap' if rock else mid,main if rock else 'moss' if leaf else 'sea','magma' if rock else 'sun' if leaf else 'ice',light],.024)
 P.finish()
def gnoll(u):
 scout='scout' in u;chief='chief' in u;shaman='shaman' in u;staff=shaman or 'sentinel' in u;raider='raider' in u
 fur='hem' if scout else 'hide' if shaman else 'fur';mane='sable' if scout or chief else 'mane'
 bone('hips',(0,-.08,.807));bone('chest',(0,-.08,.978),'hips');bone('skull',(0,.116,1.484),'chest');bone('jaw',(0,.31,1.41),'skull');bone('tail',(0,-.18,.83),'hips')
 P=Piece('Prowler',model,'hips')
 P.loft(0,-.071,[(.622,.511,.38),(.874,.464,.383),(.97,.422,.364)],'strap')
 P.box(0,-.041,.88,.545,.434,.127,'boot',.066)
 P.badge([(-.176,.872),(.186,.872),(.116,.604),(0,.54),(-.118,.634)],.171,.025,T)
 star(P,0,.199,.807,.079)
 P.b='tail';P.loft(0,0,[(.364,.084,.102,0,-.596),(.507,.164,.165,0,-.504),(.72,.183,.16,0,-.416),(.858,.149,.167,0,-.206)],['ink',mane,fur,fur,'strap'])
 P.b='chest';P.loft(0,0,[(.911,.396,.361,0,-.052),(1.225,.641,.478),(1.414,.745,.493,0,.04),(1.553,.471,.343,0,.066)],['strap','boot',fur,fur,mane],.081)
 rod(P,(-.275,.255,1.386),(.202,.233,1.021),.108,'strap',.04)
 P.box(0,.277,1.184,.164,.077,.159,G,.023,.017)
 P.box(0,.316,1.184,.089,.018,.088,'iron')
 for j in range(4):
  P.loft(0,-.155+j*.077,[(1.19+j*.117,.295,.229),(1.293+j*.117,.388,.275),(1.474+j*.115,.179,.028,0,-.221) ],mane,.067)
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
 if chief or shaman:
  P.box(0,.196,1.707,.493,.469,.06,G,.065)
  for s in [-1,1]:P.loft(.219*s,.328,[(1.681,.11,.114),(1.89,.094,.095,.099*s),(2.038,.016,.016,.069*s)],'bone')
 P.b='jaw';P.box(0,.431,1.341,.203,.319,.094,'strap',.038);P.box(0,.43,1.384,.21,.306,.047,'ink',.034)
 for i in [-1,1]:
  l='L' if i<0 else 'R';x=.159*i
  bone('thigh'+l,(x,-.08,.79),'hips');bone('hock'+l,(x,.094,.465),'thigh'+l);bone('paw'+l,(x,-.083,.132),'hock'+l)
  P.b='thigh'+l;rod(P,(x,-.083,.834),(x,.097,.439),.259,fur,.245,.049)
  P.b='hock'+l;rod(P,(x,.085,.482),(x,-.091,.12),.165,mane,.179,.033)
  P.box(x,.079,.468,.205,.209,.165,'boot',.034)
  P.b='paw'+l;P.box(x,0,.096,.214,.334,.192,mane,.039,.019)
  for k in [-1,0,1]:P.box(x+.061*k,.164,.051,.044,.088,.069,'bone',.009)
  x=.466*i;bone('arm'+l,(x,.02,1.35),'chest');bone('wrist'+l,(x,.077,1.038),'arm'+l)
  P.b='arm'+l;P.box(x,.051,1.214,.206,.255,.422,fur,.038,.02)
  P.loft(x,0,[(1.251,.306,.358),(1.29,.331,.392),(1.425,.299,.371),(1.492,.182,.245)],['mail',G,T,T,T],.056)
  if raider or chief:
   for j in [-1,0,1]:P.loft(x,j*.11,[(1.397,.11,.088),(1.647,.011,.013,.143*i)],'bone' if chief else 'steel',.01)
  P.b='wrist'+l;rod(P,(x,.068,1.042),(x,.333,.903),.193,'boot',.187,.025)
  P.box(x,.322,.92,.191,.212,.207,mane,.026)
  n='axe' if i>0 else 'buckler';bone(n,(x,.322,.92),'wrist'+l)
  P.b=n;P.transform((x,.322,.92),(-8,7*i,0))
  if i>0 and staff:
   h=1.34 if shaman else 1.701
   P.box(0,0,(h-.722)/2,.069,.066,h+.722,'hide',.015)
   P.loft(0,0,[(h-.26,.076,.084),(h-.106,.203,.136),(h+.078,.025,.025)],['strap',G,'verdigris' if shaman else 'blade','edge'])
   if shaman:star(P,0,.072,h-.106,.112,'自发光')
  elif i<0 and not scout:
   if not staff and not raider:roundshield(P,.244 if not chief else .292)
  else:
   P.box(0,0,.113,.075,.071,.541,'hide',.01)
   if scout:
    P.loft(0,0,[(.189,.123,.071),(.307,.118,.06),(.556,.009,.01,.081)],'blade',.01)
   elif chief:
    P.box(0,0,.436,.075,.082,1.345,'oak')
    for side in [-1,1]:P.badge([(0,.825),(.201*side,.709),(.19*side,1.127),(0,1.047)],-.046,.092,'steel',.015)
   else:
    H=.86 if raider else .664
    P.badge([(-.062,.204),(.113,.17),(.137,.285),(.102,.318),(.153,.372),(.171,H),(-.077,H-.049)],-.044,.088,'iron',.018)
    P.badge([(.119,.385),(.154,.369),(.172,H),(.131,H-.035)],-.046,.092,'blade')
  P.transform((0,0,0))
 P.finish()
def golem():
 bone('hips',(0,0,1.39));bone('chest',(0,0,1.894),'hips');bone('skull',(0,0,3.38),'chest')
 P=Piece('Foundry',model,'hips')
 P.box(0,0,1.625,1.32,.89,.519,'iron',.124,.063);P.box(0,0,1.76,1.415,.96,.162,'bronze',.089)
 P.b='chest';P.loft(0,0,[(1.819,.991,.734),(2.345,1.114,.849),(2.544,1.518,1.097),(3.244,1.671,1.052),(3.475,1.232,.865)],['mail','iron','bronze','gold','bronze','iron'],.186)
 for j in range(3):P.box(0,.43,1.964+.199*j,.81,.177,.082,'gold',.03)
 disk(P,.431,.542,'iron',2.915,.091);disk(P,.356,.635,T,2.915,.055);star(P,0,.699,2.915,.342,'ice')
 P.b='skull';P.box(0,0,3.812,.905,.802,.87,'gold',.136,.108);P.box(0,.398,3.832,.723,.099,.179,'mail')
 P.box(0,.457,3.821,.557,.026,.056,'ice')
 for s in [-1,1]:
  P.loft(.361*s,0,[(3.83,.127,.425),(4.321,.035,.279,.21*s)],T)
  l='L' if s<0 else 'R';x=s*.409
  bone('thigh'+l,(x,0,1.562),'hips');bone('hock'+l,(x,0,.886),'thigh'+l);bone('paw'+l,(x,0,.201),'hock'+l)
  P.b='thigh'+l;P.box(x,0,1.186,.542,.691,.914,'iron',.089)
  P.b='hock'+l;P.box(x,0,.618,.656,.744,.889,'bronze',.091,.062);P.box(x,.336,.888,.511,.236,.451,T,.086)
  P.b='paw'+l;P.box(x,0,.198,.711,1.017,.396,'iron',.118,.085)
  x=s*1.003;bone('arm'+l,(x,0,3.151),'chest');bone('wrist'+l,(x,.079,2.285),'arm'+l)
  P.b='arm'+l;P.box(x,0,2.746,.429,.552,1.023,'iron',.097)
  P.box(x,0,3.176,.772,1.05,.722,T,.141,.106);P.box(x,0,2.928,.812,1.073,.119,G,.097)
  P.b='wrist'+l;P.box(x,.112,2.057,.62,.697,.811,'bronze',.103,.065)
  P.box(x,.192,1.585,.756,.781,.739,'gold',.104,.069)
  for j in [-1,0,1]:P.box(x+.209*j,.557,1.544,.19,.148,.445,'bronze',.031,.023)
 P.finish()
