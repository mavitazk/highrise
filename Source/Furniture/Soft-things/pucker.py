"""Adds slack to a settled pillow: same place and pose as before, but the cover is a real flat pattern, so it puckers along the seam and creases where it bends.
py -3 pucker.py name tag [key=value]  reads Source/Units/U02/cloth-cache/<name>.pkl, writes cache/<name>_<tag>.npz (python-libs on PYTHONPATH)"""
import sys,types,pickle,os,time
import numpy as np
from scipy import ndimage as nd
H='C:/Users/you/Documents/ChatGPT/Highrise/';nm,tag=sys.argv[1:3];K=dict(m=2,slack=1.03,press=.9,bend=.10,hold=.10,wide=5.,steps=150,it=14,damp=.94,rc=.045,seed=1,pull=.0);K.update({a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[3:]})
class V_:                                                    # stand-in for Blender's vectors
    def __init__(s,*a):s.a=a
v,f,(ix,N)=pickle.load(open(H+'Source/Units/U02/cloth-cache/%s.pkl'%nm,'rb'));v=np.array(v,float);W,Hh=dict(velvet=(20.7,20.7),stitch=(19,19),boucle=(18.3,18.3),ottpillow=(18.9,15.))[nm];W*=.0254;Hh*=.0254
S=np.zeros((2,N+1,N+1,3))
for (sg,i,j),k in ix.items():
    if sg<=0:S[0,i,j]=v[k]
    if sg>=0:S[1,i,j]=v[k]
n=int(N*K['m']);co=np.mgrid[0:n+1,0:n+1]/K['m'];T=np.stack([np.stack([nd.map_coordinates(S[s,...,c],co,order=3,mode='nearest') for c in range(3)],-1) for s in(0,1)])
e=np.zeros((n+1,n+1),bool);e[[0,-1]]=1;e[:,[0,-1]]=1
def weld(P):m=(P[0]+P[1])/2;P[0][e]=m[e];P[1][e]=m[e];return P
T=weld(T);u,w=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1),indexing='ij');X=u*W*K['slack'];Z=w*Hh*K['slack'];rc=K['rc'];a,b=np.abs(X)-(W*K['slack']/2-rc),np.abs(Z)-(Hh*K['slack']/2-rc);k=(a>0)&(b>0);q=np.where(k,np.maximum(a,b)/np.maximum(np.hypot(a,b),1e-9),1);X=np.where(k,np.sign(X)*(W*K['slack']/2-rc+a*q),X);Z=np.where(k,np.sign(Z)*(Hh*K['slack']/2-rc+b*q),Z);R=np.stack([X,Z],-1)
G=[]                                                         # groups of springs that share no point
for di,dj,s in((1,0,1.),(0,1,1.),(1,1,.35),(1,-1,.35)):
    I,J=np.meshgrid(np.arange(0,n+1-di),np.arange(1 if dj<0 else 0,n+1-(dj if dj>0 else 0)),indexing='ij');I,J=I.ravel(),J.ravel();par=(I if di else J)%2
    for p in(0,1):
        i,j=I[par==p],J[par==p];L=np.linalg.norm(R[i+di,j+dj]-R[i,j],axis=1);G.append((i,j,i+di,j+dj,L,s))
rng=np.random.default_rng(int(K['seed']));P=T.copy();nz=np.stack([nd.gaussian_filter(rng.standard_normal((n+1,n+1)),2.2) for _ in(0,1)]);nz/=nz.std()
def nrm(P):
    N_=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=2));return N_
c=T.mean((0,1,2));N0=nrm(T);sg=np.sign((N0*(T-c)).sum((1,2,3)))[:,None,None,None]
P+=.0012*nz[...,None]*N0*sg/np.maximum(np.linalg.norm(N0,axis=-1,keepdims=True),1e-9)*~e[None,...,None];V=np.zeros_like(P);h=(W/n);t0=time.time();sig=K['wide']*K['m']
low=lambda A:nd.gaussian_filter(A,(0,sig,sig,0),mode='nearest')
for st in range(int(K['steps'])):
    O=P.copy();P=P+V*K['damp'];P+=K['press']*3e-2*nrm(P)*sg/h*1.
    for _ in range(int(K['it'])):
        for s in(0,1):
            A=P[s]
            for i,j,i2,j2,L,g in G:d=A[i2,j2]-A[i,j];l=np.sqrt((d*d).sum(1));m=(.5*g*(1-L/np.maximum(l,1e-9)))[:,None]*d;A[i,j]+=m;A[i2,j2]-=m
        P=weld(P)
    lap=lambda P:nd.convolve1d(P,[.25,.5,.25],axis=1,mode='nearest')*.5+nd.convolve1d(P,[.25,.5,.25],axis=2,mode='nearest')*.5
    B=lap(P);P=np.where(e[None,...,None],P,P+K['bend']*(B-P));P+=K['hold']*low(T-P);P=weld(P);V=P-O
# short puckers across the seam and a few long soft creases toward the corners; kept small, the pillows stay tidy
if K.get('puck',2.6):
    r=np.random.default_rng(int(K['seed'])+5);U_=np.stack([X,Z],-1);wx,wz=W*K['slack']/2,Hh*K['slack']/2;D=np.stack([wx-X,wx+X,wz-Z,wz+Z]);A_=np.stack([Z,Z,X,X])
    N_=nrm(P)*sg;N_/=np.maximum(np.linalg.norm(N_,axis=-1,keepdims=True),1e-9);N_=np.stack([nd.gaussian_filter(N_[s],(2,2,0)) for s in(0,1)])
    def line(x,q,lo,hi):                                     # smooth noise along the seam, wavelengths in metres
        f=r.uniform(1/hi,1/lo,14);p_=r.uniform(0,6.28,14);return np.sin(x[...,None]*f*6.283+p_).sum(-1)/2.6
    for s in(0,1):
        d=0
        for k in range(4):
            a=line(A_[k],k,.022,.055);env=np.clip(.55+.55*line(A_[k],k,.12,.35),0,1.3);reach=.022+.016*np.clip(line(A_[k],k,.05,.16)+.5,0,1.6);half=(wz if k<2 else wx);cn=np.clip((half-np.abs(A_[k]))/.05,0,1)
            d=d+K.get('puck',2.6)*1e-3*(np.tanh(a*1.2)-.25)*env*np.exp(-D[k]/reach)*np.clip(D[k]/.006,0,1)*cn
        for cx in(-1,1):
            for cz in(-1,1):                                 # creases that leave a corner and fade toward the middle
                dx,dz=wx-cx*X,wz-cz*Z;rr=np.hypot(dx,dz);an=np.arctan2(dz,dx)
                for q in range(3):
                    c0=r.uniform(.35,1.22);wd=r.uniform(.045,.08);l=r.uniform(.10,.20);d=d-K.get('puck',2.6)*1e-3*r.uniform(.5,1.05)*np.exp(-((an-c0-.35*(rr-.1))/wd)**2)*np.clip(rr/.05,0,1)*np.exp(-(rr/l)**2)
        P[s]+=N_[s]*d[...,None]
    P=weld(P)
st_=np.sqrt(((P[:,1:]-P[:,:-1])**2).sum(-1))/np.linalg.norm(R[1:]-R[:-1],axis=-1);print('B',nm,tag,'%.0f s'%(time.time()-t0),'moved mean/max mm',(np.linalg.norm(P-T,axis=-1).mean()*1000).round(1),(np.linalg.norm(P-T,axis=-1).max()*1000).round(1),'stretch',np.percentile(st_,[1,50,99]).round(3),'speed',np.abs(V).max()*1000)
np.savez(H+f'Source/Furniture/Soft-things/cache/{nm}_{tag}.npz',P=P,T=T,U=R/.0254)
