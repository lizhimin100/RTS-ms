from studio import *
import json,struct,hashlib,re
from collections import Counter
out={}
for p in sorted(R.rglob('*.glb')):
 b.ops.wm.read_factory_settings(use_empty=True);obs=load(p);raw=p.read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);unit='单位' in p.parts;house='建筑' in p.parts;errors=[];materials={m.name for m in b.data.materials};meshes=[o for o in obs if o.type=='MESH' and not o.name.startswith('Icosphere')];bones=sum(len(a.bones) for a in b.data.armatures);acts=[a['name'] for a in g.get('animations',[])];roots=[g['nodes'][i] for i in g['scenes'][g.get('scene',0)]['nodes']];identity=all(np.allclose(o.get(k,v),v,atol=1e-5) for o in roots for k,v in dict(scale=[1]*3,rotation=[0,0,0,1],translation=[0]*3,matrix=np.eye(4).flatten()).items());images=g.get('images',[]);tex=all('bufferView' in t and g['bufferViews'][t['bufferView']]['byteLength']>0 for t in images) and all(i.size[0]>0 for i in b.data.images if i.type=='IMAGE');team={'team','team_trim'}<=materials;tris=sum(len(o.data.loop_triangles) for o in meshes)
 if not identity:errors.append('TRS')
 if not tex or re.search(r'[a-zA-Z]:[\\/]',json.dumps(g)):errors.append('resource')
 if (unit or house) and not team:errors.append('team')
 if unit and (bones!=25 or len(acts)!=12 or not all(a.islower() for a in acts)):errors.append('25/12')
 if unit and not set(acts)<={a.name for a in b.data.actions}:errors.append('lost_action')
 if not meshes or not tris:errors.append('empty')
 pts=np.array([tuple(o.matrix_world@V(v)) for o in meshes for v in o.bound_box]);lo,hi=pts.min(0),pts.max(0);w,d,h=hi-lo
 if house and (max(w,d)>5.8001 or abs(lo[2]+.2)>.001):errors.append('size')
 fill=None
 if house or unit:
  im=Image.open(p.with_name(p.stem+('_图标' if unit else '')+'.png'));al=im.getchannel('A');x,y,u,v=al.point(lambda a:255 if a>12 else 0).getbbox();fill=round(max(u-x,v-y)/im.width,3)
  if al.getextrema()!=(0,255) or house and not .82<=fill<=.88:errors.append('alpha/fill')
 out[p.as_posix()]=dict(read=True,identity=identity,embedded=tex,team=team,triangles=tris,textures=len(images),bones=bones,actions=acts,width=round(w,4),depth=round(d,4),top=round(hi[2],4),bottom=round(lo[2],4),fill=fill,errors=errors,sha256=hashlib.sha256(raw).hexdigest());print('CHECK',p.stem,tris,errors,flush=True)
(Q/'reload.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8');rows=['# 空场回读 · Blender 5.1.2','每件恢复空厂设置，导入后统计。尺寸为 Blender 世界包围盒宽/深/顶部；单位为导入首帧；TRS 指 glTF 根节点，环境不强求阵营槽。纹理检查内嵌与解码。图标阈值 alpha>12。动作朝向需结合人像与队列，面数为实测非预算批准。','文件|导入|TRS|纹理|阵营双槽|三角面|宽/深/顶部 m|骨/动作|占幅|结果','---|---|---|---|---|---|---|---|---|---']
for p,r in out.items():rows.append('|'.join(map(str,[p,'PASS',r['identity'],r['textures'] if r['embedded'] else 'FAIL',r['team'] if '/C/' not in p else '—',r['triangles'],'/'.join(str(r[k]) for k in ['width','depth','top']),str(r['bones'])+'/'+str(len(r['actions'])),r['fill'] or '—','FAIL '+','.join(r['errors']) if r['errors'] else 'PASS'])))
(Q/'GLB_RELOAD_ASSERTION_TABLE.md').write_text('\n\n'.join(rows[:2])+'\n\n'+'\n'.join(rows[2:]),'utf8');print(len(out),Counter(e for q in out.values() for e in q['errors']))
