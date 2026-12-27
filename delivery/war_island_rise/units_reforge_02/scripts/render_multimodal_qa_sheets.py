from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage as st
from stage import *
from forms import lin
def dye(mes,red):
 for m,M in mes:
  for j,ma in enumerate(list(m.materials)):
   key=ma.name.split('.')[0]
   if key in ('team','team_trim'):
    ma=ma.copy();m.materials[j]=ma
    sock=ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
    for link in list(sock.links):ma.node_tree.links.remove(link)
    sock.default_value=lin((['305DA5','D9B55C'],['BB342C','16120F'])[int(red)][int(key=='team_trim')])
def load(u):return bring('glb/'+roster[u]['side']+'/'+u+'.glb')
def proof(u):
 reset();r=load(u);p=Path('qa_renders')/u;p.mkdir(parents=True,exist_ok=True);Path('png').mkdir(exist_ok=True)
 acts={a.name:round(a.frame_range[1]) for a in sorted(r[2],key=lambda a:a.name)};print(u,acts,flush=True)
 pose(r,'idle',0);mes=snap(r);obs=[]
 for i,yaw in enumerate([0,90,180,31]):obs+=stage(mes,i,0,yaw,9 if i<3 else 20,fit=.82,shift=(0,-.015))
 im=render(4,1,496,7);board(im,4,1,[u+'   /   -Z','SIDE','BACK','3/4    20 deg'],496).save(p/'IMG_A.png')
 remove(obs);obs=stage(snap(r),0,0,30,22,fit=.89);render(1,1,1024,8,'png/'+u+'.png');remove(obs)
 if 'fast' not in args:
  obs=[];labels=[];allimgs=[]
  for j,(a,N) in enumerate(acts.items()):
   for i in range(6):
    f=round(N*[0,.24,.40,.5,.7,1][i]);pose(r,a,f);m=snap(r)
    for k,angle in enumerate([34,90]):
     obs+=stage(m,i+k*6,j%6,angle,12,fit=.79,shift=(0,-.044))
   labels+=[(a if i%6==0 else 'f ')+str(round(N*[0,.24,.40,.5,.7,1][i%6])) for i in range(12)]
   if j%6==5 or j==len(acts)-1:
    nr=j%6+1;allimgs.append(board(render(12,nr,168,3),12,nr,labels,168));remove(obs);obs=[];labels=[]
  sheet=Image.new('RGB',(2016,168*len(acts)))
  for j,im in enumerate(allimgs):sheet.paste(im,(0,j*1008))
  sheet.save(p/'IMG_B.png')
 obs=[];labels=[]
 for i,(a,t,ang) in enumerate([('attack',.29,14),('attack',.5,58),('attack',.5,-29),('attack',.66,87),('guard_idle' if 'guard_idle' in acts else 'reload' if 'reload' in acts else 'walk',.25,-35),('walk',.67,70),('hurt',.36,15),('death',1,45)]):
  f=round(t*acts[a]);pose(r,a,f);obs+=stage(snap(r),i%4,i//4,ang,24 if i!=7 else 45,fit=.88,shift=(0,-.029));labels.append(a+'   /   '+str(f))
 board(render(4,2,360,5),4,2,labels,360).save(p/'IMG_C.png');remove(obs)
 pilot=load('infantry')
 for k in range(2):
  for j,q in enumerate([pilot,r,r]):
   pose(q,'idle',0);m=snap(q);dye(m,k)
   scale=.78/max(1.8,roster[u]['bbox'][1],roster[u]['bbox'][0]*1.36);stage(m,j,k,(-1 if k else 1)*(25 if j!=2 else 60),45,scale=scale,center=(0,0,(1.755 if j==0 else roster[u]['bbox'][1])*.48))
 im=render(3,2,296,5);bg=Image.new('RGB',im.size,'#77784a');bg.paste(im,mask=im.getchannel('A'));bg.save(p/'IMG_D.png')
for u in roster:
 if u in args or 'all' in args or ('allbuilt' in args and Path('glb',roster[u]['side'],u+'.glb').exists()):proof(u)
