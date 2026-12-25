from pathlib import Path
import sys,json,collections
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'生产工具/lib'))
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
p,l,o=[root/n/sys.argv[1] for n in ['预览场景','批次记录','候选交付']];res=Image.Resampling.LANCZOS
ink='#203b30';sage='#55715b';ivory='#f7f6ed'
def load(name,src=l):return Image.open(src/(name+'.png')).convert('RGBA')
def txt(x,y,t,k=23,co=ink,anchor='lm'):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',k),fill=co,anchor=anchor)
def page(w,h,title,sub):
    global b,d
    b=Image.new('RGB',(w,h),ivory);d=ImageDraw.Draw(b);txt(36,50,title,32);txt(w-36,53,sub,19,sage,'rm');d.line((36,95,w-36,95),'#b3c2af',2)
def paste(a,x,y,w,h):
    a=a.resize((w,h),res);b.paste(a,(x,y),a)
def save(n):b.save(p/(n+'.png'))
def pair(n,title,sub,a,c,cap,w,h):
    page(2*w+90,h+199,title,sub)
    for i,im in enumerate([a,c]):
        x=36+i*(w+18);paste(im,x,117,w,h);txt(x,h+155,cap[i],22)
    save(n)
plan=load('Plan');grid=plan.copy();dr=ImageDraw.Draw(grid)
for j in range(1,8):
    q=160*j;dr.line((q,0,q,1279),'#f0f0ce',2);dr.line((0,q,1279,q),'#f0f0ce',2)
pair('02_Cells','河湾地表   /   32 × 32 m','正俯视  ·  仅地表 GLB 回读  /  4 m 辅线后叠加',plan,grid,['连续地表    /    关闭辅线','8 × 8 格    /    同一张图开启辅线'],870,870)
pair('03_Edges','从干土到水线','西岸局部  /  Blender 回读组合  ·  48°',load('Lane'),load('Bank'),['草与干土    /    路肩磨损、宽窄变化','湿土与浅滩    /    水位低 0.20 m'],912,808)
pair('07_AB','同一段小径   /   两种地表','中等植被  ·  同光、同机位、同一帧  /  Blender',load('Flat'),load('01_Meadow',p),['A    /    三角形平涂色块','B    /    连续草色与土壤过渡'],1040,585)
pair('01_Pitch','策略视角   /   俯角变化','偏航 24°  ·  视宽 18.4 m  /  Blender 回读组合',load('Pitch34'),load('Pitch62'),['34°    /    低俯角','62°    /    高俯角'],960,540)
inst=json.loads((l/'instances.json').read_text());audit=json.loads((l/'audit.json').read_text());cost=[]
page(1968,914,'草丛密度   /   只增加落点，不重排','同一机位局部  ·  数量为全场实例  /  Blender')
for j,title in enumerate(['稀疏','中等','较丰富']):
    x=36+638*j;paste(load('Density'+str(j+1)),x,119,620,668);counts=collections.Counter(row[1] for row in inst if row[0]<=j);tri=sum(audit[k]['tris']*v for k,v in counts.items());cost.append((counts,tri));txt(x,827,title+'    /    '+str(sum(counts.values()))+' 簇',24);txt(x,867,'含 '+str(counts['Star'])+' 簇小花    ·    '+format(tri,',')+' 三角面',18,sage)
save('06_Density')
page(1800,1080,'初夏地表   /   实物回读','Blender  ·  单体独立取景，非同比例  /  G01A')
for j,(n,title) in enumerate(zip(['Fan','Clover','Rush','Oat','Star'],['扇叶草','阔叶草','细叶草','高穗野草','白瓣小花'])):
    x=36+j*348;d.rounded_rectangle((x,119,x+334,473),13,'#dfe9d8');paste(load(n,o),x,132,334,334);st=audit[n];txt(x,511,title+'   /   '+n,23);txt(x,550,'高 %.1f cm   ·   %s 三角面'%(st['max'][2]*100,st['tris']),18,sage)
for j,(n,title) in enumerate(zip(['Grass','Dry','Wet','Mini'],['初夏草面','风干土','湿岸泥','4 m 样块 ＋ 植被'])):
    x=36+j*435;paste(load(n,o),x,578,421,421);txt(x+210,1019,title,23,ink,'mm')
save('08_Readback')
frames=[load('Walk%02d'%j).convert('RGB') for j in range(0,60,3)];frames[0].save(p/'05_Walk.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
assert Image.open(p/'05_Walk.gif').n_frames==20
for size in [128,64]:load('Mini',o).resize((size,size),res).save(o/('Mini_%d.png'%size))
alpha={}
for name in list(audit)+['Mini','Mini_128','Mini_64']:
    a=Image.open(o/(name+'.png')).getchannel('A');bounds=a.getbbox();assert a.getextrema()==(0,255) and min(bounds[:2])>0 and max(bounds[2:])<a.width,(name,bounds);alpha[name]=bounds
base=load('Field_Base',o).convert('RGB');blocks=[base.crop((x,y,x+256,y+256)).tobytes() for x in range(0,2048,256) for y in range(0,2048,256)];assert len(set(blocks))==64
# Mean absolute 1-pixel gradient across regular 4m joins vs other samples.
def steps(a):
    delta=ImageChops.difference(a.crop((1,0,2048,2048)),a.crop((0,0,2047,2048)));strips=[delta.crop((x-1,0,x,2048)) for x in range(256,2048,256)];return [round(sum(sum(ImageStat.Stat(u).mean) for u in ims)/(3*len(ims)),3) for ims in [strips,[delta]]]
qa=dict(alpha=alpha,cellPatterns=64,cost=cost,gradient4m_vs_all=[steps(base),steps(base.transpose(Image.Transpose.TRANSPOSE))]);print(qa);(l/'qa.json').write_text(json.dumps(qa,indent=2))
