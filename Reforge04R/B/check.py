from meshio04 import *
from PIL import Image
import hashlib
log=[]
for name,path in units.items():
 prev=Asset(path);gl=Asset(dst/path.relative_to(src));u=gl.unit
 assert all(prev.j[k]==gl.j[k] for k in ['nodes','skins','animations'])
 samples={s[k] for a in prev.j['animations'] for s in a['samplers'] for k in ('input','output')}
 assert all(np.array_equal(prev.read(i),gl.read(i)) for i in samples|{0})
 mats=[m['name'] for m in gl.j['materials']];assert set(mats)>={'team','team_trim'}
 data=json.loads((work/'measure'/(u+'.json')).read_text('utf8'));im=Image.open(data['icon']);assert im.size==(256,256) and im.mode=='RGBA' and im.getchannel('A').getextrema()==(0,255)
 def geom(asset):
  for p in asset.p:
   d={k:asset.read(idx) for k,idx in p['attributes'].items()};tri=asset.read(p['indices']).reshape(-1,3);pts=d['POSITION'];assert np.allclose(d['WEIGHTS_0'].sum(1),1) and d['JOINTS_0'].max()<len(asset.bones)
   a,b,c=pts[tri].transpose((1,0,2));n=np.cross(b-a,c-a);area=np.linalg.norm(n,axis=1)
   yield pts,d,tri,area
 g=list(geom(gl));v=np.vstack([part[0] for part in g]);v0=np.vstack([part[0] for part in geom(prev)]);labels=[]
 for image in gl.j['images']:
  view=gl.j['bufferViews'][image['bufferView']];i=view['byteOffset'];raw=gl.buf[i:i+view['byteLength']];assert Image.open(io.BytesIO(raw)).size==(512,512);labels.append(hashlib.sha256(raw).hexdigest()[:12])
 data.update(bind_BBox=np.ptp(v,0).tolist(),previous_BBox=np.ptp(v0,0).tolist(),bind_minY=float(v[:,1].min()),same_animation_accessors=len(samples),embedded_512_base_orm=labels,degenerate_triangles=sum(int((a<1e-10).sum()) for p,d,t,a in g),abnormal_normals=sum(int((abs(np.linalg.norm(d['NORMAL'],axis=1)-1)>.001).sum()) for p,d,t,a in g));log.append(data)
 print(u,len(data['animations']),data['degenerate_triangles'],data['abnormal_normals'],np.round(np.ptp(v,0)-np.ptp(v0,0),5))
(work/'B_READBACK.json').write_text(json.dumps(dict(pipeline=['portraits.py','studio.py','sheets.py','check.py'],root='.',source=src.as_posix(),note='脚本为重生入口，blend 是实际 GLB 回读快照；重跑按序覆盖 B 候选，手修请另存。Gltf 节点、蒙皮、逆绑定矩阵、动作名和全部采样与原版相同，不补空动作。未验证引擎混合和逐帧穿插。',units=log),ensure_ascii=False,indent=2),'utf8')
