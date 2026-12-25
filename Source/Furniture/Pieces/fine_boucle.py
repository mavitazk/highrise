"""Finer boucle: the project's T_Boucle, shrunk so its loops are the size in mm given on the command line (2.5 is the size in photo 8735), laid in random overlapping patches so nothing repeats inside 24 cm. Seamless."""
import os,sys,numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));N=2048;a=np.array(Image.open(D+'/../../Units/U02/textures/T_Boucle.png').convert('L')).astype(np.float32)
a/=cv2.GaussianBlur(a,(0,0),60);MM=float(sys.argv[1]);k=N/24*30*MM/9.3/a.shape[1];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);h,w=a.shape
P=int(min(192*max(1,MM/3),k and a.shape[0]*.6))//32*32;S=P*2//3;S=N//round(N/S);rng=np.random.default_rng(3);out=np.zeros((N,N),np.float32);wt=np.zeros((N,N),np.float32);r=np.clip(np.minimum(np.arange(P),np.arange(P)[::-1])/20,0.001,1);W=np.outer(r,r)**6
for y in range(0,N-S//2,S):
    for x in range(0,N-S//2,S):
        j,i=rng.integers(0,h-P),rng.integers(0,w-P);p=a[j:j+P,i:i+P];p=p[::-1] if rng.random()<.5 else p;p=p[:,::-1] if rng.random()<.5 else p;yy=np.arange(y,y+P)%N;xx=np.arange(x,x+P)%N
        m=W*rng.uniform(.2,1)
        out[np.ix_(yy,xx)]+=p*m;wt[np.ix_(yy,xx)]+=m
o=out/wt;o=(o-o.mean())/o.std();Image.fromarray(np.clip(190+o*30,40,255).astype(np.uint8)).convert('RGB').save(D+'/textures/T_Boucle_%gmm.png'%MM);print('boucle',MM,P,S,(h,w),'ok')
