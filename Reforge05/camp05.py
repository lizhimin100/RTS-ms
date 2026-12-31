import sys,json
sys.path.insert(0,'Reforge04')
from proofs import *
base=P('Reforge05');q=base/'QA';s=clear();load(P('Reforge04/C/Planning_Camp/Planning_Camp.glb'));rows=[]
for j,names in enumerate([['靶场','城镇大厅','兵营','哨塔','箭塔'],['农场','民兵营','骑士营','礼拜堂']]):
 for i,n in enumerate(names):
  x=(i-(len(names)-1)/2)*8.3;y=(.5-j)*8.3;grid(x,y);p=next(base.rglob(n+'.glb')) if n in ['箭塔','兵营','城镇大厅'] else A/n/(n+'.glb');obs=load(p);a=0 if n in ['兵营','城镇大厅'] else pi;move(obs,x,y,a);s.frame_set(0);dg=b.context.evaluated_depsgraph_get();bounds=[]
  for o in obs:
   if o.type=='MESH':
    ob=o.evaluated_get(dg);bounds.extend(tuple(ob.matrix_world@v.co) for v in ob.data.vertices)
  ar=np.array(bounds);margin=3.5-np.max(abs(ar[:,:2]-[x,y]));rows.append(dict(name=n,glb=p.as_posix(),pos=[x,0,-y],yaw_deg=degrees(a),margin_m=round(float(margin),4)));assert margin>=0,(n,margin)
(q/'camp05.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf8');shot(q/'AUDIT_05_PLANNING_CAMP_WITH_REWORKED_BUILDINGS.png',1920,1080,180,45,49,(0,1.2,1.2),9);print(rows)
