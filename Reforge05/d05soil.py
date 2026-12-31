"""05 terrain: export indexed glTF with tiled PBR, linear colour and grass/dry/wet splat.
All coordinates inside the generator are east, north, up (m). No sidecar textures.
"""
import math, struct, io, json, random
from pathlib import Path
from math import sin,cos,exp,pi
import numpy as np
from PIL import Image

def clamp(t): return max(0,min(1,t))
def ramp(t):
    t=clamp(t);return t*t*(3-2*t)
def wave(x,y):return .49*sin(.53*x+.29*y)+.28*cos(.84*x-.67*y)+.23*sin(1.76*y+.12*x)

def height(x,y,canyon):
    if y<=9:return 0.
    n=wave(x,y)
    if canyon:
        return ramp((y-10.9)/4.65)*(1.16+.36*n)+ramp((y-17.4)/4.6)*(3.8+.78*n)+ramp((y-23.5)/3.5)*(1.16+.77*n)
    return ramp((y-12.55)/6.8)*(1.28+.74*sin(x*.21)+.55*n)+ramp((y-19.35)/8)*(1.72+1.02*sin(.24*x+1.14)+.52*n)

def paint(x,y,d,canyon,rng):
    n=wave(x,y);m=wave(x*.49+1.5,y*.85);r=rng.uniform(-1,1)
    if canyon:
        wet=.78*ramp((y-6.7+m*1.36+n*.63+.39*r)/4.9)+.05*ramp((y-1)/6)
        grass=.025+.52*ramp((-y-7.9+2.7*n+1.2*m)/6.5)+.15*ramp(m+.7*n+.25*r-.35)
        dry=1-grass
        v=.94+.042*n+.067*m+.03*r
        colors=((157,150,83),(192,148,100),(113,91,78))
    else:
        offset=.55*m+.32*n+.33*r
        lane=ramp((5.-d+offset)/1.52)
        rut=exp(-((d-1.16)/.265)**2)*clamp(.93+.18*m+.11*n+.08*r)
        verge=exp(-((d-4.36)/.57)**2)*clamp(.74+.42*m+.19*r)
        dry=clamp(.036+.21*ramp(m+.6*n+.17*r+.17)+lane*(1-.21*exp(-(d/.52)**2))+.56*verge)
        wet=clamp(.62*rut+.085*lane+.2*ramp(.48+m+n+.27*r)*ramp((y-8)/6))
        grass=1-dry
        v=.96+.063*n+.06*m+.021*r-.11*rut-.105*ramp((abs(y)-9)/8)
        colors=((142,173,88),(207,162,109),(123,89,62))
    weights=np.array((grass*(1-wet),dry*(1-wet),wet))
    return (weights@np.array(colors))*v,weights

def terrain(path,canyon):
    rng=random.Random(88344+int(canyon));u=rng.uniform
    xs=np.linspace(-40,40,113)
    # Dedicated rows follow both wheel grooves and both verges; outer rows lock at +/-9m.
    edge=[.48,.86,1.04,1.28,1.48,2.23,3.01,3.63,3.95,4.36,4.72,5.13,6.1,7.5,9]
    core=np.linspace(-9,9,31) if canyon else [-a for a in edge[::-1]]+[0]+edge
    rows=[-32,-27,-23,-19,-16.5,-14.5,-13,-11.5,-10]+list(core)+[10,11,12,13,14,15,16,17,18,19,20,21,22.5,24,26,29,32 if canyon else 36]
    verts=[];colors=[];weights=[];faces=[];stone_count=0
    def vert(x,y,d):
        c,w=paint(x,y,abs(d),canyon,rng);colors.append(c);weights.append(w);verts.append((float(x),float(y),height(x,y,canyon)));return len(verts)-1
    for j,d in enumerate(rows):
        for i,x0 in enumerate(xs):
            x=x0+(u(-.057,.057) if i not in [0,len(xs)-1] else 0.)
            y=d
            if abs(d)<9:
                if canyon:y+=u(-.17,.17)
                else:
                    track=.83*sin(.136*x+.54)+.36*sin(.291*x-1.24)+.11*sin(.58*x)
                    y+=track*ramp((9-abs(d))/3.8)+u(-.033,.033)
                    if 3.6<=abs(d)<=4.8:y+=.14*sin(.67*x)+.075*cos(1.43*x)+u(-.04,.04)
            vert(x,y,d)
    def quad(a,b,c,d):
        faces.extend([(a,b,c),(a,c,d)] if rng.random()<.5 else [(a,b,d),(b,c,d)])
    for j,d in enumerate(rows[:-1]):
        for i in range(len(xs)-1):
            a=j*len(xs)+i;b=a+1;c=b+len(xs);e=c-1
            verge=3.94<=abs((d+rows[j+1])*.5)<=4.72
            x,y,z=verts[a]
            chance=(.055+.121*ramp(.24+wave(x,y)+.25*wave(x*.4,y))) if canyon else (.74+.21*sin(.72*x+1.6*y) if verge else .0)
            if abs(d)>8.8 or rng.random()>chance:quad(a,b,c,e);continue
            # Replace (not overlay) a cell with a flat, irregular inlaid cobble.
            ring=[a,b,c,e];inside=[];stone_count+=1
            tone=u(.83,1.03) if not canyon else u(.84,1.01)
            for k,o in enumerate(ring):
                inset=u(.1,.29) if not canyon else u(.13,.41)
                p=(1-inset*2)*np.array(verts[o])+inset*2*np.mean([verts[q] for q in ring],axis=0)
                idx=vert(p[0],p[1],d);inside.append(idx)
                colors[idx]=np.array([163,151,128] if canyon else [169,159,140])*tone*(.95+.08*(k>=2))
                weights[idx]=np.array([.06,.78,.16])
            for k in range(4):quad(ring[k-1],ring[k],inside[k],inside[k-1])
            quad(*inside)
    assert len(faces)<=25000
    points=np.array(verts);tri=np.array(faces)
    normal=np.cross(points[tri[:,1]]-points[tri[:,0]],points[tri[:,2]]-points[tri[:,0]])
    assert normal[:,2].min()>0,normal[:,2].min()
    normals=np.zeros_like(points)
    for idx in range(3):np.add.at(normals,tri[:,idx],normal)
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    def gl(v):return np.stack([v[:,0],v[:,2],-v[:,1]],axis=1)
    data=bytearray();views=[];access=[];materials=[];images=[];textures=[];prim=[]
    def store(raw):
        data.extend(b'\0'*(-len(data)%4));views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)));data.extend(raw);return len(views)-1
    def attr(arr,index=False):
        a=np.array(arr,dtype='<u2' if index else '<f4');typ='SCALAR' if index else 'VEC'+str(a.shape[1])
        access.append(dict(bufferView=store(a.tobytes()),componentType=5123 if index else 5126,count=len(a),type=typ,min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist()));return len(access)-1
    channels=np.array(weights);target=np.array(colors)
    tint=np.clip((target/233)**2.2,0,1)
    uv=np.stack([(points[:,0]+.143*np.sin(.51*points[:,1]))/5.78,(-points[:,1]+.123*np.sin(.37*points[:,0]))/5.78],axis=1)
    attributes=dict(POSITION=attr(gl(points)),NORMAL=attr(gl(normals)),TEXCOORD_0=attr(uv),COLOR_0=attr(tint),COLOR_1=attr(channels))
    dominant=np.argmax(channels[tri].mean(axis=1),axis=1)
    for i,substrate in enumerate(('Grass','Dry','Wet')):
        ix=tri[dominant==i];assert len(ix),substrate
        prim.append(dict(attributes=attributes,material=i,indices=attr(ix.flatten(),True)))
        for suffix in ('Base','ORM'):
            key=substrate+'_'+suffix;src=Image.open(Path('候选交付/G01A')/(key+'.png')).convert('RGB');buf=io.BytesIO()
            if suffix=='Base':
                # Keep each G01A tile's high-frequency grain. Move mean hue into COLOR_0
                # so adjacent primitives share the same low-frequency boundary values.
                pix=np.asarray(src).astype('f');pix=(pix-pix.mean(axis=(0,1)))*1.55+233
                src=Image.fromarray(np.clip(pix,0,255).astype('uint8'))
            src.save(buf,format='PNG');images.append(dict(name='G01A_'+key,mimeType='image/png',bufferView=store(buf.getvalue())));textures.append(dict(source=len(images)-1,sampler=0))
        materials.append(dict(name='G01A_'+substrate,pbrMetallicRoughness=dict(baseColorTexture=dict(index=i*2),metallicRoughnessTexture=dict(index=i*2+1))))
    node=path.stem
    doc=dict(asset=dict(version='2.0',generator='WI 05 ground'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=node,mesh=0)],meshes=[dict(name=node,primitives=prim,extras=dict(COLOR_1='Grass Dry Wet linear splat'))],materials=materials,samplers=[dict(wrapS=10497,wrapT=10497,minFilter=9987,magFilter=9729)],textures=textures,images=images,accessors=access,bufferViews=views,buffers=[dict(byteLength=len(data))])
    raw=json.dumps(doc,separators=(',',':')).encode();raw+=b' '*(-len(raw)%4);data.extend(b'\0'*(-len(data)%4))
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(raw)+len(data),len(raw),0x4E4F534A)+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(node,len(tri),'triangles',stone_count,'inlays',np.bincount(dominant),flush=True)
    return len(tri),stone_count

if __name__=='__main__':
    for subtype in ('Canyon','Trail'):
        n='Battle_Forest_'+subtype;folder=Path('Reforge05/Scenes')/n;folder.mkdir(parents=True,exist_ok=True);f=folder/(n+'_Terrain.glb')
        if not f.exists():terrain(f,subtype=='Canyon')
