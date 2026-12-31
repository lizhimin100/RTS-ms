import bpy as b,json,re,numpy as np
from PIL import Image
from pathlib import Path as P
R=P('Reforge05');L=P('PropLibrary');Q=R/'QA';rows=[]
for p in sorted([*R.rglob('*.glb'),*L.rglob('*.glb')]):
 raw=p.read_bytes();head=raw[20:20+int.from_bytes(raw[12:16],'little')];j=json.loads(head);b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=str(p.resolve()));obs=list(b.context.scene.objects);meshes=[o for o in obs if o.type=='MESH' and not o.name.startswith('Icosphere')];ar=np.array([(u.co.x,u.co.z,-u.co.y) for o in meshes for u in o.data.vertices]);tri=sum(len(f.vertices)-2 for o in meshes for f in o.data.polygons);unit='单位' in p.parts;ally='联盟' in p.parts;geo='Scenes' in p.parts;nodes={n['name']:n for n in j['nodes']};mats={m['name'] for m in j['materials']};an=[a['name'] for a in j.get('animations',[])];tests={'root':all(np.allclose(o.matrix_world,np.eye(4),atol=1e-5) for o in obs if not o.parent or o.type=='MESH'),'embedded':all('bufferView' in t for t in j.get('images',[])) and all(im.size[0]>0 for im in b.data.images if im.type=='IMAGE') and not re.search(rb'[a-zA-Z]:[\\/]',head),'finite':bool(np.isfinite(ar).all())}
 if geo:tests['budget']=tri<=25000
 else:
  f=p.with_suffix('.png');tests['png']=False
  if f.exists():
   im=Image.open(f);tests['png']=im.mode=='RGBA' and im.getextrema()[3]==(0,255)
 if ally:tests['team']={'team','team_trim'}<=mats
 if unit:
  tests['rig']=set(an)=={'idle','attack','hurt','death'} and 'Root' in nodes and bool(j.get('skins')) and any(o.type=='ARMATURE' for o in obs);tests['path']=p.stem==p.parent.name and p.with_name(p.stem+'_图标.png').exists()
  if '塔' in p.stem:tests['forward']=nodes.get('Muzzle',{}).get('translation',[0,0,0])[2]<0
  else:
   obs0=meshes[0];attr=obs0.data.color_attributes.active_color;front=[v.co.y for v in obs0.data.vertices if abs(v.co.x)<.13 and .13<v.co.z<.23];tests['forward']=bool(front and max(front)>.12 and 'gel' in nodes)
 if p.stem.startswith(('Oak','Fir')):tests['two_sided']=all(m.get('doubleSided') for m in j['materials'])
 row=dict(path=p.as_posix(),bbox_m=np.ptp(ar,axis=0).round(5).tolist(),triangles=tri,materials=sorted(mats),animations=an,tests=tests,passed=all(tests.values()));rows.append(row)
(Q/'reload05.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8');(Q/'GLB_RELOAD_ASSERTION_TABLE.md').write_text('# Reforge 05 | Blender 5.1.2\n\n逐件空场回读。静态网格 XYZ，根/网格单位变换，非骨骼局部变换；塔用 Muzzle 局部 -Z，胶团以前侧几何抽查并结合正面图核对。非 Godot 实测。\n\nGLB | XYZ m | tris | result | failed\n---|---|---|---|---\n'+'\n'.join(f"{r['path']} | {r['bbox_m']} | {r['triangles']} | "+('PASS' if r['passed'] else 'FAIL')+' | '+','.join(k for k,v in r['tests'].items() if not v) for r in rows),encoding='utf8');print(len(rows),[r['path'] for r in rows if not r['passed']]);print([(r['path'],r['bbox_m']) for r in rows if r['animations']])
