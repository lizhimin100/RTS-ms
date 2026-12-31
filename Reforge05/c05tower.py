from c05 import *
steel=(1,'778190');dark=(1,'353642');rim=(1,'A6B3B9');gold=(1,'C58A4F');hot=(2,'FFFFFF');orange=(3,'FFFFFF')
def tower(i):
 r=Rig(names[i]);r.ms=[mat('Masonry',.02,.88),mat('Cast',.64,.4),mat('Cinder',0,.6,'FFBF47',e='FF861D'),mat('Magma',0,.6,'F44411',e='EE2908') if i else mat('team',0,.85,'962FB8')]
 r.bone('Keep');r.bone('Platform',(0,0,3.84),'Keep');r.bone('Weapon',(0,0,4.68),'Platform');r.bone('Muzzle',(0,1.92 if i else 2.02,4.86 if i else 4.72),'Weapon');r.bone('Ember' if i else 'Hide',(0,0,5.38 if i else 4.14),'Weapon' if i else 'Platform');r.use('Keep')
 if i:forge(r)
 else:wolf(r)
 part='Ember' if i else 'Hide'
 for name,keys in [('idle',[(0,0,0,0,0),(15,0,-3,.018,1),(30,0,0,-.018,-.4),(45,0,3,.009,.5),(60,0,0,0,0)]),('attack',[(0,0,0,0,0),(6,0,0,-.11,-.34),(9,0,0,.16,2.9),(11,0,0,-.31,1.2),(17,0,0,.04,-.7),(24,0,0,0,0)]),('hurt',[(0,0,0,0,0),(3,-.065,-6,-.15,-.75),(6,.039,2,.056,.35),(12,0,0,0,0)]),('death',[(0,0,0,0,0),(6,-.088,4,.09,1),(11,.06,-13,-.2,-.36),(22,.27,-30,-.38,-1.4),(28,.22,-25,-.3,-1.8),(36,.34,-35,-.39,-1.8)])]:
  ks={k:[] for k in ('Keep','Platform','Weapon',part)}
  for f,x,angle,y,v in keys:
   d=({0:0,6:.035,11:.13,22:.72,28:.66,36:.88}[f] if name=='death' else 0)
   ks['Keep'].append(pose(f,x=x,h=1-d));ks['Platform'].append(pose(f,a=angle,axis=1 if name=='idle' else 2,z=y*.26));ks['Weapon'].append(pose(f,y=y,a=y*22));ks[part].append(pose(f,h=1+(.29 if i else .06)*v,b=1+(.057 if i else .005)*v,a=0 if i else v*2.5))
  r.action(name,{k:a for k,a in ks.items() if name!='idle' or k!='Keep'})
 return r
def wolf(r):
 random.seed(315);R=r.rod;B=r.block;L=r.lathe;bone='FFE2A2';tan='C4996B';wood='844428';purple=(3,'FFFFFF');cloth=(3,'AE9FBD')
 L(0,0,[(-.2,1.55),(.27,1.47),(3.85,1.13)],'584136',10)
 for k in range(7):
  z=-.2+.57*k;N=10 if k<3 else 9;RR=1.86-.082*k
  for j in range(N):
   a=360*(j+(k%2)*.5)/N;r.place(a=a);h=.584+random.uniform(-.036,.036);d=random.uniform(.495,.622);w=2*(RR-.18)*math.tan(pi/N)
   B((0,RR-.298,z+h/2 if k else z+.32),(w,d,h),random.choice(['987760','806658','A08068','8F7566','B49A80','847060']),.112,.94,random.uniform(-.066,.066) if k else 0)
 for j in range(4):
  r.place(a=45+90*j);p=np.array((0,1.9,.16));q=np.array((0,1.48,4.19));R(p,q,.235,wood,7,.9);B((0,1.89,.26),(.62,.68,.695),'8C7460',.1,.85)
  for t in [.086,.61,.83,.88]:R(p+(q-p)*t,p+(q-p)*(t+.036),.262 if t<.2 else .246,dark if t<.7 else 'DEA95E',7)
  for s in (-1,1):
   R((0,1.72,1.39),(s*1.04,1.32,3.76),.142,'A05C32',6,.91);R((0,1.76,2.6),(s*.49,1.88,3.93),.134,'8C4826')
  R((0,1.75,1.23),(0,1.7,1.44),.269,dark,7);R((0,1.95,1.34),(0,2.06,1.34),.092,rim)
  r.place(a=90*j);B((0,1.44,1.58),(.25,.11,.76),'382325',.032);B((0,1.49,1.99),(.54,.22,.18),'BA926A',.048)
 r.place();r.use('Platform');L(0,0,[(3.45,1.32),(3.83,2.01),(4.04,2.045)],['502F1F','643724','BD7137','A65932'],12);L(0,0,[(3.766,2.013),(3.88,2.08)],dark,12)
 for j in range(20):
  r.place(a=18*j)
  if j in [0,1,19]:continue
  h=4.78+.13*cos(j*3.14);R((0,1.74,3.89),(0,1.97,h),.188,'9A542E',6,.85);R((0,1.97,h),(0,2.056,h+.33),.162,'E6AB69',6,.06);R((0,1.84,4.238),(0,1.875,4.348),.198,'D19751')
  if j%2==0:R((0,1.6,3.74),(0,2.07,3.74),.14,'9A5930')
 r.use('Hide')
 for j in range(4):
  r.place(a=90*j)
  for k in range(-2,3):
   h=1.34-.192*abs(k)+.18*sin(4*k+j);x=k*.3;B((x,2.028-.094*abs(k),4.19-h*.5),(.313,.092,h),purple if k%2==0 else cloth,.024,.98,.15*(-1)**k)
   if k%2==0:B((x,2.081-.094*abs(k),4.36-h),(.291,.038,.066),'E4A459',0,1,.15*(-1)**k)
 r.place();r.use('Weapon');L(0,0,[(3.98,1.04),(4.3,1.22),(4.46,1.11)],dark)
 # Giant hyena skull, ridged maxilla, deep sockets and paired curved trophy horns.
 L(0,.32,[(4.26,.51,0,.15,.51),(4.63,1.09,0,0,.934),(5.27,1.17,0,0,1.04),(5.67,.895,0,-.085,.84),(5.85,.54,0,-.092,.506)],['8D6142',tan,'E8C487',bone,'FFEAB6','FFECC9'],10,0)
 for s in (-1,1):
  L(s*.86,.23,[(4.94,.32),(5.13,.336,s*.38,0,.29),(5.49,.246,s*.69,-.12,.205),(5.95,.024,s*.76,-.24,.022)],[tan,'BE8B5C','E6BF79',bone,bone],7)
  B((s*.452,1.248,5.063),(.604,.286,.513),'3D2524',.118,.87,s*.35);B((s*.444,1.398,5.04),(.267,.075,.154),hot,.03,.8,s*.34)
  B((s*.515,1.34,5.37),(.83,.331,.185),bone,.083,1.06,s*.385);B((s*.693,1.12,4.67),(.48,.38,.37),'EDC58B',.11,1.03,s*.27)
  R((s*.5,1.54,4.687),(s*.515,1.63,4.056),.155,bone,6,.12)
 B((0,1.441,4.692),(1.031,.764,.426),'F8D294',.126,.81);B((0,1.835,4.759),(.484,.217,.303),'3C292A',.057,1.35)
 for k in range(-1,2):B((k*.216,1.716,4.421),(.18,.23,.269),'FFF1C6',.046,1.13)
 R((0,1.26,5.543),(0,1.39,5.543),.148,purple,4,.93,0)
def forge(r):
 R=r.rod;B=r.block;L=r.lathe;basalt='414050';plate=(1,'50596A');brass=(1,'DFAC60')
 L(0,0,[(-.2,2.024),(.286,2.024),(.46,1.84),(.83,1.741),(3.83,1.253)],[basalt,'3C3741','636372','494659','373640','333344'])
 for z,rr,h,c in [(.22,2.097,.125,steel),(.467,1.96,.12,dark),(.577,1.938,.07,gold),(.686,1.832,.15,plate),(3.224,1.495,.141,gold),(3.354,1.536,.276,dark)]:L(0,0,[(z,rr),(z+h,rr)],c)
 for j in range(8):
  r.place(a=45*j);R((0,1.88,.279),(0,2,.279),.083,brass)
  B((0,1.248,2.06),(1.316,.636,2.54),plate if j%2==0 else dark,.082,.752)
  R((0,1.611,1.03),(0,1.372,3.135),.163,orange,4,.8,0);R((0,1.725,1.155),(0,1.488,3.013),.069,hot,4,.71,0)
  for s in [-1,1]:R((s*.258,1.62,.886),(s*.217,1.376,3.21),.092,steel,4,.77)
  if j%2==1:
   B((0,1.618,.59),(.82,1.11,1.432),basalt,.138,.8);B((0,1.662,.878),(.786,1.08,.168),steel,.093,.94)
   R((0,1.739,.956),(0,1.319,3.454),.535,plate,4,.63);R((0,2.076,.936),(0,1.526,3.434),.179,steel,4,.6)
   for t in [.29,.81]:
    y=2.219-.575*t;z=1+2.4*t;R((0,y-.097,z),(0,y+.082,z),.128,dark);R((0,y+.067,z),(0,y+.121,z),.083,brass)
  else:
   B((0,1.53,.934),(.876,.634,.228),dark,.074,.84);B((0,1.55,3.159),(.784,.372,.26),dark,.051,1.14)
   # Alternating oval forged links suspended catenary-fashion over furnace apertures.
   for k in range(-4,5):
    x=.235*k;y=1.874-.017*k*k;z=1.485+.042*k*k;pts=[]
    for l in range(8):
     t=l*pi/4;u=.166*cos(t);v=.094*sin(t);pts.append((x+u,y+(v if k%2 else 0),z+.353*k*u+(0 if k%2 else v)))
    for l in range(8):R(pts[l-1],pts[l],.037,steel if k%2 else gold,4)
 r.place();r.use('Platform');L(0,0,[(3.54,1.42),(3.937,2.002),(4.37,2.002),(4.49,1.918)],[plate,steel,dark,plate,basalt]);L(0,0,[(3.99,2.022),(4.083,2.022)],gold);L(0,0,[(4.347,2.057),(4.428,2.057)],rim)
 for j in range(8):
  r.place(a=45*j);R((0,1.815,4.205),(0,1.94,4.205),.089,brass)
  if j==0:continue
  B((0,1.657,4.637),(.764,.57,.507),plate,.084,.91);B((0,1.669,4.849),(.802,.62,.097),steel,.065)
  R((0,1.66,4.897),(0,1.936,5.591 if j%2 else 5.334),.244,steel,5,.063);R((0,1.93,4.628),(0,2.028,4.628),.091,brass)
 r.place();r.use('Weapon');R((0,.63,4.86),(0,1.61,4.86),.538,plate,8,.812);R((0,1.35,4.86),(0,1.707,4.86),.494,gold,8);R((0,1.688,4.86),(0,1.789,4.86),.426,dark,8);R((0,1.783,4.86),(0,1.798,4.86),.301,orange,8);R((0,1.79,4.86),(0,1.827,4.86),.187,hot,8)
 L(0,0,[(4.366,1.114),(4.72,1.014),(5.162,1.39),(5.404,1.407)],[plate,plate,dark,steel,dark]);L(0,0,[(5.318,1.442),(5.42,1.452)],brass);L(0,0,[(5.406,1.242),(5.475,1.226)],orange)
 for k in range(8):
  r.place(a=k*45);B((0,1.355,5.299),(.322,.227,.436),dark,.049,1.07);R((0,1.402,5.31),(0,1.521,5.31),.081,rim)
 r.place();r.use('Ember')
 for k in range(7):
  t=k*2*pi/7;h=.539+.238*cos(3*t);L(.708*sin(t),.708*cos(t),[(5.448,.346),(5.709,.304),(5.652+h,.031,.211*sin(t),.186*cos(t),.032)],[hot,hot,orange,orange],5)
 L(0,0,[(5.391,.661),(5.986,.584,.097,0,.541),(6.221,.344,.021,0,.276),(6.56,.029,.268,0,.027)],[orange,orange,hot,hot,hot],7)
if __name__=='__main__':
 for i in range(5):
  r=tower(i) if i<2 else slime(i);r.write(path(i));d,g=load(path(i));pr=d['meshes'][0]['primitives'];p=np.vstack([g(t['attributes']['POSITION']) for t in pr]);print(names[i],np.ptp(p,axis=0),p.min(0),sum(len(g(t['indices'])) for t in pr)//3,len(d['materials']))
