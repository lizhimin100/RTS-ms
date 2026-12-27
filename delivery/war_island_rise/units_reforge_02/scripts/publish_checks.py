"""Join readback, engine and manual observations. No automatic visual grading."""
import os,json,re,hashlib
from pathlib import Path
from PIL import Image
from audit_legacy_units import D,save,sole
os.chdir(D)
def load(n):return json.loads(Path('audit',n+'.json').read_text('utf8'))
roster=load('roster');engine=load('godot');vision=load('vision')
compare=[];rows=[];sync={};counts=[0]*5;proof=[]
for u,v in roster.items():
 d=load(u);a=d['frames'];names=d['actions'];glb=Path(d['path'])
 assert set(engine[u]['actions'])==set(names)==set(v['required'])
 assert engine[u]['bones']==d['bones']
 assert all(abs(engine[u]['actions'][k]*30-f['end'])<.001 for k,f in a.items())
 assert all(set(engine[u][key])=={'team','team_trim'} for key in ('blue','red'))
 assert all(t['lowest']>=-.0001 and t['gap']<=.0001 for t in a.values()) and not d['collision']
 assert all(t['loop_error']<.0001 for k,t in a.items() if k not in ('death','guard_death','guard_raise','guard_lower'))
 assert d['bytes']==glb.stat().st_size
 for letter in 'ABCD':
  with Image.open('qa_renders/'+u+'/IMG_'+letter+'.png') as im:
   if letter=='B':assert im.size==(2016,168*len(names))
   im.verify()
 with Image.open('png/'+u+'.png') as im:
  assert im.mode=='RGBA' and im.size==(1024,1024)
  x,y,X,Y=im.getchannel('A').getbbox();assert min(x,y,1024-X,1024-Y)>0
 end=a['attack']['end'];event=end//2
 ranged=u in ['archer','crossbowman','musketeer','gnoll_shaman']
 sync[u]=dict(attack_hit_frame=None if ranged else event,projectile_release_frame=event if ranged else None,total_frames=end+1,fps=30,attack_duration_s=round(end/30,6),path=glb.as_posix(),sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
 if 'guard_attack' in names:sync[u]['guard_attack_hit_frame']=a['guard_attack']['end']//2
 if u=='crossbowman':sync[u]['shoot_release_frame']=event
 if u=='golem':sync[u]['attack_alt_hit_frame']=a['attack_alt']['end']//2
 counts=[i+j for i,j in zip(counts,[len(names),sum(x['end']+1 for x in a.values()),d['tri'],d['bytes'],len(d['slots'])])]
 def fmt(values):return ' × '.join('%.3f'%t for t in values)
 verdict,description=vision[u]
 assert verdict=='PPPPPP',u
 compare.append('|'+u+'|'+'|'.join(map(fmt,[v['contact_xz'],sole(glb),v['bbox'][::2],d['bbox'][::2]]))+'|')
 assert set(v['actions'])<=set(names)
 assert all(t in d['slots'] for t in v['slots'] if t in ['team','team_trim'])
 assert end%2==0
 proof.append('|['+u+'](qa_renders/'+u+'/IMG_C.png)|'+'|'.join('PASS' if t=='P' else 'FAIL' for t in verdict)+'|'+description+'|')
 rows.append('|'+ '|'.join(['['+u+'](png/'+u+'.png)',glb.as_posix(),v['category'],fmt(d['bbox']),fmt(d['contact_xz']),'0,0,0','−Z / +Y',str(d['bones']),', '.join(names),', '.join(d['slots']),str(d['tri']),'0',str(verdict.count('P'))+'/6'])+'|')
save('attack_sync.json',sync)
print(counts)
doc=Path('scripts/guide.txt').read_text('utf8')
table=['|unit_id|attack_hit_frame|projectile_release_frame|total_frames|fps|','|---|---:|---:|---:|---:|']
for k,v in sync.items():table+=['|'+k+'|'+'|'.join(str(x) if x is not None else '—' for x in list(v.values())[:4])+'|']
doc=doc.replace('@COMPARE@','\n'.join(compare)).replace('@SYNC@','\n'.join(table)).replace('@ROSTER@','\n'.join(rows)).replace('@VISION@','\n'.join(proof)).replace('@TOTAL@',' / '.join(map(str,counts)))
Path('MANIFEST.md').write_text(doc,'utf8')
for p in Path('.').rglob('*'):
 if p.suffix in ('.blend','.py','.md','.json'):
  assert not re.search(rb'[A-Za-z]:[\\/]|/[U]sers/|/[h]ome/|/[V]olumes/',p.read_bytes()),p
frames=[Image.open(p).convert('RGB') for p in sorted(Path('audit').glob('motion_*.png'))]
if frames:
 assert len(frames)==36
 frames[0].save('qa_renders/Godot_Attack.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=2)
assert Image.open('qa_renders/Godot_Attack.gif').n_frames==36
