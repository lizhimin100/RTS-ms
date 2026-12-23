from pathlib import Path
import sys,json
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'生产工具/lib'))
from PIL import Image,ImageDraw,ImageFont
p,l,o=[r/x/sys.argv[1] for x in ['预览场景','批次记录','候选交付']];paper='#f8f5ed';ink='#1b3b38';green='#337463';bg='#e0e8df';res=Image.Resampling.LANCZOS
font=lambda a:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',a)
def text(x,y,w,size=22,c=ink,anchor='lm'):d.text((x,y),w,fill=c,font=font(size),anchor=anchor)
def page(x,y,title,sub='H–B    /    GLB 回读    ·    01B'):
    global b,d
    b=Image.new('RGB',(x,y),paper);d=ImageDraw.Draw(b);text(37,49,title,32);text(x-37,51,sub,18,green,'rm');d.line((37,94,x-37,94),'#96b0a2',2)
def load(n):return Image.open(l/(n+'.png')).convert('RGBA')
def paste(ob,x,y,width):
    a=ob.resize((width,width),res);b.paste(a,(int(x-width/2),y),a)
def field(left,top,w,h):d.rounded_rectangle((left,top,left+w,top+h),12,bg)
page(1520,772,'河湾居民   /   一副骨架，四种装束');field(37,121,1446,519)
for j,(name,title) in enumerate([('本色居民','Idle   ·   站立'),('赤发村民','Talk   ·   交谈'),('工匠','Hold   ·   布帽、围裙、木槌'),('行旅者','Walk   ·   草帽、背包')]):
    x=220+j*360;paste(load('Style'+str(j)),x,125,510);text(x,681,name,25,ink,'mm');text(x,724,title,18,green,'mm')
b.save(p/'06_Wardrobe.png')
page(1370,868,'居民骨架   /   中性 A 姿','H–B    /    22 骨    ·    1.80 m');field(37,118,736,704);paste(load('Rest'),406,119,700)
for k,ends in json.loads((l/'projection.json').read_text()).items():
    a,z=[(int(x*700+56),int(y*700+119)) for x,y in ends];col='#e58e3e' if k.endswith('L') else ('#34adb1' if k.endswith('R') else '#fff1b2');d.line((a,z),ink,10);d.line((a,z),col,5)
    for x,y in [a,z]:d.ellipse((x-5,y-5,x+5,y+5),col,ink,2)
for i,(a,z) in enumerate([('躯干   /   6','Root › Pelvis › Spine › Chest › Neck › Head'),('双臂   /   4 × 2','Shoulder › UpperArm › Forearm › Hand'),('双腿   /   4 × 2','Thigh › Shin › Foot › Toe'),('穿戴   /   不增骨','Head  帽子     Chest  背包     Hand.R  木槌'),('地面原点   /   双脚之间','正面 +Z    ·    角色左 .L（橙）   右 .R（青）')]):
    text(821,177+135*i,a,26);text(821,224+135*i,z,20,green)
b.save(p/'01_Rig.png')
alpha={}
for f in o.glob('*.png'):
    im=Image.open(f);bb=im.getchannel('A').getbbox();assert min(bb[:2])>0 and max(bb[2:])<im.width and im.getchannel('A').getextrema()==(0,255);alpha[f.name]=bb
(l/'alpha.json').write_text(json.dumps(alpha))
if 'still' in sys.argv:quit()
clips=json.loads((l/'rig.json').read_text())['clips'];frames={n:[Image.open(f).convert('RGBA') for f in sorted(l.glob(n+'_*.png'))] for n in clips}
def gif(path,seq,ms):
    times=[10*(round((i+1)*ms/10)-round(i*ms/10)) for i in range(len(seq))];seq[0].save(p/(path+'.gif'),save_all=True,append_images=seq[1:],duration=times,loop=0,disposal=1,optimize=True)
    f=Image.open(p/(path+'.gif'));print(path,f.n_frames,sum((f.seek(i) or f.info['duration']) for i in range(f.n_frames)))
for j,n in enumerate(clips):
    a=frames[n];assert len(a)==[30,15,20,20,18,18,12,15,15,15][j],(n,len(a));seq=[]
    for k,v in enumerate(a):
        b=Image.new('RGB',(360,408),bg);d=ImageDraw.Draw(b);paste(v,180,0,360);d.rectangle((0,360,360,408),paper);text(14,382,n,18);text(346,382,'GLB  /  %.2f s'%(clips[n]/30),14,green,'rm');seq.append(b)
    gif(('%02d'%(j+3) if j<3 else '09')+'_'+n,seq,1000*clips[n]/30/len(a))
labels=['待机','行走','奔跑','左右观察','抬头低头','交谈','工具握持','挥槌劳动','左转','右转']
page(1560,1460,'居民动作   /   起势、发力与收势','H–B    /    原地动作    ·    转身叠加外部朝向')
for j,n in enumerate(clips):
    row=j%5;col=j//5;x=36+col*752;y=119+row*265;field(x,y,734,245);text(x+18,y+93,labels[j],21);text(x+18,y+132,n,16,green);text(x+18,y+164,'%.2f s'%(clips[n]/30),15,green)
    for i,q in enumerate([0,.28,.57,.82]):paste(frames[n][int(len(frames[n])*q)],x+199+i*146,y+18,217)
b.save(p/'02_Keys.png')
seq=[]
for i in range(120):
    page(1030,776,'河湾日常   /   共用动作','H–B    ·    GLB 回读')
    for j,n in enumerate(['Idle','Walk','Run','LookAround','Talk','Work']):
        x=33+326*(j%3);y=109+326*(j//3);field(x,y,311,275);a=frames[n];paste(a[int(i*2*len(a)/clips[n])%len(a)],x+155,y,275);text(x+155,y+296,labels[list(clips).index(n)]+'   /   '+n,17,ink,'mm')
    seq.append(b)
gif('00_Life',seq,1000/15)
