import sys,json
sys.path.insert(0,'Reforge04')
from studio import *
from PIL import ImageFont,ImageEnhance
Q=P('Reforge05/QA');data=json.loads(P('PropLibrary/prop_library_catalog.json').read_text());D={x['master_id']:x for x in data}
if 'sheet' not in sys.argv:
 for x in data:
  p=P(x['icon'])
  if p.exists() and p.stat().st_mtime>P(x['glb']).stat().st_mtime:continue
  s=clear();s.render.threads=4;load(P(x['glb']));shot(p,256,256,32,36,samples=5)
 for name in ['Oak','Rock','Log']:
  for i in range(5):
   s=clear();s.render.threads=4;o=load(P(D[name+'_02']['glb']))[0];o.rotation_mode='XYZ';o.rotation_euler.z=radians(i*73);o.scale=(.86+i*.06,)*3;b.context.view_layer.update();shot(Q/f'{name}{i}.png',192,192,22,45,dict(Oak=8.8,Rock=4.8,Log=4.2)[name],(0,0,dict(Oak=3,Rock=1,Log=.3)[name]),4)
 s=clear();obs=load(next(P('Reforge04R/单位/联盟').rglob('*步兵.glb')));shot(Q/'inf.png',224,224,22,30,samples=6)
im=Image.new('RGB',(1800,1910),'#16120F');d=ImageDraw.Draw(im);gold='#D9B55C'
def txt(x,y,t,size=19,c=gold):d.text((x,y),t,font=ImageFont.truetype('msyh.ttc',size),fill=c)
def paste(p,x,y,w,shift=1):
 a=Image.open(p).convert('RGBA').resize((w,w),Image.Resampling.LANCZOS);a=ImageEnhance.Brightness(a).enhance(shift);im.paste(a,(int(x),int(y)),a)
txt(36,24,'05   /   原岛崛起     •     道具母版库',32);txt(1110,33,'33 TYPES    /    99 MASTERS     +     1.75 m',23);paste(Q/'inf.png',1620,0,104)
for i in range(33):
 a=data[i*3];x=30+i%4*441;y=105+i//4*160;d.rounded_rectangle((x,y,x+418,y+150),8,fill=('#242922','#302722','#302b27','#292623','#25282b')[int(a['category'][:2])-1]);txt(x+12,y+5,a['category'][:2]+'   '+a['master_id'][:-3],17);txt(x+234,y+6,' / '.join('%.2f'%z['max_m'][1] for z in data[i*3:i*3+3])+' m',14,'#c7bca8')
 for j in range(3):paste(data[3*i+j]['icon'],x+9+136*j,y+26,120)
txt(488,1410,'固定母版   /   5 次实例化     •     Oak 02     /     Rock 02     /     Log 02',23);txt(488,1464,'yaw   0° — 292°      uniform   0.86 — 1.10      value   −6% — +6%      |      上方单体按框缩放，标注为地上高度',17,'#d1c9bc')
for j,k in enumerate(['Oak','Rock','Log']):
 for i in range(5):paste(Q/f'{k}{i}.png',28+j*589+i*114,1580,124,.94+i*.03)
for i,k in enumerate(['Oak_02','Rock_02','Log_02']):
 txt(35+i*586,1718,k,16);paste(D[k]['icon'],35+i*586,1744,144);paste(Q/'inf.png',190+i*586,1744,round(144*min(1,1.75/max(D[k]['bbox_m']))))
im.save(Q/'AUDIT_01_PROP_LIBRARY_CATALOG_SHEET.png')
