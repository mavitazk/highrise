# general camera solve: points {name:(xyz inches,(u,v))}, image size, optional free widths. writes ref/hcam_<n>.json in shot2 dict form
import numpy as np,json,cv2
from scipy.optimize import least_squares
def solve(n,P,wh,res=1200,f0=None,fix=None):
    W,H=wh;X=np.array([p[0] for p in P.values()],float);U=np.array([p[1] for p in P.values()],float);best=None
    for ff in ([f0] if f0 else [.55,.65,.72,.8,.95,1.1]):
        f=ff*max(W,H);K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]);ok,r,t=cv2.solvePnP(X,U,K,None,flags=cv2.SOLVEPNP_SQPNP);q=np.r_[r.ravel(),t.ravel(),f]
        def err(q):
            K=np.array([[q[6],0,W/2],[0,q[6],H/2],[0,0,1.]]);u,_=cv2.projectPoints(X,q[:3],q[3:6],K,None);return ((u[:,0]-U)/max(W,H)*1000).ravel()
        s=least_squares(err,q,loss='soft_l1',f_scale=3,x_scale=[.1,.1,.1,5,5,5,200])
        if best is None or s.cost<best.cost:best=s
    q=best.x;R,_=cv2.Rodrigues(q[:3]);eye=-R.T@q[3:6];e=err(q).reshape(-1,2);print(n,'f/max',round(q[6]/max(W,H),3),'eye',eye.round(1),{k:tuple(v.round(1)) for k,v in zip(P,e)})
    k=res/max(W,H);json.dump(dict(R=R.tolist(),eye=eye.tolist(),lens=36*q[6]/max(W,H),sh=(0,0),res=(int(W*k),int(H*k))),open(f'ref/hcam_{n}.json','w'));return q
def proj(n,X):
    c=json.load(open(f'ref/hcam_{n}.json'));p=(np.atleast_2d(X)-c['eye'])@np.array(c['R']).T;w,h=c['res'];f=c['lens']/36*max(w,h);return np.c_[p[:,0]/p[:,2]*f+w/2,p[:,1]/p[:,2]*f+h/2]
