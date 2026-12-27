from forms import *
from math import sin,cos,pi
import forms
pal.update(amber='F7AE45',fur='A45832',mane='4A2926',bone='F2DEB3',moss='547647',sable='302534',verdigris='45BEAB',bronze='B67234',gold='EDBD5F',glow='FFBC52',flame='FF6732',wine='962B33',ivory='FFF0C6')
pal['自发光']='FF7B34'
T='team';G='team_trim'
def rod(P,a,b,w,k,d=None,corner=0):
 a=Vector(a);b=Vector(b);old=P.pivot,P.R
 P.pivot=old[0]+old[1]@((a+b)/2);P.R=old[1]@(b-a).to_track_quat('Z','Y').to_matrix()
 P.box(0,0,0,w,d or w,(b-a).length,k,corner)
 P.pivot,P.R=old
def star(P,x,y,z,r,k=G):
 P.badge([(x+r*sin(i*pi/4)*(.34 if i%2 else 1),z+r*cos(i*pi/4)*(.34 if i%2 else 1)) for i in range(8)],y,.012,k)
def disk(P,r,y,k,z=0,h=.04):
 P.badge([(r*sin(i*pi/6),z+r*cos(i*pi/6)) for i in range(12)],y,h,k,.007)
def roundshield(P,r):
 P.box(0,.06,0,.066,.16,.22,'boot',.01)
 for f,y,k,h in [(1,.11,'iron',.072),(.9,.18,'oak',.024),(.74,.202,T,.016),(.4,.217,G,.022),(.29,.238,'steel',.045)]:disk(P,r*f,y,k,0,h)
 for i in range(6):P.box(r*.82*cos(i*pi/3),.21,r*.82*sin(i*pi/3),.022,.018,.022,'edge')
def copy(c,part):
 ob=next(o for o in bpy.data.collections['Kit_Infantry'].objects if o.name.startswith(part)).copy();c.objects.link(ob);return ob
def hat(P,u):
 if u in ['spearman','crossbowman','farmer','musketeer']:
  cloth=u=='farmer';cap=u=='musketeer';r=.54 if cap else .695 if cloth else .607
  P.loft(0,0,[(1.447,r,r*.91),(1.486,r+.014,r*.94),(1.555,.46,.435),(1.65,.414,.38),(1.72 if u=='crossbowman' else 1.701,.292,.26)],['strap' if cloth else 'mail',G,'hide' if cloth else 'iron',T,'hide' if cloth else T,T],.109)
  if u=='spearman':P.loft(0,0,[(1.515,.47,.445),(1.62,.434,.413),(1.743,.18,.18)],['mail','steel','blade',G],.086)
  if cap:
   P.box(0,.17,1.25,.31,.135,.19,'fur',.04)
   for s in (-1,1):P.box(.134*s,.188,1.286,.092,.114,.16,'oak',.015)
   P.box(0,.247,1.17,.073,.035,.058,G)
  star(P,0,.277,1.509,.054)
 elif u=='archer':
  P.loft(0,-.05,[(1.176,.49,.364),(1.46,.51,.417),(1.61,.448,.435),(1.703,.238,.254,-.046,-.083)],T,.072)
  P.loft(0,.017,[(1.474,.5,.475),(1.544,.488,.473),(1.66,.383,.375),(1.722,.23,.26,-.043,-.15)],['strap',G,T,T,T],.065)
  for s in [-1,1]:
   P.badge([(s*.245,1.515),(s*.154,1.467),(s*.169,1.282),(s*.248,1.213)],.108,.12,T)
  P.badge([(-.202,1.467),(-.275,1.62),(-.342,1.689),(-.307,1.566)],.128,.022,'bone')
 elif u in ['swordsman','blackiron','spellbreaker','knight']:
  dark=u=='blackiron';metal='mail' if dark else 'iron'
  P.loft(0,0,[(1.198,.436,.429),(1.289,.478,.489),(1.566,.504,.495),(1.668,.407,.398),(1.693,.317,.306)],['ink',metal,metal,'iron' if dark else 'steel',metal,metal],.06)
  P.box(0,.248,1.421,.425,.032,.073,'ink',.013)
  P.box(0,.265,1.421,.333,.012,.024,'自发光' if dark else 'verdigris' if u=='spellbreaker' else 'felt')
  P.box(0,.274,1.39,.04,.018,.191,G)
  P.box(0,0,1.502,.536,.545,.055,T,.067)
  for i in [-3,-2,-1,1,2,3]:P.box(.046*i,.248,1.298,.019,.01,.074,'ink')
  if not dark:
   P.loft(0,0,[(1.599,.116,.218),(1.729,.156,.27),(1.798,.133,.363,0,-.097)],T,.04)
   if u=='swordsman':P.loft(0,-.09,[(1.768,.143,.28),(1.905,.135,.385,0,-.036),(1.966,.09,.27,0,-.17)],T)
  else:
   for s in (-1,1):P.loft(s*.23,0,[(1.468,.09,.148),(1.635,.126,.124,s*.049),(1.693,.018,.072,s*.116)],'iron',.017)
def cross(P,gun):
 P.box(0,.261,.041,.101,.478,.096,'oak',.016,.008)
 P.box(0,.069,.06,.093,.026,.085,G,.012)
 P.box(0,.306,.104,.08,.506,.041,'iron',.01)
 P.box(0,.067,.108,.113,.098,.058,G,.008)
 if gun:
  P.box(0,.439,.101,.114,.825,.114,'mail',.03)
  for y in (.155,.6,.822):P.box(0,y,.102,.143,.058,.139,'bronze',.029)
  P.box(0,.853,.102,.096,.014,.089,'ink',.022)
 else:
  for s in [-1,1]:
   for a,b in [((0,.491,.065),(.29*s,.469,.065)),((.29*s,.469,.065),(.442*s,.363,.065))]:rod(P,a,b,.073,'steel',.058,.009)
   P.box(.431*s,.375,.065,.057,.079,.074,G,.01)
   start=len(P.w);rod(P,(.44*s,.364,.072),(0,.119,.161),.013,'linen')
   for j in range(start,len(P.w)):
    if P.v[j].y<.45:P.w[j]='weapon_L'
  P.box(0,.455,.067,.154,.129,.15,T,.019)
  P.b='shield';P.box(0,.382,.161,.026,.545,.026,'hide')
  P.box(0,.644,.161,.053,.084,.051,'blade',.011)
  P.box(0,.158,.16,.061,.096,.037,'wine')
def quiver(P,bow):
 P.b='chest';P.transform((.177 if bow else -.179,-.242,1.04),(0,20 if bow else -22,0))
 P.loft(0,0,[(-.27,.153,.135),(.208,.204,.154),(.255,.224,.177)],['strap','oak',G,'strap'],.034)
 P.box(0,0,.154,.212,.17,.055,T,.033)
 for i in [-1,0,1]:
  h=.33+.13*bow+.026*i;P.box(.059*i,0,(h+.228)/2,.021,.023,h-.228,'hide')
  P.box(.059*i,0,h,.042,.045,.115 if bow else .075,'linen' if i else T,.008)
def foot(u,c):
 if u=='spellbreaker':return ward(c)
 if u=='infantry':return
 if u=='militia':
  c.objects.unlink(bpy.data.objects['Hatchet'])
  P=Piece('Forester',c,'weapon_R');P.transform((.352,.238,.754),(0,0,90))
  P.box(0,0,.177,.057,.06,.444,'oak',.009)
  P.badge([(-.073,.274),(.067,.299),(.189,.226),(.2,.445),(.045,.392),(-.073,.379)],-.042,.084,'iron',.009)
  P.badge([(.189,.226),(.2,.445),(.234,.454),(.244,.332),(.218,.199)],-.038,.076,'edge',.005)
  P.finish()
  P=Piece('Alder buckler',c,'shield');P.transform((-.352,.238,.754),(0,0,23));roundshield(P,.235);P.finish();return
 heavy=u in ['spearman','swordsman','blackiron','spellbreaker']
 if heavy:copy(c,'Halfplate')
 else:
  ob=next(o for o in bpy.data.collections['Kit_Militia'].objects if o.name=='Jerkin');c.objects.link(ob)
 P=Piece(u+' | Crown',c,'head');hat(P,u);P.finish()
 P=Piece(u+' | Livery',c,'chest')
 if not heavy:
  for s,l in [(-1,'L'),(1,'R')]:
   P.b='shoulder_'+l;P.box(.352*s,0,1.16,.223,.257,.075,T,.041,.012)
  P.b='chest'
  P.badge([(-.132,1.128),(.132,1.128),(.104,.9),(0,.83),(-.104,.9)],.174,.015,T)
  star(P,0,.189,1.041,.078)
 if u in ['archer','crossbowman']:quiver(P,u=='archer')
 if u=='farmer':
  P.b='hips';P.box(-.226,-.07,.682,.144,.221,.214,'hide',.035)
  P.box(-.233,.035,.696,.149,.04,.063,'boot')
  P.b='shield'
  P.loft(-.352,.238,[(.833,.196,.169),(.875,.283,.244),(1.036,.249,.228),(1.077,.149,.146),(1.133,.177,.166)],['strap','oak','hide','oak','linen','linen'])
  P.box(-.352,.238,1.07,.18,.174,.034,G,.036)
  diskpts=[(-.352+.068*sin(i*pi/4),.941+.068*cos(i*pi/4)) for i in range(8)]
  P.badge(diskpts,.355,.022,'gold')
  P.b='weapon_L'
  for i in [-1,1]:
   P.box(-.352,.238+.066*i,.893,.61,.123,.117,'oak',.011,.012)
   for s in [-1,1]:P.box(-.352+.303*s,.238+.066*i,.893,.011,.093,.087,'hide')
  P.box(-.352,.238,.899,.067,.288,.153,'strap',.016)
  P.b='hips'
 if u=='spellbreaker':
  for s in [-1,1]:P.loft(.38*s,0,[(1.172,.17,.268),(1.354,.026,.087,.133*s)],G,.018)
 if u=='blackiron':
  P.b='chest';star(P,0,.219,1.025,.082,'glow')
 P.finish()
 if u=='swordsman':copy(c,'Sword')
 if u in ['blackiron','spellbreaker']:copy(c,'Kite')
 if u=='swordsman':
  P=Piece('Sun boss',c,'shield');P.transform((-.352,.238,.754),(0,0,23));roundshield(P,.333);P.finish();return
 P=Piece(u+' | Arms',c,'weapon_R')
 P.transform((.352,.238,.754))
 if u=='spearman':
  P.box(0,0,.672,.06,.06,1.336,'oak',.011)
  P.box(0,0,.021,.068,.068,.034,'iron',.012)
  P.box(0,0,1.189,.087,.087,.128,G,.014)
  P.loft(0,0,[(1.245,.067,.067),(1.327,.165,.086),(1.516,.009,.009)],['mail','iron',['edge','blade','blade','steel'],'edge'],.024)
  P.badge([(-.02,1.19),(.33,1.11),(.226,1.078),(.315,1.021),(-.02,1.041)],0,.027,T)
  P.badge([(.05,1.169),(.086,1.161),(.086,1.043),(.05,1.043)],.027,.005,G)
 elif u in ['musketeer','crossbowman']:cross(P,u=='musketeer')
 elif u=='archer':
  P.b='weapon_L';P.transform((-.352,.238,.754))
  P.box(0,0,0,.062,.072,.386,'boot',.013)
  for s in [-1,1]:
   for a,b,w,k in [((0,0,.159),(0,.043,.325),.08,'hide'),((0,.043,.325),(0,-.021,.523),.064,'oak'),((0,-.021,.523),(0,-.132,.678),.046,'hide'),((0,-.132,.678),(0,-.105,.739),.035,G)]:
    rod(P,(0,a[1],a[2]*s),(0,b[1],b[2]*s),w,k,w*.81,.008)
   P.box(0,0,.157*s,.086,.09,.057,G,.013)
   start=len(P.w);rod(P,(0,-.13,.682*s),(0,-.259,0),.012,'linen')
   for j in range(start,len(P.w)):
    if abs(P.v[j].z-.754)<.02:P.w[j]='weapon_R';P.v[j].x+=.704
  P.b='shield';P.box(0,.066,.041,.021,.653,.021,'hide')
  P.box(0,.387,.041,.044,.095,.041,'blade',.007)
  P.box(0,-.204,.041,.034,.117,.069,'wine')
 elif u=='spellbreaker':
  P.transform((.352,.238,.754),(-12,13,0))
  P.box(0,0,.191,.051,.059,.449,'boot')
  for s in [-1,1]:
   P.badge([(.04*s,.348),(.342*s,.417),(.161*s,.294),(.04*s,.275)],-.029,.058,'blade',.009)
   P.badge([(-.038,.316),(-.087*s,.318+.323*s),(.033,.318+.139*s),(.04,.316)],-.027,.054,'steel')
  disk(P,.117,.028,G,.318);disk(P,.076,.067,'verdigris',.318)
 else:
  P.transform((.352,.238,.754),(0,0,90));P.box(0,0,.254,.062,.066,.602,'oak',.01)
  if u=='farmer':
   P.badge([(-.297,.369),(-.132,.499),(.128,.526),(.298,.458),(.293,.39),(.11,.452),(-.11,.442)],-.04,.08,'steel')
  else:
   P.badge([(-.097,.339),(.069,.367),(.235,.286),(.23,.616),(.086,.523),(-.097,.499)],-.052,.104,'iron',.016)
   P.box(.222,0,.452,.045,.109,.328,'blade',.008)
 P.finish()
def ward(c):
 copy(c,'Halfplate')
 P=Piece('Aegis | pinions',c,'head')
 P.loft(0,0,[(1.24,.47,.45),(1.34,.534,.51),(1.55,.54,.54),(1.66,.417,.423),(1.69,.24,.29)],['mail','iron','mail','steel','iron',G],.084)
 P.box(0,.255,1.424,.405,.038,.077,'ink',.014)
 for s in [-1,1]:
  P.badge([(s*x,z) for x,z in [(0,1.41),(.19,1.446),(.192,1.421),(.044,1.378)]],.275,.012,'verdigris')
  P.badge([(s*x,z) for x,z in [(0,1.495),(.242,1.56),(.208,1.482),(0,1.427)]],.266,.034,G,.008)
  for j in range(3):
   P.loft(.231*s,.107-.105*j,[(1.426,.06,.098),(1.545,.119,.149,.064*s),(1.798-j*.046,.021,.039,(.191+.028*j)*s,-.161)],['mail',G,G if j!=1 else T,'ivory'],.025)
 P.badge([(0,1.617),(.054,1.5),(.029,1.323),(0,1.287),(-.029,1.323),(-.054,1.5)],.293,.035,G,.009)
 star(P,0,.329,1.512,.042,'ice' if 'ice' in pal else 'ivory')
 P.box(0,0,1.586,.124,.561,.074,T,.03)
 P.b='chest'
 for i in [-1,1]:
  P.badge([(i*x,z) for x,z in [(0,.873),(.231,1.076),(.225,1.158),(0,1.021)]],.196,.027,G,.006)
  P.b='hips';P.loft(.208*i,0,[(.519,.182,.412,.042*i),(.571,.172,.419,.038*i),(.804,.128,.349)],['mail',G,T,'iron'],.042)
  P.b='chest'
  P.loft(.34*i,0,[(1.121,.228,.39),(1.163,.248,.411),(1.249,.181,.32)],['iron',G,T,G],.047)
 star(P,0,.226,1.031,.084,'ivory')
 P.b='shield';P.transform((-.352,.238,.754),(0,0,23))
 P.box(0,.08,0,.092,.17,.171,'boot',.018)
 for r,y,k,d in [(1,.136,'mail',.065),(.96,.2,G,.03),(.84,.23,T,.021)]:
  P.badge([(x*r,z*r) for x,z in [(0,.483),(.279,.337),(.23,-.127),(0,-.475),(-.23,-.127),(-.279,.337)]],y,d,k,.009)
 for r,y,k in [(.226,.251,G),(.179,.275,'mail')]:P.badge([(0,r*1.6),(r,0),(0,-r*1.6),(-r,0)],y,.025,k,.006)
 star(P,0,.301,0,.163,'ivory')
 P.b='weapon_R';P.transform((.352,.238,.754),(-14,16,0))
 P.box(0,0,.175,.054,.064,.43,'boot',.009)
 for j in [-1,1]:
  P.badge([(j*x,z) for x,z in [(0,.209),(.128,.266),(.212,.467),(.201,.77),(.141,.61),(.059,.477),(-.008,.452)]],-.037,.074,'blade',.014)
  P.badge([(j*x,z) for x,z in [(.031,.313),(.116,.34),(.179,.575),(.1,.449)]],.038,.014,T)
 disk(P,.124,.038,G,.331);disk(P,.092,.078,'mail',.331);star(P,0,.119,.331,.083,'verdigris')
 P.finish()
