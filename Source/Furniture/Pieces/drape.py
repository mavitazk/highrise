"""Duvet: middle sheet of a filled cover, laid over the mattress and settled by a small position solver (centimetres; head at +Y, as SM_B_Bed4). python drape.py name -> cache/name.npz
Starts from the drape in photo 8678: sides end just above the platform, the foot hangs past it, the two foot corners fall as one soft lobe each."""
import sys,os,time,numpy as np
D=os.path.dirname(os.path.abspath(__file__));T=6.0;C=1.6;HX,HY=71.,102.;HEAD=50.;TOP=41.4+T/2;SIDE,FOOT=25.8,33.
nx=int(round(2*(HX+SIDE)/C));ny=int(round((HEAD+HY+FOOT)/C));u=np.linspace(-(HX+SIDE),HX+SIDE,nx+1);v=np.linspace(-(HY+FOOT),HEAD,ny+1);U,V=np.meshgrid(u,v)
r=19.;dx,dy=np.abs(U)-(HX+SIDE-r),-V-(HY+FOOT-r);k=(dx>0)&(dy>0);q=np.where(k,np.hypot(dx,dy),1);m=np.where(k,np.maximum(dx,dy)/q,1);U=np.where(k,np.sign(U)*(HX+SIDE-r+dx*m),U);V=np.where(k,-(HY+FOOT-r+dy*m),V);F=np.stack([U,V],-1)
def drop(p):R=7.5;a=np.clip(p/R,0,np.pi/2);e=np.maximum(p-R*np.pi/2,0);return R*np.sin(a)+e*.14,R*(1-np.cos(a))+e*.985
ax,ay=np.maximum(np.abs(U)-HX,0),np.maximum(-V-HY,0);th=np.arctan2(ay,ax);rho=np.hypot(ax,ay);out,dn=drop(rho);asy=np.where(U>0,.12,-.05);t2=np.clip(th+asy*np.sin(2*th),0,np.pi/2);lobe=np.sin(2*t2)**1.05*np.maximum(rho-7,0)*np.where(U>0,.40,.36);R_=out+lobe
sway=lambda x,s:np.sin(x/11.+s)*.55+np.sin(x/5.3+2.1*s)*.28+np.sin(x/23.+3*s)*.8
hang=np.clip((rho-6)/22,0,1)**1.3;R_=R_+hang*np.where(ay>ax,sway(U,1.),sway(V,np.where(U>0,2.3,4.1)))*1.25+hang*1.;dn=dn+hang*np.where(ay>ax,sway(U*.6,5.),sway(V*.6,np.where(U>0,3.3,.4)))*.55
P=np.stack([np.sign(U)*(np.minimum(np.abs(U),HX)+R_*np.cos(th)*(ax>0)),np.maximum(V,-HY)-R_*np.sin(th)*(ay>0),TOP-dn],-1)
def folds(U,V,seed=2):                                       # long soft ridges running from the pillow end toward the foot, with finer ones between
    g=np.random.default_rng(seed);d=lambda a,L,x,y:(x*np.cos(a)+y*np.sin(a))/L*2*np.pi
    wx=U+9*np.sin(d(1.9,120,U,V)+1)+5*np.sin(d(.7,70,U,V)+2);wy=V+8*np.sin(d(.3,110,U,V));z=0
    for a,L,h,s in((.42,40,1.05,0),(.64,24,1.05,2.),(.20,30,1.05,4.),(.95,15,.40,1.)):
        h*=1.3;w=.5+.5*np.sin(d(a+1.4,150+20*s,wx,wy)+s*1.7);c=np.cos(d(a,L,wx,wy)+s);z=z+h*w*(np.exp(-((1-c)/.42))*1.9-.36)
    return z
def boxout(P,lo,hi,r):                                       # push points out of a rounded box
    c=(lo+hi)/2;h=(hi-lo)/2-r;q=P-c;a=np.abs(q)-h;o=np.maximum(a,0);d=np.linalg.norm(o,axis=-1);inn=np.max(a,-1);ins=(d<r);n=np.where((d>1e-6)[...,None],o/np.maximum(d,1e-6)[...,None],np.eye(3)[np.argmax(a,-1)]);dist=np.where(d>1e-6,d,np.minimum(inn,0));return P+np.where(ins[...,None],n*np.sign(q)*(r-dist)[...,None],0)
def settle(P,steps=45,it=9,grav=.012):
    g=T/2;Q=P.copy();B=[]
    def add(di,dj,k):
        L=np.linalg.norm(F[di:,max(dj,0):F.shape[1]+min(dj,0)]-F[:F.shape[0]-di,max(-dj,0):F.shape[1]-max(dj,0)],axis=-1) if dj>=0 else np.linalg.norm(F[di:,:dj]-F[:-di,-dj:],axis=-1);B.append((di,dj,k,L))
    for di,dj,k in((0,1,1.),(1,0,1.),(1,1,.25),(1,-1,.25)):add(di,dj,k)
    bend=[(0,3),(3,0),(0,6),(6,0)];BL=[np.linalg.norm(F[a:,b:]-F[:F.shape[0]-a,:F.shape[1]-b],axis=-1) for a,b in bend];pin=(V>10)&(np.abs(U)<HX-2);P0=P.copy();ny_,nx_=U.shape
    for s in range(steps):
        N=P+(P-Q)*.8;N[...,2]-=grav;Q=P;P=N
        for _ in range(it):
            for di,dj,k,L in B:
                for par in(0,1):
                    a=[slice(di,None),slice(dj,None)] if dj>=0 else [slice(di,None),slice(None,dj)];b_=[slice(0,ny_-di),slice(0,nx_-dj)] if dj>=0 else [slice(0,ny_-di),slice(-dj,None)]
                    A,Bv=P[tuple(a)],P[tuple(b_)];d=A-Bv;l=np.linalg.norm(d,axis=-1);c=(l-L)/np.maximum(l,1e-6)*k*.5;I,J=np.indices(l.shape);c=np.where(((I if di else J)%2)==par,c,0)[...,None]*d;P[tuple(a)]-=c;P[tuple(b_)]+=c
            for (di,dj),L in zip(bend,BL):                    # filling: neighbours a little way off may not fold close together
                A,Bv=P[di:,dj:],P[:ny_-di,:nx_-dj];d=A-Bv;l=np.linalg.norm(d,axis=-1);c=np.minimum(l-L*(.975 if di+dj==3 else .90),0)/np.maximum(l,1e-6);c=(c*.16)[...,None]*d;P[di:,dj:]-=c;P[:ny_-di,:nx_-dj]+=c
            P[pin]=P0[pin];lo=np.array([-73-g,-104-g,5.]);hi=np.array([73+g,300,41.4+g]);P=boxout(P,lo,hi,5+g);P=boxout(P,np.array([-85-g,-108.5-g,8.]),np.array([85+g,300,19.4+g]),1.+g*.9);P[...,2]=np.maximum(P[...,2],3+g)
        Q=np.where(np.linalg.norm(P-Q,axis=-1,keepdims=True)<.004,P,Q)
    return P
def normals(P):a=np.gradient(P,axis=1);b=np.gradient(P,axis=0);n=np.cross(a,b);return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
if __name__=='__main__':
    t=time.time();nm=sys.argv[1];np.savez(D+'/cache/'+nm+'_start.npz',P=P/100,F=F/100);P=settle(P);e=np.minimum(HX+SIDE-np.abs(U),V+HY+FOOT);S=P.copy()
    for _ in range(14):                                      # even out, hems along their own line
        for a in(S[0],S[-1],S[:,0],S[:,-1]):a[1:-1]=.5*a[1:-1]+.25*(a[2:]+a[:-2])
        S[1:-1,1:-1]=.5*S[1:-1,1:-1]+.125*(S[2:,1:-1]+S[:-2,1:-1]+S[1:-1,2:]+S[1:-1,:-2])
    f=folds(U,V);S=S+normals(S)*(f*np.clip(e/12,.10,1)*np.interp(HEAD-V,[0,34,60],[.18,.22,1.])*np.where(rho>4,.62,1.)+.15)[...,None];np.savez(D+'/cache/'+nm+'.npz',P=S/100,F=F/100,T=T);print('DRAPE',nm,S.shape,round(time.time()-t),'s',S.reshape(-1,3).min(0).round(1),S.reshape(-1,3).max(0).round(1),'stretch',np.percentile(np.linalg.norm(np.diff(P,axis=1),axis=-1)/np.linalg.norm(np.diff(F,axis=1),axis=-1),[2,50,98]).round(3))
