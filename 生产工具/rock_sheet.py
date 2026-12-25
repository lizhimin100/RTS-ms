from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'生产工具/lib'))
from PIL import Image,ImageDraw,ImageFont,ImageChops
p,l,o=[root/n/sys.argv[1] for n in ['预览场景','批次记录','候选交付']];res=Image.Resampling.LANCZOS
ink='#243b35';sage='#526757';ivory='#f6f4eb';mat='#dfe6d8';gold='#9b6636'
def load(n,d=l):return Image.open(d/(n+'.png')).convert('RGBA')
def text(x,y,s,k=22,co=ink,anc='lm'):d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',k),fill=co,anchor=anc)
def page(w,h,title,sub):
    global b,d
    b=Image.new('RGB',(w,h),ivory);d=ImageDraw.Draw(b);text(36,52,title,32);text(w-36,54,sub,19,sage,'rm');d.line((36,96,w-36,96),'#b2c1b5',2)
def paste(a,x,y,w,h):
    a=a.resize((w,h),res);b.paste(a,(x,y),a)
def save(n):b.save(p/(n+'.png'))
def pair(n,title,sub,ims,caps,w,h):
    page(2*w+90,h+201,title,sub)
    for j,im in enumerate(ims):
        x=36+(w+18)*j;paste(load(im),x,116,w,h);text(x,h+156,caps[j],22)
    save(n)
audit=json.loads((l/'audit.json').read_text());cells=json.loads((l/'cells.json').read_text())['layouts'];names=list(audit);qa={}
for name in names:
    a=load(name,o);alpha=a.getchannel('A');box=alpha.getbbox();assert a.size==(1024,1024) and alpha.getextrema()==(0,255) and min(box[:2])>0 and max(box[2:])<1024,(name,box)
    qa[name]={'bounds':box,'alpha':alpha.getextrema()}
    for dim in [128,64]:a.resize((dim,dim),res).save(o/(name+'_'+str(dim)+'.png'))
assert ImageChops.difference(load('BankA').convert('RGB'),load('BankB').convert('RGB')).getbbox()
page(1992,1020,'河湾岩石   /   三种母形','R01A    ·    同一米制比例    /    Blender  ·  GLB 回读');paste(load('Line'),36,117,1920,780)
for j,(t,sub) in enumerate([('ROCK_A    宽滩石','钝顶，低而宽'),('ROCK_B    双峰断岩','错落断面，西肩较高'),('ROCK_C    斜层石','沿层面向东伏入地表')]):
    x=100+623*j;text(x,938,t,26);text(x,978,'%s    /    地上高 %.2f m'%(sub,audit[names[j]]['max'][2]),20,sage)
save('01_Forms')
page(2052,846,'居民与岩石   /   地上尺度','H01B_05    ·    标称 1.80 m    /    正交 13°  ·  未作独立缩放');paste(load('Sizes').crop((0,110,1980,680)),36,117,1980,570)
for x,t,s in [(325,'宽滩石','0.83 m'),(582,'居民','1.80 m'),(865,'双峰断岩','2.38 m'),(1167,'居民','1.80 m'),(1460,'斜层石','1.36 m'),(1770,'块石','0.38 m'),(1904,'石片','0.23 m')]:text(x,737,t,23,ink,'mm');text(x,781,s,21,sage,'mm')
save('02_Scale')
page(1908,830,'岩面近看   /   B 材质','日光下的暖灰、石英细脉与苔斑    ·    独立取景')
for i,t in enumerate(['A     水磨肩与浅色矿脉','B     裂隙自根部向上张开','C     主层与前侧剥片']):
    x=36+618*i;paste(load('Face'+str(i)),x,117,600,607);text(x,774,t,24)
save('03_Close')
page(1788,1238,'岩石群   /   单格与投影','每组 7 件    ·    下排方框为 4 × 4 m 操作参考，非阻挡范围')
for j,(key,t) in enumerate(zip(cells,['低矮分散','中央大岩','倾斜连续'])):
    x=36+578*j;paste(load('Cell'+key),x,116,560,541);text(x,696,t+'    /    '+key,25);stats=audit[key];w,h=stats['size'][:2];text(x,737,'水平包围盒 %.2f × %.2f m    ·    %d 三角面'%(w,h,stats['tris']),19,sage)
    side=420;pad=round(side*.41/4.82);left=x+70;top=782;d.rectangle((left,top,left+side,top+side),mat);paste(load('Top'+key),left,top,side,side);d.rectangle((left+pad,top+pad,left+side-pad,top+side-pad),outline=sage,width=2)
save('04_Cells')
pair('05_Pitch','林缘与河湾   /   俯角对照','偏航 24°    ·    正交视宽 18.4 m    /    Blender',['View34','View62'],['34°    /    观察高度与遮挡','62°    /    观察占地与走向'],1008,567)
pair('06_Shore','岩脚过渡   /   土径与河湾','G01A 地表重绘根区    ·    静水面低于草地 0.20 m',['Trail','Water'],['疏石向路肩逐渐变小','滩石压入湿岸，碎石进入浅水'],920,797)
pair('07_AB','同一处林缘   /   两种石材','同几何、同帧、同光照、同机位    ·    Blender',['BankA','BankB'],['A    /    断面平涂，固定粗糙度','B    /    增加风化、粗糙度变化与局部苔色'],1080,648)
page(1820,1080,'导出复核   /   单体正反面','Blender 重新导入    ·    上排 18°、下排 163° 偏航    /    各自取景')
for j,key in enumerate(names[:5]):
    x=36+352*j;st=audit[key];d.rectangle((x,120,x+337,777),mat);paste(load(key,o),x,120,337,337);paste(load('Back'+key),x,463,337,301);text(x,825,key,26);text(x,874,'%d 三角面   /   1 材质'%st['tris'],20);text(x,915,'埋入 %.2f m    ·    高 %.2f m'%(-st['min'][2],st['max'][2]),19,sage);text(x,957,'2 × %d px  内嵌贴图'%(1024 if j<3 else 256),18,sage)
text(36,1030,'另有三份组合 GLB 回读见 04。正反面包含地表下的模型；不代表 Godot 实机表现。',20,sage);save('08_Readback')
page(1840,1120,'缩小识别   /   透明底','从 1024 px 原图等比缩小    ·    下方按 128 与 64 px 原像素排布')
for i,key in enumerate(names):
    x=36+447*(i%4);y=120+490*(i//4);d.rectangle((x,y,x+426,y+300),mat);paste(load(key,o),x+63,y,300,300);d.rectangle((x,y+311,x+426,y+450),ink);paste(load(key+'_128',o),x+12,y+316,128,128);paste(load(key+'_64',o),x+152,y+348,64,64);text(x+240,y+378,key,24,ivory)
save('09_Icons');(l/'alpha.json').write_text(json.dumps(qa,indent=2));print('alpha:',len(qa),'plates:',len(list(p.glob('*.png'))))
