from meshio04 import *
from PIL import Image,ImageDraw,ImageFont
import os
order=['infantry','militia','spearman','archer','crossbowman','knight','spellbreaker','golem','farmer','musketeer']
names=['联盟步兵','民兵','长枪兵','弓箭手','弩兵','骑士','破法者','魔金傀儡','农民','矮人火枪手']
styles=['钢鼻盔 · 短胡茬','浅肤红颊 · 布帽','护颊 · 蓝羽','绿兜帽 · 围巾','护目镜 · 浓须','金边 · 全盔','翼盔 · 蓝光','石铁 · 符文芯','晒斑 · 麦色发','赤髯 · 金箍']
fonts=Path(os.environ['WINDIR'])/'Fonts'
def title(x,y,s,size=21,c='#E8DCC8',bold=False,anc='lm'):
 draw.text((x,y),s,font=ImageFont.truetype(str(fonts/('msyhbd.ttc' if bold else 'msyh.ttc')),size),fill=c,anchor=anc)
def image(p,x,y,size):
 im=Image.open(p).convert('RGBA');im=im.resize((size,size),Image.Resampling.LANCZOS) if im.width!=size else im;page.paste(im,(x,y),im)
def rule(x,y,w):draw.line((x,y,x+w,y),fill='#51412D',width=1)
gold='#D9B55C';muted='#AF9C82';bg='#16120F'
for close in [False,True]:
 W,H=((1800,1480) if close else (1830,1600));page=Image.new('RGB',(W,H),bg);draw=ImageDraw.Draw(page)
 title(36,42,'联盟  /  面部近景与图标' if close else '联盟  /  头像重铸对照',33,bold=True);title(W-36,42,'REFORGE 04     /     B     +     GLB READBACK     /     IDLE  00',17,gold,True,'rm');rule(36,79,W-72)
 for i,u in enumerate(order):
  data=json.loads((work/'measure'/(u+'.json')).read_text('utf8'));new=Path(data['icon']);old=src/new.relative_to(dst)
  if close:
   x=20+i%5*354;y=100+i//5*680
   title(x+167,y+16,names[i],24,gold,True,'mm');image(work/'close'/(u+'.png'),x,y+46,334);image(new,x+39,y+386,256);title(x+167,y+654,styles[i],17,muted,False,'mm')
  else:
   x=35+i//5*896;y=153+i%5*284
   if i%5==0:
    for offset,s in [(193,'原版  /  256'),(474,'重铸  /  256'),(672,'96  上原下新'),(803,'64  上原下新')]:title(x+offset,118,s,18,muted,False,'mm')
   title(x,y+14,names[i],20,gold,True);image(old,x+65,y,256);image(new,x+346,y,256)
   for k,item in enumerate([old,new]):
    image(item,x+624,y+12+131*k,96);image(item,x+771,y+28+131*k,64)
   rule(x,y+268,850)
 page.save(work/('AUDIT_ALLIANCE_FACES_CLOSEUP_AND_ICONS.png' if close else 'ALLIANCE_UNIT_ICONS_COMPARISON_SHEET.png'))
