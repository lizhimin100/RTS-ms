from pathlib import Path
import json,struct,os
import numpy as np
D=Path(__file__).resolve().parents[1]
os.chdir(D)
legacy=Path('../../../../美术资源/美术资产')
ids=dict(zip('联盟步兵 民兵 弩兵 长枪兵 弓箭手 农民 剑士 破法者 矮人火枪手 骑士 魔金傀儡 黑铁战士 豺狼人战士 豺狼人斥候 豺狼人酋长 豺狼人哨兵 豺狼人掠夺者 豺狼人萨满 史莱姆老大'.split(),'infantry militia crossbowman spearman archer farmer swordsman spellbreaker musketeer knight golem blackiron gnoll gnoll_scout gnoll_chief gnoll_sentinel gnoll_raider gnoll_shaman slime_boss'.split()))
for i,s in enumerate(['small','medium','large']):
 for j,t in enumerate(['water','leaf','rock']):
  ids['小中大'[i]+'型史莱姆_'+['水','树叶','岩石'][j]]='slime' if i==j==0 else 'slime_'+s+'_'+t
def read(p):
 b=p.read_bytes();return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
def sole(p):
 b=p.read_bytes();d=read(p);xyz=[]
 base=28+struct.unpack_from('<I',b,12)[0]
 for m in d['meshes']:
  for prim in m['primitives']:
   acc=d['accessors'][prim['attributes']['POSITION']]
   assert acc['componentType']==5126 and acc['type']=='VEC3'
   buf=d['bufferViews'][acc['bufferView']]
   xyz.append(np.ndarray((acc['count'],3),'<f',b,base+buf.get('byteOffset',0)+acc.get('byteOffset',0),strides=(buf.get('byteStride',12),4)))
 vs=np.concatenate(xyz);g=vs[:,1].min()
 return np.ptp(vs[vs[:,1]<g+.001],axis=0)[[0,2]].astype(float).round(5).tolist()
def data(p):
 d=read(p);pr=[a for m in d['meshes'] for a in m['primitives']]
 acc=d['accessors'];pts=[acc[a['attributes']['POSITION']] for a in pr]
 lo=np.min([x['min'] for x in pts],0);hi=np.max([x['max'] for x in pts],0)
 return dict(path=p.as_posix(),bbox=(hi-lo).round(5).tolist(),tri=sum(acc[x['indices']]['count']//3 for x in pr),bones=sum(len(k['joints']) for k in d.get('skins',[])),actions=[k['name'] for k in d.get('animations',[])],slots=[m['name'] for m in d['materials']])
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def report(units,inventory):
 lines=['# 旧库清点与缺陷诊断','旧美术库只读。按玩家、敌人、单位三个目录的完整角色取并集。优先玩家和敌人版本，旧同名角色合并动作，LOD、身体拆件和单独道具不另计兵种。旧库无游戏运行时注册表，剑士即使没有动画也纳入。尺寸是默认 POSITION 的 XYZ 包围盒，米。路径相对交付目录。旧姿势抽样见 [第 1 组](audit/legacy_0.jpg)、[第 2 组](audit/legacy_7.jpg)、[第 3 组](audit/legacy_14.jpg)、[第 4 组](audit/legacy_21.jpg)。新旧尺寸与逐项目检见 [交付清单](MANIFEST.md)。','']
 defects=json.loads(Path('audit/observations.json').read_text('utf8')) if Path('audit/observations.json').exists() else {}
 for w in (1,2,3):
  lines+=['## Wave '+str(w),'']
  for u,v in units.items():
   if v['wave']!=w:continue
   lines+=['### '+u+' · '+v['category'],'','- '+v['path'],'- '+str(v['bbox'])+' · '+str(v['tri'])+' tris · '+str(v['bones'])+' bones','- 原动作 '+(', '.join(v['actions']) or '无')+'。合并后需覆盖 '+', '.join(v['required']),'- 材质 '+', '.join(v['slots']),'- '+defects.get(u,'待目检'),'- [新版压力图](qa_renders/'+u+'/IMG_C.png) · [回读数据](audit/'+u+'.json)','']
 lines+=['## 全部文件（含重复版本与附件）','','|角色或用途|文件|XYZ|面|骨|动作|材质|','|---|---|---|---|---|---|---|']
 for v in inventory:lines+=['|'.join(['',v['id'],v['path'],str(v['bbox']),str(v['tri']),str(v['bones']),', '.join(v['actions']),', '.join(v['slots']),''])]
 Path('ROSTER_AUDIT_AND_DEFECT_LOG.md').write_text('\n'.join(lines),'utf8')
if __name__=='__main__':
 Path('audit').mkdir(exist_ok=True)
 inventory=[];units={}
 for root in ('玩家','敌人','单位'):
  for p in sorted((legacy/root).rglob('*')):
   if p.suffix.lower() not in ('.tscn','.scn','.gltf','.glb'):continue
   assert p.suffix=='.glb',p
   label=p.stem.removeprefix('方块人_');v=data(p);u=ids.get(label)
   v['id']=u or ('LOD' if '低模' in label or '手游' in label else '拆件')
   if not u:assert '_' in label or '武器' in p.parts,p
   inventory.append(v)
   if not u:continue
   w=2 if u=='knight' else 3 if u.startswith(('gnoll','slime')) or u in ['blackiron','golem','musketeer'] else 1
   row=units.setdefault(u,dict(**v,wave=w,category=['HUMAN_FOOT','CAVALRY','NON_HUMAN'][w-1] if u!='blackiron' else 'HUMAN_FOOT',required=[],side='enemies' if root=='敌人' else 'alliance'))
   for a in v['actions']+['idle','walk','attack','hurt','death']:
    if a not in row['required']:row['required'].append(a)
 units['knight']['required']+=['guard_raise','guard_idle','guard_lower']
 units={u:units[u] for u in ids.values()}
 for v in units.values():v['contact_xz']=sole(Path(v['path']))
 print(len(inventory),len(units));save('audit/roster.json',units);save('audit/files.json',inventory);report(units,inventory)
