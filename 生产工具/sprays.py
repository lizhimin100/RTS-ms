# Original silhouettes of compound sprays; no external art. Run with project Python.
import sys, math, random, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'lib'))
from PIL import Image, ImageDraw
v=sys.argv[1];assert re.fullmatch('[a-zA-Z0-9_-]+',v)
folder=Path(__file__).resolve().parents[1]/'生产源'/v;folder.mkdir(exist_ok=False)
r=random.Random(718);u=r.uniform
for pine in (False,True):
    mask=Image.new('L',(1024,1024));d=ImageDraw.Draw(mask)
    def xy(p):return (int(1024*p.real),int(1024*(1-p.imag)))
    def sprig(p,q,w):d.line([xy(p),xy(q)],255,max(2,int(w*1024)))
    def leaf(p,q,w):
        e=q-p;f=1j*e/abs(e)*w;contour=[];bend=u(-.19,.19)
        for side in [-1,1]:
            for i in range(19):
                t=(i if side==1 else 18-i)/18
                a=math.sin(t*math.pi)**.78*(1+.23*t)
                if not pine:a*=1+.105*math.sin(t*math.pi*8+side)
                contour.append(xy(p+t*e+f*a*(side+bend)))
        d.polygon(contour,255)
    stem=.5+.024j;end=.484+.806j;sprig(stem,end,.022)
    if pine:
        for k in range(15):
            t=.07+k*.056;p=stem+(end-stem)*t
            for a in [-1,1]:
                q=p+complex(a*u(.37,.485)*(1-.71*t),u(.11,.22));sprig(p,q,.016)
                for j in range(9):
                    b=p+(q-p)*j/9
                    for h in [-1,1]:leaf(b,b+(q-p)*.28+complex(-a*h*.022,h*u(.033,.074)),u(.009,.016))
        leaf(.49+.70j,.5+.99j,.024)
    else:
        for j in range(4):
            for a in [-1,1]:
                p=stem+(.101+.186*j+u(-.05,.05))*1j;q=p+complex(a*(.338-.047*j),u(.081,.16));sprig(p,q,.014)
                for t,h in [(.24,1),(.51,-1),(.7,1),(.91,0)]:
                    c=p+t*(q-p);b=c+complex(a*(.16 if h==0 else u(.052,.126)),.079+h*u(.128,.189));leaf(c,b,u(.05,.075))
        leaf(.48+.69j,.52+.986j,.077)
    im=Image.new('RGBA',mask.size,'white');im.putalpha(mask);im.resize((256,256),Image.Resampling.LANCZOS).save(folder/('FirSpray.png' if pine else 'OakSpray.png'))
