"""R01 | authored support planes, in metres, +X east +Y north Z up.
Each row is a face x*a+y*b+z*c <= d; unequal offsets carve spalls.
The two flanks of a joint share the rock envelope, but not a cap or a foot.
"""
import numpy as np, itertools, math
from ground_field import smooth, sat, mix, noise
SEED=47129
names=['ROCK_A','ROCK_B','ROCK_C','Chip','Flake']
heights=[.83,2.38,1.36,.38,.23]
# Broad, stream-worn shoulders. A long polished face on the near side.
A=[(0,0,-1,.19),(-1,.07,-.18,1.37),(-.81,-.61,-.08,1.39),(-.32,-1,.12,1.01),(.18,-1,.03,.94),(.84,-.73,-.02,1.32),(1,-.13,.06,1.45),(.95,.54,.12,1.44),(.41,1,.09,1.09),(-.22,1,-.04,.93),(-.87,.67,.08,1.25),
   (.08,-.045,1,.789),(-.14,.035,1,.83),(-.47,-.18,1,1.14),(-.9,-.44,.76,1.51),(-.37,-.86,.87,1.34),(.04,-.51,1,1.09),(.65,-.64,.75,1.43),(.6,.13,1,1.31),(1,.26,.68,1.57),(.25,.69,1,1.28),(-.49,.8,.83,1.29),(-.03,-.76,-1,.72),(.93,.12,-1,1.17),(-.66,.36,-1,.86),(.16,.8,-1,.67)]
# A resistant high west shoulder and a downthrown east block. The joint opens upwards.
B=[(.04,.02,-1,.27),(-1,.16,.086,1.18),(-.89,-.54,.12,1.29),(-.44,-1,.105,1.18),(.13,-1,.19,1.09),(.78,-.72,.13,1.34),(1,-.14,.22,1.25),(.84,.49,.19,1.32),(.15,1,.04,1.03),(-.69,.84,.02,1.13),(-.06,-.85,-.5,.88),(.7,.2,-.6,.88),(-.91,-.26,-.6,1.03),(.11,.92,-.53,.91)]
J=(1,-.285,-.18)
B1=B+ [(*J,-.146),(.245,-.06,1,2.26),(-.17,.14,1,2.49),(-.68,-.6,1,2.97),(-1,.01,.56,2.09),(.19,-.76,1,2.54),(.21,.53,1,2.53),(.93,-.68,.04,.178),(-.15,-1,.53,1.83),(-.44,-.83,.31,1.43)]
B2=B+ [(-1,.285,.208,.119),(.32,-.074,1,1.994),(-.13,.04,1,1.86),(.94,-.12,.86,2.04),(.74,.38,.9,2.15),(-.45,-.82,.63,1.29),(-.68,.99,.09,.82),(.88,-.83,.38,1.59)]
# A tilted bed with a thin parallel slip on the near edge. Strike ~Y, dip to the east.
C=[(0,0,-1,.24),(-1,-.08,-.41,.92),(-.92,.51,-.24,1.05),(.23,1,.015,.82),(.72,.72,.05,1.05),(1,.06,.2,1.47),(.67,-.79,-.055,1.09),(-.16,-1,.105,.81),(-.75,-.79,-.26,.94),(.52,-.025,1,.882),(.38,.27,1,.982),(-.37,.06,1,1.81),(-.8,-.28,.18,1.25),(.72,.54,.88,1.2),(.1,.8,-.51,.61),(.86,-.37,-.55,1.07)]
C1=C+[(.115,-1,.087,.486),(.48,-.49,1,.983),(-.55,-.83,.43,1.31)]
C2=C+[(-.115,1,-.078,-.508),(.49,-.056,1,.668),(-.78,-.04,.03,.69),(.42,-.72,.64,.914)]
D=[(0,0,-1,.089),(.22,.12,1,.329),(-.67,-.24,1,.47),(.95,-.21,.72,.48),(.15,-1,.48,.34),(-1,.25,.25,.36),(.23,1,.3,.332),(.87,.78,.06,.352),(-.8,-.7,.12,.354),(1,.1,-.08,.413),(-.25,-.92,-.6,.29)]
E=[(0,0,-1,.068),(-.21,.17,1,.205),(-.98,.39,.16,.35),(-.76,-.63,.24,.34),(.14,-1,.34,.236),(1,-.16,.53,.364),(.59,.82,.37,.312),(-.16,1,.32,.22),(.71,.12,1,.345)]
forms=[[A],[B1,B2],[C1,C2],[D],[E]]

def hull(rows):
    p=np.asarray(rows,float);p=p/np.linalg.norm(p[:,:3],axis=1)[:,None];n=p[:,:3];d=p[:,3]
    combos=np.array(list(itertools.combinations(range(len(p)),3)));a=n[combos];good=np.abs(np.linalg.det(a))>1e-6
    v=np.linalg.solve(a[good],d[combos[good]][:,:,None])[:,:,0];v=v[np.max(v@n.T-d,axis=1)<1e-7];v=np.unique(v.round(7),axis=0)
    faces=[];ids=[]
    for j,w in enumerate(n):
        ii=np.where(abs(v@w-d[j])<2e-6)[0]
        if len(ii)<3:continue
        z=v[ii]-v[ii].mean(0);u=z[0]/np.linalg.norm(z[0]);t=np.cross(w,u);order=np.argsort(np.arctan2(z@t,z@u));faces.append(ii[order].tolist());ids.append(j)
    return v,faces,p[ids]

def sculpt(k):
    pts=[];polys=[];rng=np.random.default_rng(SEED+k)
    for side,rows in enumerate(forms[k]):
        v,faces,p=hull(rows);chips=[]
        for i,j in itertools.combinations(range(len(p)),2):
            edge=list(set(faces[i])&set(faces[j]));a,b=p[i],p[j]
            if len(edge)!=2 or min(a[2],b[2])<-.7 or a[:3]@b[:3]>.88:continue
            length=np.linalg.norm(v[edge[0]]-v[edge[1]]);r=rng.uniform(.44,1.51)
            if length<.22 or (r<.69 and k!=0):continue
            cut=a+r*b;cut[3]-=min(length*.095,[.044,.037,.031,.018,.012][k]*rng.uniform(.38,1.44));chips.append(cut)
        v,faces,p=hull([*rows,*chips]);polys.extend([[len(pts)+i for i in face] for face in faces]);pts.extend(v)
    v=np.array(pts);v[:,2]*=heights[k]/v[:,2].max();return v,polys

# Atlas per model. Each planar polygon has its own padded oblique projection;
# overscan evaluates the same solid mineral field, not unrelated neighbouring pixels.
def facets(v,faces,N):
    parts=[]
    for i,face in enumerate(faces):
        a=v[face];o=a.mean(0);b=a-o;n=np.cross(b,np.roll(b,-1,axis=0)).sum(0);n/=np.linalg.norm(n)
        e=np.roll(a,-1,axis=0)-a;u=e[np.argmax(np.linalg.norm(e,axis=1))];u/=np.linalg.norm(u);w=np.cross(n,u);uv=np.stack([b@u,b@w],1)
        parts.append((i,o,n,u,w,uv,uv.min(0),np.ptp(uv,axis=0)))
    parts.sort(key=lambda x:-x[-1][1]);scale=N*.75;pad=5
    while True:
        x=y=row=0;rect=[]
        for *_,span in parts:
            W,H=np.ceil(span*scale).astype(int)+2*pad
            if x+W>N:x=0;y+=row;row=0
            if W>N or y+H>N:break
            rect.append((x,y,W,H));x+=W;row=max(H,row)
        if len(rect)==len(parts):break
        scale*=.965
    uvout=[None]*len(parts)
    for (x,y,W,H),(i,o,n,u,w,uv,base,span) in zip(rect,parts):
        uvout[i]=((uv-base)*scale+(x+pad,y+pad))/N
        xx,yy=np.meshgrid(np.arange(W,dtype='f')+.5-pad,np.arange(H,dtype='f')+.5-pad)
        xyz=o+u*(xx/scale+base[0])[...,None]+w*(yy/scale+base[1])[...,None]
        yield (slice(y,y+H),slice(x,x+W)),xyz,n,i,uvout,scale

def pigment(k,xyz,n,i):
    x,y,z=xyz.transpose(2,0,1).astype('f');t=z/heights[k];h=[.09,.21,.51,.19,-.22][k];s=z+x*h-.052*y
    def cloud(scale,key):return .55*noise(x+.41*y+.13*z,y+.83*z,scale,key+k*53)+.45*noise(.74*x-.46*y,z-.17*x,scale,key+13+k*53)
    a=cloud(1.55,4);b=cloud(4.9,7);c=cloud(14,11);d=cloud(42,16);m=cloud(2.96,18)
    band=noise(.51*x+.27*y,s*5+.13*a+.086*b,2.36,22);stain=smooth((b+.3*c+.3*a-.18)*3)
    tone=np.array([155,151,143],dtype='f')+np.sin(i*31.437+k*4.1)*5+5*n[2]
    flat=tone+np.zeros_like(x)[...,None];base=flat+(17*a+10*b+5*c+3*d+6*band)[...,None]
    base+=stain[...,None]*[7,1,-6];base+=m[...,None]*[-3,1,9]
    # Interrupted thin quartz lenses, not drawn cracks.
    q=abs(s+.037*a+.014*b+.005*c-[.51,1.23,.48,.15,.08][k]);lens=smooth((.026-q)*69)*smooth((.24-m)*3)
    base+=lens[...,None]*[18,15,12]
    foot=smooth((.28-t+.14*b+.07*c)*3.1);base=mix(base,[89,78,62],.51*foot)
    if k in (1,2):
        gap=abs(x-.285*y-.18*z+.132) if k==1 else abs(.115*x-y+.082*z-.498)
        base*=1-(.3*smooth((.108-gap)*10))[...,None]
    moss=smooth((m+.38*c+.17*d+.15*a+.13*n[2]+.27*foot-.41)*5.5)
    base=mix(base,mix((100,115,63),(164,163,90),sat(.43+.59*b+.36*c+.23*d)),moss*.74)
    fleck=smooth((c+.53*d-.63)*8)*smooth((a+.18)*3);base+=fleck[...,None]*[19,19,12]
    rough=sat(.783+.061*b+.035*c+.083*moss-.122*foot-.09*lens)
    return flat,base,rough
