from meshio04 import *
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1080,1100),'#191614');d=ImageDraw.Draw(im);font=ImageFont.truetype('msyh.ttc',17)
for i,n in enumerate('民兵 方块人_联盟步兵 长枪兵 弓箭手 方块人_弩兵 方块人_农民 方块人_矮人火枪手 骑士 破法者 魔金傀儡'.split()):
 p=units[n].relative_to(src).with_name(n+'_图标.png');x=i//5*540;y=50+i%5*210
 if i%5==0:d.text((x+22,13),'上版                     五官回退               96 px    64 px',font=font,fill='#dec188')
 for r,size,left in [('Reforge04',166,10),('Reforge04R',166,184),('Reforge04R',96,363),('Reforge04R',64,468)]:
  a=Image.open(Path(r)/p).resize((size,size),Image.Resampling.LANCZOS);im.paste(a,(x+left,y+(166-size)//2),a)
 d.text((x+205,y+169),n.replace('方块人_',''),font=font,fill='#e4dbc4')
im.save(work/'Face_Rollback.png')
