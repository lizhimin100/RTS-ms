import bpy,math,random
from mathutils import Vector,Matrix
from math import sin,cos,pi

def props():
    man=bpy.data.materials.new('Alder & Iron | vertex pigment');man.use_nodes=True
    nt=man.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.84
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Color';nt.links.new(vc.outputs[0],bs.inputs['Base Color'])
    out={};rng=random.Random(313);U=rng.uniform
    v=[];f=[];colors=[]
    def face(ids,c,fac=1):
        f.append(ids);colors.extend([tuple(min(1,(int(c[i:i+2],16)/255)**2.2*fac) for i in range(0,6,2))+(1,)]*len(ids))
    def bar(p,q,r,c,n=8,top=None,end=None):
        idx=len(v);p=Vector(p);q=Vector(q);R=(q-p).to_track_quat('Z','Y').to_matrix()
        for pt,rad in [(p,r),(q,r if top is None else top)]:
            a,b=rad if type(rad)==tuple else (rad,rad)
            for j in range(n):
                t=2*pi*(j+.5)/n;v.append(pt+R@Vector((a*cos(t),b*sin(t),0)))
        for j in range(n):
            a=idx+j;b=idx+(j+1)%n;face([a,b,b+n,a+n],c,U(.74,1.12))
        face(list(reversed(range(idx,idx+n))),c);face(list(range(idx+n,idx+2*n)),end or c)
    def save(name):
        m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();m.materials.append(man)
        a=m.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER');a.data.foreach_set('color',[k for col in colors for k in col]);out[name]=m
        v.clear();f.clear();colors.clear()
    bark='744129';cut='E3B978';wood='AD6938';gold='D9A542';metal='465059'
    for broken in [0,1]:
        for x in [-1.5,1.5]:
            h=U(1.18,1.37) if x<0 or not broken else .64
            bar((x,0,-.2),(x+.04,0,h),.142,bark,7,.116,cut)
            for j in range(3):bar((x+.03,0,h-.13-j*.037),(x+.03,0,h-.1-j*.037),.13,'D0AA66')
        for i in range(2):
            z=.45+i*.46
            bar((-1.72,-.13,z),(1.72,-.13,z+.03) if not broken else (1.18-i*.42,-.14,.075),.118,wood,4,.10,cut)
        save('SplitFence' if broken else 'Fence')
    bar((0,0,-.2),(0,0,2.96),.072,bark,9,.05,cut);bar((0,0,2.92),(0,0,3.15),.106,gold,7,.001)
    bar((-.66,0,2.72),(.66,0,2.72),.045,wood)
    start=len(v)
    for k in range(6):
        for j in range(5):
            t=k/5;s=(j-2)/4;v.append((s+.17*t*t,-.06+.11*sin(t*7+s*3)*t,2.71-t*(1.33-.5*abs(s))))
    for k in range(5):
        for j in range(4):
            a=start+k*5+j;face([a+5,a+6,a+1,a],gold if k in [0,4] else '215286' if j in [0,3] else '3378B2')
    for h in [.16,.52,2.9]:bar((0,0,h),(0,0,h+.07),.093,metal)
    save('Pennon')
    for j in range(9):
        x,y=U(-.4,.4),U(-.42,.42);z=U(.32,.74);r=U(.22,.41);c=rng.choice(['57763A','7C993B','6B9331','538344','8DAA4F'])
        bar((x,y,-.015),(x,y,z*.71),r*.65,c,7,r);bar((x,y,z*.71),(x+.06,y,z),r,c,7,r*.51,'97B644')
    save('Hazel')
    bar((-1.7,0,.27),(1.52,.09,.315),.315,bark,10,.25,cut);bar((1.52,.09,.315),(1.535,.09,.315),.17,wood,9,.17,wood)
    bar((.47,.02,.32),(.72,-.4,.76),.12,bark,7,.072,cut);bar((-.92,.03,.31),(-1.23,.33,.79),.13,bark,8,.079,cut)
    for x in [-1.3,-1.08,-.31,.2,.35]:bar((x,.05,.56),(x+.23,.05,.58),(.15,.075),'6A833A',7,.043)
    save('FallenAlder')
    bar((0,0,-.18),(.05,0,1.61),.106,bark,7,.11,cut)
    bar((-.65,-.11,1.17),(.69,-.11,1.22),(.083,.225),wood,4,(.083,.225),cut)
    bar((.49,-.2,1.21),(.84,-.2,1.22),.246,cut,3,.007)
    for h in [.4,.51,1.47]:bar((.02,0,h),(.02,0,h+.06),.14,metal)
    save('Waypost')
    bar((0,0,-.12),(0,0,.86),.49,'858478',5,.35,'BAB39C');bar((0,0,.86),(0,0,.98),.35,'AAA995',5,.24,'CEC6A7');bar((0,0,.64),(0,0,.71),.39,'E8C574',5,.38)
    save('Milestone')
    bar((0,0,-.04),(0,0,.9),.69,'94562F',4)
    for y in [-.49,.49]:
        for h in [.07,.83]:bar((-.51,y,h),(.51,y,h),.092,'CB8A4C',4)
        for x in [-.44,.44]:bar((x,y,0),(x,y,.9),.092,'CB8A4C',4)
        bar((-.4,y,.12),(.4,y,.79),.09,'BD8043',4)
    for i in range(5):bar((i*.19-.38,-.49,.91),(i*.19-.38,.49,.91),(.126,.046),wood,4)
    save('ProvisionBox')
    bar((0,0,-.035),(0,0,.48),.34,wood,12,.41);bar((0,0,.48),(0,0,.97),.41,wood,12,.34,cut)
    for h,r in [(.065,.377),(.4,.415),(.7,.392),(.88,.372)]:bar((0,0,h),(0,0,h+.055),r,metal,12)
    save('Cask');return out
