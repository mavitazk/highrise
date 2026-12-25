"""The inside of the bucket: one sheet from the rim to the seat that bends as little as possible and runs through the seams measured in the owner's photos (inner.json). -> inner.npz: u (columns), P[row][column], in the fitted shell's inches.
Columns come down from the rim: the ones at the back end on the seat's back seam C, the ones of an arm in the seat corner K, the front ones on C from the other side. So U0 runs along seam A and UF along seam B."""
import numpy as np,json
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.interpolate import CubicSpline
from fit import basis
from edge_ev import patch,RIM
import sys
H=np.load('shell.npy');NR,NU,_=H.shape;U0,UF=float(sys.argv[1]),18.05;J=json.load(open('inner.json'));A,B,K=[np.array(J[k]) for k in('A','B','K')];K=K[0]
def ev(tv,tu):TU=[t%NU for t in tu];return patch(tv,np.asarray(TU),(basis(tv,TU,NR)@H.reshape(-1,3)).reshape(len(tv),len(tu),3))
np.save('shell_rim.npy',H)
sm=lambda a,b,n:np.linspace(a,b,n,endpoint=False)
h=np.r_[sm(0,U0,28),sm(U0,UF,40),sm(UF,NU/2,12)];u=np.r_[h,NU/2,NU-h[:0:-1]];n=len(u);s=np.where(u>NU/2,NU-u,u);sg=np.where(u>NU/2,-1,1)*np.sign(ev([4.],[8.])[0,0,0])
nf=6;VE=3.2;VQ=np.linspace(3.95,VE,60);R_=ev(VQ,u);l_=np.concatenate([np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=2),0)]);R=np.stack([np.stack([np.interp(np.linspace(.35,1,nf)*l_[-1,i],l_[:,i],R_[:,i,k]) for k in range(3)],-1) for i in range(n)],1);M=56;t=np.linspace(0,1,M+1)[1:];t=.3*t+.7*t*t
rs=lambda C,m:np.stack([np.interp(m*np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))][-1],np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))],C[:,k]) for k in range(3)],-1)
cut=lambda C,p:C[int(np.linalg.norm(C-p,axis=1).argmin()):]
R1=R[-1];iA=int(np.argmin(abs(u-U0)));iB=int(np.argmin(abs(u-UF)));g=np.array([sg[iA],1,1])
Ac=cut(A,R1[iA]*g);Bc=B[::-1];Bc=cut(Bc,R1[iB]*g);print('rim to seam A',np.linalg.norm(Ac[0]-R1[iA]*g).round(2),'B',np.linalg.norm(Bc[0]-R1[iB]*g).round(2),'start',R1[iA].round(2),R1[iB].round(2))
# first guess: straight blends between the seams
k_=lambda q:np.where(q<U0,q/U0,np.where(q<UF,1,(NU/2-q)/(NU/2-UF)));E=np.c_[sg*k_(s)*K[0],np.full(n,K[1]),np.full(n,K[2])]
G=[*R];LA=np.array([rs(Ac,q) for q in t]);LB=np.array([rs(Bc,q) for q in t]);a0,b0=R1[iA]*g,R1[iB]*g
for j,q in enumerate(t):
    row=R1*(1-q)+E*q;dA=LA[j]-(a0*(1-q)+K*q)-(Ac[0]-a0)*(1-q)**8;dB=LB[j]-(b0*(1-q)+K*q)-(Bc[0]-b0)*(1-q)**8;w=np.clip(s/U0,0,1)*(s<=U0)+((UF-s)/(UF-U0))*((s>U0)&(s<UF));v=((s-U0)/(UF-U0))*((s>U0)&(s<=UF))+(s>UF)*(NU/2-s)/(NU/2-UF)*0+(s>UF)
    row=row+(w[:,None]*dA+v[:,None]*dB)*np.c_[sg,np.ones(n),np.ones(n)]*np.c_[np.where(s>UF,(NU/2-s)/(NU/2-UF),1),np.ones(n),np.ones(n)];G.append(row)
G=np.array(G);m=len(G)
ID=np.arange(m*n).reshape(m,n);last=ID[-1].copy()            # weld: arm columns meet in K, back and front columns meet on C
mp=np.arange(m*n);lk={}
for i in range(n):
    key=round(E[i,0]/.02);mp[last[i]]=lk.setdefault(key,last[i])
def lap(V):
    I=[];Jj=[];W=[];Ar=np.zeros(m*n);F=[]
    for j in range(m-1):
        a,b=mp[ID[j]],mp[ID[j+1]];a1,b1=np.roll(a,-1),np.roll(b,-1);F+=[np.c_[a,a1,b1],np.c_[a,b1,b]]
    F=np.concatenate(F);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    for c in range(3):
        i,k,l=F[:,c],F[:,(c+1)%3],F[:,(c+2)%3];p,q=V[k]-V[i],V[l]-V[i];cr=np.linalg.norm(np.cross(p,q),axis=1);co=np.clip((p*q).sum(1)/np.maximum(cr,1e-5),-3,60)/2;I+=[k,l];Jj+=[l,k];W+=[co,co];np.add.at(Ar,i,cr/6)
    L=sp.csr_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(Jj))),(m*n,m*n));return sp.diags(np.asarray(L.sum(1)).ravel())-L,np.maximum(Ar,1e-3)
V=G.reshape(-1,3).copy();T=np.zeros(m*n);Tg=V.copy()
def soft(i,X,w):T[i]+=0;T[i]=w;Tg[i]=X
Rk=ev([2.0],u)[0]                                             # the padding's inner face near the rim, held lightly
for j in range(nf,m):
    q=t[j-nf]
    for i in range(n):
        if j==m-1:soft(mp[ID[j,i]],E[i],3.)
        elif abs(s[i]-U0)<1e-6 and q>.42:soft(ID[j,i],G[j,i],1.)
        elif abs(s[i]-UF)<1e-6 and q>.5:soft(ID[j,i],G[j,i],1.)
fix=np.zeros(m*n,bool);fix[ID[:nf].ravel()]=True;dead=np.ones(m*n,bool);dead[mp]=False
from scipy.spatial import cKDTree
RA,RB=2.2,3.;TF=float(sys.argv[4]) if len(sys.argv)>4 else 1.25;WT=float(sys.argv[2]) if len(sys.argv)>2 else 30.;WP=float(sys.argv[3]) if len(sys.argv)>3 else 3.
tv=np.arange(4,8.6,.04);tu=np.arange(0,NU,.1);OS=ev(tv,tu);ON=np.cross(np.roll(OS,-1,1)-np.roll(OS,1,1),np.gradient(OS,axis=0));ON/=np.linalg.norm(ON,axis=-1,keepdims=True);ro=int(np.searchsorted(tv,6));ON*=np.sign(((OS[ro]-np.array([0,17,17.]))*ON[ro]).sum(-1).mean());KT=cKDTree(OS.reshape(-1,3));ON=ON.reshape(-1,3);OP=OS.reshape(-1,3)
su=np.where(np.tile(tu,len(tv))>NU/2,NU-np.tile(tu,len(tv)),np.tile(tu,len(tv)))
TH=lambda q:np.interp(q,[0,6,9,13,16,18.5],[1.75,1.75,1.7,1.65,1.5,TF])  # padding, inches, from the maker's pictures
ss=np.tile(s,m)
zone=np.interp(ss,[0,5.,7.2,9.4,11,13.5,16.,21],[1,1,0,0,1,1,0,0])   # held on the flat of the back and of the arms; free in the corners and on the seat
L,Ar=lap(V);Q=L.T@sp.diags(1/Ar)@L;W=sp.diags(T*Ar*WT);P=V[mp].reshape(m,n,3);ln=np.concatenate([np.zeros((nf,n)),np.cumsum(np.linalg.norm(np.diff(P[nf-1:],axis=0),axis=2),0)]);rest=ln[-1]-ln
for it in range(9):                                         # re-measure the sheet and its distance to the outside each round
    fz=np.interp(ss,[16.5,18.5],[0,1]).reshape(m,n)*np.clip((ln-.6)/.8,0,1)*np.clip((9-ln)/4,0,1)     # front lip: thin enough to show the whole seat cushion, as in the maker's front picture
    w=(zone*(np.clip((ln-RA)/RB,0,1)*np.clip((rest-3.)/3.,0,1)).ravel()+fz.ravel())*WP*Ar*(~fix)*(~dead);k=KT.query(V)[1];N_=-ON[k];q=OP[k]+N_*TH(su[k])[:,None]
    A3=sp.bmat([[sp.diags(w*N_[:,a]*N_[:,b]) for b in range(3)] for a in range(3)]);w0=(q*N_).sum(1)*w
    BB=sp.block_diag([Q+W]*3)+A3;rh=np.concatenate([(W@Tg)[:,a]+N_[:,a]*w0 for a in range(3)]);f3=np.tile(~fix&~dead,3);x3=np.tile(fix,3);BB=BB.tocsr();x=V.T.ravel().copy()
    x[f3]=spsolve(BB[f3][:,f3].tocsc(),rh[f3]-BB[f3][:,x3]@x[x3]);V2=x.reshape(3,-1).T;P=V2[mp].reshape(m,n,3).copy()
    ch=np.abs(P.reshape(-1,3)-V).max();V=P.reshape(-1,3).copy()
    if it%3==1:print('round',it,'moved',ch.round(3))
P=V[mp].reshape(m,n,3);mi=np.array([-1,1,1]);P=(P+P[:,(-np.arange(n))%n]*mi)/2
for nm,C,i in(('A',Ac,iA),('B',Bc,iB)):
    q=P[nf+3:,i]*g;print(nm,'seam to sheet, inches',np.round(np.sort(np.linalg.norm(q[:,None]-C,axis=2).min(1))[[len(q)//2,-3]],2))
from scipy.spatial import cKDTree
o=ev(np.arange(4,10.01,.05),np.arange(0,NU,.2)).reshape(-1,3);dd=cKDTree(o).query(P[nf+4:].reshape(-1,3))[0];print('padding thickness min',round(dd.min(),2),'median',np.median(dd).round(2),'max',dd.max().round(2),'| at the seat middle',round(float(cKDTree(o).query(P[-1,0])[0]),2),'K',P[-1,iA].round(2))
# on the columns of the model
base=np.arange(0,NU,1/6);kk=np.array([-.17,-.11,-.065,-.03,0,.03,.065,.11,.17]);S=np.r_[base,U0+kk,NU-U0+kk,UF+kk,NU-UF+kk];S=np.unique(np.round(S,4));S=S[np.r_[True,np.diff(S)>.012]]
Z=CubicSpline(np.r_[u,NU],np.concatenate([P,P[:,:1]],1),axis=1,bc_type='periodic')(S);Z=Z[nf-1:];Z[0]=ev([VE],S)[0];SS=np.where(S>NU/2,NU-S,S);Z[-1]=np.c_[np.where(S>NU/2,-1,1)*sg[1]*k_(SS)*P[-1,iA,0]*g[0],np.full(len(S),P[-1,iA,1]),np.full(len(S),P[-1,iA,2])]
# cloth: every sewn piece laid flat with the least stretch (least squares conformal map), in inches
from scipy.sparse.linalg import lsqr,splu
Zf=np.concatenate([ev(RIM[:0:-1],S),Z]);mr,nc=Zf.shape[:2];UV=np.zeros((4,mr,nc,2));e0,e1=[np.where(abs(S-c)<1e-3)[0][0] for c in(round(U0,4),UF)];f0,f1=[np.where(abs(S-c)<1e-3)[0][0] for c in(round(NU-U0,4),round(NU-UF,4))]
def flat(cols,up):
    nn=len(cols);X=Zf[:,cols].reshape(-1,3);I=np.arange(mr*nn).reshape(mr,nn);a,b,c,d=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel();F=np.r_[np.c_[a,b,c],np.c_[a,c,d]]
    p,q=X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]];lx=np.linalg.norm(p,axis=1);ok=lx>1e-6;F,p,q,lx=F[ok],p[ok],q[ok],lx[ok];ex=p/lx[:,None];x2=(q*ex).sum(1);y2=np.linalg.norm(q-ex*x2[:,None],axis=1);ok=y2>1e-6;F,lx,x2,y2=F[ok],lx[ok],x2[ok],y2[ok];r=np.sqrt(lx*y2);nF=len(F)
    wr=np.c_[x2-lx,-x2,lx]/r[:,None];wi=np.c_[y2,-y2,0*y2]/r[:,None];rw=np.repeat(np.arange(nF),3);cl=F.ravel();MR=sp.csr_matrix((wr.ravel(),(rw,cl)),(nF,len(X)));MI=sp.csr_matrix((wi.ravel(),(rw,cl)),(nF,len(X)));A_=sp.bmat([[MR,-MI],[MI,MR]]).tocsc();N_=len(X)
    used=np.zeros(N_,bool);used[F.ravel()]=True;pa=I[0,nn//2];pb=I[mr*3//4,nn//2];x=np.zeros(2*N_);x[pb]=np.linalg.norm(X[pa]-X[pb]);pin=np.array([pa,pb,N_+pa,N_+pb]);fr=np.setdiff1d(np.where(np.r_[used,used])[0],pin);AA=A_[:,fr];x[fr]=spsolve((AA.T@AA).tocsc(),-(AA.T@(A_[:,pin]@x[pin])));w=x.reshape(2,-1).T
    for k in np.where(~used)[0]:w[k]=w[np.argmin(np.where(used,((X-X[k])**2).sum(1),1e9))]
    c2=lambda t:abs((t[F[:,1]]-t[F[:,0]])[:,0]*(t[F[:,2]]-t[F[:,0]])[:,1]-(t[F[:,1]]-t[F[:,0]])[:,1]*(t[F[:,2]]-t[F[:,0]])[:,0]);ar=lambda t:c2(t).sum();A3=(lx*y2).sum();w*=np.sqrt(A3/ar(w))
    G_=np.linalg.lstsq(np.c_[w-w.mean(0)],(X-X.mean(0))@up,rcond=None)[0];an=np.arctan2(G_[0],G_[1]);w=w@np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]);w-=w.mean(0)
    st=np.sqrt(c2(w)/(lx*y2));print('cloth stretch, middle 90 %%: %.2f to %.2f'%tuple(np.percentile(st,[5,95])));return w.reshape(mr,nn,2)
for k,(cols,up) in enumerate(((np.r_[np.arange(f0,nc),np.arange(0,e0+1)],(0,.35,.94)),(np.arange(e0,e1+1),(0,0,1.)),(np.arange(e1,f1+1),(0,1.,0)),(np.arange(f1,f0+1),(0,0,1.)))):UV[k][:,cols]=flat(cols,np.array(up))
np.savez('inner.npz',u=u,P=P,nf=nf,U0=U0,S=S,Z=Z,UV=UV,VE=VE)
