from pathlib import Path
import sys,json,math
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'生产工具/lib'))
from PIL import Image,ImageDraw,ImageFont
v=sys.argv[1];p,l,o=[r/a/v for a in ['预览场景','批次记录','候选交付']];info=json.loads((l/'cut.json').read_text(encoding='utf8'));ink='#223d40';mut='#546c6b';paper='#f5f3ec';field='#dee4dd';blue='#255c84';res=Image.Resampling.LANCZOS

def text(x,y,t,k=25,c=ink,b=False,align='lm'):
    d.text((x,y),t,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',k),anchor=align)
def start(w,h,t,sub):
    global im,d
    im=Image.new('RGB',(w,h),paper);d=ImageDraw.Draw(im);text(48,54,t,39,ink,True);text(49,112,sub,22,mut);text(w-46,54,'WAR ISLAND     /     HUMAN   01A',22,blue,True,'rm');d.line((48,147,w-48,147),'#a6b6ae',2)
def piece(path):return Image.open(path).convert('RGBA')
def fit(a,cx,cy,scale):
    a=a.resize(tuple(round(x*scale) for x in a.size),res);im.paste(a,(round(cx-a.width/2),round(cy-a.height/2)),a)
def write(n):im.save(p/(n+'.png'))
for name,fn,title in [('front','01_Front','正面'),('side','02_Side','侧面'),('high','03_Strategy','策略视角')]:
    high=name=='high';start(1560,1050 if not high else 930,'初抵河湾   /   '+title,'Blender 源模型    ·    '+('正交俯角 48°，偏航 24°' if high else '平视正交，靴底至发顶 1.80 m')+'    ·    同一中性 A 姿、光照和材质    ·    头长含头发')
    for i,k in enumerate('ABC'):
        x=292+i*488;y=535 if not high else 469;d.rectangle((x-235,173,x+235,y*2-173),field)
        if not high:
            for h in [0,.9,1.8]:
                sy=y+(.9-h)*750/1.47*.675;d.line((x-235,sy,x+235,sy),'#b6c6bd',2)
        a=piece(l/(k+'_'+name+'.png'));fit(a,x,y,.675 if not high else .704);text(x,2*y-124,'H-'+k+'    /    %.2f 头身'%info[k]['headCount'],30,ink,True,'mm');text(x,2*y-74,'肩关节间距 %.0f cm    ·    髋高 %.1f cm'%(info[k]['anchors']['Shoulder.L'][0]*200,info[k]['anchors']['Hip.L'][2]*100),21,mut,False,'mm')
    write(fn)
start(1920,937,'H-B   /   造型转面','Blender 源模型    ·    6.15 头身    /    同一比例尺    /    右端俯角 6°、偏航 37°')
for i,(n,t) in enumerate(zip(['front','side','back','quarter'],['正面','侧面','背面','四分之三'])):
    x=276+i*456;d.rectangle((x-220,173,x+220,831),field);fit(piece(l/('B_'+n+'.png')),x,502,.642);text(x,878,t,26,ink,True,'mm')
write('04_Turn')
start(1480,850,'轮廓检查   /   64 像素','左侧 64 × 64 原尺寸；右侧等比最近邻放大 5 倍。三版共用取景框，不按单人轮廓重新填满。')
for j,n in enumerate(['front','high']):
    text(47,248+j*325,'正面' if not j else '俯角 48°',27,ink,True)
    for i,k in enumerate('ABC'):
        x=188+i*421;y=175+j*325;a=piece(l/(k+'_'+n+'.png'));tile=Image.new('RGBA',(64,64));a.thumbnail((64,64),res);tile.alpha_composite(a,((64-a.width)//2,(64-a.height)//2));tile.save(p/('11_'+k+'_'+n+'_64.png'));d.rectangle((x,y,x+403,y+318),field);text(x+43,y+92,'H-'+k,23,blue,True,'mm');im.paste(tile,(x+11,y+129),tile);fit(tile.resize((320,320),Image.Resampling.NEAREST),x+244,y+160,1)
write('11_Thumbs')
a=piece(o/'HUMAN_BASE_01.png');alpha=a.getchannel('A');bounds=alpha.getbbox();assert a.size==(1024,1024) and alpha.getextrema()==(0,255) and min(bounds[:2])>0 and max(bounds[2:])<1024
checks={'alpha':alpha.getextrema(),'box':bounds,'size':a.size,'projection':{}};start(1580,1620,'五名居民   /   河湾覆盖对照','F00C · Blender 导入 H-B GLB    /    正交 48°，偏航 24°    /    左图缩览，右图为 1600 × 900 原图裁切，不放大')
for j,w in enumerate([40,64,80]):
    y=178+j*468;a=piece(p/('08_'+str(w)+'.png'));assert a.size==(1600,900);im.paste(a.resize((784,441),res),(48,y));px=1600/w*1.8*math.cos(math.radians(48));checks['projection'][w]=px;text(875,y+40,str(w)+' m',38,ink,True);text(875,y+102,'1.80 m 垂直线投影约 %.1f px'%px,23,mut);im.paste(a.crop((466,278,1134,556)) if w==40 else a.crop((466,316,1134,594)),(866,y+155))
write('08_Widths');(l/'pixels.json').write_text(json.dumps(checks,indent=2));print(checks)
start(1520,1240,'H-B   /   初到原岛','Blender 源模型面部与 GLB 回读全身    ·    下方为 F00C 五人实景    /    候选，未绑定')
d.rectangle((48,176,750,770),field);d.rectangle((766,176,1472,770),field);fit(piece(o/'HUMAN_BASE_01.png'),399,473,.585);face=piece(p/'05_Head.png').crop((33,67,1087,955));fit(face,1119,473,.667);bay=piece(p/'07_Five.png');im.paste(bay.crop((0,180,1920,756)).resize((1424,427),res),(48,781));write('00_Resident')
