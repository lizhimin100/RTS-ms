from common import *
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import math
ink='#152435';paper='#F2EEE5';gold='#AC7231';muted='#566573';line='#CEC6B5';blue='#365E96'
def font(size,bold=False):return ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc',size)
def txt(x,y,t,size=26,c=ink,anchor='lm',b=False):
 draw.text((x,y),t,font=font(size,b),fill=c,anchor=anchor)
def page(no,title,tag,h,wd=1920):
 global im,draw,W,H
 W=wd;H=h;im=Image.new('RGB',(W,H),paper);draw=ImageDraw.Draw(im)
 draw.rectangle((0,0,W,132),fill=ink);draw.rectangle((56,39,65,95),fill='#D9B55C')
 txt(91,67,no+'   /   '+title,43,'#FFF9EF',b=True);txt(W-60,67,tag,23,'#E8D09A','rm')
def finish(n,label):
 draw.line((56,H-81,W-56,H-81),fill=line,width=2)
 txt(56,H-42,label,22,muted);txt(W-56,H-42,'战争原岛    /    B01     ·     候选',21,muted,'rm',True)
 im.save(prev/('RENDER_'+n+'.png'))
def asset(k,cx,cy,w,h,shadow=True):
 pic=Image.open(rec/(k+'.png')).convert('RGBA');pic=pic.crop(pic.getbbox())
 scale=min(w/pic.width,h/pic.height);pic=pic.resize((round(pic.width*scale),round(pic.height*scale)),Image.Resampling.LANCZOS)
 left=round(cx-pic.width/2);top=round(cy-pic.height/2)
 if shadow:
  sh=Image.new('RGBA',(pic.width+34,70));ImageDraw.Draw(sh).ellipse((25,22,pic.width+9,48),fill=(42,31,18,53))
  sh=sh.filter(ImageFilter.GaussianBlur(10));im.paste(sh,(left-17,top+pic.height-42),sh)
 im.paste(pic,(left,top),pic)
def title(x,y,a,b):
 txt(x,y,a,30,ink,'mm',True);txt(x,y+47,b,22,muted,'mm')
page('01','重铸步兵   ·   轮廓与材质','BLENDER    /    GLB 回读    +    中性棚光',1200)
for i,(k,t) in enumerate(zip(['front','side','back','quarter'],['正面   −Z','右侧','背面','前侧  3/4'])):
 cx=255+i*468;asset(k,cx,478,427,582);txt(cx,826,t,27,ink,'mm',True)
draw.line((60,884,1860,884),fill=line,width=2)
pic=Image.open(rec/'face.png').crop((90,202,470,511)).resize((229,186));im.paste(pic,(80,907),pic)
txt(352,950,'面部试案',27,gold,b=True);txt(352,1012,'短眉、块鼻与短须，保留盔下眼区。',25)
for i,(col,n) in enumerate([('#305DA5','阵营蓝'),('#D9B55C','饰边金'),('#445368','锻铁'),('#8F5434','皮木'),('#DE9966','肤色')]):
 x=980+180*i;draw.rounded_rectangle((x,940,x+134,987),radius=6,fill=col);txt(x,1032,n,23,ink,b=True);txt(x,1070,col,20,muted)
finish('01_CloseUp_4View','静止高 1.755 m     /     2,738 三角面     /     5 个材质槽     /     线性顶点色，无外贴图')
page('02','同一地面上的新旧步兵','BLENDER    /    同镜头、同灯光、同世界尺度',1390)
p=Image.open(rec/'pair.png').convert('RGB');im.paste(p,(60,154))
for x,a,b in [(512,'旧库   ·   联盟步兵','1.755 m    /    3,356 三角面'),(1408,'B01   ·   重铸步兵','1.755 m    /    2,738 三角面')]:
 txt(x,1190,a,28,ink,'mm',True);txt(x,1267,b,24,muted,'mm')
finish('02_Legacy_vs_Reforged','两份 GLB 按静止姿态回读     /     取消动作，不缩放模型     /     新版减少 618 三角面')
page('03','河湾接战   ·   20 对 20','GODOT 4.7.2    /    独立预览    ·    45° 正交',1420)
contact=Image.open(prev/'Godot_Contact.png').convert('RGB')
assert contact.size==(1920,1200)
im.paste(contact,(0,132))
finish('03_Formation_45','左翼蓝金    /    右翼红黑        ·        偏航 24°    /    视宽 13.75 m    /    G01A 地表与草丛    +    R01A 岩石')
page('04','同一底模，两套装备','BLENDER    /    源文件拆解    +    GLB 回读',1440)
asset('base',248,436,366,474)
title(248,732,'共用底模','1,024 三角面')
rig=load(rec/'rig.json')
def xy(p):
 x,y,z=p;return np.array([695-322*x+126*y,674-282*z+51*y])
for bone,(p,q) in rig.items():
 a=xy(p);b=xy(q);u=b-a;t=np.array([-u[1],u[0]])/(np.linalg.norm(u)+.01)*min(9,np.linalg.norm(u)*.19)
 co=gold if bone.startswith(('weapon','shield','head','shoulder','hips','hand')) else blue
 draw.polygon([tuple(a),tuple(a+.29*u+t),tuple(b),tuple(a+.29*u-t)],fill=co)
 draw.ellipse((a[0]-4,a[1]-4,a[0]+4,a[1]+4),fill=ink)
title(695,732,'25 骨变形架','金色标记部分挂点')
for x,k,l,n in [(1178,'kit','步兵套件','1,714 三角面'),(1660,'light','民兵验证套件','460 三角面')]:
 asset(k,x,430,390,465,False);title(x,732,l,n)
draw.line((58,842,1862,842),fill=line,width=2)
asset('Infantry',324,1101,392,425);asset('Militia_Proof',1580,1101,392,425)
txt(953,946,'只切换装备集合',36,ink,'mm',True)
for i,s in enumerate(['步兵    半身甲、肩甲、盔、宽剑与鸢盾','民兵    布帽、皮背心与短斧','共用    idle   /   walk   /   hurt   /   death']):
 txt(955,1038+i*70,s,26,muted,'mm')
finish('04_Modularity','骨架示意按母版编辑骨头尾投影，重合骨可能互相遮挡。两套装备共用同一变形架与身体权重。')
page('05','剑盾动作   ·   关键帧','BLENDER    /    回读 12 个片段    ·    30 fps',1660)
rows=[[('idle',0),('walk',6),('hurt',3),('death',16),('death',30)],[('attack',6),('attack',11),('attack',17),('guard_raise',9),('guard_idle',0)],[('guard_walk',7),('guard_attack',7),('guard_attack',12),('guard_hurt',4),('guard_lower',8)]]
for j,row in enumerate(rows):
 for i,(k,f) in enumerate(row):
  cx=222+369*i;cy=340+j*462
  asset(k+str(f),cx,cy,332,317,False)
  txt(cx,cy+198,k,26,ink,'mm',True);txt(cx,cy+238,'F %02d'%f,21,gold,'mm',True)
 if j<2:draw.line((56,603+j*462,1864,603+j*462),fill=line,width=2)
finish('05_Combat','按轮廓独立放大     /     攻击从蓄势到收剑     /     含盾防切换     /     另见同步动态预览')
if 'still' in args:sys.exit(0)
frames=[]
for key in ['idle','walk','attack','guard_raise','guard_attack','guard_lower','hurt','death']:
 for p in sorted((rec/'film').glob(key+'_*.png'),key=lambda p:int(p.stem.split('_')[-1])):
  if key=='idle' and int(p.stem.split('_')[-1])>26:continue
  im=Image.new('RGB',(768,530),ink);im.paste(Image.open(p),(0,50));draw=ImageDraw.Draw(im)
  txt(20,25,'步兵     /     民兵换装',19,'#FFF9EF',b=True)
  txt(748,25,key+'   ·   F '+p.stem.split('_')[-1],18,'#E8D09A','rm')
  frames.append(im)
frames[0].save(prev/'Godot_Swap.gif',save_all=True,append_images=frames[1:],duration=[70 if i%3!=1 else 60 for i in range(len(frames)-1)]+[680],loop=0,optimize=False)

