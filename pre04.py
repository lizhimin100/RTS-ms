from pathlib import Path as P
import struct,json,hashlib
import numpy as np
from PIL import Image
from itertools import product
import bpy
from mathutils import Matrix,Quaternion,Vector
lines=['# ART REFORGE 04 · 2026-12-30 只读盘点','旧库 ../测试一/assets 与 _仓库/blender-moxing 同名交付优先于历史星级、手游和建造态。当前单位以 units_reforge_04 为准。非军用酒馆内部单列。','建筑：../测试一/工具与脚本/studio/wi_art04_icon.py 正交 +Y 向 +X 34°，俯28°，无透视 FOV，旧 span×1.085，新目标85%。单位：units_reforge_04/scripts/render_unit_icons.py 85mm/36mm，水平23.91°，俯1°，民兵长枪+35°，其余−35°，头高70.8%宽≤86%，顶3.6%。','生产源/B01/BlockyHuman_Master.blend；单位按头部骨组复用，贴图短哈希相同即共用；逐件统计实际骨数动作，不强行改异形骨架。环境不复用整块 Field，F00A 仅桥，无独立围栏。','尺寸为 POSITION 包围盒经节点变换并集，静态绑定姿态，原点列为根平移。','路径|XYZ m|根|材质槽|PNG|骨/动作|图片哈希|网格','---|---|---|---|---|---|---|---']
def audit(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);pts=[];roots=g['scenes'][g.get('scene',0)]['nodes'];nodes=g['nodes'];ms=g['meshes']
 def walk(i,M):
  o=nodes[i];x,y,z,w=o.get('rotation',[0,0,0,1]);M=M@(Matrix(np.array(o['matrix']).reshape(4,4).T) if 'matrix' in o else Matrix.LocRotScale(Vector(o.get('translation',[0]*3)),Quaternion((w,x,y,z)),Vector(o.get('scale',[1]*3))))
  if 'mesh' in o:
   for a in ms[o['mesh']]['primitives']:
    t=g['accessors'][a['attributes']['POSITION']];pts.extend(tuple(M@Vector(v)) for v in product(*zip(t['min'],t['max'])))
  for j in o.get('children',[]):walk(j,M)
 for i in roots:walk(i,Matrix.Identity(4))
 imgs=[]
 for im in g.get('images',[]):
  if 'bufferView' in im:
   v=g['bufferViews'][im['bufferView']];s=28+n+v.get('byteOffset',0);imgs.append(hashlib.sha256(b[s:s+v['byteLength']]).hexdigest()[:10])
  else:imgs.append(im.get('uri','?')[:40])
 png=next(p.parent.glob(p.stem+'*.png'),None);r=[p.as_posix(),np.ptp(pts,0).round(4),str({tuple(nodes[i].get('translation',[0]*3)) for i in roots}),','.join(m.get('name','?') for m in g.get('materials',[])),(png.name,Image.open(png).size) if png else '-',([len(t['joints']) for t in g.get('skins',[])],len(g.get('animations',[]))),imgs,[m.get('name','?') for m in ms][:6]];lines.append('|'.join(str(i).replace('|','/') for i in r))
 if 'units_reforge_04' in str(p):print(p.stem,r[5],imgs)
for d in ['../测试一/assets/建筑/联盟','../测试一/assets/单位/联盟','../测试一/玩家/联盟','delivery/war_island_rise/units_reforge_04/单位/联盟','候选交付/R01A','候选交付/F00C','候选交付/G01A','候选交付/F00A']:
 for p in P(d).rglob('*.glb'):
  if '_历史版本' not in str(p):audit(p)
P('PREFLIGHT_REFORGE_04_AUDIT.md').write_text('\n\n'.join(lines[:5])+'\n\n'+'\n'.join(lines[5:]),encoding='utf8')
