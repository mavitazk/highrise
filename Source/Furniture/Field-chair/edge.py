"""The rolled edge of the shell: one round roll of the same thickness all the way round (the owner, 2026-12-23: fingers curled round it would never feel it get smaller).
Keeps the top line and the outer side of the fitted shell, replaces everything between the inside wall and a line a few inches down the outside. -> edge.npz (dense table v,u), read by edge_ev.py."""
import numpy as np,sys
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as gf
from fit import basis
H=np.load('shell.npy');NR,NU,_=H.shape;r=.875;VE,VB=3.2,5.4;du=.05;U=np.arange(0,NU,du);n=len(U);mir=(-np.arange(n))%n;MI=np.array([-1,1,1])
def ev(tv,tu):return (basis(tv,[t%NU for t in tu],NR)@H.reshape(-1,3)).reshape(len(tv),len(tu),3)
sm=lambda a,s:gf(a,s/du,axis=0,mode='wrap');nz=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True);sy=lambda a:(a+a[mir]*MI)/2
tv=np.arange(2.6,8.61,.05);G=ev(tv,U);kv=lambda v:int(round((v-2.6)/.05))
top=G[kv(3.7)];T=nz(np.gradient(np.concatenate([top[-3:],top,top[:3]]),axis=0)[3:-3]);T=nz(sm(T,.35))
W=nz(sm(nz(G[kv(4.0)]-G[kv(5.0)]),.6));W=nz(W-T*(W*T).sum(1)[:,None]);Xi=np.cross(T,W);cen=np.array([0,14,16.]);Xi*=np.sign(((cen-top)*Xi).sum(1).mean())        # Xi points to the inside
REF=np.load('inner_ref.npz');ZR=REF['Z'];sR=REF['S'];ZD=CubicSpline(np.r_[sR,NU],np.concatenate([ZR[2:],ZR[2:,:1]],1),axis=1,bc_type='periodic')(U).reshape(-1,3)      # an earlier inside sheet, only for the direction of the inside wall
C=np.zeros((n,3));old=np.zeros(n);V=G.reshape(-1,3);vv=np.repeat(tv,n);LIM=np.interp(np.where(U>NU/2,NU-U,U),[0,7,8.5,10,14,21],[2.6,2.6,2.2,2.6,2.6,3.2])
for it in range(5):                                         # turn the roll until it stands in line with the two walls below it
    sl=np.zeros(n)
    for i in range(n):
        d=V-top[i];m=(abs(d@T[i])<.12)&((d*d).sum(1)<20);y=d[m]@W[i];x=d[m]@Xi[i];o=vv[m]>=4;ap=y.max();k=o&(y<ap-.35)&(y>ap-2.4);old[i]=ap
        C[i]=top[i]+W[i]*(ap-r)+Xi[i]*(np.percentile(x[k],4 if i*du<18.6 or i*du>NU-18.6 else 12)+r)
        k=o&(y<ap-.9)&(y>ap-LIM[i]);so=np.polyfit(y[k],x[k],1)[0] if k.sum()>5 else 0
        d=ZD-top[i];m=(abs(d@T[i])<.12)&((d*d).sum(1)<20);y=d[m]@W[i];x=d[m]@Xi[i];k=(y<ap-1.1)&(y>ap-LIM[i]);si=np.polyfit(y[k],x[k],1)[0] if k.sum()>5 else so
        sl[i]=(np.arctan(np.clip(so,-1.2,1.2))+np.arctan(np.clip(si,-1.2,1.2)))/2
    sl=sm(sl,.6);print('lean left, degrees: median %.1f most %.1f'%tuple(np.degrees(np.percentile(abs(sl),[50,100]))))
    if it<4:a_=sl[:,None]*.8;W=nz(sm(sy(np.cos(a_)*W+np.sin(a_)*Xi),.3));W=nz(W-T*(W*T).sum(1)[:,None]);Xn=np.cross(T,W);Xi=Xn*np.sign((Xn*Xi).sum(1).mean())
C0=C.copy();C=sy(sm(C,.55));print('centre line moved by smoothing: median %.2f, most %.2f in, at u=%.1f'%(*np.percentile(np.linalg.norm(C-C0,axis=1),[50,100]),U[np.linalg.norm(C-C0,axis=1).argmax()]))
T=nz(np.gradient(np.concatenate([C[-3:],C,C[:3]]),axis=0)[3:-3]);W=nz(sm(sy(W),.4));W=nz(W-T*(W*T).sum(1)[:,None]);X=np.cross(T,W);X*=np.sign((X*Xi).sum(1).mean())
kap=np.linalg.norm(np.gradient(np.concatenate([T[-3:],T,T[:3]]),axis=0)[3:-3],axis=1)/np.linalg.norm(np.gradient(np.concatenate([C[-3:],C,C[:3]]),axis=0)[3:-3],axis=1);print('tightest bend of the edge, radius %.2f in at u=%.1f'%(1/kap.max(),U[kap.argmax()]))
# every point of the old outside keeps its place along the edge and its depth below it; only its distance square to the wall changes
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
half=lambda q:np.where(q%NU>NU/2,NU-q%NU,q%NU);need=lambda q:np.interp(half(q),[0,1.5,5,7,12,14,17,19,21],[2.6,2.2,2.2,2.6,2.6,3.,4.,5.5,5.5])
per=lambda A:CubicSpline(np.r_[U,NU],np.concatenate([A,A[:1]]),bc_type='periodic');cC,cW,cX=per(C),per(W),per(X);VT=8.4;V_=np.round(np.arange(VE,VT+.001,.02),3);v4=int(np.where(V_>4-1e-6)[0][0]);O=ev(V_,U);R=O[v4:].copy()
q=np.arange(0,NU,.01);tree=cKDTree(cC(q));dist,ix=tree.query(R.reshape(-1,3));sg=q[ix]
for _ in range(3):t_=nz(cC(sg,1));sg=(sg+np.clip(((R.reshape(-1,3)-cC(sg))*t_).sum(1)/np.linalg.norm(cC(sg,1),axis=1),-.1,.1))%NU
fr=lambda s_:(cC(s_),nz(cW(s_)),nz(cX(s_)))
c,w,x=fr(sg);d=R.reshape(-1,3)-c;y=(d*w).sum(1);xo=(d*x).sum(1);sh=R.shape[:2];sg,y,xo=[a.reshape(sh) for a in(sg,y,xo)]
nr=dist.reshape(sh)<6.5
m=nr&(y<.3);P2=np.c_[sg[m],y[m]];X2=xo[m];ex=[np.concatenate([P2+[k*NU,0] for k in(-1,0,1)]),np.tile(X2,3)];kk=(ex[0][:,0]>-2)&(ex[0][:,0]<NU+2);wall=LinearNDInterpolator(ex[0][kk][::3],ex[1][kk][::3])       # old wall: distance from the roll's middle at (place, depth)
st=np.arange(0,NU,.1);nd=need(st);w0=wall(st,-nd);w1=wall(st,-nd-.25);w0=gf(w0,3,mode='wrap');w1=gf(w1,3,mode='wrap');sl=(w0-w1)/.25;W0,SL=[CubicSpline(np.r_[st,NU],np.r_[a,a[0]],bc_type='periodic') for a in(w0,sl)];print('old wall found at every place:',np.isfinite(w0).all())
def sec(s_,l):                                              # l>=0: along the roll from its outer side; l<0: depth down the wall
    c,w,x=fr(s_);n_=need(s_);f=np.clip(-l/n_,0,1);h=-r*(2*f**3-3*f*f+1)+W0(s_)*(3*f*f-2*f**3)-SL(s_)*n_*(f**3-f*f);a=np.clip(l,0,None)/r;px=np.where(l>=0,-r*np.cos(a),h);py=np.where(l>=0,r*np.sin(a),l);return c+w*py[...,None]+x*px[...,None]
L_=np.where(y<0,y,r*np.arcsin(np.clip(y/r,-1,1)));l4=L_[0];want=gf(np.clip(l4,0.05,.95*r),.8/du,mode='wrap');want=(want+want[mir])/2;print('sewn line, degrees up the roll',np.degrees(want[:421:60]/r).round(0))
fade=np.clip(1-(V_[v4:]-4)/.9,0,1);fade=(fade**2*(3-2*fade))[:,None];L_=L_+(want-l4)*fade;L_=np.minimum.accumulate(L_-0*L_,axis=0)
s4=np.unwrap(sg*2*np.pi/NU,axis=1)*NU/2/np.pi
use=nr&(y>-need(sg));N=sec(sg,L_);
t=np.clip((L_+need(sg))/.5,0,1)[...,None];t=t*t*(3-2*t);O[v4:]=np.where(use[...,None],R*(1-t)+N*t,R)
for j in range(v4):t=(4-V_[j])/(4-VE);La=np.pi*r-want;s0=1.1*(4-VE);O[j]=sec(sg[0],want+s0*t+(La-s0)*t*t)
O=(O+O[:,mir]*MI)/2;VB=VT
np.savez('edge.npz',V=V_,O=O.astype(np.float64),VE=VE,VB=VB,du=du,C=C,W=W,X=X,r=r)
print('outside moved, inches, by v',{float(v):np.linalg.norm(O[int(round((v-VE)/.02))]-ev([v],U)[0],axis=1).max().round(2) for v in(4.4,4.8,5.2,5.6,6.,6.6,7.2)})
