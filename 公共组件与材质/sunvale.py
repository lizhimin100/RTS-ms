"""Sunvale / F00C. Source meshes, separate from preview dressing."""
from woodland import *
from mathutils import noise

def renew_tree(ob,name):
    me=ob.data.copy();me.name='C_'+name;fir=name=='Fir';t=me.color_attributes['Tint'];leaf=me.materials[1].copy();me.materials[1]=leaf;leaf.name=name+'_Bounce'
    # Small constant tint approximates scattered light inside leaf clusters. Portable glTF PBR.
    b=leaf.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(*color('203B26' if fir else '2D4018'),1);b.inputs['Emission Strength'].default_value=.63 if fir else .39
    fol={i for f in me.polygons if f.material_index==1 for i in f.vertices}
    for i in fol:
        p=me.vertices[i].co;c=V(t.data[i].color[:3]);k=sat(p.z/(6.95 if fir else 6.18));c=c*(1.43-.34*k if fir else 1.15-.18*k);c=c.lerp(color('5F904F' if fir else '76963D'),.17 if fir else .1);t.data[i].color=(*c,1)
    me.update();return me

def stone(idx):
    g=Geo(35041+idx);u=g.u;h=[1.21,1.87,.69][idx]
    # Start from half-spaces of a tipped fractured wedge. Intersect faces and shear apart along a joint.
    def cut(faces,n,dist):
        n=V(n);new=[];cap=[]
        for row in faces:
            q=[]
            for a,b in zip(row,row[1:]+row[:1]):
                s=a.dot(n)-dist;t=b.dot(n)-dist
                if s<=0:q.append(a)
                if (s<0<t) or (t<0<s):
                    p=a.lerp(b,s/(s-t));q.append(p)
                    if all((p-v).length>.0001 for v in cap):cap.append(p)
            if len(q)>2:new.append(q)
        if len(cap)>2:
            c=sum(cap,O.copy())/len(cap);e=n.orthogonal().normalized();w=n.normalized().cross(e)
            cap.sort(key=lambda p:math.atan2((p-c).dot(w),(p-c).dot(e)));new.append(cap)
        return new
    def wedge(x,y,rx,ry,rise,angle,grade,main=False):
        e=radial(angle);w=Z.cross(e);arr=[]
        for si in [-1,1]:
            for n in [Z*si,V((si,0,0)),V((0,si,0))]:
                a=n.orthogonal().normalized()*2;b=n.cross(a);arr.append([2*n+a+b,2*n-a+b,2*n-a-b,2*n+a-b])
        for j in range(7):
            a=j*tau/7+u(-.15,.15);arr=cut(arr,(cos(a),sin(a),u(.06,.52)),u(.8,1.04))
        for n,d in [((0,0,-1),.23),((grade,.145,1),.85),((-.67,-.035,1),1.04),((.02,.74,1),1.08),((-.13,-.77,1),1.13),((.96,-.34,.84),1.064),((-.94,-.56,.37),1.032)]:arr=cut(arr,n,d)
        parts=[(arr,0)]
        if main:
            normal=V((.86,.41,-.42)) if idx!=2 else V((.21,-.12,1));d=.14 if idx!=2 else .38
            parts=[(cut(arr,normal,d-.012),0),(cut(arr,-normal,-d-.012),1)]
        tint=u(.91,1.05);cold=color('616B70');warm=color('ADA28F');mix=u(.3,.63);base=cold.lerp(warm,mix)*tint
        for fs,k in parts:
            for face in fs:
                pts=[V((x,y,-.058))+e*(p.x*rx+.02*k)+w*(p.y*ry+.046*k)+Z*(rise*(p.z-.115*k)) for p in face];a,b,c=pts[:3];norm=(b-a).cross(c-a).normalized();fshade=u(.95,1.045)*(.95+.14*norm.z);cen=sum(pts,O.copy())/len(pts)
                def vertex(p):
                    f=noise.noise(p*3.6)+.45*noise.noise(p*10.7);z=p.z;exposure=sat(.53+.46*norm.z+.12*f);col=base.lerp(color('C8BCA2'),.34*exposure)*fshade
                    col*=.62+.37*sat((z+.035)/.42)+.063*f+.045*sin(31*(z+.29*p.x+.18*p.y)+.4*f)
                    moss=sat((f+.55*norm.z+.15*sin(p.y*5+p.x*4)-.29)*2.55)*(.73 if main else .38)
                    col=col.lerp(color('7E9245')*(.71+.36*exposure),moss);col=col.lerp(color('635A3F'),.42*sat(1-z*6));return g.vert(p,col)
                def tri(a,b,c,l):
                    if (b-a).cross(c-a).length<.0000002:return
                    if l:
                        ab=(a+b)/2;bc=(b+c)/2;ca=(c+a)/2
                        for f in [(a,ab,ca),(ab,b,bc),(ca,bc,c),(ca,ab,bc)]:tri(*f,l-1)
                    else:g.face([vertex(p) for p in (a,b,c)])
                for a,b in zip(pts,pts[1:]+pts[:1]):tri(a,b,cen,2 if main and norm.z>-.35 else 0)
    for slab in [[(-.13,.08,1.28,.87,1.12,.35,.48),(.56,-.43,.74,.39,.5,.51,.36),(-.83,.49,.58,.36,.74,.43,.49)],[(.1,.05,.92,.7,1.75,-.28,-.54),(-.61,.21,.54,.48,.95,-.26,-.42),(.37,-.48,.55,.41,.54,-.31,-.41)],[(0,.03,1.49,.87,.75,-.06,.22),(-.72,-.43,.75,.5,.36,-.1,.26)]][idx]:wedge(*slab,main=slab[0] in [-.13,.1,0])
    for j in range(4):
        a=u(-2.98,-.18);r=u(.139,.33);wedge(cos(a)*[1.21,.91,1.34][idx],sin(a)*.8,r,r*.78,r*u(.84,1.42),a,.36)
    me=g.mesh('Rift'+str(idx),[mat('C_Gneiss')],h);me.name='C_'+NAMES[2+idx]
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002);bm.to_mesh(me);bm.free();me.update();me.color_attributes.active_color=me.color_attributes.get('Tint');return me
