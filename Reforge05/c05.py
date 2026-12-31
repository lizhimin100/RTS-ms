"""Run .forge/Scripts/python -Xutf8 -B Reforge05/c05.py from workspace. +Y studio front = -Z game front."""
from pathlib import Path
import json,struct,math,random,sys
from math import pi,sin,cos,radians as rad
import numpy as np
D=Path('Reforge05'); base=Path('delivery/war_island_rise/units_reforge_04/单位'); names=['野蛮石塔','黑铁之塔']+['微型史莱姆_'+s for s in ('岩石','树叶','水')]
def path(i):
 n=names[i]; return D/'单位'/(['豺狼人','黑铁','史莱姆'][min(i,2)])/n/(n+'.glb')
def parent(i):
 n=names[i].replace('微型','小型'); return base/'史莱姆'/n/(n+'.glb')
def load(p):
 b=p.read_bytes(); l=struct.unpack_from('<I',b,12)[0]; doc=json.loads(b[20:20+l]); assert len(b)==struct.unpack_from('<I',b,8)[0]
 def get(i):
  a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; return np.frombuffer(b,offset=28+l+v.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],count=k*a['count']).reshape(-1,k)
 return doc,get
def gl(p):return p[0],p[2],-p[1]
def rgb(h):return [*((np.array(list(bytes.fromhex(h)))/255+.055)/1.055)**2.4,1.]
def mat(n,m,r,hex='FFFFFF',a=1,e=None):
 x={'name':n,'pbrMetallicRoughness':{'metallicFactor':m,'roughnessFactor':r,'baseColorFactor':rgb(hex)[:3]+[a]}}
 if a<1:x.update(alphaMode='BLEND',doubleSided=False)
 if e:x.update(emissiveFactor=rgb(e)[:3])
 return x
class Rig:
 def __init__(self,n):
  self.bones=[];self.n=n;self.ms=[];self.groups={};self.parts={};self.bone('Root');self.anim=[];self.place((0,0,0))
 def bone(self,name,p=(0,0,0),parent='Root'):
  self.bones.append((name,np.array(gl(p),float),parent));self.b=len(self.bones)-1
 def use(self,n):self.b=[x[0] for x in self.bones].index(n)
 def place(self,p=(0,0,0),a=0):self.o=np.array(p);self.a=rad(a)
 def xf(self,p):
  x,y,z=p;a=self.a;return self.o+(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a),z)
 def face(self,q,c):
  if type(c)==str:c=(0,c)
  m,h=c;v,n,j,col,idx=self.groups.setdefault(m,([],[],[],[],[]));p=np.array([gl(self.xf(a)) for a in q]);norm=np.cross(p[1]-p[0],p[2]-p[0]);length=np.linalg.norm(norm);assert length>1e-10
  l=len(v);v.extend(p);n.extend([norm/length]*len(q));j.extend([[self.b,0,0,0]]*len(q));col.extend([rgb(h)]*len(q));idx.extend([[l,l+i,l+i+1] for i in range(1,len(q)-1)])
 def loft(self,rings,c):
  if not isinstance(c,list):c=[c]*(len(rings)+1)
  self.face(rings[0][::-1],c[0]);self.face(rings[-1],c[-1]);N=len(rings[0])
  for k,(a,b) in enumerate(zip(rings,rings[1:])):
   for i in range(N):self.face([a[i-1],a[i],b[i],b[i-1]],c[k+1])
 def lathe(self,x,y,levels,c,N=8,phase=.5):
  rows=[]
  for z,r,*opt in levels:
   dx,dy,ry=opt or (0,0,r);rows.append([(x+dx+r*cos(t),y+dy+ry*sin(t),z) for t in (2*pi*(i+phase)/N for i in range(N))])
  self.loft(rows,c)
 def block(self,p,size,c,b=0,taper=1,tilt=0):
  x,y,z=p;w,d,h=np.array(size)*.5; rows=[]; b=min(b,w*.92,d*.92)
  for s in [-1,1]:
   a=w*(taper if s>0 else 1);r=d*(taper if s>0 else 1);u=min(b,a*.8,r*.8)
   pts=[(-a,-r),(a,-r),(a,r),(-a,r)] if not b else [(-a,-r+u),(-a+u,-r),(a-u,-r),(a,-r+u),(a,r-u),(a-u,r),(-a+u,r),(-a,r-u)]
   rows.append([(x+i,y+j,z+s*h+tilt*i) for i,j in pts])
  self.loft(rows,c)
 def rod(self,p,q,r,c,N=6,taper=1,phase=.5):
  p,q=np.array(p),np.array(q);z=q-p;z=z/np.linalg.norm(z);x=np.cross((0,0,1) if abs(z[2])<.93 else (0,1,0),z); x/=np.linalg.norm(x);y=np.cross(z,x);R=[r*(x*cos(t)+y*sin(t)) for t in (2*pi*(i+phase)/N for i in range(N))];self.loft([[p+i for i in R],[q+i*taper for i in R]],c)
 def action(self,name,key):self.anim.append((name,key))
 def write(self,out):
  nodes=[{'name':'DEFORM_RIG','children':[1,len(self.bones)+1]}];ib=[];bind={};bm={b[0]:i+1 for i,b in enumerate(self.bones)}
  for i,(name,p,parent) in enumerate(self.bones):
   t=p.copy()
   if i:t-=self.bones[bm[parent]-1][1];nodes[bm[parent]].setdefault('children',[]).append(i+1)
   nodes.append({'name':name,'translation':list(t)});bind[name]=t;M=np.eye(4);M[3,:3]=-p;ib.append(M.flatten())
  nodes.append({'name':self.n,'mesh':0,'skin':0});data=bytearray();views=[];acc=[];pr=[];an=[]
  def store(arr,dtype=5126,mm=False):
   a=np.array(arr,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[dtype]);assert np.isfinite(a).all();a=a.reshape(len(a),-1);b=a.tobytes();views.append({'buffer':0,'byteOffset':len(data),'byteLength':len(b)});data.extend(b);data.extend(b'\0'*(-len(data)%4));o={'bufferView':len(acc),'componentType':dtype,'count':len(a),'type':{1:'SCALAR',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]]}
   if mm:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
   acc.append(o);return len(acc)-1
  inverse=store(ib)
  for material,(p,n,j,c,idx) in sorted(self.groups.items(),key=lambda item:self.ms[item[0]].get('alphaMode')=='BLEND'):
   assert len(p)<65535;pr.append(dict(attributes=dict(POSITION=store(p,mm=True),NORMAL=store(n),JOINTS_0=store(j,5121),WEIGHTS_0=store([[1.,0,0,0]]*len(p)),COLOR_0=store(c)),indices=store(np.array(idx).flatten(),5123,True),material=material))
  for nm,keys in self.anim:
   ch=[];sam=[]
   for bone,rows in keys.items():
    time=store([r[0]/30 for r in rows],mm=True)
    for k,kind in enumerate(['translation','rotation','scale']):
     vals=[]
     for f,move,angle,scale in rows:
      a=rad(angle[1])/2;q=[0.,0.,0.,cos(a)];q[angle[0]]=sin(a);vals.append([bind[bone]+np.array(gl(move)),q,[scale[0],scale[2],scale[1]]][k])
     if np.ptp(vals,axis=0).max()<1e-6:continue
     ch.append({'sampler':len(sam),'target':dict(node=bm[bone],path=kind)});sam.append({'input':time,'output':store(vals),'interpolation':'LINEAR'})
   an.append(dict(name=nm,channels=ch,samplers=sam))
  doc=dict(asset=dict(version='2.0',generator='Reforge05 - Bastion'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=[dict(name=self.n,primitives=pr)],materials=self.ms,skins=[dict(name='Skin',joints=list(bm.values()),skeleton=1,inverseBindMatrices=inverse)],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc,animations=an)
  text=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();text+=b' '*(-len(text)%4);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(text)+len(data),len(text),0x4e4f534a)+text+struct.pack('<II',len(data),0x004e4942)+data)
def pose(f,y=0,z=0,a=0,b=1,h=1,axis=0,x=0):return f,(x,y,z),(axis,a),(b,b,h)
def slime(i):
 doc,get=load(parent(i));r=Rig(names[i]);r.ms=doc['materials'];r.bone('gel')
 for node in doc['nodes'][3:5]:
  x,y,z=np.array(node['translation'])*.5;r.bone(node['name'],(x,-z,y),'gel')
 for pr in doc['meshes'][0]['primitives']:
  m=pr['material'];matname=r.ms[m]['name'];p,n,j,c=(get(pr['attributes'][k]).copy() for k in ('POSITION','NORMAL','JOINTS_0','COLOR_0'));p[:,1]=np.maximum(p[:,1],0)
  if matname=='Matte':
   eye=(p[:,2]<-.26)&((c[:,0]>.6)|(c[:,1]<.012)|(c[:,1]>.8))
   # Identify entire eye islands, never split a face.
   for tri in get(pr['indices']).reshape(-1,3):
    if eye[tri].any():eye[tri]=True
   p[eye,0]=np.sign(p[eye,0])*.154+1.32*(p[eye,0]-np.sign(p[eye,0])*.154);p[eye,1]=.382+(p[eye,1]-.366)*1.19;p[eye,2]-=.021
   c[(c[:,0]>.97)&(c[:,1]>.77),:3]=1.; c[(j[:,0]==2),:3]=rgb(['FFB044','E1FF79','9CFFFF'][i-2])[:3]
   r.ms[m]['pbrMetallicRoughness']['roughnessFactor']=.59
  if matname=='主体_透明':
   v=r.ms[m]['pbrMetallicRoughness'];v.update(roughnessFactor=.17,metallicFactor=.08,baseColorFactor=[1,1,1,.54]);c[p[:,1]>.55,:3]=c[p[:,1]>.55,:3]*.8+.2
  r.groups[m]=((p*.5).tolist(),n.tolist(),j.tolist(),c.tolist(),get(pr['indices']).reshape(-1,3).tolist())
 r.use('gel');r.ms.append(mat('Lustre',.1,.19,e='6A6A68'));glint=(len(r.ms)-1,'FEFFF6')
 # Faceted studio glints set into the outer meniscus. Distinct silhouettes for the fire, sprout and droplet.
 for side in [-1,1]:
  for k in range(2):
   x=side*(.126+.014*k);y=.109-.008*k;h=.273-.023*k;u=.012-.005*k
   r.lathe(x,y,[(h-u*1.4,u*.18),(h,u),(h+u*1.25,u*.19)],glint,5)
 r.use('crest');color=['FFAA3F','D9FE62','97FFFF'][i-2]
 if i==3:
  for s in [-1,1]:r.lathe(0,-.044,[(.334,.006),(.368,.03,s*.041,0,.017),(.39,.003,s*.069,-.006,.002)],[color,'438941','9DDB36',color],5)
 elif i==2:
  for s in [-1,1]:r.lathe(0,-.035,[(.328,.013),(.35,.025,s*.036,0,.019),(.375,.011,s*.045,0,.01)],['623E46','634054','CC7951',color],5)
 else:r.lathe(.009,-.044,[(.344,.011),(.373,.027),(.404,.003,.013,-.01,.004)],['3298BF','448CFF',color,'FFFFFF'],7)
 f=[.83,1.,1.13][i-2]
 for nm,keys in {'idle':[(0,0,0,0),(11,0,0,-.077),(23,0,0,.08),(34,0,0,-.052),(48,0,0,.036),(60,0,0,0)],'attack':[(0,0,0,0),(6,-.03,0,-.28),(9,.072,.064,.29),(12,.12,.031,.085),(15,.06,0,-.23),(20,0,0,.063),(24,0,0,0)],'hurt':[(0,0,0,0),(3,-.049,0,-.22),(6,-.024,.02,.15),(10,0,0,-.08),(12,0,0,0)],'death':[(0,0,0,0),(4,0,0,-.21),(9,0,.098,.32),(14,0,0,-.57),(20,0,0,-.41),(27,0,0,-.82),(36,0,0,-.966)]}.items():
  g=[];c=[];w=[]
  for frame,y,z,k in keys:
   if nm!='death':k*=f
   g.append(pose(frame,y*f,z,0,1-.52*k,1+k));c.append(pose(frame,z=-.052*k,a=k*31,axis=1));w.append(pose(frame,y=k*.038,z=-k*.015,a=38*k,b=1+.2*k,h=1-.35*k))
  r.action(nm,{'gel':g,'core':c,'crest':w})
 return r
