# fit2.py pts.npz view yaw0 [refit]: camera from the outline of a maker's picture (coloured chair on white). Saves ref/hcam_view.json, ref/hfit_view.png
import sys,json,os,numpy as np,cv2
from scipy.optimize import minimize
from PIL import Image
S=np.load(sys.argv[1])['S'];n=sys.argv[2];psi0=np.radians(float(sys.argv[3]));N=384
S0=S;S=S[::3]
a=np.array(Image.open(f'ref/{n}.png').convert('RGB').resize((N,N),Image.BOX)).astype(int);mask=((a.max(2)-a.min(2))>38).astype(np.uint8)
def proj(q,P):                                               # distance, height, scale at the chair, image place of the chair's middle, pitch, yaw
    D,H,k,cx,cy,pt,yaw=q;f=k*D;c,s=np.cos(yaw),np.sin(yaw);X=P[:,0]*c-P[:,1]*s;Y=P[:,0]*s+P[:,1]*c;c,s=np.cos(pt),np.sin(pt)
    g=lambda X,y,z:(X/(y*c-z*s),(y*s+z*c)/(y*c-z*s));u,v=g(X,Y+D,P[:,2]-H);u0,v0=g(0,D,21-H);return cx+f*(u-u0),cy-f*(v-v0)
def model(q,P=S):
    o=np.zeros((N,N),np.uint8);u,v=proj(q,P);u,v=np.round(u).astype(int),np.round(v).astype(int);k=(u>=0)&(v>=0)&(u<N)&(v<N);o[v[k],u[k]]=1;return cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
sc=np.array([25,6,.25,4,4,.06,.12])
def loss(q,s):a=cv2.GaussianBlur(model(q).astype(np.float32),(0,0),s);b=cv2.GaussianBlur(mask.astype(np.float32),(0,0),s);return float(np.abs(a-b).sum()/mask.sum())
ys,xs=np.where(mask);J=f'ref/hcam_{n}.json';best=None
if os.path.exists(J) and 'new' not in sys.argv:best=(0,np.array(json.load(open(J))))
else:
    for D in(130,):
        for h in(26,38):
            for dp in(-.15,.15):
                q=np.array([D,h,(ys.max()-ys.min())/42,192,192,np.arctan((h-21)/D),psi0+dp]);u,v=proj(q,S);q[3]+=(xs.min()+xs.max())/2-(u.min()+u.max())/2;q[4]+=(ys.min()+ys.max())/2-(v.min()+v.max())/2
                r=minimize(lambda e:loss(q+e*sc,4.),np.zeros(7),method='Powell',options=dict(maxiter=3,ftol=1e-3));c=(r.fun,q+r.x*sc)
                if best is None or c[0]<best[0]:best=c
q=best[1]
r=minimize(lambda e:loss(q+e*sc*.4,1.2),np.zeros(7),method='Powell',options=dict(maxiter=4,ftol=1e-4));q=q+r.x*sc*.4
m=model(q,S0);print(n,'IoU %.4f'%((m&mask).sum()/(m|mask).sum()),[round(float(x),3) for x in q]);json.dump([float(x) for x in q],open(J,'w'))
o=np.array(Image.open(f'ref/{n}.png').convert('RGB').resize((N*2,N*2),Image.BOX));M=cv2.resize(m,(N*2,N*2),interpolation=0);K=cv2.resize(mask,(N*2,N*2),interpolation=0);o[(M==1)&(K==0)]=(230,40,40);o[(M==0)&(K==1)]=(40,60,240);Image.fromarray(o).save(f'ref/hfit_{n}.png')
