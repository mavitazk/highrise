"""Joins the three shots of u02_photo.py. Arguments: folder with live.png, mask.png and exact.png, the file to write, and how much the lamps are on (0 to 1). Runs in the normal Python with numpy, Pillow and scipy.
Outside comes from the live view. The room comes from the exact shot, with its colours and overall brightness brought to those of the live view."""
import sys,os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D,OUT=sys.argv[1:3];LAMPS=float(sys.argv[3]) if len(sys.argv)>3 else 0.
load=lambda n:np.asarray(Image.open(os.path.join(D,n+'.png')).convert('RGB'),np.float32)/255
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
Y=np.float32([.2126,.7152,.0722])
def match(live,exact,room):
    """How the exact shot must change to keep the room's own colours: one table over place in the picture and brightness, very smooth, so contact shadows, reflections and light patches of the exact shot stay."""
    f=max(1,live.shape[1]//480);s=lambda c:nd.uniform_filter(c,(f,f)+(1,)*(c.ndim-2))[f//2::f,f//2::f]
    r=s(room.astype(np.float32))>.98;a,b=np.log2(s(live)+.003),np.log2(s(exact)+.003);l=np.log2(s(exact)@Y+.003)
    d=a-b;ld=np.log2(s(live)@Y+.003)-l;ok=r&(np.abs(ld)<2.5)&((s(live)@Y)>.004)&((s(exact)@Y)<.9)&((s(live)@Y)<.9)
    if ok.sum()<2000:return exact
    n=24;lo,hi=-8.5,.6;h,w=l.shape;c=10;gh,gw=h//c+1,w//c+1
    yy,xx=np.mgrid[:h,:w];idx=(yy[ok]//c,xx[ok]//c,np.clip((l[ok]-lo)/(hi-lo)*(n-1),0,n-1).round().astype(int))
    num=np.zeros((gh,gw,n,3),np.float32);den=np.zeros((gh,gw,n),np.float32);np.add.at(num,idx,d[ok]);np.add.at(den,idx,1.)
    def blur(sp,sl):
        q=(sp,sp,sl);k=dict(mode='constant');D_=nd.gaussian_filter(den,q,**k);N=np.stack([nd.gaussian_filter(num[...,i],q,**k) for i in range(3)],-1);return N,D_
    # near, wide and whole picture: the near answer counts only where enough pixels speak for it
    all_n=num.sum((0,1,2))/den.sum();t=np.zeros_like(num)+all_n
    for sp,sl,need in((200,2.5,.02),(14,2.5,1.),(6,1.8,3.)):
        N,D_=blur(sp,sl);t=(N+t*need)/(D_[...,None]+need)
    L=np.log2(exact@Y+.003);H,W=L.shape;Yy,Xx=np.mgrid[:H,:W].astype(np.float32)
    co=np.stack([(Yy/f)/c-.5,(Xx/f)/c-.5,np.clip((L-lo)/(hi-lo)*(n-1),0,n-1)]);g=np.stack([nd.map_coordinates(t[...,i],co,order=1,mode='nearest') for i in range(3)],-1)
    print('gain',2**all_n,'range',np.percentile(g,[2,50,98]));out=exact*2**np.clip(g,-2.2,1.6)
    k=np.clip((srgb(np.clip(exact.max(2),0,1))-.9)/.1,0,1)[...,None]          # burnt-out spots stay white
    return out*(1-k)+np.maximum(out,exact*.92)*k
def calm(live,exact):
    """Takes out the faint stains the noise filter leaves on plain walls in lamplight. Weighs neighbours by likeness in the live view (which has no stains) and in the exact shot, at a quarter of the size, so edges, grain and shadows stay."""
    f=max(1,live.shape[1]//960);s=lambda c:nd.uniform_filter(c,(f,f,1))[f//2::f,f//2::f]
    a,b=np.log2(s(live)+.004),np.log2(s(exact)+.004);x=b
    for step in(1,2,4,8):
        num=x.copy();den=np.ones(a.shape[:2],np.float32)[...,None]
        for dy in(-2,-1,0,1,2):
            for dx in(-2,-1,0,1,2):
                if not(dy or dx):continue
                q=lambda c:np.roll(c,(dy*step,dx*step),(0,1));w=np.exp(-(dy*dy+dx*dx)/4.-(((q(a)-a)**2).sum(2)/.02)-(((q(x)-x)**2).sum(2)/.10))[...,None]
                num+=w*q(x);den+=w
        x=num/den
    d=np.clip(x-b,-.35,.35);H,W=exact.shape[:2];d=np.stack([nd.map_coordinates(d[...,i],np.mgrid[:H,:W].astype(np.float32)/f-.5,order=1,mode='nearest') for i in range(3)],-1)
    return exact*2**d
if __name__=='__main__':
    live,exact=load('live'),load('exact')
    far=load('mask').mean(2)>.5 if os.path.exists(os.path.join(D,'mask.png')) else np.zeros(live.shape[:2],bool)
    if far.any():w=np.clip(1.5-nd.distance_transform_edt(~far)/2.,0,1) if not far.all() else np.ones(far.shape);w=np.minimum(1,w)
    else:w=np.zeros(far.shape)
    exact=srgb(match(lin(live),calm(lin(live),lin(exact)) if LAMPS>.05 else lin(exact),~nd.binary_dilation(far,iterations=6)))
    pic=live*w[...,None]+exact*(1-w[...,None]);rng=np.random.default_rng(1)
    Image.fromarray(np.clip(pic*255+rng.random(pic.shape,np.float32),0,255).astype(np.uint8)).save(OUT);print('saved',OUT,'outside %.3f'%w.mean())
