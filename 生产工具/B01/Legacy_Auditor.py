import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import bpy
from mathutils import Vector,Matrix,Quaternion,Euler
import hashlib
md=['# LEGACY_BLOCKY_DISSECTION_REPORT','单位 m。几何来自 GLB 静止 POSITION，X Y Z 顺序。权重最大骨分组，头身含头盔，肩宽取两侧 shoulder 并集。厚度列为整组所有点在最窄水平投影上的卡尺读数，含附件。局部刃厚另以长刃几何块最短投影测量。','']
records=[]
for p in legacy:
 d,a=read(p);ns=d['nodes']; js=d['skins'][0]['joints'];par={j:i for i,n in enumerate(ns) for j in n.get('children',[])}
 tree={ns[j]['name']:ns[par[j]]['name'] if par.get(j) in js else None for j in js}
 g=list(geo(d,a));x,b=[np.concatenate(k) for k in list(zip(*g))[:2]]
 size=np.ptp(x,0)
 md += ['## '+p.stem, p.as_posix()+'  ', 'SHA256 '+hashlib.sha256(p.read_bytes()).hexdigest(), '',
 f'尺寸 {fmt(size)}，范围 {fmt(x.min(0))} → {fmt(x.max(0))}，{len(x)} 顶点，{sum(len(q[-1]) for q in g)} 三角面。{size[1]/np.ptp(x[b=="head",1]):.4f} 头身，肩宽 {np.ptp(x[np.char.startswith(b,"shoulder"),0]):.5f}。','',
 '|刚性块|XYZ 尺寸|水平卡尺|','|---|---|---|']
 for n in sorted(set(b)):
  y=x[b==n];r=np.linspace(0,np.pi,1801)
  md.append(f'|{n}|{fmt(np.ptp(y,0))}|{np.ptp(y[:,[0,2]]@np.array([np.cos(r),np.sin(r)]),0).min():.5f}|')
 md+=['','### 面分配与 PBR','|网格 / 图元|材质|局部三角面序号|属性|金属 / 粗糙|','|---|---|---|---|---|']
 blocks=[]
 for m in d['meshes']:
  for k,pr in enumerate(m['primitives']):
   ma=d['materials'][pr['material']];ma2=ma['pbrMetallicRoughness']
   md.append(f'|{m["name"]} / {k}|{ma["name"]}|0–{len(a(pr["indices"]))//3-1}|{", ".join(pr["attributes"])}|{ma2.get("metallicFactor",1)} / {ma2.get("roughnessFactor",1):.3f}|')
   at=pr['attributes'];y=a(at['POSITION']);bn=np.array([ns[j]['name'] for j in js])[a(at['JOINTS_0'])[:,0]]
   for part in ['weapon_R','shield']:
    group={}
    for tri in a(pr['indices']).reshape(-1,3):
     if bn[tri[0]]!=part:continue
     pts=set(tuple(z) for z in y[tri].round(5));u=set.union(pts,*[group[z] for z in pts if z in group])
     for z in u:group[z]=u
    for pts in set(map(frozenset,group.values())):
     arr=np.array(sorted(pts));axes=np.linalg.svd(arr-arr.mean(0),full_matrices=False)[2]
     dim=np.ptp(arr@axes.T,0)
     if dim[0]>.19:blocks.append(part+' '+ma['name']+' '+fmt(dim))
 md+=['','嵌入图像数 '+str(len(d.get('images',[])))+'。分槽可直接换色。主体将多种表面合用相同金属度和粗糙度，铁、皮、布反射缺少区分。','', '长于 0.19 m 的武器、盾连通块主轴跨度（PCA，第三数近似本体厚度，非统一板厚）','',*['- '+t for t in sorted(blocks)],'', '### 骨架','场景根 '+str([{k:n.get(k) for k in ['name','translation','rotation','scale','matrix'] if k in n} for n in [ns[i] for i in d['scenes'][0]['nodes']]])+'。省略项取单位变换。原始 root '+str(ns[js[list(tree).index('root')]])+'。','', 'Blender 回读 BLENDER 模式，编辑骨头尾为 Blender XYZ，roll 为弧度。GLB 没有独立尾点及 roll 字段，原始局部 TRS 见 lock.json。','|骨|父|头|尾|roll|','|---|---|---|---|---|']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(p.resolve()),bone_heuristic='BLENDER')
 arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
 for n,parent in tree.items():
  e=arm.data.edit_bones[n];md.append(f'|{n}|{parent or "—"}|{fmt(e.head)}|{fmt(e.tail)}|{e.roll:.7f}|')
 bpy.ops.object.mode_set(mode='OBJECT')
 acts={}
 md+=['','### 片段','帧率由采样时标推算。闭合取全部 TRS 首尾最大分量差，四元数同号化。','|名称|Hz|帧含末帧|首尾差|闭合 ≤1e-5|root ΔXYZ|','|---|---|---|---|---|---|']
 for ac in d['animations']:
  err=[];delta=np.zeros(3)
  for ch in ac['channels']:
   s=ac['samplers'][ch['sampler']];t=a(s['input'])[:,0];q=a(s['output']);u=q[-1]-q[0]
   if ch['target']['path']=='rotation' and q[0]@q[-1]<0:u=q[-1]+q[0]
   err.append(abs(u).max())
   if ns[ch['target']['node']]['name']=='root' and ch['target']['path']=='translation':delta=u
  t=np.unique(np.concatenate([a(s['input'])[:,0] for s in ac['samplers']]))
  h=round(1/np.median(np.diff(t)));print(ac['name'],h,len(t),t[0],t[-1])
  assert np.allclose(t*h,np.arange(len(t))+round(t[0]*h),atol=.0001)
  acts[ac['name']]=len(t)-1;md.append(f'|{ac["name"]}|{h}|{round(t[0]*h)}–{round(t[-1]*h)}|{max(err):.7f}|{max(err)<=1e-5}|{fmt(delta)}|')
 records.append(dict(tree=tree,actions=acts,rest={ns[j]['name']:ns[j] for j in js}))
 print(p.stem,len(tree),acts)
assert len(tree)==25 and len(acts)==12 and records[0]['tree']==tree and set(records[0]['actions'])==set(acts)
md+=['','两文件名称、父链和动作集合一致。新母版锁定步兵时长及命名，重新定关节位置和武器握点。']
(rec/'LEGACY_BLOCKY_DISSECTION_REPORT.md').write_text('\n'.join(md),encoding='utf8');save(rec/'lock.json',records)

