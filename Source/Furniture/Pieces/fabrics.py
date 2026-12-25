"""Surfaces with depth for the bed and the Heads Up chair, all seamless and drawn here (no photo content).
python fabrics.py [wool oak duvet sheet] -> textures/T_X.png, T_X_N.png (normal map, Unreal's green direction), T_X_NGL.png (for Blender)
wool: 24 cm, boiled light grey melange (photo 8702). oak: 60 x 15 cm, straight grain with open pores. duvet: 16 cm, soft plain weave with uneven yarns (8678). sheet: 90 cm, washed cotton with fine creases (8746)."""
import os,sys,numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/textures/'
def noise(h,w,sx,sy,seed):                                   # seamless soft noise, sx sy: size in pixels, mean 0, spread 1
    r=np.random.default_rng(seed).normal(size=(h,w));fy=np.fft.fftfreq(h)[:,None];fx=np.fft.rfftfreq(w)[None];a=np.fft.irfft2(np.fft.rfft2(r)*np.exp(-2*(np.pi**2)*((fx*sx)**2+(fy*sy)**2)),(h,w));return ((a-a.mean())/a.std()).astype(np.float32)
def save(n,c,z,mmx,mmy,mean):                                # c: brightness, z: height in mm, pixels per mm
    c=c/c.mean()*mean;Image.fromarray(np.clip(c,0,255).astype(np.uint8)).convert('RGB').save(D+n+'.png') if c.ndim==2 else Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(D+n+'.png')
    gx=(np.roll(z,-1,1)-np.roll(z,1,1))/2*mmx;gy=(np.roll(z,-1,0)-np.roll(z,1,0))/2*mmy;q=np.stack([-gx,gy,np.ones_like(z)],-1);q/=np.linalg.norm(q,axis=-1,keepdims=True);g=np.clip(q*127.5+127.5,0,255).astype(np.uint8);d=g.copy();d[...,1]=255-d[...,1];Image.fromarray(g).save(D+n+'_NGL.png');Image.fromarray(d).save(D+n+'_N.png');print(n,'mean',round(float(c.mean()),1),'slope',round(float(np.degrees(np.arccos(q[...,2])).mean()),1))
def wool():
    N=2048;m=N/240;z=noise(N,N,.55*m*.55,.8*m*.55,1)*.5+noise(N,N,.35*m*.5,.45*m*.5,2)*.32+noise(N,N,1.6*m*.5,2.2*m*.5,3)*.2
    f=noise(N,N,.40*m*.5,.75*m*.5,4)*.75+noise(N,N,1.1*m*.5,1.8*m*.5,5)*.35;dark=np.clip((f-.75)/1.1,0,1);light=np.clip((-f-.8)/1.2,0,1)
    save('T_WoolGrey',(1.0-.40*dark+.12*light+.055*z).astype(np.float32),(z*.115).astype(np.float32),m,m,205)
def erwin():                                                 # dining chair seat: plain soft wool, short even nap (8655, 8649), 20 cm
    N=2048;m=N/200;z=noise(N,N,.42*m,.42*m,61)*.55+noise(N,N,.22*m,.24*m,62)*.4+noise(N,N,.9*m,1.0*m,63)*.12
    save('T_ErwinWool',(1.0+.05*z).astype(np.float32),(z*.10).astype(np.float32),m,m,205)
def oak():
    H,W=1024,4096;px=W/600;py=H/150;w=noise(H,W,160*px*.5,9*py*.5,1)*2.2;Y=np.arange(H)[:,None]/py+w;r=.5+.5*np.sin(2*np.pi*Y/7.5+noise(H,W,220*px*.5,14*py*.5,2)*1.2);late=r**2.5
    fib=noise(H,W,14*px*.5,.22*py,3);pore=np.clip(noise(H,W,3.2*px*.5,.20*py,4)*.8+late*.9-1.75,0,1);big=noise(H,W,120*px*.5,20*py*.5,5)
    t=(1-.13*late+.035*fib+.03*big-.42*pore)[...,None];c=np.array([196,143,96.])*t**np.array([1.,1.25,1.6]);z=(-pore*.10+fib*.010-late*.012).astype(np.float32);save('T_OakWarm',c.astype(np.float32),z,px,py,142)
def duvet():
    N=2048;m=N/160;n=128;p=N/n;y,x=np.mgrid[0:N,0:N].astype(np.float32);x=x+noise(N,N,7*m,1.2*m,1)*1.1;y=y+noise(N,N,1.2*m,7*m,2)*1.1       # 128 yarns in 16 cm = 1.25 mm
    rng=np.random.default_rng(6);tx=rng.normal(1,.07,n);ty=rng.normal(1,.07,n);cx=rng.normal(1,.016,n);cy=rng.normal(1,.016,n);i=np.floor(x/p).astype(int);j=np.floor(y/p).astype(int);u=x/p-i-.5;v=y/p-j-.5;i%=n;j%=n
    over=((i+j)%2==0);a=np.where(over,u/tx[i],v/ty[j]);b=np.where(over,v,u);z=np.sqrt(np.maximum(0,1-(a*1.9)**2))*(.55+.45*np.cos(b*np.pi*.95));z=cv2.GaussianBlur(np.pad(z.astype(np.float32),32,mode='wrap'),(0,0),1.6)[32:-32,32:-32];z=z+noise(N,N,1.4,1.4,9)*.05
    c=(.86+.18*z)*np.where(over,cx[i],cy[j])*(1+.010*noise(N,N,1.2*m,1.2*m,7)+.03*noise(N,N,2.2*m,.35*m,8)*.7+.03*noise(N,N,.35*m,2.2*m,9)*.7);save('T_DuvetWeave',c.astype(np.float32),(z*.15).astype(np.float32),m,m,190)
def sheet():
    N=2048;m=N/900;z=np.zeros((N,N),np.float32)
    for k,(s,h,q) in enumerate(((85,1.5,.5),(40,1.0,.6),(18,.42,.7),(8,.16,.7))):                                  # ridged noise: creases with soft flanks, stronger in patches
        a=noise(N,N,s*m*.95,s*m*.26,20+k);b=noise(N,N,s*m*.36,s*m*.5,40+k);w=np.clip(.75+.45*noise(N,N,120*m*.5,120*m*.5,60+k),.15,1.6);z+=h*w*(np.exp(-(a/.50)**2)+q*np.exp(-(b/.46)**2)*.8)
    z=cv2.GaussianBlur(np.pad(z,32,mode='wrap'),(0,0),1.5)[32:-32,32:-32];y,x=np.mgrid[0:N,0:N];w=noise(N,N,.8,.8,3)*.012
    save('T_SheetCotton',(1+.012*(z-z.mean())).astype(np.float32),z+w,m,m,215)
def libby():                                                 # sofa: heathered basket-like plain weave with pale slubs (8636, 8637), 20 cm, 160 yarns
    N=2048;m=N/200;n=160;p=N/n;y,x=np.mgrid[0:N,0:N].astype(np.float32);x=x+noise(N,N,6*m,1.5*m,1)*1.3;y=y+noise(N,N,1.5*m,6*m,2)*1.3;rng=np.random.default_rng(8)
    tx=rng.normal(1,.12,n);ty=rng.normal(1,.12,n);i=np.floor(x/p).astype(int);j=np.floor(y/p).astype(int);u=x/p-i-.5;v=y/p-j-.5;i%=n;j%=n;over=((i+j)%2==0);a=np.where(over,u/tx[i],v/ty[j]);b=np.where(over,v,u)
    z=np.sqrt(np.maximum(0,1-(a*1.85)**2))*(.5+.5*np.cos(b*np.pi*.95));z=cv2.GaussianBlur(np.pad(z.astype(np.float32),32,mode='wrap'),(0,0),1.3)[32:-32,32:-32]
    sv=np.clip(noise(N,N,.20*m,1.5*m,3)-2.1,0,1.);sh=np.clip(noise(N,N,1.5*m,.20*m,4)-2.1,0,1.);sl=np.where(over,sv,sh);yv=noise(N,N,.30*m,6*m,5);yh=noise(N,N,6*m,.30*m,6);z=z+.25*sl
    c=(.70+.42*z)*(1+.05*np.where(over,yv,yh))*(1+.75*sl)*(1+.06*noise(N,N,.35*m,.35*m,7));save('T_LibbyWeave',c.astype(np.float32),(z*.24).astype(np.float32),m,m,110)
def tweed():                                                 # Acre chair: chunky two-tone weave, pale and grey yarns (8715, 8692), 20 cm, 104 yarns
    N=2048;m=N/200;n=104;p=N/n;y,x=np.mgrid[0:N,0:N].astype(np.float32);x=x+noise(N,N,6*m,2*m,1)*1.8;y=y+noise(N,N,2*m,6*m,2)*1.8;rng=np.random.default_rng(9)
    i=np.floor(x/p).astype(int);j=np.floor(y/p).astype(int);u=x/p-i-.5;v=y/p-j-.5;i%=n;j%=n;over=((i+j)%2==0);a=np.where(over,u,v);b=np.where(over,v,u);z=np.maximum(0,1-(a*1.75)**2-(b*1.55)**2)**.5;z=cv2.GaussianBlur(np.pad(z.astype(np.float32),32,mode='wrap'),(0,0),1.7)[32:-32,32:-32]
    fib=noise(N,N,.16*m,.16*m,3);tone=rng.normal(0,1,(n,n));tone=tone[j,i];sv=noise(N,N,.8*m,7*m,5);sh=noise(N,N,7*m,.8*m,6);c=(.52+.50*z)*np.where(over,1.10+.05*sv,.80+.06*sh)*(1+.075*tone)*(1+.035*fib);z=z*(1+.10*tone)+.05*fib
    save('T_AcreWeave',c.astype(np.float32),(z*.42).astype(np.float32),m,m,170)
def grain(name,seed,wav,late_k,cols,depth,ring=7.5):        # open-pored wood, 90 x 22.5 cm: arched figure, fine dark pores
    H,W=1024,4096;px=W/900;py=H/225;w=noise(H,W,150*px*.5,26*py*.5,seed)*wav;Y=np.arange(H)[:,None]/py+w;r=.5+.5*np.sin(2*np.pi*Y/ring+noise(H,W,220*px*.5,14*py*.5,seed+1)*1.1);r=np.where(np.arange(H)[:,None]>=0,r,r);late=r**2.2
    fib=noise(H,W,14*px*.5,.26*py,seed+2);pore=np.clip(noise(H,W,3.6*px*.5,.24*py,seed+3)*.8+late*1.1-1.55,0,1);big=noise(H,W,120*px*.5,20*py*.5,seed+4);t=np.clip(1-late_k*late+.05*fib+.05*big-.5*pore,.05,2)[...,None]
    save(name,(np.array(cols,float)*t**np.array([1.,1.05,1.1])).astype(np.float32),(-pore*.13+fib*.012-late*.02).astype(np.float32),px,py,125)
def greyoak():grain('T_GreyOak',21,15.,.27,[126,122,118],.1,8.5)     # entry bench: grey stained oak (8762)
def blackash():grain('T_BlackAsh',41,11.,.16,[126,126,128],.1,9.)    # media console: black stained ash (8634, 8654)
def pads():                                                  # entry bench pads: coarse weave, pale grains on dark yarn (8761, 8762), 20 cm, 64 yarns
    N=2048;m=N/200;n=64;p=N/n;y,x=np.mgrid[0:N,0:N].astype(np.float32);x=x+noise(N,N,8*m,2.5*m,1)*2.6;y=y+noise(N,N,2.5*m,8*m,2)*2.6;rng=np.random.default_rng(12)
    i=np.floor(x/p).astype(int);j=np.floor(y/p).astype(int);u=x/p-i-.5;v=y/p-j-.5;i%=n;j%=n;pale=((i+j)%2==0);a=np.where(pale,u*.86,u*1.05);b=np.where(pale,v*.92,v*1.0);z=np.maximum(0,1-(a*1.8)**2-(b*1.75)**2)**.5;z=cv2.GaussianBlur(np.pad(z.astype(np.float32),32,mode='wrap'),(0,0),1.8)[32:-32,32:-32]
    fib=noise(N,N,.18*m,.18*m,3);tone=rng.normal(0,1,(n,n))[j,i];tw=noise(N,N,.30*m,.12*m,4);g=(.45+.62*z)*(1+.05*fib);P=np.array([205,196,180.]);K=np.array([52,53,60.]);w=np.where(pale,np.clip(.93+.10*tone+.05*tw,.35,1.1),np.clip(.12+.16*np.maximum(0,tone-.6),0,.6))[...,None]
    save('T_PadWeave',((K+(P-K)*w)*g[...,None]).astype(np.float32),(z*.62*(1+.12*tone)+.05*fib*.6).astype(np.float32),m,m,112)
def stone():                                                 # dining table: Room & Board marbled black ceramic, broken grey veins (8755, 8756, maker's swatch), 92 cm, one picture for the whole top
    N=3072;m=N/920;c=np.ones((N,N,3),np.float32)*np.array([37,37.5,39.],np.float32);c*=(1+.05*noise(N,N,28*m,28*m,1)+.06*noise(N,N,7*m,7*m,2)+.09*noise(N,N,1.2*m,1.2*m,3)+.06*noise(N,N,.35*m,.35*m,4))[...,None];V=np.zeros((N,N),np.float32)
    rng=np.random.default_rng(17)
    def vein(x,y,h,ln,w,a,depth=0):                          # a wandering hairline with fading strength, a few branches
        h0=h;st=2.2*m;n=int(ln*m/st);P=[(x,y)];A=[];op=rng.uniform(0,6.28)
        for k in range(n):h+=rng.normal(0,.16)-(h-h0)*.10;x+=st*np.cos(h);y+=st*np.sin(h);P.append((x,y));e=k/max(n-1,1);A.append(a*min(1,6*e+.3,6*(1-e)+.1)*(.62+.38*np.sin(op+k*.17)+rng.normal(0,.08)))
        for (p,q,al) in zip(P[:-1],P[1:],A):
            if al>.02:
                for ox in(-N,0,N):
                    for oy in(-N,0,N):
                        if -50<p[0]+ox<N+50 and -50<p[1]+oy<N+50:L=np.zeros((1,));cv2.line(V,(int((p[0]+ox)*16),int((p[1]+oy)*16)),(int((q[0]+ox)*16),int((q[1]+oy)*16)),float(min(1,max(al,0))),max(1,int(round(w*(.7+.6*rng.random())))),cv2.LINE_AA,4)
        if depth<2:
            for k in range(rng.poisson(ln/75)):e=int(rng.integers(1,max(2,n)));vein(*P[min(e,n)],h0+rng.choice([-1,1])*rng.uniform(.35,1.1),ln*rng.uniform(.15,.45),max(1,w*.6),a*rng.uniform(.45,.8),depth+1)
    for k in range(215):f=[2.05,.55,2.7][rng.choice(3,p=[.5,.32,.18])];big=k<20;vein(rng.uniform(0,N),rng.uniform(0,N),f+rng.normal(0,.22),rng.uniform(260,620) if big else rng.uniform(50,260),2.6 if big else rng.choice([1,1,2]),rng.uniform(.55,.85) if big else rng.uniform(.15,.5))
    V=np.maximum(cv2.GaussianBlur(V,(0,0),.7),.55*cv2.GaussianBlur(V,(0,0),1.6*m)*np.clip(1+.8*noise(N,N,9*m,9*m,33),0,2.5)*(.7+.3*noise(N,N,.8*m,.8*m,34)))
    fl=np.clip(noise(N,N,.45*m,.45*m,80)-3.1,0,1)*.6;V=np.clip(V+fl,0,1)[...,None];c=c*(1-V)+np.array([158,158,157.],np.float32)*V;Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(D+'T_DarkStone2.png');print('T_DarkStone2 mean',c.mean().round(1))
    p=D+'T_DarkStone2.png';Image.open(p).resize((4096,4096),Image.LANCZOS).save(p)      # power of two, or Unreal cannot smooth it with distance
if __name__=='__main__':
    for k in(sys.argv[1:] or ['wool','erwin','oak','duvet','sheet','libby','tweed','greyoak','blackash','pads','stone']):globals()[k]()
