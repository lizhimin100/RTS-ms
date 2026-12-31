"""World-coordinate G01A surface compositor. No Blender node dependency on export."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def sat(x):return np.clip(x,0,1)
def sm(x):
    t=sat(x);return t*t*(3-2*t)

def bake(root,out,kind,W,D,slots,roots):
    seed=7743+kind
    rng=np.random.default_rng(seed)
    ppm=32
    w=2*W*ppm;h=2*D*ppm
    def noise(radius):
        im=Image.fromarray(rng.integers(0,256,(int(2*D/radius)+2,int(2*W/radius)+2),'uint8'))
        return np.asarray(im.resize((w,h),Image.Resampling.BICUBIC))
    n1,n2,n3,n4=[noise(r) for r in [5.3,1.8,.6,.14]]
    stamps=Image.new('L',(w,h));pen=ImageDraw.Draw(stamps)
    for x,y,r in roots:
        a=(x+W)*ppm;b=(D-y)*ppm;c=r*ppm
        pen.ellipse((a-c,b-c*.84,a+c,b+c*.84),fill=240)
    stamps=np.asarray(stamps.filter(ImageFilter.GaussianBlur(.42*ppm)))
    src=[np.concatenate([np.asarray(Image.open(root/'候选交付'/'G01A'/(name+'_'+s+'.png')).convert('RGB'))[:,:,channels] for s,channels in [('Base',[0,1,2]),('ORM',[1])]],axis=2) for name in ['Grass','Dry','Wet']]
    base=np.empty((h,w,3),'uint8');orm=np.empty_like(base);mask=np.empty_like(base)
    orm[:,:,0]=255;orm[:,:,2]=0
    x=(np.arange(w,dtype='f')[None,:]+.5)/ppm-W
    for i in range(0,h,96):
        sl=slice(i,i+96)
        y=D-(np.arange(i,min(i+96,h),dtype='f')[:,None]+.5)/ppm
        big,mid,fine,grit=[(v[sl].astype('f')-128)/128 for v in [n1,n2,n3,n4]]
        earth=stamps[sl].astype('f')/255
        warp=.59*mid+.24*fine+.12*grit
        # continuous sampling, mirrored at tile edges, with independent domain distortion
        def sample(k):
            u=(x+.34*big+.17*mid+.021*fine)*(82+7*k)+101*k
            v=(y+.33*mid-.14*big+.024*grit)*(88+9*k)+77*k
            return src[k][np.abs((v.astype('i')%1022)-511),np.abs((u.astype('i')%1022)-511)].astype('f')
        grass,dry,wet=map(sample,range(3))
        grass[:,:,:3]*=[.85,.945,1.07]
        dry[:,:,:3]*=[.97,1.03,1.1]
        edge=sm((np.abs(y)-7.5+warp)/6)
        shade=.14*edge+.10*sm((y-13)/5)+.17*earth
        dirt=.21*sm(.14+.57*big+.48*warp)+.04
        damp=.15*sm(.5+big+.52*warp)*edge+.18*earth
        if kind==0:
            street=sm((1.32-np.abs(y-.19*np.sin(x*.36))+warp*.82)/1.06)
            dirt+=.87*street
            for a,b in slots:
                d=((np.abs((x-a)/3.22))**5+(np.abs((y-b)/3.02))**5)**.2
                plot=sm((1.16-d+.075*warp)/.31)
                track=sm((1.61-np.abs(x-a)+warp*.65)/1.19)*sm((2.72-np.abs(y-np.sign(b)*1.84)))
                dirt=np.maximum(dirt,.075+plot*(.62+.11*big+.07*mid)+.54*track)
            dirt+=.27*sm(1-(np.abs(x)-20)**2*.26)*sm((9-np.abs(y))/3)
        elif kind==1:
            dirt+=.34*np.exp(-(y*.35+.15*np.sin(x*.5))**2-(x/21)**2)*sm(.88+big+.6*warp)
            grass[:,:,:3]*=[.95,1,1.08]
        elif kind==2:
            bank=sm((y-7.7+.9*mid+1.2*big)/3)
            dirt+=.53+.31*big+.21*warp+.32*sm(1-(y/6)**2)-.28*sm((-y-10)/6)
            damp+=bank*(.29+.24*big+.15*mid)+.18*sm(big+.6*mid)*edge
            dry[:,:,:3]*=[.955,.971,.967]
            grass[:,:,:3]*=[1.08,.94,.96]
            peb=sm((grit+.51*fine-.78)*6)*sm(.74+mid+.51*big)*(.45+.55*edge)
            dry[:,:,:3]+=peb[:,:,None]*np.array([-22,-7,6],dtype='f')
        else:
            track=1.57*np.sin(.162*x+.31)+.52*np.sin(.29*x-1.1)
            d=np.abs(y-track-.23*mid-.17*big)
            lane=sm((3.11+.55*big+.7*warp-d)/1.09)
            dirt=np.maximum(dirt,lane*(.945-.41*sm((.78-d+.19*mid+.1*grit)/.68)))
            trench=sm((.36-np.abs(d-1.01)+.09*warp)/.26)*sm(.93+mid*.43+fine*.19)
            damp+=.43*trench
            verge=sm((.71-np.abs(d-2.7+.32*big)+.29*warp)/.55)*sm(.42+mid+fine*.53)
            shade+=trench*.051+.03*verge
            stone=sm((grit+.37*fine-.44)*6)*verge
            dirt+=verge*.36+stone*.65
            dry[:,:,:3]+=stone[:,:,None]*np.array([-47,-20,16],dtype='f')
            grass[:,:,:3]*=[.91,.96,1.11]
        dirt=sat(dirt+.62*earth+.06*warp);damp=sat(damp)
        col=grass+(dry-grass)*dirt[:,:,None];col+=(wet-col)*damp[:,:,None]
        col[:,:,:3]*=(1-shade+.062*big+.031*mid+.018*fine+.01*grit)[:,:,None]
        col[:,:,:3]+=np.array([-6,-1,9],dtype='f')*edge[:,:,None]
        base[sl]=np.clip(col[:,:,:3],0,255).astype('uint8');orm[sl,:,1]=col[:,:,3].astype('uint8')
        mask[sl]=(np.stack([(1-dirt)*(1-damp),dirt*(1-damp),damp],axis=-1)*255).round().astype('uint8')
    for arr,s in [(base,'Base'),(orm,'ORM'),(mask,'G_D_W')]:Image.fromarray(arr).save(out/('Ground_'+s+'.png'),compress_level=3)
