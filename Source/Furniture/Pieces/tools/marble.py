# the real table top, straightened from photo 8654; objects, shadow edges and reflections are filled from clear parts of the same slab
import json,numpy as np,cv2
from PIL import Image
K=60;W,H=62*K,32*K;F=1533.;C=np.array([1106.,829.5]);q=json.load(open('ref/own_8654.json'));R,_=cv2.Rodrigues(np.array(q[:3]));t=np.array(q[3:6])
gy,gx=np.meshgrid(np.arange(W)/K-31+.5/K,np.arange(H)/K-16+.5/K);X=np.stack([gx,gy,np.full_like(gx,12.)],-1)@R.T+t;uv=(X[...,:2]/X[...,2:]*F+C)*(5712/2212)
big=np.array(Image.open('ref/p8654.png').convert('RGB')).astype(np.float32);im=cv2.remap(big,uv[...,0].astype(np.float32),uv[...,1].astype(np.float32),cv2.INTER_AREA,borderValue=(0,0,0))
bad=np.zeros((H,W),np.uint8);P=lambda L:np.array([[(x/20+1)*K,(y/20+1)*K] for x,y in L],np.int32)     # drawn on the 20 px/in view
for L in([(60,60),(290,60),(375,150),(370,250),(290,440),(215,420),(20,380)],[(20,340),(200,340),(200,510),(20,510)],          # magazines, remote
         [(490,-30),(950,-30),(950,85),(900,150),(560,150),(490,90)],[(720,180),(1240,-30),(1240,640),(640,640),(690,470),(720,440)],[(305,330),(345,330),(425,430),(425,505),(385,505)]):cv2.fillPoly(bad,[P(L)],1)
n=3.47;inside=(np.abs(gx)/14.75)**n+(np.abs(gy)/29.75)**n<1;bad[~inside]=1;bad[(uv[...,0]<8)|(uv[...,0]>5700)|(uv[...,1]>4270)]=1
ok=1-bad;g=lambda a,s:cv2.GaussianBlur(a,(0,0),s);w=g(ok.astype(np.float32),110)+1e-4;low=np.stack([g(im[...,c]*ok,110)/w for c in range(3)],-1)
L=im.mean(-1,keepdims=True)/np.maximum(low.mean(-1,keepdims=True),1);tone=im/np.maximum(low,1);tone=.35*tone+.65*L     # even light, only a trace of colour
target=np.array([226,226,223.]);out=np.clip(tone,.3,1.2)
rng=np.random.default_rng(4);pt=360;st=240;ov=pt-st;ds=6;fill=ok.astype(bool).copy()
nosrc=ok.copy();[cv2.fillPoly(nosrc,[P(L)],0) for L in([(370,430),(425,430),(425,500),(370,500)],[(330,340),(420,340),(420,500),(330,500)])];ii=cv2.integral(nosrc.astype(np.uint8));ys=np.arange(0,H-pt,20);xs=np.arange(0,W-pt,20);cand=[(y,x) for y in ys for x in xs if ii[y+pt,x+pt]-ii[y,x+pt]-ii[y+pt,x]+ii[y,x]==pt*pt];print('clear source patches',len(cand))
src=out.mean(-1);small=np.array([cv2.resize(src[y:y+pt,x:x+pt],(pt//ds,pt//ds),interpolation=cv2.INTER_AREA) for y,x in cand]);used=np.zeros(len(cand))
cells=[(min(y,H-pt),min(x,W-pt)) for y in range(0,H,st) for x in range(0,W,st)];cells=sorted(set(cells),key=lambda c:-fill[c[0]:c[0]+pt,c[1]:c[1]+pt].mean())
while True:
    cells=[c for c in cells if not fill[c[0]:c[0]+pt,c[1]:c[1]+pt].all()]
    if not cells:break
    c=max(cells,key=lambda c:fill[c[0]:c[0]+pt,c[1]:c[1]+pt].mean());y,x=c;f=fill[y:y+pt,x:x+pt]
    fs=cv2.resize(f.astype(np.float32),(pt//ds,pt//ds),interpolation=cv2.INTER_AREA)>.99;cur=cv2.resize(src[y:y+pt,x:x+pt],(pt//ds,pt//ds),interpolation=cv2.INTER_AREA)
    e=(((small-cur)**2)*fs).sum((1,2))/max(fs.sum(),1)+used*1.6e-3+rng.random(len(cand))*1e-4;b=int(np.argmin(e));sy,sx=cand[b];d2=np.array([(sy-a)**2+(sx-b_)**2 for a,b_ in cand]);used+=np.exp(-d2/(2*150**2))
    new=out[sy:sy+pt,sx:sx+pt].copy();dist=cv2.distanceTransform(f.astype(np.uint8),2,5);a=np.clip(1-dist/50,0,1);a=(a*a*(3-2*a))[...,None];out[y:y+pt,x:x+pt]=out[y:y+pt,x:x+pt]*(1-a)+new*a;src[y:y+pt,x:x+pt]=out[y:y+pt,x:x+pt].mean(-1);fill[y:y+pt,x:x+pt]=True
m=out.mean((0,1));o=out/m;o=1+(o-1)*1.8;o=np.clip(o*target,0,250).astype(np.uint8)
Image.fromarray(o).save('C:/Users/you/Documents/ChatGPT/Highrise/Source/Furniture/Pieces/textures/T_SwovalTop.png');Image.fromarray(o).resize((1240,640),Image.LANCZOS).save('ref/marb2.png')
