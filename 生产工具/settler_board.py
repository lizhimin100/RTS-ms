from pathlib import Path
import sys,json
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'生产工具/lib'))
from PIL import Image,ImageDraw,ImageFont
p,o,l=[r/x/sys.argv[1] for x in ['预览场景','候选交付','批次记录']];res=Image.Resampling.LANCZOS

def new(w,h,title):
    global b,d
    b=Image.new('RGB',(w,h),'#f7f3e9');d=ImageDraw.Draw(b);text(45,55,title,36);text(w-45,55,'WAR ISLAND    /    H–B     01B',22,'rm','#477265');d.line((45,102,w-45,102),'#adc0b3',2)
def text(x,y,s,k,a='lm',c='#213f39'):d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',k),anchor=a,fill=c)
def draw(a,x,y,h):
    a=a.resize((h,h),res);b.paste(a,(x-h//2,y),a)
names=['HUMAN_BASE_01','Field','Smith','Scout','Courier'];titles=['居民','农夫','铁匠','巡林人','信使'];new(1800,940,'河湾居民   /   一个底模，五种身份');d.rectangle((45,133,1755,748),'#dce6dd');checks={}
for i,n in enumerate(names):
    a=Image.open(o/(n+'.png'));alpha=a.getchannel('A');box=alpha.getbbox();assert min(box[:2])>0 and max(box[2:])<1024 and alpha.getextrema()==(0,255) and a.size==(1024,1024);checks[n]=box;x=216+342*i;draw(a,x,136,600);text(x,789,titles[i],30,'mm');draw(a,x,838,64)
b.save(p/'01_Roles.png');(l/'alpha.json').write_text(json.dumps(checks,indent=2));new(1200,845,'站姿   /   同一模型的两个状态');d.rectangle((45,125,1155,742),'#dee5df');draw(Image.open(p/'Neutral.png'),323,130,600);draw(Image.open(o/'HUMAN_BASE_01.png'),877,130,600);text(323,789,'中性 A 姿  ·  0',25,'mm');text(877,789,'日常站姿  ·  1',25,'mm');b.save(p/'02_Pose.png')
if (p/'09_Scale.png').exists():
    new(1500,1520,'河湾   /   F00C   ·   48° 俯角，24° 偏航');
    for i,w in enumerate([40,64,80]):
        a=Image.open(p/('08_%s.png'%w));assert a.size==(1600,900);y=135+455*i;b.paste(a.resize((752,423),res),(45,y));text(836,y+46,str(w)+' m    /    桥头原图裁切',26);b.paste(a.crop((478,266,1098,585)),(836,y+92))
    b.save(p/'08_Widths.png');new(1590,1130,'初抵原岛   /   H-B 居民与 F00C 河湾');b.paste(Image.open(p/'07_Five.png').resize((1500,844),res).crop((0,103,1500,726)),(45,128));d.rectangle((45,771,1545,1087),'#dce6dd')
    for i,n in enumerate(names):draw(Image.open(o/(n+'.png')),195+300*i,774,312)
    b.save(p/'00_Resident.png')
