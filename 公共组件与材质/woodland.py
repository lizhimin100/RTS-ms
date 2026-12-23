"""Original riverbank vegetation and fractured outcrops, in meters, Z up."""
import bpy,random,math
from math import sin,cos,pi,tau
from mathutils import Vector as V
Z=V((0,0,1));O=V((0,0,0))
def radial(a):return V((cos(a),sin(a),0))
def color(c):return V([((int(c[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4)])
def sat(x):return min(1,max(x,0))
def mat(name,path=None):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;link=nt.links.new
    bs=n.get('Principled BSDF');bs.location=(50,250);bs.inputs['Roughness'].default_value=.89;bs.inputs['Specular IOR Level'].default_value=.18
    c=n.new('ShaderNodeVertexColor');c.layer_name='Tint';c.location=(-480,380);link(c.outputs['Color'],bs.inputs['Base Color'])
    if path:
        im=bpy.data.images.load(str(path));im.pack();tex=n.new('ShaderNodeTexImage');tex.image=im;tex.location=(-840,110)
        cut=n.new('ShaderNodeMath');cut.operation='GREATER_THAN';cut.inputs[1].default_value=.42;cut.location=(-315,-60);link(tex.outputs['Alpha'],cut.inputs[0]);link(cut.outputs[0],bs.inputs['Alpha']);m.use_backface_culling=False
    return m
class Geo:
    def __init__(self,seed):
        self.p=[];self.f=[];self.tint=[];self.ns=[];self.uv=[];self.mi=[];self.wood=0;self.sprays=0;self.r=random.Random(seed);self.u=self.r.uniform
    def vert(self,p,c,n=O,uv=(0,0)):
        self.p.append(p);self.tint.append((*c,1));self.ns.append(n);self.uv.append(uv);return len(self.p)-1
    def face(self,f,m=0):self.f.append(tuple(f));self.mi.append(m)
    def tube(self,pts,rr,n):
        self.wood+=1;base=len(self.p);side=None;u=self.u
        phase=u(0,tau);tone=u(.88,1.12);stripe=[u(.81,1.13) for j in range(n)]
        for k,(p,r) in enumerate(zip(pts,rr)):
            t=(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)]).normalized()
            if side is None:side=t.orthogonal().normalized()
            side=(side-t*side.dot(t)).normalized();cross=t.cross(side);a=len(self.p)
            for j in range(n):
                ang=phase+tau*j/n;normal=side*cos(ang)+cross*sin(ang);co=p+normal*r*u(.94,1.06)
                if co.z<0:co.z=0
                tint=color('523829').lerp(color('91613C'),sat(.47+normal.z*.25+.13*sin(ang*3)))*stripe[j]*tone*(.65+.35*sat(co.z*2))
                self.vert(co,tint,normal)
                if k:
                    x=a+j;y=a+(j+1)%n;self.face((x-n,y-n,y,x))
        self.face(reversed(range(base,base+n)));self.face(range(a,a+n))
    def spray(self,p,d,w,l,normal,c,roll):
        # Normal field follows each crown lobe, with a mild upward bias.
        h=d.normalized();x=h.cross(normal).normalized()
        if x.length<.01:x=h.orthogonal().normalized()
        x=(x*cos(roll)+h.cross(x)*sin(roll));a=len(self.p);self.sprays+=1
        for s,t in [(-.5,0),(.5,0),(.5,1),(-.5,1)]:
            pt=p+h*(t-.08)*l+x*s*w*(.81+.19*t);nm=(normal+(pt-p)*.32).normalized()
            self.vert(pt,c*(.77+.28*t),nm,(s+.5,t))
        self.face((a,a+1,a+2,a+3),1)
    def mesh(self,name,mats,height):
        me=bpy.data.meshes.new('B_'+name);k=height/max(p.z for p in self.p)
        me.from_pydata([(p.x,p.y,p.z*k) for p in self.p],[],self.f);me.update()
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi);ca=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',[v for c in self.tint for v in c]);me.color_attributes.active_color=ca
        if self.sprays:
            uv=me.uv_layers.new(name='SprayUV');uv.data.foreach_set('uv',[v for l in me.loops for v in self.uv[l.vertex_index]])
            for f in me.polygons:f.use_smooth=True
            me.normals_split_custom_set_from_vertices([tuple(V((n.x,n.y,n.z/k)).normalized()) for n in self.ns])
        me.update();return me
    def root(self,base):
        for j in range(7):
            a=j*.91+self.u(-.28,.28);e=radial(a);w=base*self.u(1.7,2.78)
            self.tube([Z*base*1.75,e*base*.93+Z*.17,e*w*.69+Z*.079,radial(a+.14)*w+Z*.021],[base*.48,base*.47,.091,.018],6)
    def oak(self):
        u=self.u;self.root(.31);trunk=[O,V((.056,.017,.45)),V((.015,.04,1.12)),V((-.19,.053,1.82)),V((-.21,-.028,2.32)),V((.085,-.04,2.96)),V((.38,.11,3.54)),V((.34,.23,4.09)),V((.12,.32,4.73)),V((.04,.34,5.34))]
        self.tube(trunk,[.45,.3,.242,.225,.195,.153,.125,.087,.063,.023],11)
        for i in range(12):
            p=trunk[3+i//2];a=i*2.403+.38+u(-.28,.28);e=radial(a);side=radial(a+pi/2);length=(1.95-i*.106)*u(.82,1.1);lift=u(.91,1.44);q=p+e*length+Z*lift
            mid=p+e*length*.42+side*u(-.32,.32)+Z*lift*.6;fork=mid.lerp(q,.58)+Z*u(-.25,.045);rad=.132-i*.0067
            self.tube([p,mid,fork,q],[rad,rad*.72,rad*.4,.026],7)
            for j in range(4):
                start=[mid,fork,fork,q][j];end=start+e*u(.11,.47)+side*[-.48,.51,-.33,.02][j]+Z*u(.22,.73)
                elbow=start.lerp(end,.52)+side*u(-.14,.14)-Z*.07
                self.tube([start,elbow,end],[.039,.028,.011],5)
                tint=color('407434').lerp(color('9FBF49'),sat((end.z-2.8)*.25+u(-.14,.17)))
                for m in range(4):
                    v=radial(m*1.57+a+u(-.31,.31));base=end.lerp(elbow,u(0,.65));tip=base+v*u(.24,.48)+Z*u(-.06,.32)
                    self.tube([base,tip],[.014,.006],4)
                    for l in range(10):
                        x=base.lerp(tip,u(.04,1));d=radial(l*2.4+a+u(-.26,.26))+v*.77+Z*u(-.8,1.3);d.normalize()
                        normal=(x-end+d*.32+Z*.28+e*.09).normalized();sz=u(.41,.73)
                        self.spray(x,d,sz*1.02,sz,normal,tint*u(.92,1.11)*(.88+.24*normal.z),u(-1.03,1.03))
    def fir(self):
        u=self.u;self.root(.247);trunk=[V((.095*sin(j*.49),.075*sin(j*.71),j*.415)) for j in range(17)]
        self.tube(trunk,[.325]+[.199*(1-j/17)**.89 for j in range(1,17)],9)
        for j in range(3,17):
            for k in range(5):
                p=trunk[j].lerp(trunk[j-1],u(0,.58));a=j*2.05+k*tau/5+u(-.25,.25);e=radial(a);s=Z.cross(e);r=(1.49-.099*(j-3))*u(.76,1.14)
                q=p+e*r+Z*(.033*j-.37);mid=p.lerp(q,.57)-Z*.13+s*u(-.12,.12)
                self.tube([p,mid,q],[.047*(1.23-j*.043),.024,.009],5)
                tint=color('215843').lerp(color('679843'),sat(j/18+u(-.17,.09)))
                for m in range(9):
                    t=(m+1)*.10;origin=p.lerp(mid,t*2) if t<.5 else mid.lerp(q,2*t-1)
                    f=1 if m%2 else -1;d=(e*.75+s*f*(1.32-t)+Z*(.04*j+u(-.46,.13))).normalized();length=(.49+.18*(1-t))*u(.82,1.18)*(.55+r*.38)
                    for l in [-1,0,1]:
                        vec=(d+Z*l*.49+s*.21*l).normalized();normal=(s*f*.62+Z*(.89+.32*l)+e*(t-.29)).normalized()
                        self.spray(origin,vec,length*.99,length,normal,tint*u(.87,1.15),u(-.45,.45))
    def stone(self,idx):
        # Tilted strata share a cleavage plane. Smaller fallen chips sit below the main face.
        u=self.u;tilt=[(-.19,.095),(.22,-.16),(-.075,.04)][idx];basecol=color(['858783','70797C','968E78'][idx]);moss=color('819541')
        def slab(x,y,z,rx,ry,h,ang,major):
            e=radial(ang);w=Z.cross(e);n=9;ring=[];tone=u(.92,1.07);start=len(self.p)
            for i in range(n):
                a=tau*i/n+u(-.145,.145);dx=math.copysign(abs(cos(a))**.65,cos(a))*rx*u(.84,1.08);dy=math.copysign(abs(sin(a))**.65,sin(a))*ry*u(.87,1.08);ring.append(e*dx+w*dy)
            lean=e*h*[.13,-.176,.09][idx]+w*.051*h
            for m,(t,r) in enumerate([(0,.89),(.18,1),(.68,.94),(.91,.79),(1,.63)]):
                for i,v in enumerate(ring):
                    q=v*(r*u(.95,1.04))+lean*t;dz=(q.x*tilt[0]+q.y*tilt[1])*t
                    p=V((x+q.x,y+q.y,z+h*(t+u(-.044,.044)*(m in [1,2,3]))+dz));c=basecol*tone*u(.94,1.07)*[.39,.69,.93,1.19,1.27][m]
                    if m==0:c=c.lerp(color('594C39'),.48)
                    if m==3 and i%4==idx:c=c.lerp(moss,.34)
                    self.vert(p,c)
            self.face(reversed(range(start,start+n)));cent=V((x,y,z+h))+lean;cent.z+=tilt[0]*lean.x+tilt[1]*lean.y;ci=self.vert(cent,basecol*1.27)
            tops=[]
            for m in range(5):
                for j in range(n):
                    a=start+m*n+j;b=start+m*n+(j+1)%n
                    if m<4:
                        self.face((a,b,b+n));self.face((a,b+n,a+n));
                        if m==3:tops.extend([(a,b,b+n),(a,b+n,a+n)])
                    else:self.face((a,b,ci));tops.append((a,b,ci))
            if major:
                # Patch islands follow contiguous top facets, rather than a green cap.
                for a,b,c in tops:
                    p0,p1,p2=[self.p[k] for k in (a,b,c)];N=(p1-p0).cross(p2-p0).normalized()
                    if N.z<.36:continue
                    for j in range(7):
                        t=u(0,1);P=p0.lerp(p1,t).lerp(p2,u(.04,.84));s=sin(P.x*6+P.y*2)+cos(P.y*9-.75)+.65*sin(P.x*12-P.y*4)
                        if s<.36:continue
                        radius=u(.034,.119)*min(rx+.36,1.05);col=moss.lerp(color('B3B958'),u(0,.55))*u(.78,1.05)
                        self.tuft(P,N,radius,col)
        for data in [[(0,0,-.125,1.03,.75,1.44,.25),(-.68,-.36,-.086,.47,.46,.67,-.3),(.78,.24,-.07,.49,.43,.75,.17)],[(.12,.06,-.142,.62,.59,1.98,-.29),(-.45,.18,-.108,.45,.5,1.21,.08),(.39,-.31,-.09,.43,.32,.81,-.26)],[(0,.04,-.1,1.34,.72,.66,.11),(.15,.035,.22,1.08,.69,.55,.07),(-.89,-.32,-.073,.48,.47,.43,-.18)]][idx]:slab(*data,True)
        for i in range(5):
            a=u(-pi,0);r=u(.092,.214);slab([1.09,.78,1.32][idx]*cos(a),.76*sin(a),-.05,r,r*u(.65,1),r*u(.82,1.52),a,False)
    def tuft(self,p,n,r,c):
        x=n.orthogonal().normalized();y=n.cross(x);a=len(self.p)
        for i in range(6):
            t=tau*i/6;self.vert(p+(x*cos(t)+y*sin(t))*r*self.u(.72,1.16)-n*.003,c*.71)
        self.vert(p+n*r*.42,c*1.14)
        for i in range(6):self.face((a+i,a+(i+1)%6,a+6))
        self.face(reversed(range(a,a+6)))
NAMES=['Oak','Fir','Rock','Spire','Shelf']
def produce(name,src):
    i=NAMES.index(name);g=Geo(71682+i)
    if i<2:
        (g.oak if not i else g.fir)();mats=[mat('Bark_WI'),mat(name+'_Fronds',src/(name+'Spray.png'))]
    else:g.stone(i-2);mats=[mat('Lichen_WI')]
    return g.mesh(name,mats,[6.18,6.95,1.46,1.91,.73][i]),dict(seed=71682+i,limbs=g.wood,sprays=g.sprays)
