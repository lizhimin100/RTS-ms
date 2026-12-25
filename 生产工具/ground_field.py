"""River coordinates (x east, y north). Continuous in metres. No cell-local UV resets."""
import numpy as np, struct, zlib, math
from numpy import sin,cos,exp,maximum as mx,minimum as mn
X,Y,L=-20,-16,32
SEED=17261
# These colour stops are in sRGB byte space. Mix texture artwork before linear lighting.
shade=(79,133,72); meadow=(142,177,78); sun=(191,195,90)
loam=(170,120,79); ochre=(212,166,105); silt=(115,81,62); clay=(154,116,78)

def river(y):return (4.7*sin(.236*y)+1.45*sin(.49*y))*(1-exp(-.042*y*y))
def half(y):return 2.69+.36*sin(y*.6)+.64*(1-cos(.36*y))+.13*sin(y*2.32)
def distance(x,y):return abs(x-river(y))-half(y)
def path(x):return (1-exp(-mx(0,abs(x)-4)**2*.055))*(3.2*sin(.33*x-1.63)+.19*x)
def radius(x):return .77+.13*sin(.88*x+1.6)+.09*cos(1.76*x)+.13*exp(-((abs(x)-4.4)/1.1)**2)
def track(x,y):return abs(y-path(x))/(1+((path(x+.03)-path(x-.03))/.06)**2)**.5

def sat(x):return mn(1,mx(0,x))
def smooth(x):v=sat(x);return v*v*(3-2*v)
def z_at(x,y):return -.2*(1-smooth(distance(x,y)/.54))
def mix(a,b,t):return np.asarray(a,dtype='f')+(np.asarray(b,dtype='f')-a)*np.asarray(t)[...,None]
# Deterministic lattice hash, not periodic at cell boundaries.
def noise(x,y,k,i):
    a=(.86*x+.51*y)*k+54.33;b=(.86*y-.51*x)*k+44.21
    p=np.floor(a).astype('i');q=np.floor(b).astype('i');u=smooth(a-p);v=smooth(b-q)
    def h(j,l):
        w=(p+j)*1597334677+(q+l)*38120191+(i+SEED)*3547
        w=(w^(w>>13))*1274126177
        return (((w^(w>>16))&65535).astype('f')/32767.5-1)
    return (h(0,0)*(1-u)+h(1,0)*u)*(1-v)+(h(0,1)*(1-u)+h(1,1)*u)*v

def paint(x,y,anchors,layer='Field'):
    d=distance(x,y);t=track(x,y);w=radius(x)
    a=noise(x,y,.21,1);b=noise(x,y,.64,2);c=noise(x,y,1.8,3);f=noise(x,y,5,4);g=noise(x,y,13,5)
    # Windswept brush shapes, sparse individual accents. No photographic grass or stone layer.
    v=noise(x-.34*y,y*2.6,5.6,10);brush=smooth((v+.36*g+.27*c-.5)*3)-.16
    n=.47*a+.29*b+.17*c+.09*f+.05*g
    soil=mix(loam,ochre,sat(.62+.46*n+.1*f+.045*g+.06*v))+(4*brush+2*g)[...,None]
    mud=mix(silt,clay,sat(.38+.51*n+.1*f+.12*v))+(5*brush+2*g)[...,None]
    if layer=='Dry':return soil,.84+.04*n
    if layer=='Wet':return mud,.46+.07*n
    hue=.53+.46*n+.047*brush+.023*g+.045*smooth((c+.43*f-.27)*5)
    green=mix(mix(shade,meadow,sat(hue*1.95)),sun,sat((hue-.49)*1.84))
    if layer=='Grass':return green,.91+.025*n
    root=np.zeros_like(a);dust=root.copy()
    for px,py,r,tree in anchors:
        if py+2.3*r<y.min() or py-2.3*r>y.max():continue
        sl=(slice(None),slice(max(0,int((px-r*2.4-X)*x.shape[1]/L)),max(0,int((px+r*2.4-X)*x.shape[1]/L)+1)))
        q=(((x[sl]-px)**2+(y[sl]-py)**2)**.5)/r+.26*c[sl]+.13*f[sl]+.07*g[sl]
        root[sl]=mx(root[sl],smooth((1.88-q)*.83)*(.9 if tree else .69));dust[sl]=mx(dust[sl],smooth((.91-q)*1.81))
    green=mix(green,shade,root*.79);green=mix(green,(107,154,84),.4*smooth((1.9-d+.36*b)*.95))
    # Scuffed clearings that break away from the main path.
    for px,py,rx,ry in [(-8,-1.65,1.57,.83),(-12.9,-3.7,.9,.5),(-5.8,1.9,.77,.49),(6,-2.5,1.7,1.08),(-15,9,2.2,1.3)]:
        q=((x-px)/rx)**2+((y-py)/ry)**2
        dust=mx(dust,smooth((1-q+.49*b+.61*c+.37*f+.27*g)*1.11)*.91)
    side=t-w+.18*b+.18*c+.12*f+.075*g+.046*brush
    road=mx(smooth((.19-side)*2.53),smooth((.48-side)*1.7)*.49)*smooth((abs(x)-3.4)*1.8)
    wear=mx(road,dust*.83);soil+=((9-13*sat(t)-5*cos(t*7))*.82*road)[...,None]
    turf=mix(green,soil,wear);rough=.912-.076*wear+.025*n
    shore=d+.17*b+.147*c+.091*f+.05*g
    damp=smooth((.82-shore)*2.32);wet=smooth((.5-shore)*2.73)
    turf=mix(turf,mix(soil,mud,.48+.52*wet),damp);rough=rough*(1-damp)+damp*(.69-.26*wet+.07*n)
    water=mix((32,125,139),(116,199,166),smooth((1.49+d+.28*b+.15*c)/1.56))*(1+.112*n+.027*f)[...,None]
    edge=smooth((.015-d+.017*f+.017*g)*39)
    return mix(turf,water,edge),rough*(1-edge)+.59*edge

def png(p,rgb):
    data=np.ascontiguousarray(np.clip(np.rint(rgb),0,255).astype('uint8'));h,w,c=data.shape;assert c==3
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    p.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in data),5))+chunk(b'IEND',b''))

def bake(out,anchors):
    for kind in ['Grass','Dry','Wet','Field']:
        n=2048 if kind=='Field' else 512;size=L if kind=='Field' else 4
        axis=(np.arange(n,dtype='f')+.5)/n*size
        rgb=np.empty((n,n,3),'f');orm=np.zeros_like(rgb);orm[:,:,0]=255
        for i in range(0,n,128):
            x,y=np.meshgrid(axis+X,Y+size-axis[i:i+128]);rgb[i:i+128],r=paint(x,y,anchors,kind);orm[i:i+128,:,1]=255*r
        png(out/(kind+'_Base.png'),rgb);png(out/(kind+'_ORM.png'),orm)
        if kind=='Field':
            # A: flat triangles on a non-cell-aligned lattice. Same colour stops and bank mask.
            for i in range(0,n,128):
                x,y=np.meshgrid(axis+X,Y+size-axis[i:i+128]);u=(x+.31*y)*1.94;v=(y-.23*x)*1.94
                a=np.floor(u);b=np.floor(v);j=np.where(u-a+v-b<1,1/3,2/3);a=a+j;b=b+j
                sx=(a-.31*b)/2.078322;sy=(b+.23*a)/2.078322
                ix=np.clip(((sx-X)*64).astype(int),0,n-1);iy=np.clip(((Y+L-sy)*64).astype(int),0,n-1)
                if not i:flat=rgb.copy()
                mask=(abs(distance(x,y))>.43)&(distance(x,y)*distance(sx,sy)>0)
                flat[i:i+128]=np.where(mask[...,None],rgb[iy,ix],rgb[i:i+128])
            png(out/'Facets_Base.png',flat)
        print('Baked',kind,n,flush=True)
