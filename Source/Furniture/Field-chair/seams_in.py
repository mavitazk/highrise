"""The seams inside the bucket in 3D, from four photos at once, both sides mirrored. A: arm corner down to the seat corner K. B: K forward to the front lip. C: K across to the other side. -> inner.json, in the fitted shell's inches"""
import numpy as np,json,cv2
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
import cam_own as c
C=json.load(open('own_cams.json'));O=c.O;sc=np.array(C['scale']);C0=np.array([0,19,13.]);m=np.array([-1,1,1]);un=lambda X:C0+(X-C0)/sc;af=lambda X:C0+(X-C0)*sc
A0=np.array([[13.6,28.8,21.],[12.6,28.,18.5],[11.5,27.,16.],[10.8,26,14]]);K0=np.array([[10.2,24.5,12.]]);B0=np.array([[10.8,20,11.5],[11.4,15,11.8],[11.9,10,12.6],[12.,6.5,13.4],[11.6,3.6,13.6]]);M0=np.array([[5.,25,11.8],[0,25.2,11.7]])
nA,nB=len(A0),len(B0)
def cur(z):
    p=z.reshape(-1,3);A,K,B,M=p[:nA],p[nA:nA+1],p[nA+1:nA+1+nB],p[nA+1+nB:].copy();M[-1,0]=0;r=[]
    for Q in(np.vstack([A,K]),np.vstack([K,B]),np.vstack([K,M,M[:1]*m,K*m])):
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];r.append(CubicSpline(t,Q,bc_type='natural')(np.linspace(0,t[-1],80)))
    return r,(A,K,B,M)
def pd(p,l):
    a,b=l[:-1],l[1:];d=b-a;t=np.clip(((p[:,None]-a)*d).sum(-1)/(d*d).sum(-1),0,1);e=p[:,None]-a-d*t[...,None];h=np.hypot(e[...,0],e[...,1]);i=h.argmin(1);return e[np.arange(len(p)),i]
def res(z):
    (A,B,D),(a,k,b,q)=cur(z);r=[]
    for v,d in O.items():
        P=lambda X:c.pr(np.array(C[v]),C['f'],X)
        for s,mm in(('L',m),('R',1)):
            if 'A'+s in d:r+=list(pd(np.array(d['A'+s]),P(A*mm)).ravel()*.7)
            if 'B'+s in d:r+=list(pd(np.array(d['B'+s])[:None if v in('8870','8866') else -1],P(B*mm)).ravel()*.7)
            if ('A'+s in d) and not(v=='8871' and s=='R'):r+=list((P(k*mm)[0]-d['A'+s][-1])*.7)
            if v!='8871' or s=='L':r+=list((P(a[:1]*mm)[0]-d['A'+s][0])*.25)
        if 'C' in d:r+=list(pd(np.array(d['C']),P(D)).ravel()*.7)
    for Q in(np.vstack([a,k]),np.vstack([k,b])):r+=list(np.diff(Q,2,axis=0).ravel()*3)
    l=np.linalg.norm(np.diff(np.vstack([a,k]),axis=0),axis=1);r+=list((l-l.mean())*4);l=np.linalg.norm(np.diff(np.vstack([k,b]),axis=0),axis=1);r+=list((l-l.mean())*4)
    r+=[(q[0,0]-k[0,0]/2)*5,*((b[-1]-af(c.c0))*2)];return np.array(r)
z=least_squares(res,np.vstack([A0,K0,B0,M0]).ravel(),loss='soft_l1',f_scale=8,max_nfev=300).x;(A,B,D),(a,k,b,q)=cur(z);W=[]
for v,d in O.items():
    i=cv2.imread(f'{c.S}/own/IMG_{v}.jpg');P=lambda X:c.pr(np.array(C[v]),C['f'],X);e=[]
    for s,mm in(('L',m),('R',1)):
        for n,X in(('A',A),('B',B)):
            cv2.polylines(i,[P(X*mm).round().astype(int)],False,(0,0,255),4)
            if n+s in d:e.append((n+s,round(float(np.median(np.linalg.norm(pd(np.array(d[n+s]),P(X*mm)),axis=1))),1)));[cv2.circle(i,(int(x),int(y)),6,(0,255,0),-1) for x,y in d[n+s]]
    cv2.polylines(i,[P(D).round().astype(int)],False,(255,0,0),4);print(v,'median px',e);W.append(cv2.resize(i,(900,1200)))
cv2.imwrite(c.S+'/own/seams.jpg',np.vstack([np.hstack(W[:2]),np.hstack(W[2:])]))
for n,x in(('A',a),('K',k),('B',b),('C',q)):print(n,un(x).round(2).tolist())
json.dump({n:un(x).tolist() for n,x in(('A',A),('B',B),('C',D),('K',k))},open('inner.json','w'))
