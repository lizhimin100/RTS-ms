import sys,time,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from island_motion import *
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

def read(name):
    file=out/(name+'.glb');raw=file.read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    assert not any(g.get(k) for k in ('cameras','textures','images')) and len(g['skins'])==1 and len(g['skins'][0]['joints'])==22
    assert len(g['nodes'])==23+len(g['meshes']) and all({'JOINTS_0','WEIGHTS_0','COLOR_0'}<=set(p['attributes']) for m in g['meshes'] for p in m['primitives'])
    an=g.get('animations',[]);assert len(an)==(10 if name==t.base else 0);lengths={}
    for a in an:
        inputs=[g['accessors'][s['input']] for s in a['samplers']];lengths[a['name']]=max(i['max'][0] for i in inputs);assert min(i['min'][0] for i in inputs)==0 and abs(lengths[a['name']]-clips[a['name']]/30)<1e-5
    if an:assert set(lengths)==set(clips)
    prev=set(t.sc.objects);bpy.ops.import_scene.gltf(filepath=str(file));obs=set(t.sc.objects)-prev;r,=[o for o in obs if o.type=='ARMATURE'];parts={o.name:o for o in obs if o.type=='MESH' and o.parent==r};assert set(parts)==({'Resident'} if an else set(kit)),list(parts)
    ref=json.loads((log/'rig.json').read_text());assert {b.name:(b.parent.name if b.parent else None) for b in r.data.bones}==ref['parent'];assert (r.scale-V((1,1,1))).length<.00001 and r.location.length<.00001
    for o in parts.values():
        assert all(1<=len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices)
    data=t.geometry(list(parts.values()));data.update(bytes=len(raw),seconds=lengths,joints=len(r.data.bones));print(name,data,flush=True);return r,parts,data

def setup(river=False):
    global r,body,ward,report,sc
    if river:bpy.ops.wm.open_mainfile(filepath=str(t.root/'生产源/F00C/River.blend'));t.sc=bpy.context.scene
    else:t.studio()
    sc=t.sc;sc.render.fps=30;sc.frame_start=0;sc.frame_end=119;sc.render.use_persistent_data=True
    r,parts,d=read(t.base);body=parts['Resident'];w,ward,z=read('Wardrobe');report={'base':d,'kit':z};assert abs(d['size'][2]-1.80)<.001
    for b in w.data.bones:assert max(abs(x) for row in (b.matrix_local-r.data.bones[b.name].matrix_local) for x in row)<.00001
    for o in ward.values():o.parent=r;o.modifiers[0].object=r
    bpy.data.objects.remove(w,do_unlink=True)
    for ob in list(sc.objects):
        if ob.name.startswith('Icosphere') and not ob.parent:bpy.data.objects.remove(ob,do_unlink=True)
    for track in list(r.animation_data.nla_tracks):r.animation_data.nla_tracks.remove(track)
    for n in clips:bpy.data.actions[n].use_fake_user=True
    play('Idle',0)

def play(name,frame,wear=()):
    r.animation_data.action=bpy.data.actions[name];r.animation_data.action_slot=bpy.data.actions[name].slots[0]
    for n,o in ward.items():o.hide_render=n not in wear
    sc.frame_set(frame);bpy.context.view_layer.update()

def verts(o,dg=None):
    if dg:o=o.evaluated_get(dg)
    p=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',p);return p.reshape((-1,3))

def check():
    setup();base=verts(body);soles=[np.where((base[:,2]<.002)&(base[:,0]*h>0))[0] for h in [1,-1]];assert min(map(len,soles))>8
    report['samples']={};ge={n:verts(o) for n,o in ward.items()};worst=0
    for name,N in clips.items():
        lows=[];drift=[];lift=[];root=[];stable=[[],[]];play(name,0,kit);deviations=[]
        for i in range(N+1):
            sc.frame_set(i);dg=bpy.context.evaluated_depsgraph_get();p=verts(body,dg);assert np.isfinite(p).all();lows.append(float(p[:,2].min()));root.append(max(abs(v) for row in (r.pose.bones['Root'].matrix-r.data.bones['Root'].matrix_local) for v in row));
            if i==0:first=p.copy()
            if name in ['Walk','Run']:
                stride,f=(1.10,.53) if name=='Walk' else (1.84,.32)
                for j,ids in enumerate(soles):
                    phase=(i/N+.5*j)%1
                    if phase<=f:
                        foot=p[ids].copy();lift.append(float(abs(foot[:,2]).max()));foot[:,1]-=phase*stride;stable[j].append(foot)
            if i%3==0:
                for key,b in links.items():
                    mat=np.array(r.pose.bones[b].matrix@r.data.bones[b].matrix_local.inverted());ref=ge[key]@mat[:3,:3].T+mat[:3,3];deviations.append(float(np.linalg.norm(verts(ward[key],dg)-ref,axis=1).max()))
        drift=max([float(np.ptp(np.stack(v),axis=0).max()) for v in stable if v] or [0]);seam=float(np.linalg.norm(p-first,axis=1).max());stat=dict(frames=N+1,minZ=min(lows),maxMinZ=max(lows),supportSlide=drift,contactZ=max(lift or [0]),rootError=max(root),seam=seam,kitError=max(deviations));print(name,stat,flush=True);report['samples'][name]=stat
    (log/'verification.json').write_text(json.dumps(report,indent=2));play('Idle',14);t.cam(18,6,2.07);sc.render.resolution_x=sc.render.resolution_y=1024
    if not (src/'Readback.blend').exists():t.save(src/'Readback.blend')

def render(name,sz=360):t.snap(log/name,sz,sz)
def dye(o,idx):
    if idx==0:return
    o.data=o.data.copy();att=o.data.color_attributes.active_color
    for face in o.data.polygons:
        id=o.data.materials[face.material_index].name[:2];scale=[{}, {'02':(2.75,2.8,1.65),'03':(.46,.69,.53),'06':(2.45,.81,.33)}, {'02':(.39,.49,.57),'03':(.43,.61,.75)}, {'02':(1.32,.65,.45),'03':(.88,.48,.27),'06':(.57,.97,.64)}][idx].get(id)
        if scale:
            for j in face.loop_indices:
                c=att.data[j];c.color=tuple(a*b for a,b in zip(c.color,scale))+(1,)

def still():
    setup();sc.cycles.samples=6;t.cam(16,6,2.07);t.snap(out/t.base);r.data.pose_position='REST';t.cam(0,0,2.15);bpy.context.view_layer.update();render('Rest',880)
    def proj(v):
        p=world_to_camera_view(sc,sc.camera,r.matrix_world@v);return [p.x,1-p.y]
    (log/'projection.json').write_text(json.dumps({b.name:[proj(b.head_local),proj(b.tail_local)] for b in r.data.bones}));r.data.pose_position='POSE'
    for i,(a,k,f,y) in enumerate([('Idle',[],15,12),('Talk',[],27,-22),('Hold',['ClothCap','Mallet','Apron'],22,-32),('Walk',['Pack','FieldHat'],5,139)]):
        dat=body.data;dye(body,i);play(a,f,k);t.cam(y,8,2.15);render('Style'+str(i),680);body.data=dat
    play('Hold',0,['Pack','Mallet','ClothCap','Apron']);t.cam(-29,8,2.18);t.snap(img/'08_Readback',860,860)
    body.hide_render=True
    for i,(n,o) in enumerate(ward.items()):
        play('Hold',0,[n]);bb=verts(o,bpy.context.evaluated_depsgraph_get());mid=(bb.min(axis=0)+bb.max(axis=0))*.5;t.cam(146 if n=='Pack' else -30,17,float(np.ptp(bb,axis=0).max())*1.5,mid);t.snap(out/n,512,512)

def animate():
    setup();sc.cycles.samples=3;sc.cycles.max_bounces=2;sc.cycles.use_adaptive_sampling=False
    for name,y,wear,inc in [('Walk',-62,[],2),('Run',-68,[],1),('Work',-54,['ClothCap','Apron','Mallet'],3),('Talk',-31,[],5),('LookAround',12,['FieldHat'],6),('LookUpDown',57,[],5),('Hold',-27,['Mallet','Apron'],5),('TurnL',-17,['Pack'],2),('TurnR',15,['Pack'],2),('Idle',17,[],4)]:
        if t.job=='turns' and not name.startswith('Turn'):continue
        r.rotation_mode='XYZ';t.cam(y,6,2.19 if name!='Work' else 2.44,(0,-.12 if name=='Work' else 0,.95 if name=='Work' else .9));play(name,0,wear)
        for j in range(0,clips[name],inc):
            f=name+'_%03d'%j
            if (log/(f+'.png')).exists() and t.job!='turns':continue
            sc.frame_set(j);r.rotation_euler.z=(1 if name=='TurnL' else -1)*pi*.5*s(j/clips[name]) if name.startswith('Turn') else 0;render(f,360)
        r.rotation_euler.z=0

def crowd():
    setup(True);cs=bpy.data.collections;assert len(cs['03 | Canopy'].objects)==115 and len(cs['04 | Outcrops'].objects)==111 and not cs['07 | Living ground'].hide_render
    guides=sorted([o for o in cs['05 | Travellers + span'].objects if o.name.startswith('Guide.')],key=lambda x:x.name);assert len(guides)==5
    for g in guides:g.hide_render=g.hide_viewport=True
    wear=[[],['FieldHat','Pack'],['ClothCap','Apron','Mallet'],['Pack'],['FieldHat']];actions=['Talk','LookAround','Work','Idle','LookUpDown'];clones=[]
    def add(i,m):
        j=i%5;a=r.copy();sc.collection.objects.link(a);a.matrix_world=m;a.animation_data_clear();track=a.animation_data_create().nla_tracks.new();act=bpy.data.actions[actions[j]];st=track.strips.new(act.name,-(13*i%clips[act.name]),act);st.repeat=24
        for ob in [body]+[ward[n] for n in wear[j]]:
            c=ob.copy();sc.collection.objects.link(c);c.modifiers[0].object=a;c.parent=a;c.hide_render=c.hide_viewport=False
            if ob==body:dye(c,i%4)
        clones.append(a)
    for i,g in enumerate(guides):add(i,g.matrix_world.copy())
    for o in [body]+list(ward.values())+[r]:o.hide_render=o.hide_viewport=True
    sc.frame_set(12);sc.cycles.samples=4;t.cam(24,48,18.4,(-.66,.25,.74));sc.render.resolution_x=1760;sc.render.resolution_y=990;t.save(src/'F00C_Five.blend');t.snap(img/'07_Five',1760,990);t.cam(6,20,5.6,(0,0,1.05));t.snap(img/'07_Bridge',1440,900)
    def measure():
        sc.frame_set(1);tim=[]
        for k in range(2,33):
            start=time.perf_counter();sc.frame_set(k);bpy.context.view_layer.update();tim.append(1000*(time.perf_counter()-start))
        return statistics.median(tim)
    perf={5:measure()}
    for i in range(5,25):
        j=i-5;m=T(((-1 if j%2==0 else 1)*(3.6+(j//2)%5*1.13),-1.42 if j<10 else 1.13,0))@Z((j*97)%360).to_4x4();add(i,m)
    perf[25]=measure();(log/'crowd.json').write_text(json.dumps(perf));sc.frame_set(18);t.cam(24,48,21,(-.5,.1,.61));t.snap(img/'07_Crowd25',1600,900);print(perf)
if t.job=='turns':animate()
if t.job in ['audit','stills','film','crowd']:{'audit':check,'stills':still,'film':animate,'crowd':crowd}[t.job]()
