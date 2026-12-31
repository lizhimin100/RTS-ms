from studio import *
from PIL import ImageFont
D=P('../测试一/assets/建筑/联盟')
def path(n,s=''):
 return D/n/('_历史版本' if s else '')/((n if not s.startswith('二本') else '城镇大厅')+s+'.glb')
rows=[('兵营','_手游_近','ART_03 同框用件'),('民兵营','_ART03','ART_03'),('骑士营','_ART03','ART_03'),('兵营','_历史展示版','历史展示版'),('民兵营','','旧库同名版'),('骑士营','','旧库同名版'),('城镇大厅','_手游_近','手游近景'),('城镇大厅','_历史展示版','历史展示版'),('驻军堡','二本_ART04','城镇大厅二本 ART_04')]
im=Image.new('RGB',(1200,1134),'#222427');draw=ImageDraw.Draw(im);font=ImageFont.truetype('msyh.ttc',19)
for i,(n,s,label) in enumerate(rows):
 p=path(n,s);clear();load(p);out=Q/(p.stem+'_legacy.png');shot(out,420,420,26,27,samples=10);tile=Image.open(out).resize((336,336),Image.Resampling.LANCZOS);x=i%3*400;y=i//3*378;im.paste(tile,(x+32,y+34),tile);draw.text((x+14,y+10),str(i+1)+'  '+(n if i!=8 else '')+'  '+label,font=font,fill='#f0ce8c')
im.save(Q/'Legacy_03_04.png')
