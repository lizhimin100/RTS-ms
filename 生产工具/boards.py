import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'生产工具/lib'))
from PIL import Image, ImageFont, ImageDraw
v=sys.argv[1];img=root/'预览场景'/v;out=root/'候选交付'/v;log=root/'批次记录'/v
ink='#173E39';paper='#F6F3E9';muted='#597168'
def text(x,y,t,k=30,bold=False,c=ink):
    d.text((x,y),t,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',k),anchor='lm')
def board(size,title,sub):
    global b,d
    b=Image.new('RGB',size,paper);d=ImageDraw.Draw(b);text(44,46,title,36,True);text(44,99,sub,23,False,muted);text(size[0]-295,45,'WAR ISLAND   /   00A',23,True);d.line((44,136,size[0]-44,136),fill='#AEC4B8',width=2)
def compare(file,title,sub,rows):
    board((1320,1860),title,sub)
    for i,(name,main,detail) in enumerate(rows):
        y=168+i*560;im=Image.open(img/(name+'.png'));assert im.size==(1600,900);b.paste(im.convert('RGB').resize((960,540),Image.Resampling.LANCZOS),(316,y));text(44,y+56,'0'+str(i+1),25,True,muted);text(44,y+138,main,53,True)
        for j,line in enumerate(detail):text(44,y+222+j*42,line,22,False,muted)
    b.save(img/file)
compare('05_Widths.png','河湾  /  横向覆盖','Blender 源场景    ·    正交 48°    /    偏航 24°    /    16 : 9    /    同一焦点与日光',[(key,str(w)+' m',[str(w//4)+' 格宽','地面纵深 %.1f m'%depth,'成人投影约 %d px'%px,'原图 1600 × 900']) for key,w,depth,px in [('02_Bay',40,30.28,48),('05b_64',64,48.44,30),('05c_80',80,60.55,24)]])
compare('03_Angles.png','河湾  /  俯角对照','Blender 源场景    ·    正交横宽 40 m    /    偏航 24°    /    16 : 9    /    同一焦点与日光',[(key,str(el)+'°',[label,'地面纵深 %.1f m'%depth]) for key,el,depth,label in [('03_Low',34,40.24,'低俯角'),('02_Bay',48,30.28,'基准候选'),('04_High',62,25.48,'高俯角')]])
board((1512,1250),'候选单体  /  透明通道','Blender 重新导入 GLB 渲染    ·    各自适配画幅，非等比    /    原图 1024 × 1024 RGBA    /    棋盘仅用于预览')
checks={}
for i,(name,zh,dim) in enumerate([('Guide','人物比例样板','高 1.80 m'),('Oak','阔叶树冠','高 6.18 m'),('Rock','岸石','高 1.46 m'),('Bridge','简易木桥','长 9.01 m')]):
    x=44+i%2*724;y=168+i//2*528;im=Image.open(out/(name+'.png'));assert im.mode=='RGBA' and im.size==(1024,1024);a=im.getchannel('A');box=a.getbbox();assert a.getextrema()==(0,255) and min(box[:2])>0 and max(box[2:])<1024
    checks[name]=dict(size=im.size,mode=im.mode,alpha=a.getextrema(),bbox=box,partial=sum(a.histogram()[1:255]));im=im.crop(box);im.thumbnail((654,394),Image.Resampling.LANCZOS)
    for j in range(18):
        for h in range(29):d.rectangle((x+h*24,y+j*24,x+h*24+23,y+j*24+23),fill=['#DCE4DD','#E8EDE6'][(h+j)%2])
    b.paste(im,(x+348-im.width//2,y+216-im.height//2),im);text(x,y+472,zh+'  /  '+name,26,True);text(x+504,y+472,dim,24,False,muted)
b.save(img/'09_Alpha.png');print(checks);(log/'alpha.json').write_text(json.dumps(checks,indent=2))
