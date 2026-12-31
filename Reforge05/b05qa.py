from b05 import *
from PIL import Image,ImageDraw,ImageFont
legacy=P('../测试一/assets/建筑/联盟/兵营/_历史版本/兵营_手游_近.glb')
def validate(n):
 p=target(n);data=p.read_bytes();l=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+l]);assert len(doc['meshes'])==1 and 'images' not in doc
 def raw(i):
  a=doc['accessors'][i];u=doc['bufferViews'][a['bufferView']];width={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];return np.frombuffer(data,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],count=width*a['count'],offset=l+28+u.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
 tower=n in names[2:];vs=[];tri=0;bad=0;materials={m['name']:m for m in doc['materials']}
 for k,c in [('team','t'),('team_trim','g')]:assert np.allclose(materials[k]['pbrMetallicRoughness']['baseColorFactor'],linear(c))
 for g in doc['meshes'][0]['primitives']:
  d=g['attributes'];v=raw(d['POSITION']);vs.append(v);ix=raw(g['indices']).reshape(-1,3);tri+=len(ix);pts=v[ix];bad+=int((np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)<1e-10).sum());assert np.allclose(np.linalg.norm(raw(d['NORMAL']),axis=1),1,rtol=.0005) and 'COLOR_0' in d
  if tower:assert np.allclose(raw(d['WEIGHTS_0']).sum(axis=1),1)
 v=np.vstack(vs);assert abs(v[:,1].min()+.2)<.0001 and np.isfinite(v).all();assert not bad,bad
 r=dict(name=n,triangles=tri,materials=list(materials),bbox=[v.min(0).tolist(),v.max(0).tolist()],span=np.ptp(v,axis=0).tolist(),degenerate=bad,front='-Z' if tower else '+Z',meshes=1,skins=len(doc.get('skins',[])),textures=0)
 if tower:
  nodes=doc['nodes'];bones=[nodes[j]['name'] for j in doc['skins'][0]['joints']];assert set(['Root','Muzzle','Tier_3_Crown_Socket'])<=set(bones);r['joints']=bones;r['motion']={}
  for a in doc['animations']:
   t=max(float(raw(u['input']).max()) for u in a['samplers']);assert any(np.ptp(raw(u['output']),axis=0).max()>.01 for u in a['samplers']);r['motion'][a['name']]=round(t,3)
  assert r['motion']==dict(attack=.8,idle=2.,hurt=.4,death=1.2);r.update(attack_frame_zero_based=9,socket_m=4.34,fps=30)
 return r

def scene(p):
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.fps=30;b.ops.import_scene.gltf(filepath=str(p.resolve()));s.frame_set(0);obs=list(s.objects);assert any(o.type=='MESH' for o in obs)
 if p==legacy:
  vv=np.array([tuple(o.matrix_world@v.co) for o in obs if o.type=='MESH' for v in o.data.vertices]);center=(vv.max(0)+vv.min(0))/2;center[2]=0
  for o in obs:
   if not o.parent:o.matrix_world=M.Rotation(pi,4,'Z')@M.Scale(.386,4)@M.Translation(-V(center))@o.matrix_world
 if p.stem in names[2:]:
  rig=next(o for o in obs if o.type=='ARMATURE');assert 'Muzzle' in rig.data.bones and len(b.data.actions)==4
  assert (rig.matrix_world@rig.pose.bones['Muzzle'].head).y>2.15
  for a in b.data.actions:
   rig.animation_data.action=a;s.frame_set(9 if a.name!='death' else 36);assert np.isfinite(np.array(rig.pose.bones['Muzzle'].matrix)).all()
  rig.animation_data.action=b.data.actions['idle'];s.frame_set(0);rig.matrix_world=M.Rotation(pi,4,'Z')@rig.matrix_world
 b.context.view_layer.update();s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.max_bounces=3;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=5;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.world=b.data.worlds.new('Sky');s.world.color=(.56,.7,.96);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.52
 for v,p,c in [((-4,-5,8),3.8,(1,.865,.74)),((5,1,6),1.78,(.82,.91,1))]:
  b.ops.object.light_add(type='SUN');o=b.context.object;o.rotation_euler=V(v).to_track_quat('Z','Y').to_euler();o.data.energy=p;o.data.color=c;o.data.angle=.158
 b.ops.object.camera_add();s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.clip_end=500;return s

def shot(s,p,icon):
 a,e=map(radians,[27,29 if icon else 45]);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));q=v.to_track_quat('Z','Y');cam=s.camera;cam.rotation_euler=q.to_euler();pts=np.array([tuple(q.inverted()@(o.matrix_world@u.co)) for o in s.objects if o.type=='MESH' for u in o.data.vertices]);span=max(np.ptp(pts[:,:2],0))/.88;t=q@V((pts.min(0)+pts.max(0))/2)
 if not icon:
  span=10.75;t=V((0,0,2.321));b.ops.mesh.primitive_cube_add(location=(0,0,-.05),scale=(3.5,3.5,.05));o=b.context.object;ma=b.data.materials.new('Reference_7m');ma.diffuse_color=(.194,.238,.135,1);o.data.materials.append(ma)
 res=384 if icon else 596;cam.data.ortho_scale=span;cam.location=t+v*120;s.render.resolution_x=s.render.resolution_y=res;s.render.resolution_percentage=100;s.render.filepath=str(p.resolve());b.ops.render.render(write_still=True)
 if icon:
  im=Image.open(p).convert('RGBA').resize((256,256),Image.Resampling.LANCZOS);assert im.getextrema()[3]==(0,255);im.save(p)
  if p.stem in names[2:]:im.save(p.with_name(p.stem+'_图标.png'))

def render(n):
 p=target(n) if n!='ART03' else legacy;s=scene(p)
 if p!=legacy:shot(s,p.with_suffix('.png'),True)
 shot(s,S/(n+'_45.png'),False)
def sheet():
 im=Image.new('RGB',(1800,1728),'#16120F');dr=ImageDraw.Draw(im);gold='#e2bd72';ivory='#eedeca';muted='#baa789'
 def text(x,y,a,size=24,col=ivory):dr.text((x,y),a,fill=col,font=ImageFont.truetype('msyh.ttc',size))
 def layer(p,x,y,w):
  u=Image.open(p).convert('RGBA').resize((w,w),Image.Resampling.LANCZOS);im.paste(u,(x,y),u)
 text(53,27,'02    /    联盟建筑与固守塔',36,gold);text(1085,41,'GLB 回读    ·    Blender  正交 45°    /    单格边长 7 m',23)
 for i,n in enumerate(['ART03']+names):
  x=6+598*(i%3) if i<3 else 328+(i-3)*585;y=77 if i<3 else 658;layer(S/(n+'_45.png'),x,y,586);text(x+29,y+3 if i<3 else y-22,['ART03  同框兵营   ×0.386','05   兵营','05   城镇大厅','05   哨塔    /    开放哨台','05   箭塔    /    重装箭楼'][i],24,gold)
 text(60,889,'共用石基与塔身',25);text(60,932,'换冠接口  +4.34 m',22,muted);text(1503,889,'单位朝向  −Z',25);text(1503,932,'30 fps   /   4 动作',22,muted)
 dr.line((53,1257,1747,1257),fill='#63533e',width=2);text(56,1277,'透明图标   /   原尺寸 256 px   +   64 px',24,gold)
 for j,n in enumerate(names):
  x=58+436*j;p=target(n).with_suffix('.png');layer(p,x,1330,256);layer(p,x+279,1509,64);text(x+71,1601,n,23)
 text(54,1674,'旧件按含院深度归一展示，未修改历史源。其余均为 1:1，底板仅作尺度参照。',20,muted);im.save(Q/'AUDIT_02_REWORKED_BUILDINGS_AND_TOWER_LINEUP.png')
if __name__=='__main__':
 items=sys.argv[1:] or names+['ART03','sheet'];report=[validate(n) for n in names];print(report,flush=True)
 for n in items:
  if n=='sheet':sheet()
  elif n!='check':render(n)
 (S/'readback.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
