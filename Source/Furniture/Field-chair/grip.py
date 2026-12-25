# how thick is the rolled edge? cut square across it all the way round, as fingers curled round it would feel
import sys,numpy as np
from PIL import Image,ImageDraw
F=sys.argv[1] if len(sys.argv)>1 else 'inner.npz';S_="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad/"
I=np.load(F);Z,S=I['Z'],I['S'];NU=42
if 'O' in I:OUT=I['O']
else:
    H=np.load('shell_rim.npy') if 0 else np.load('shell.npy')
    def bw(t,m,per):
        i=np.floor(t).astype(int);f=t-i;w=np.stack([(1-f)**3,3*f**3-6*f*f+4,-3*f**3+3*f*f+3*f+1,f**3],-1)/6;ix=i[...,None]+np.arange(-1,3);return (ix%m if per else np.clip(ix,0,m-1)),w
    def ev(tv,tu):
        iv,wv=bw(np.asarray(tv,float),H.shape[0],False);iu,wu=bw(np.asarray(tu,float),NU,True);return np.einsum('va,ub,vaubk->vuk',wv,wu,H[iv][:,:,iu])
    OUT=ev(np.r_[np.arange(float(I['VE']),8.6,.08)],S)
    if 'old' not in sys.argv:
        from edge_ev import patch;OUT=patch(np.arange(float(I['VE']),8.6,.08),S,OUT)
G=np.concatenate([Z[:0:-1],OUT]);nr,n=G.shape[:2];kz=len(Z)-1
# apex of the edge: farthest along the wall direction
k5=kz+int(np.argmin(abs(np.arange(float(I['VE']),8.6,.08)-5.4))) if 'O' not in I else kz+int(I['kw'])
def smooth(a,s):
    p=np.exp(-.5*(np.arange(-40,41)/s)**2);p/=p.sum();return sum(w*np.roll(a,k-40,0) for k,w in enumerate(p))
top=G[kz+3];W=top-G[k5];W/=np.linalg.norm(W,axis=1)[:,None]
from scipy.interpolate import CubicSpline
if 'old' not in sys.argv:
    _=np.load('edge.npz');jj=np.round(S/float(_['du'])).astype(int)%len(_['C']);top=_['C'][jj]+_['W'][jj]*float(_['r']);W=_['W'][jj]
stat=np.arange(0,21.01,.5);D=[.4,.8,1.2,1.6,2.2];R=[];pics=[]
rimc=smooth(top,3);T=np.roll(rimc,-1,0)-np.roll(rimc,1,0);T/=np.linalg.norm(T,axis=1)[:,None]
tri=[];
q=np.arange(nr*n).reshape(nr,n);a,b,c,d=q[:-1].ravel(),np.roll(q,-1,1)[:-1].ravel(),np.roll(q,-1,1)[1:].ravel(),q[1:].ravel();V=G.reshape(-1,3);E=np.r_[np.c_[a,b],np.c_[a,d],np.c_[a,c]];
for s in stat:
    i=int(np.argmin(abs(S-s)));p0,t=top[i],T[i];w=W[i]-t*(W[i]@t);w/=np.linalg.norm(w);x=np.cross(t,w)
    h=(V-p0)@t;m=(h[E[:,0]]*h[E[:,1]]<0);e=E[m];f=h[e[:,0]]/(h[e[:,0]]-h[e[:,1]]);X=V[e[:,0]]+(V[e[:,1]]-V[e[:,0]])*f[:,None]-p0;X=X[np.linalg.norm(X,axis=1)<5];y=X@w;xx=X@x;ap=y.max();r=[]
    for dd in D:
        k=(abs(y-(ap-dd))<.2)&(abs(xx)<4.5);L_,R_=xx[k&(xx<0)],xx[k&(xx>0)];r.append((R_.min()-L_.max() if len(L_) and len(R_) else np.nan))
    R.append(r);pics.append((s,xx,y-ap))
R=np.array(R);print('edge thickness this far down from the top of the roll:',D)
for s,r in zip(stat,R):print('%5.1f '%s,np.round(r,2))
print('spread (min, max)',np.round(np.nanmin(R,0),2),np.round(np.nanmax(R,0),2))
im=Image.new('RGB',(11*180,4*240),'white');dr=ImageDraw.Draw(im)
for k,(s,x,y) in enumerate(pics[:44]):
    ox,oy=(k%11)*180+90,(k//11)*240+20;dr.text((ox-80,oy-15),str(s),fill='red')
    for a_,b_ in zip(x,y):
        u,v=ox+a_*40,oy-b_*40
        if oy-15<v<oy+215 and abs(u-ox)<88:dr.ellipse((u-1.5,v-1.5,u+1.5,v+1.5),fill='black')
im.save(S_+'own/grip.png')
