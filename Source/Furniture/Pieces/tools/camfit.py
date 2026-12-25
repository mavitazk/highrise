# camfit.py photo initial-yaw : camera, seat turn and base turn from the outline of a maker's picture
import sys,json,numpy as np,cv2
from scipy.optimize import minimize
from PIL import Image
n=sys.argv[1];psi0=float(sys.argv[2]);Z=np.load('pts_c.npz');S,M=Z['S'],Z['M'];base=M!='M_B_Boucle';base&=S[:,2]<11.25   # spider turns with the seat
im=np.array(Image.open(f'ref/{n}.png').convert('RGB').resize((384,384),Image.BOX)).astype(int);mask=(im.max(2)<205).astype(np.uint8)
def rot(P,a):c,s=np.cos(a),np.sin(a);return np.c_[P[:,0]*c-P[:,1]*s,P[:,0]*s+P[:,1]*c,P[:,2]]
def proj(p,P):                                               # p: distance, height, focal, cx, cy, pitch
    D,H,f,cx,cy,pt=p;y=P[:,1]+D;z=P[:,2]-H;c,s=np.cos(pt),np.sin(pt);yy=y*c-z*s;zz=y*s+z*c;return cx+f*P[:,0]/yy,cy-f*zz/yy
def model(q):
    o=np.zeros((384,384),np.uint8);X=np.where(base[:,None],rot(S,q[7]),rot(S,q[6]));u,v=proj(q[:6],X);u,v=np.round(u).astype(int),np.round(v).astype(int);k=(u>=0)&(v>=0)&(u<384)&(v<384);o[v[k],u[k]]=1;return cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
sc=np.array([15,3,60,4,4,.04,.12,.12])
def loss(q,s=2.):a=cv2.GaussianBlur(model(q).astype(np.float32),(0,0),s);b=cv2.GaussianBlur(mask.astype(np.float32),(0,0),s);return float(np.abs(a-b).sum()/mask.sum())
import os
ys,xs=np.where(mask);best=None
if os.path.exists(f'ref/cam_{n}.json'):best=(0,np.array(json.load(open(f'ref/cam_{n}.json'))))
for D in(() if best else (100,)):
  for dp in(-.18,0,.18):
    for h in(24,45):
        f=(xs.max()-xs.min())/33*D;pt=-np.arctan((h-15)/D);q=np.array([D,h,f,192,192,-pt*-1,np.radians(psi0)+dp,np.pi/4*0]);
        for sg in(1,-1):
            t=q.copy();t[5]=sg*abs(np.arctan((h-15)/D));u,v=proj(t[:6],rot(S,t[6]));t[3]+=xs.mean()-u.mean();t[4]+=(ys.min()+ys.max())/2-(v.min()+v.max())/2
            r=minimize(lambda e:loss(t+e*sc,5.),np.zeros(8),method='Powell',options=dict(maxiter=2,ftol=1e-3));c=(r.fun,t+r.x*sc)
            if best is None or c[0]<best[0]:best=c
q=best[1]
for s,it in((1.2,4),):r=minimize(lambda e:loss(q+e*sc*.4,s),np.zeros(8),method='Powell',options=dict(maxiter=it,ftol=1e-4));q=q+r.x*sc*.4
m=model(q);iou=(m&mask).sum()/(m|mask).sum();print(n,'IoU %.4f'%iou,[round(float(x),3) for x in q]);json.dump([float(x) for x in q],open(f'ref/cam_{n}.json','w'))
o=np.stack([255-90*mask-0*m,255-90*mask,255-90*mask],2).astype(np.uint8);o[(m==1)&(mask==0)]=(230,40,40);o[(m==0)&(mask==1)]=(40,60,240);Image.fromarray(o).resize((640,640),0).save(f'ref/fit_{n}.png')
