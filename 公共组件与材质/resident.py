"""HUMAN_BASE_01 / H01A. Deterministic pattern cutting in millimetres; Blender Z up, -Y face.
Palette is a linear multiplier over locally painted sRGB swatches. No external texture.
"""
import bpy,bmesh,math
from math import sin,cos,pi,tau,sqrt,exp,radians
from mathutils import Vector as V
# head count, transverse build, hip z, shoulder z, arm length factor, hand / shoe size, leg width
CUT={'A':(7.25,.915,945,1460,1.04,.89,.93,.91),'B':(6.15,1,910,1405,1,1,1,1),'C':(5.25,1.105,864,1346,.955,1.135,1.095,1.105)}
S,H,L,P,D,B,F='01 Skin','02 Chestnut','03 Flax','04 Trousers','05 Hide','06 Alliance','07 Features'
def rgba(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def palette():
    for name,h in zip([S,H,L,P,D,B,F],['d99569','603827','e2d4b3','675750','623e30','306eae','754737']):
        m=bpy.data.materials.new(name);m.diffuse_color=rgba(h);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.61 if name==D else .82
        vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Tint';vc.location=(-670,250);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(1,1,1,1);mix.label='Dye | RGB multiplier';mix.name='Dye';mix.location=(-420,260);nt.links.new(vc.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs[0]);m.use_backface_culling=True
class Pattern:
    def __init__(self):self.v=[];self.f=[];self.paint=[];self.groups={};self.fn=lambda p:p
    def shell(self,rows,m,col,smooth=True,join=True,cap=True,group=None):
        b=len(self.v);n=len(rows[0]);k=len(rows)
        for row in rows:self.v.extend([V(self.fn(p))*.001 for p in row])
        if group:self.groups.setdefault(group,[]).extend(range(b,len(self.v)))
        def face(a,i,j,sm):
            self.f.append(a);self.paint.append((m,col(i,j) if callable(col) else col,sm))
        for i in range(k-1):
            for j in range(n if join else n-1):
                a=b+i*n+j;c=b+i*n+(j+1)%n;face([a,c,c+n,a+n],i,j,smooth)
        if cap:
            face(list(reversed(range(b,b+n))),0,0,False);face(list(range(b+(k-1)*n,b+k*n)),k-2,0,False)
    def lathe(self,t,m,c,n=16,power=1,mod=None,smooth=True,group=None):
        def pw(x):return math.copysign(abs(x)**power,x)
        rows=[]
        for i,(z,w,d,*xy) in enumerate(t):
            x,y=(xy+[0,0])[:2];row=[]
            for j in range(n):
                a=tau*j/n;r=(x+w*pw(sin(a)),y-d*pw(cos(a)),z);row.append(mod(r,a,i) if mod else r)
            rows.append(row)
        self.shell(rows,m,c,smooth,group=group)
    def orb(self,xyz,r,m,c,n=12,k=7):
        x,y,z=xyz;w,d,h=r;self.lathe([(z+h*sin(a),w*cos(a),d*cos(a),x,y) for a in [-1.49+2.98*i/(k-1) for i in range(k)]],m,c,n)
    def cord(self,pts,rad,m,c,n=8,axis=(0,1,0),smooth=True,group=None):
        pts=list(map(V,pts));rows=[]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u=t.cross(V(axis)).normalized();v=t.cross(u);r=rad[i] if isinstance(rad,list) else rad;w,d=r if isinstance(r,tuple) else (r,r)
            rows.append([p+u*(w*cos(tau*j/n))+v*(d*sin(tau*j/n)) for j in range(n)])
        self.shell(rows,m,c,smooth,group=group)
    def finish(self,name,coll):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();ob=bpy.data.objects.new(name,me);coll.objects.link(ob);colors=me.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER');slots={}
        for poly,(m,h,sm) in zip(me.polygons,self.paint):
            if m not in slots:slots[m]=len(slots);me.materials.append(bpy.data.materials[m])
            poly.material_index=slots[m];poly.use_smooth=sm
            for l in poly.loop_indices:colors.data[l].color=rgba(h)
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
        for g,ids in self.groups.items():ob.vertex_groups.new(name=g).add(ids,1,'REPLACE')
        return ob

def make(key):
    heads,w,hip,sh,arm,hand,shoe,leg=CUT[key];chin=1800-1800/heads;h=(1800-chin)/300
    def collection(name):
        c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
    visible=collection('01 | HUMAN_BASE_01 · H-'+key);body=collection('02 | Underbody forms · source only');joints=collection('03 | Fit guides · NOT a skeleton');body.hide_render=body.hide_viewport=joints.hide_render=joints.hide_viewport=True
    def pin(name,p):
        o=bpy.data.objects.new(name,None);joints.objects.link(o);o.location=V(p)*.001;o.empty_display_type='PLAIN_AXES';o.empty_display_size=.033
    def head(p):return (p[0]*h,(p[1]-12)*h,chin+p[2]*h)
    def part(fn=head):
        q=Pattern();q.fn=fn;return q
    pin('Hat Seat',head((0,0,208)));pin('Neck',(0,0,chin+27));pin('Pelvis',(0,0,hip))
    # skull profiles: z, cheek breadth, face depth, occiput
    skull=[(0,25,86,4),(6,45,99,24),(18,64,103,47),(32,78,103,63),(49,89,105,79),(62,93,103,92),(74,96,101,102),(84,99,100,108),(94,101,101,111),(103,102,103,114),(111,103,102,116),(119,103,100,117),(128,102,99,118),(140,101,101,119),(148,101,105,119),(159,102,106,119),(181,103,101,117),(202,101,95,112),(227,94,85,100),(253,75,65,81),(271,48,43,54),(279,20,17,26)]
    nose=[(0,0,12),(62,0,13),(74,4,14),(84,25,15),(94,30,13),(103,23,11),(111,18,10),(128,9,10),(148,2,13),(159,0,14),(300,0,14)]
    def interp(rows,z):
        for a,b in zip(rows,rows[1:]):
            if a[0]<=z<=b[0]:return [x+(y-x)*(z-a[0])/(b[0]-a[0]) for x,y in zip(a[1:],b[1:])]
        return rows[-1][1:]
    def skinY(x,z):
        r,d,_=interp(skull,z);v=sqrt(max(0,1-(x/r)**2));a,b=interp(nose,z);u=abs(x)
        return -d*v**.69-a*exp(-(u/b)**2)-8*exp(-((u-15)/7)**2-((z-86)/8)**2)+5*exp(-((u-42)/23)**2-((z-127)/16)**2)-4*exp(-((u-52)/27)**2-((z-102)/17)**2)
    q=part();rows=[];angles=[0,3,6,9,13,18,24,31,40,52,68,90,112,134,157,180];angles=angles+[-a for a in angles[-2:0:-1]]
    for z,r,d,back in skull:
        row=[]
        for deg in angles:
            a=radians(deg);x=r*sin(a);y=skinY(x,z) if abs(deg)<90 else -back*cos(a);row.append((x,y,z))
        rows.append(row)
    q.shell(rows,S,'e2a076')
    for s in (-1,1):
        q.orb((101*s,-2,107),(20,15,31),S,'df956d');q.orb((110*s,-13,110),(8,5,17),S,'b96d52',10,5);q.orb((105*s,-16,104),(5,3,9),S,'ea9e72',8,5)
    q.finish('10 | Head · jaw & nose',visible)
    q=part()
    def line(coords,r,m,c,off=2):q.cord([(x,skinY(x,z)-off,z) for x,z in coords],r,m,c)
    for s in (-1,1):
        # convex almond eye following the plane of the cheek
        def eye(p):
            x,v,z=p;X=s*(x+41);return head((X,skinY(X,z)+v,z))
        q.fn=eye
        q.lathe([(116,6,1,1,-1.6),(118,14,2,0,-2),(122,19,3,0,-2),(126,19,3,0,-2),(130,14,2,1,-2),(132,6,1,1,-1)],F,'ffe6c5',16)
        q.orb((-1,-4.4,124.4),(9.2,2.4,8.6),F,'583021',16,7);q.orb((-1,-6.3,125),(5.8,1,6.7),F,'251d20',12,6);q.orb((-1-3*s,-7.25,128),(2.1,.7,2),F,'fff6dd',8,4)
        q.fn=head;line([(s*x,z) for x,z in [(21,122),(27,128),(38,131),(48,131),(57,128),(63,124)]],[.75,1.8,2.3,2.5,2.2,.6],F,'462922',4.3)
        line([(s*x,z) for x,z in [(17,146),(23,148),(40,152),(53,153),(64,150),(72,145)]],[1.4,(4,2),(5,2.5),(4.6,2.3),(3,1.9),.6],H,'4a2a1f',3)
        line([(s*x,z) for x,z in [(9,81),(13,82),(18,83)]],[.5,1.6,.5],S,'9d523a',2)
    line([(-32,55),(-26,52),(-14,49),(0,48),(14,49),(26,52),(33,56)],[.6,1.8,2,2,2,1.8,.6],S,'914636',2.4)
    line([(-17,45),(0,43),(17,45)],[.4,(2.3,1.6),.4],S,'cf765b',1.9);q.finish('11 | Expression · hazel',visible)
    q=part();rows=[]
    for i in range(7):
        row=[]
        for j in range(28):
            a=tau*j/28;f=cos(a);base=119+72*f+6*sin(3*a+.7)+4*sin(5*a);t=[0,.072,.32,.57,.8,.945,1][i];z=base+(300-base)*t;u=max(0,(z-173)/127);k=sqrt(max(.005,1-u*u))*(1+.021*sin(5*a+t*3))*min(1,.74+z/425);x=117*k*sin(a)-9*t;y=6-131*k*f+5*t
            if i==0:x*=.84;y*=.8;z=base+10
            row.append((x,y,z))
        rows.append(row)
    q.shell(rows,H,lambda i,j:'45281f' if i<1 else '593324' if i<3 else '683a25')
    def lock(pts,sizes,col,axis=(0,1,0)):
        q.cord(pts,sizes,H,col,9,axis)
    lock([(52,-59,257),(29,-87,260),(-7,-104,245),(-48,-110,219),(-77,-99,187),(-92,-80,154)],[(7,6),(25,20),(31,22),(30,19),(17,14),(2,2)],'6d3d27')
    lock([(62,-70,237),(41,-101,230),(9,-115,213),(-18,-122,194),(-51,-115,172)],[(5,6),(21,16),(20,17),(12,10),(1,1)],'78432b')
    lock([(53,-65,245),(73,-83,224),(91,-79,197),(105,-52,163)],[(7,7),(22,17),(18,15),(2,3)],'623423')
    for s in [-1,1]:
        lock([(86*s,-48,204),(98*s,-53,172),(101*s,-46,136),(98*s,-37,102)],[(13,7),(23,12),(14,8),(3,2)],'512d21',(s,0,0))
        lock([(90*s,44,185),(108*s,37,143),(103*s,42,103),(89*s,46,72)],[(13,8),(24,10),(17,10),(3,2)],'593326',(s,0,0))
        lock([(50*s,109,177),(63*s,112,137),(65*s,99,88),(52*s,87,55)],[(8,6),(27,14),(19,11),(2,2)],'512b20')
    q.finish('12 | Hair · swept crop',visible)
    q=part(lambda p:p);q.lathe([(sh-40,84*w,81*w),(sh+36,71*w,73*w),(chin+16,64*w,65*w),(chin+74,69*w,69*w)],S,'ce865e');q.finish('13 | Neck',visible)
    def trunk(p):
        x,y,z=p;return (x*w,y*w,hip+(z-910)*(sh-hip)/495)
    q=part(trunk);q.lathe([(849,132,83),(910,167,99),(1040,144,93),(1150,148,96),(1290,194,114),(1370,204,106),(1410,166,89),(1440,82,70)],S,'d9966d');q.finish('Base · chest and pelvis',body)
    def fold(p,a,i):
        x,y,z=p;k=1+(.012*sin(7*a+z*.008)+.009*sin(11*a-1))*([1,1,1,.9,.6,.5,1,1,.6,.4,.25,.1,0,0][i]);return (x*k,y*k,z+(4*sin(3*a)+2*cos(6*a)+23*abs(sin(a))**16 if i<3 else 0))
    q=part(trunk);q.lathe([(786,226,150),(793,228,152),(811,225,150),(881,207,141),(974,177,120),(1039,169,115),(1060,184,126),(1094,189,135),(1165,183,132),(1280,218,146),(1350,227,137),(1394,229,118),(1422,184,99),(1434,79,69)],L,lambda i,j:['907051','c19e70','e0cea9','e5d6b4','c6ac81','c2a97f','dbcca9','e6d8b7','eddfc0','ede0c1','eddfbf','e4d6b5','d8c49e'][i],32,.9,fold);q.finish('20 | Linen · tunic and split-ready hem',visible)
    q=part(trunk)
    def fall(p,a,i):
        x,y,z=p;f=max(0,cos(a));return (x,y-(13+i*2)*f,z-(34*f**3+[78,62,29,7,0][i]*max(0,1-abs(math.atan2(sin(a+.14),cos(a+.14)))/1.24)))
    q.lathe([(1409,146,129),(1420,154,134),(1444,136,116),(1463,112,99),(1468,86,79)],B,lambda i,j:['204b79','2c6599','377fb7','255783'][i],32,1,fall)
    q.cord([(-23,-144,1330),(-29,-153,1305),(-47,-153,1264),(-65,-148,1227)],[(17,10),(25,10),(21,7),(3,2)],B,'347bb2');q.cord([(-18,-149,1321),(-1,-158,1288),(4,-154,1251)],[(16,8),(18,7),(3,1)],B,'275985');q.orb((-20,-154,1319),(25,13,19),B,'3b85bc',10,5);q.finish('21 | Alliance · knotted kerchief',visible)
    q=part(trunk);q.lathe([(987,181,126),(992,185,130),(1044,176,126),(1049,171,122)],D,lambda i,j:['3e281f','67402b','90603c'][i],32,.9)
    q.cord([(-32,-132,994),(-32,-132,1040),(32,-132,1040),(32,-132,994),(-34,-132,994)],5,F,'c39756');q.cord([(6,-137,1017),(35,-137,1017)],3,F,'c89951');q.cord([(64,-120,988),(62,-119,1048)],(10,6),D,'895839');q.finish('22 | Leather belt · brass frame',visible)
    for side,s in [('L',1),('R',-1)]:
        shoulder=V((201*w*s,0,sh-18));down=V((.47*s,0,-.88267));out=V((.88267*s,0,.47));pin('Shoulder.'+side,shoulder)
        def sleeve(p):
            x,y,z=p;t=-z;return shoulder+out*x*w+V((0,y*w+14*sin(pi*t/500)-max(0,t-307)*.19,0))+down*t*arm
        for n,t in [('Elbow',303),('Wrist',547),('Grip',635)]:pin(n+'.'+side,sleeve((0,0,-t)))
        q=part(sleeve);q.lathe([(-569,34,37),(-536,35,36),(-437,45,48),(-359,57,57),(-326,52,54),(-303,52,55),(-282,54,56),(-210,64,65),(-80,73,71),(0,76,74),(45,52,56)],S,'d9966d');q.finish('Base · arm.'+side,body)
        q=part(sleeve);q.lathe([(-505,51,54),(-487,63,68),(-458,65,68),(-389,61,65),(-340,65,68),(-318,67,67),(-300,64,64),(-278,69,71),(-203,76,79),(-90,88,88),(-28,93,97),(4,83,90),(21,63,72),(30,36,47)],L,lambda i,j:'d6c199' if i in [0,1,5] else 'e8daba',16)
        q.lathe([(-550,45,47),(-545,49,50),(-505,54,57),(-498,58,61),(-492,57,60)],L,lambda i,j:['95724d','c2a479','ad8b61','d9bf94'][i]);q.finish('23 | Sleeve.'+side,visible)
        def palm(p):
            x,y,z=p;return sleeve((x*hand/w,y*hand/w,-544+z*hand/arm))
        q=part(palm);q.lathe([(-103,21,44),(-86,28,50),(-52,32,50),(-21,31,40),(0,33,36),(20,33,36)],S,'df996a',12,.78)
        for i,t in enumerate([81,89,82,64]):
            y=-34+22.5*i;z=-87+i*2;q.cord([(2,y,z),(3,y,z-19),(-2,y,z-t*.54),(-12,y-1,z-t*.81),(-23,y-3,z-t),(-27,y-3,z-t-2)],[(15,11.7),(14,11.2),(12,10.6),(11,10),(8,8),(3,4)],S,'df996a',8,group=['Index','Middle','Ring','Little'][i]+'.'+side)
        q.cord([(-10,-26,-32),(-21,-42,-55),(-34,-56,-79),(-45,-55,-101),(-49,-50,-108)],[20,19,16,13,6],S,'df996a',9,group='Thumb.'+side);q.finish('30 | Hand.'+side,visible)
        def lower(p):
            x,y,z=p;return (s*(x*leg+133*w-39*w*max(0,(z-200)/710)),y*leg,z*hip/910)
        for n,z in [('Hip',900),('Knee',496),('Ankle',102)]:pin(n+'.'+side,lower((0,-14 if z==496 else 0,z)))
        q=part(lower);q.lathe([(61,45,44),(101,46,46),(170,53,52),(309,68,72,0,9),(449,60,60),(485,64,67,0,-12),(514,68,70,0,-15),(547,69,74),(690,82,87),(828,90,96),(914,85,85)],S,'d9966d');q.finish('Base · leg.'+side,body)
        q=part(lower);q.lathe([(274,63,70),(342,66,73),(371,82,86),(399,84,88),(452,73,77,0,-7),(479,75,83,0,-12),(499,76,84,0,-15),(526,76,84,0,-14),(555,80,85,0,-8),(673,93,100),(761,100,110),(846,102,116),(928,97,103)],P,lambda i,j:'564840' if i in [0,1,4] else '6c5d52',16);q.finish('31 | Breeches.'+side,visible)
        def boot(p):
            x,y,z=p;return (s*(133*w+(x*.996-y*.087)*shoe),(y*.996+x*.087)*shoe,z*hip/910)
        q=part(boot);q.lathe([(0,81,162,0,-63),(7,86,168,0,-64),(30,87,169,0,-64),(39,84,166,0,-64)],D,lambda i,j:['271e1c','392622','8a573a'][i],20,.69)
        q.lathe([(34,84,164,0,-65),(62,84,163,0,-66),(84,81,156,0,-62),(102,76,131,0,-44),(130,70,98,0,-14),(158,69,78),(178,72,77),(201,70,76),(268,78,84),(329,81,87),(349,81,87)],D,lambda i,j:'70442d' if i<4 else '563529',20,.78)
        q.lathe([(309,89,97),(315,93,101),(360,91,99),(366,87,94)],D,lambda i,j:['432b22','75492e','99603c'][i]);q.lathe([(144,74,86,0,-4),(150,76,88,0,-4),(168,76,85),(171,72,82)],D,'70472f');q.finish('32 | Boot.'+side,visible)
    return visible,body,joints
