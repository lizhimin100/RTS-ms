"""H-B / Z up, metres. FK deltas + analytic stance solve. No runtime IK requirement."""
import sys, json, struct, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import human as t
from resident import *
from mathutils import Matrix as M,Quaternion
src,out,img,log=t.src,t.out,t.img,t.log
old=t.root/'生产源/H01B_03'
clips=dict(Idle=120,Walk=30,Run=20,LookAround=120,LookUpDown=90,Talk=90,Hold=60,Work=45,TurnL=30,TurnR=30)
kit=['ClothCap','Pack','Mallet','Apron','FieldHat']
links=dict(ClothCap='Head',Pack='Chest',Mallet='Hand.R',FieldHat='Head')
def X(a):return M.Rotation(radians(a),3,'X')
def Y(a):return M.Rotation(radians(a),3,'Y')
def Z(a):return M.Rotation(radians(a),3,'Z')
def T(v):return M.Translation(V(v))
def s(x):x=max(0,min(1,x));return x*x*(3-2*x)
def pulse(u,a,b,c,d):return s((u-a)/(b-a))*s((d-u)/(d-c))
def select(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
def rig(p):
    global bones
    bones={}
    ar=bpy.data.armatures.new('H-B_01');r=bpy.data.objects.new('IslandRig',ar);t.sc.collection.objects.link(r);select([r]);r.show_in_front=True;ar.display_type='OCTAHEDRAL';bpy.ops.object.mode_set(mode='EDIT')
    def bone(n,a,b,par=None):
        e=ar.edit_bones.new(n);e.head=V(a);e.tail=V(b);e.roll=0
        if par:e.parent=ar.edit_bones[par]
        bones[n]=(V(a),V(b),par)
    bone('Root',(0,0,0),(0,.18,0));bone('Pelvis',p['Pelvis'],(0,0,1.025),'Root');bone('Spine',(0,0,1.025),(0,0,1.205),'Pelvis');bone('Chest',(0,0,1.205),(0,0,1.423),'Spine');bone('Neck',(0,0,1.423),(0,0,1.51),'Chest');bone('Head',(0,0,1.51),(0,0,1.755),'Neck')
    for k,h in [('.L',1),('.R',-1)]:
        bone('Shoulder'+k,(h*.054,0,1.365),p['Shoulder'+k],'Chest');bone('UpperArm'+k,p['Shoulder'+k],p['Elbow'+k],'Shoulder'+k);bone('Forearm'+k,p['Elbow'+k],p['Wrist'+k],'UpperArm'+k);bone('Hand'+k,p['Wrist'+k],p['Grip'+k],'Forearm'+k)
        bone('Thigh'+k,p['Hip'+k],p['Knee'+k],'Pelvis');bone('Shin'+k,p['Knee'+k],p['Ankle'+k],'Thigh'+k);bone('Foot'+k,p['Ankle'+k],(h*.14,-.148,.04),'Shin'+k);bone('Toe'+k,(h*.14,-.148,.04),(h*.15,-.222,.04),'Foot'+k)
    bpy.ops.object.mode_set(mode='OBJECT');return r

def bind(o,r):
    k=o.name[-2:];h=1 if k=='.L' else -1;n=int(o.name[:2]) if o.name[:2].isdigit() else 41
    o.vertex_groups.clear();groups={}
    for v in o.data.vertices:
        x,y,z=v.co;w={}
        def two(a,b,u):return {a:1-u,b:u}
        if o.name in links:w={links[o.name]:1}
        elif n in (10,11,12):w={'Head':1}
        elif n==13:w=two('Chest','Neck',s((z-1.39)/.09)) if z<1.48 else two('Neck','Head',s((z-1.48)/.06))
        elif n==21:w={'Chest':1}
        elif n==22:w={'Pelvis':1}
        elif n in (20,41):
            if z<.966:
                f=s((.97-z)/.19)*(.92 if n==41 else .81);l=s((x+.085)/.17);w={'Thigh.L':l*f,'Thigh.R':(1-l)*f,'Pelvis':1-f}
            elif z<1.12:w=two('Pelvis','Spine',s((z-1.019)/.101))
            else:w=two('Spine','Chest',s((z-1.12)/.148))
        elif n==23:
            d=(V((x,y,z))-bones['UpperArm'+k][0]).dot(V((.47*h,0,-.883)))
            if d<.17:w=two('Shoulder'+k,'UpperArm'+k,.45+.55*s((d+.012)/.12))
            else:w=two('UpperArm'+k,'Forearm'+k,s((d-.24)/.126))
        elif n==30:w=two('Forearm'+k,'Hand'+k,s((.93-z)/.055))
        elif n==31:w=two('Shin'+k,'Thigh'+k,s((z-.417)/.159)) if z<.7 else two('Thigh'+k,'Pelvis',.58*s((z-.822)/.124))
        elif n==32:w=two('Foot'+k,'Toe'+k,s((-y-.113)/.081)) if z<.109 else two('Foot'+k,'Shin'+k,s((z-.109)/.124))
        assert abs(sum(w.values())-1)<1e-5
        for a,b in w.items():
            if b<.000001:continue
            if a not in groups:groups[a]=o.vertex_groups.new(name=a)
            groups[a].add([v.index],b,'REPLACE')
    o.parent=r;o.modifiers.new('Shared skin','ARMATURE').object=r

def dress(coll,p):
    # Only append garment meshes, not another body.
    for file,items in [('Smith',{'40':'ClothCap','41':'Apron'}),('Field',{'40':'FieldHat'})]:
        with bpy.data.libraries.load(str(old/(file+'.blend'))) as (a,b):b.objects=[n for n in a.objects if n[:2] in items]
        for o in b.objects:
            coll.objects.link(o);o.shape_key_clear();o.name=items[o.name[:2]]
            for i,m in enumerate(o.data.materials):o.data.materials[i]=bpy.data.materials[m.name.split('.')[0]]
            for v in o.data.vertices:
                if o.name=='ClothCap':v.co.y*=1.105;v.co.x*=1.035
                if o.name=='Apron' and v.co.y<0:v.co.y-=.016+.024*s((.98-v.co.z)/.24)
    q=Pattern();q.lathe([(990,128,55,0,204),(1018,155,78,0,207),(1225,159,78,0,205),(1295,144,69,0,202),(1318,121,54,0,198)],D,'8b4e2c',20,.44)
    q.lathe([(1154,162,79,0,212),(1165,167,83,0,212),(1275,166,80,0,209),(1326,147,69,0,204),(1338,109,47,0,194)],D,lambda i,j:'69371e' if i==0 else 'ba7343',20,.48)
    for h in [-1,1]:
        q.cord([(h*97,182,1045),(h*150,146,1143),(h*172,74,1306),(h*142,24,1424),(h*125,-43,1426),(h*118,-130,1350),(h*152,-120,1200),(h*180,-61,1122),(h*178,46,1090),(h*114,171,1100)],(18,7),D,'72402a',10,(h,0,0));q.cord([(h*87,276,1058),(h*87,295,1170),(h*87,292,1264),(h*87,260,1325)],(16,6),D,'603524',8,(1,0,0));q.orb((h*87,301,1187),(14,6,14),F,'e3b35b')
    q.cord([(-172,167,1344),(172,167,1344)],55,P,'587d73',14);q.finish('Pack',coll)
    q=Pattern();center=p['Grip.R']*1000+V((16,-1,-20));q.fn=lambda v:center+Y(-28)@X(90)@V(v)
    q.lathe([(-96,21,21),(-85,24,24),(-71,17,17),(186,19,19),(233,22,22),(293,17,17)],D,lambda i,j:'724021' if i<2 else 'c38a47',12)
    q.cord([(0,-103,250),(0,-89,250),(0,89,250),(0,103,250)],[46,56,56,46],D,'90572f',10,(1,0,0),False)
    for h in (-1,1):q.cord([(0,h*62,250),(0,h*82,250)],58,F,'4a5257',10,(1,0,0),False)
    q.finish('Mallet',coll)

def step(u,run):
    # metres per cycle; ground moves linearly during support. Swing matches end velocity.
    d,f,lift=(1.84,.32,.245) if run else (1.10,.53,.115)
    if u<=f:return d*(u-f/2),0,0
    v=(u-f)/(1-f);a=sin(pi*v)**2
    return d*(u-f/2-s(v)),lift*a*(1+.27*sin(tau*v)),a*((33 if run else 16)*cos(pi*v)+ (16 if run else 6))

def pose(r,clip,u,frame):
    u=u%1;w=tau*u;g=clip in ('Walk','Run');run=clip=='Run';turn=clip.startswith('Turn');hdir=1 if clip=='TurnL' else -1
    bob=-.012+.002*sin(w);shift=.018*sin(w);lean=1.8;twist=2*sin(w);yaw=4*sin(w);nod=1+1.5*cos(w);hip=0;tilt=0;strike=0
    if g:
        b=.175 if run else .275;phase=tau*(u-b);shift=(.016 if run else .027)*cos(phase);bob=(-.046-.046*cos(2*phase)) if run else (-.039+.025*cos(2*phase));lean=12 if run else 5;hip=-(7 if run else 5)*sin(phase);twist=-hip*1.85;yaw=-.73*(hip+twist);nod=-lean*.64+1.5*sin(2*phase);tilt=2*cos(phase)
    elif clip=='LookAround':yaw=46*(pulse(u,.04,.19,.3,.49)-pulse(u,.47,.64,.8,.97));twist=yaw*.22;nod=2+3*sin(w)
    elif clip=='LookUpDown':nod=28*pulse(u,0,.18,.31,.49)-23*pulse(u,.49,.65,.8,1);lean+=nod*.13;yaw=2*sin(w)
    elif clip=='Talk':nod=2+5*sin(3*w+.5)+2*sin(2*w);yaw=10+6*sin(w);twist=6*sin(w+.8);lean+=2*sin(w)**2
    elif clip=='Work':
        strike=pulse(u,.29,.49,.56,.98);bob-=.083*strike;lean=5+22*strike;nod=15-11*strike;twist=8-16*strike;shift=-.022*strike
    elif turn:
        hip=hdir*90*(s((u-.12)/.75)-s(u));twist=hdir*13*sin(pi*u)**2;yaw=hdir*32*sin(w)*sin(pi*u);shift=-hdir*.045*sin(w);bob-=.022*sin(w)**2
    if g:
        for suffix,sign in [('.L',1),('.R',-1)]:
            dy,dz,_=step((u+(0 if sign==1 else .5))%1,run);a0=bones['Pelvis'][0];a=a0+V((shift,0,0))+Z(hip)@(bones['Thigh'+suffix][0]-a0);vec=bones['Foot'+suffix][0]+V((0,dy,dz))-a
            bob=min(bob,vec.z+sqrt(.796**2-vec.x**2-vec.y**2))
    rot={'Root':M.Identity(3),'Pelvis':Z(hip),'Spine':Z(hip+.4*twist)@Y(tilt*.4)@X(.43*lean)}
    chest=Z(hip+twist)@Y(tilt)@X(lean);rot['Chest']=chest;rot['Neck']=chest@Z(.32*yaw)@X(.32*nod);rot['Head']=chest@Z(yaw)@X(nod)@Y(-.55*tilt)
    for k,h in [('.L',1),('.R',-1)]:
        ph=(u+(0 if h==1 else .5))%1;dx=0;dy=0;dz=0;curl=0;toe=0;ang=-5+h*2*sin(w);flex=9-h*2*sin(w);outward=8;wr=0
        if g:
            dy,dz,curl=step(ph,run);a=cos(tau*(ph-(.175 if run else .275))+.98);a=sin(tau*(ph-(.175 if run else .275))-.14);ang=(-17 if run else -5)+(34 if run else 23)*a;flex=(59 if run else 15)+(12 if run else 6)*a;outward=9
        if turn:
            v=(u-(.06 if h==hdir else .47))/.45;dz=.084*sin(pi*max(0,min(1,v)))**2;toe=hdir*90*(s(v)-s(u));ad=Z(toe)@V((h*.133,0,0));dx=ad.x-h*.133;dy=ad.y;ang+=h*hdir*9*sin(w)
        if clip=='Talk':
            a=pulse(u,.04,.25,.48,.78) if h==-1 else pulse(u,.37,.59,.76,.99);flex+=a*(49+9*cos(3*w));ang+=a*(27+8*sin(3*w));outward+=a*14;wr=-11*a
        if clip in ('Hold','Work'):
            if h==-1:
                ang,flex,wr=(7+2*sin(w),52,5) if clip=='Hold' else (62-31*strike,54-38*strike,9-22*strike);outward=10
            else:ang,flex,outward=(0,17,9) if clip=='Hold' else (12+19*strike,26-15*strike,18)
        shoulder=chest@Y(-h*max(0,ang)*.085);upper=shoulder@X(-ang)@Y(h*(28-outward));fore=shoulder@X(-ang-flex)@Y(h*(28-outward));rot['Shoulder'+k]=shoulder;rot['UpperArm'+k]=upper;rot['Forearm'+k]=fore;rot['Hand'+k]=shoulder@X(-ang-flex-wr)@Y(h*(28-outward))
        thigh,knee,ankle=[bones[a+k][0] for a in ['Thigh','Shin','Foot']];a0=bones['Pelvis'][0];A=a0+V((shift,0,bob))+rot['Pelvis']@(thigh-a0);B0=ankle+V((dx,dy,dz));line=B0-A;axis=line.normalized();d=line.length;l1=(knee-thigh).length;l2=(ankle-knee).length
        assert d<=l1+l2+.0001,(clip,frame,h,d,l1+l2)
        pole=Z(toe*.65+hip*.35)@V((.075*h,-1,0));pole=(pole-axis*pole.dot(axis)).normalized();length=(d*d+l1*l1-l2*l2)/(2*d);K=A+axis*length+pole*sqrt(max(0,l1*l1-length*length))
        for name,aa,bb in [('Thigh',knee-thigh,K-A),('Shin',ankle-knee,B0-K)]:
            zrot=Z(toe*.65+hip*.35);rot[name+k]=(zrot@aa).rotation_difference(bb).to_matrix()@zrot
        rot['Foot'+k]=Z(toe)@X(curl);rot['Toe'+k]=Z(toe)@X(curl*.68)
    for name,(a,b,parent) in bones.items():
        pb=r.pose.bones[name];basis=pb.bone.matrix_local.to_3x3();q=(basis.transposed()@(rot[parent].transposed()@rot[name] if parent else rot[name])@basis).to_quaternion();q.make_compatible(pb.rotation_quaternion);pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=frame)
        if name=='Pelvis':pb.location=basis.transposed()@V((shift,0,bob));pb.keyframe_insert('location',frame=frame)

def export(name,obs,anim):
    select(obs);file=out/(name+'.glb');assert not file.exists();bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_yup=True,export_animations=anim,export_animation_mode='ACTIONS',export_frame_range=False,export_anim_slide_to_zero=True,export_force_sampling=True,export_morph=False,export_vertex_color='ACTIVE',export_leaf_bone=False,export_optimize_animation_size=True)

def make():
    assert not any(p.exists() for p in (src,out,img,log))
    for p in (src,out,img,log):p.mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(old/(t.base+'.blend')));sc=t.sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=1;sc.frame_end=120
    p={o.name:o.location.copy() for o in sc.objects if o.type=='EMPTY'};body=[o for o in sc.objects if o.type=='MESH' and o.name[:2].isdigit()];assert len(body)==15
    for o in list(sc.objects):
        if o.type=='EMPTY' or o.type=='MESH' and o not in body:bpy.data.objects.remove(o,do_unlink=True)
    for o in body:
        o.shape_key_clear()
        if o.name.startswith('30'):
            h=1 if o.name.endswith('.L') else -1;g=p['Grip'+o.name[-2:]]
            for v in o.data.vertices:
                if not v.groups:continue
                name=o.vertex_groups[v.groups[0].group].name;local=Y(-28*h)@(v.co-g)
                if not name.startswith('Thumb'):
                    f=s((-local.z-.004)/.087);local.x-=h*.04*f;local.z+=.056*f*f
                v.co=g+Y(28*h)@local
    c=bpy.data.collections.new('Wardrobe');sc.collection.children.link(c);dress(c,p);r=rig(p)
    for o in body+list(c.objects):bind(o,r)
    r.animation_data_create();acts={}
    for n,count in clips.items():
        a=acts[n]=bpy.data.actions.new(n);a.use_fake_user=True;r.animation_data.action=a
        for i in range(count+1):pose(r,n,i/count,i+1)
        print(n,a.frame_range,flush=True)
    r.animation_data.action=acts['Idle'];sc.frame_set(1);sc['instructions']='H-B 01B / action editor / 30 fps / optional Wardrobe / feet centre / -Y';c.hide_render=c.hide_viewport=True;select([r]);t.save(src/(t.base+'.blend'))
    select(body);bpy.ops.object.join();b=bpy.context.object;b.name='Resident';export(t.base,[r,b],True)
    r.animation_data_clear();r.data.pose_position='REST';c.hide_render=c.hide_viewport=False;bpy.context.view_layer.update();export('Wardrobe',[r]+list(c.objects),False)
    (log/'rig.json').write_text(json.dumps(dict(parent={n:b[2] for n,b in bones.items()},clips=clips,links=links,rest={n:[list(a),list(b)] for n,(a,b,_) in bones.items()}),indent=2))
if t.job=='rig':make()
