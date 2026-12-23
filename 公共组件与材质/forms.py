"""00A | meter meshes. Blender +X east, -Y south. Closed parts use CCW rings."""
import bpy,bmesh,math,random
from math import sin,cos,pi,tau
from mathutils import Vector as V
R=random.Random(42317)
def rgb(hex):
    return tuple(((int(hex[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(h):
    name='WI_'+h
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.diffuse_color=rgb(h);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=rgb(h);n.inputs['Roughness'].default_value=.84
    n.inputs['Specular IOR Level'].default_value=.23
    return m
class Shape:
    def __init__(self):self.v=[];self.f=[];self.c=[]
    def face(self,idx,h):self.f.append(tuple(idx)); self.c.append(h)
    def rings(self,rows,h,split=False):
        n=len(rows[0]);b=len(self.v)
        for row in rows:self.v.extend(row)
        self.face(range(b+n-1,b-1,-1),h)
        for k in range(len(rows)-1):
            for j in range(n):
                a=b+j;d=b+(j+1)%n
                if split:self.face([a,d,d+n],h);self.face([a,d+n,a+n],h)
                else:self.face([a,d,d+n,a+n],h)
            b+=n
        self.face(range(b,b+n),h)
    def loft(self,levels,h,n=10,spin=0):
        self.rings([[(x+rx*cos(tau*i/n+spin),y+ry*sin(tau*i/n+spin),z) for i in range(n)] for x,y,z,rx,ry in levels],h)
    def box(self,p,size,h,r=.012):
        x,y,z=p;u,v,w=[a/2 for a in size];r=min(r,u*.4,v*.4,w*.4)
        self.rings([[(x+a,y+b,z+c) for a,b in [(-U+r,-W),(U-r,-W),(U,-W+r),(U,W-r),(U-r,W),(-U+r,W),(-U,W-r),(-U,-W+r)]] for U,W,c in [(u-r*.6,v-r*.6,-w),(u,v,-w+r),(u,v,w-r),(u-r*.6,v-r*.6,w)]],h)
    def rod(self,a,b,r,s,h,n=8):
        a,b=V(a),V(b);z=(b-a).normalized();x=z.orthogonal().normalized();y=z.cross(x)
        self.rings([[p+q*(x*cos(tau*i/n)+y*sin(tau*i/n)) for i in range(n)] for p,q in [(a,r),(b,s)]],h)
    def gem(self,p,sz,h,rough=.06,sub=2):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
        bm.verts.index_update();base=len(self.v)
        for v in bm.verts:
            k=R.uniform(1-rough,1+rough);self.v.append(tuple(p[i]+sz[i]*v.co[i]*k for i in range(3)))
        for f in bm.faces:self.face([base+v.index for v in f.verts],h)
        bm.free()
    def obj(self,name,col):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
        colors=dict.fromkeys(self.c)
        for i,h in enumerate(colors):colors[h]=i;me.materials.append(mat(h))
        me.polygons.foreach_set('material_index',[colors[h] for h in self.c]);ob=bpy.data.objects.new(name,me);col.objects.link(ob);return ob

def person():
    q=Shape();skin='D89764';boot='493129';leather='79472D';wool='31606A';dark='243A44';hem='E2AC57';hair='553326';red='B84426'
    for a in [-1,1]:
        x=.118*a;t=.032*a
        q.box((x,t-.048,.052),(.167,.298,.104),boot,.023)
        q.loft([(x,t-.05,.075,.089,.15),(x,t-.046,.135,.085,.136),(x,t,.19,.074,.084),(x,t,.365,.087,.093)],leather)
        q.rod((x,t,.327),(x,t,.386),.098,.099,boot,10)
        q.loft([(x,t,.35,.076,.08),(x,t,.52,.094,.092),(x,.01,.77,.108,.12),(x*.8,0,.94,.113,.126)],dark)
        q.rod((a*.216,0,1.326),(a*.301,-.012,1.067),.112,.085,wool,10)
        q.gem((a*.216,0,1.31),(.116,.128,.111),wool,0)
        q.rod((a*.30,-.012,1.09),(a*.331,-.089,.887),.082,.056,'C5B088',10)
        q.rod((a*.323,-.069,.946),(a*.336,-.095,.884),.071,.065,leather)
        q.gem((a*.334,-.112,.825),(.06,.071,.088),skin,0)
        q.gem((a*.148,0,1.604),(.038,.033,.052),skin,0)
    q.loft([(0,0,.729,.268,.186),(0,0,.82,.249,.176),(0,0,1.02,.20,.146),(0,0,1.28,.258,.167),(0,0,1.36,.243,.146),(0,0,1.425,.124,.10)],wool,12)
    q.loft([(0,0,.747,.268,.187),(0,0,.769,.266,.186)],hem,12)
    q.loft([(0,0,.981,.218,.164),(0,0,1.057,.218,.159)],boot,12)
    q.box((0,-.166,1.018),(.095,.025,.065),hem);q.box((.21,-.09,.96),(.13,.106,.15),leather,.023)
    q.rod((0,0,1.365),(0,0,1.55),.091,.092,skin)
    q.loft([(0,-.01,1.357,.19,.167),(0,0,1.417,.231,.185),(0,0,1.476,.15,.13)],red,12)
    q.rod((-.078,-.166,1.429),(-.15,-.171,1.19),.06,.03,red,5)
    q.loft([(0,-.049,1.469,.077,.086),(0,-.032,1.52,.133,.13),(0,-.018,1.624,.154,.155),(0,0,1.73,.135,.131)],skin,12)
    q.gem((0,-.168,1.565),(.028,.036,.036),skin,0,1)
    for a in [-1,1]:
        q.gem((.064*a,-.157,1.61),(.014,.012,.017),boot,0,1)
        q.rod((.036*a,-.164,1.637),(.093*a,-.145,1.641),.01,.007,hair,5)
        q.gem((.138*a,0,1.663),(.033,.077,.075),hair,0)
    q.loft([(0,.051,1.641,.156,.132),(0,.005,1.713,.178,.19),(-.03,0,1.778,.132,.139),(-.047,.007,1.8,.058,.063)],hair,12)
    q.gem((0,.105,1.612),(.148,.091,.13),hair,0);q.gem((-.072,-.135,1.709),(.106,.055,.053),hair,.04)
    return q

def rock(i):
    q=Shape();u,v,w=[(1.19,.88,1.24),(.84,.71,1.69),(1.41,.76,.65)][i];n=[8,7,9][i];angles=[(tau*j/n+R.uniform(-.12,.12),R.uniform(.82,1.16)) for j in range(n)]
    rows=[]
    for z,r,shift in [(0,.82,0),(.23,1,0),(.78,.83,.11),(1,.53,.21)]:
        rows.append([(u*(shift+r*k*cos(a)),v*r*k*sin(a),w*z*(1+.135*cos(a+.94*i)+R.uniform(-.055,.055))) for a,k in angles])
    q.rings(rows,['79817E','626D70','968D78'][i],True)
    # Triangulate top around a slightly lifted interior point.
    top=q.f.pop();q.c.pop();q.v.append((.21*u,0,w*1.06))
    for j in range(n):q.face([top[j],top[(j+1)%n],len(q.v)-1],['9DA28B','828C87','ABA389'][i])
    return q

def tree(i):
    q=Shape();b='67462E';q.loft([(0,0,0,.41,.37),(.05,0,.52,.274,.261),(-.09,.04,1.76,.219,.2),(.11,0,3,.158,.154),(0,0,4.8,.078,.08)],b,9)
    for j in range(6):
        a=j*2.4;q.rod((.03,0,.52),(.54*cos(a),.54*sin(a),.076),.178,.072,b,6)
    if not i:
        for j in range(7):
            a=j*2.4;u=cos(a);v=sin(a);z=3.09+.29*(j%3);k=1.22 if j%2 else 1.43
            q.rod((-.065,0,1.45+.15*(j%4)),(.87*u,.87*v,z-.67),.16,.11,b)
            q.rod((.87*u,.87*v,z-.69),(k*u,k*v,z+.28),.113,.05,b)
            q.gem((k*u,k*v,z+.29),(1.19,1.13,1.11),['577F39','69903C','769D39','487639'][j%4],.165)
            q.gem((1.92*u,1.92*v,z+.37),(.71,.69,.62),'87A743' if j%2 else '69903C',.16)
        for j in range(4):
            a=j*1.57+.23;q.gem((cos(a)*.82,sin(a)*.77,4.62+.22*sin(2*a)),(1.42,1.29,1.13),['80A23B','90AF43','739631','719735'][j],.141)
        q.gem((-.26,.01,5.19),(1.22,1.27,.94),'9CB846',.12)
    else:
        for j in range(6):
            z=1.18+.78*j;r=1.76-.214*j;n=13;rows=[]
            for h,k in [(0,.61),(.19,1),(.83,.68),(2.04 if j<5 else 1.87,.036)]:
                rows.append([(cos(a)*r*k*R.uniform(.85,1.12),sin(a)*r*k*R.uniform(.85,1.12),z+h+(.17*sin(7*a) if k>.5 else 0)) for a in [tau*l/n+j*.72 for l in range(n)]])
            q.rings(rows,['245644','285E48','326746','38754D','548045','759843'][j],True)
    return q

def span():
    q=Shape();wood='775033';edge='A47445';tie='51382B';iron='444442'
    for y in [-1.06,0,1.06]:q.box((0,y,-.077),(7.65,.235,.291),wood,.025)
    for i in range(30):
        x=(i-14.5)*.27;q.box((x,0,.121),(.261,2.69+R.uniform(-.053,.059),.13),R.choice(['B9834E','C39159','B37B48','AD7546']),.013)
        for a in (-1,1):q.rod((x,a*1.037,.185),(x,a*1.037,.193),.024,.022,iron,6)
    for x in [-3.69,-1.85,0,1.85,3.69]:
        q.box((x,0,-.197),(.237,2.88,.178),tie)
        for a in [-1,1]:
            y=a*1.25;q.box((x,y,.434),(.187,.186,1.422),wood,.021)
            q.box((x,y,1.14),(.216,.211,.072),edge)
            for z in [.383,1.007]:q.box((x,y,z),(.203,.207,.065),tie)
            if abs(x)==1.85:
                q.rod((x,y,-.99),(x,y,.06),.148,.142,tie,9)
                for d in [-1,1]:q.rod((x,y,-.571),(x+.67*d,y,-.077),.079,.079,wood,6)
    for a in [-1,1]:
        q.box((0,a*1.218,.959),(7.67,.13,.129),edge,.014)
        q.box((0,a*1.24,.543),(7.52,.086,.08),wood)
        for j in range(2):q.box((a*(4.16+j*.23),0,.055-.027*j),(.23,2.59,.11-.054*j),edge)
    return q
