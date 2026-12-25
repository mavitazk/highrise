"""Blu Dot Acre lounge chair: shell shape traced from the maker's front and side drawing (table T, first used for SM_B_Acre3), new padding, seams, seat and frame from the maker's pictures ac1_lngchr* and the owner's photos 8715 to 8717.
blender -b --factory-startup -P acre.py -> fbx/SM_B_Acre4.fbx"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *;from padded import *;from cushion import tube,bumps
bpy.ops.wm.read_factory_settings(use_empty=True);s=Mesh('SM_B_Acre4');TW,BL,CI='M_B_AcreWeave','M_B_Steel','M_B_CoverInk';OY=-15.;TH=2.0;h=TH/2
# rows run from the top of the back down the spine, then forward under the seat: (cy,cz, rx,ry,rz, fullness, wall, corner)
T=np.array([(28.4,37.95,9.2,27.5,36.85,.50,.93,.05),(28.2,36.7,9.95,26.5,35.75,.50,.90,.20),(27.85,34.7,10.2,25.2,34.0,.48,.86,.31),(27.4,32,10.45,24.2,31.8,.48,.87,.32),(26.9,29,10.8,23.2,28.9,.50,.89,.31),(26.4,26.2,11.15,22.1,26.1,.55,.93,.28),
 (26,24.2,11.4,20.7,23.9,.64,1.0,.22),(25.6,22.8,11.75,18.4,22.75,.72,1.02,.18),(25.1,21.5,12.3,14,22.35,.80,1.03,.14),(24.5,20.1,12.6,9,22,.85,1.04,.12),(23.8,18.4,12.7,5,21.65,.87,1.04,.12),(22.9,16.3,12.65,2.9,20.55,.86,1.04,.13),
 (21.9,14,12.5,1.7,18.9,.82,1.03,.15),(20.7,11.8,12.3,1.15,17.2,.76,1.01,.19),(18,10.15,11.85,.85,15.9,.72,1.0,.24),(13,11.2,11.5,.65,15.15,.72,.98,.28),(7,12.75,11.15,.5,14.75,.70,.96,.34),(.1,13.95,10.1,.35,14.2,.62,.90,.45)]);NR=len(T)-1
arcT=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T[:,:2],axis=0),axis=1))];TG=np.gradient(T,arcT,axis=0);AN=arcT[-1];row=lambda a:np.interp(a,arcT,np.arange(NR+1.))
def CS(a):                                                   # smooth curve through the table rows
    i=np.clip(np.searchsorted(arcT,a,side='right')-1,0,NR-1);H=(arcT[i+1]-arcT[i])[...,None];t=((a-arcT[i])[...,None])/H
    return (2*t**3-3*t**2+1)*T[i]+(t**3-2*t**2+t)*H*TG[i]+(3*t**2-2*t**3)*T[i+1]+(t**3-t**2)*H*TG[i+1]
def fn(k,a):                                                 # k: -1..1 across, a: inches down the spine -> middle of the padding
    q=CS(np.clip(a,0,AN));cy,cz,rx,ry,rz,p1,p2,c=[q[...,i] for i in range(8)];w=np.abs(k);x=3*w*(1-w)**2*p1+3*w*w*(1-w)*p2+w**3;g=3*w*w*(1-w)*c+w**3;return np.stack([np.sign(k)*x*rx,cy+(ry-cy)*g+OY,cz+(rz-cz)*g],-1)
fold=float(np.interp(6.3,np.arange(NR+1.),arcT));z_=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
a0,a1=h*.95,AN-h*.95;th=np.linspace(0,np.pi/2,34);A=np.unique(np.round(np.r_[a0+4.2*(1-np.cos(th)),np.linspace(a0+4.2,a1-5.,118),a1-5.*(1-np.cos(th))],5));A=np.unique(np.r_[A[np.abs(A-fold)>.55],fold+np.array([-.5,-.36,-.25,-.17,-.11,-.07,-.035,0,.035,.07,.11,.17,.25,.36,.5])])
q=np.linspace(-1,1,2401);nu=171;K=np.empty((len(A),nu));Lx=np.empty_like(K)
for j,a in enumerate(A):                                     # even spacing along every row, rim kept back by half the thickness
    P=fn(q,np.full_like(q,a));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L-=L[-1]/2;e_=np.clip((a-(AN-h*.95-5.))/5.,0,1);t=np.linspace(-1,1,nu)*(L[-1]-h*.95-4.3*(1-math.sqrt(1-min(.9999,e_)**2))-3.0*(1-math.sqrt(1-min(.9999,max(0,1-(a-h*.95)/4.2))**2)));K[j]=np.interp(t,L,q);Lx[j]=t
# side seams: from the kink in the rim down through the corner of the seat
R=row(A)[:,None]*np.ones((1,nu));ks=np.interp(R,[6.7,7.0,7.4,8.0,9.,10.5,12.5,14.2,15.2],[1.04,.93,.82,.72,.64,.585,.55,.53,.52]);dist=np.empty_like(K)
AA=A[:,None]*np.ones((1,nu));X0=np.abs(fn(K,AA)[...,0]);AA=AA+.32*np.clip(1-(X0/8.2)**2,0,1)*np.exp(-((A[:,None]-fold)/3)**2);M=fn(K,AA)
for _ in range(2):M[1:-1,1:-1]=.5*M[1:-1,1:-1]+.125*(M[2:,1:-1]+M[:-2,1:-1]+M[1:-1,2:]+M[1:-1,:-2])
N=normals(M);c=N[20,nu//2];N=N*np.sign(c[1])                 # outward: away from the sitter at the back
half=Lx[:,-1:]*1.0;sd=(np.abs(K)-ks)*half*1.25;gate=z_((R-6.75)/.3)*(1-z_((R-14.6)/.8));side=gate*(.075*np.exp(-(sd/.075)**2)+.045*np.exp(-(sd/.45)**2))
# inside: foam fills the hollow beside the head panel; one shallow stitched fold with soft swells
cq=CS(AA);cy,ry,p1,p2,cc=cq[...,0],cq[...,3],cq[...,5],cq[...,6],cq[...,7];w=np.abs(K);x=3*w*(1-w)**2*p1+3*w*w*(1-w)*p2+w**3;g=3*w*w*(1-w)*cc+w**3
dd=cy-ry;nat=g*dd;dc=3.7-np.log1p(np.exp((3.7-dd)*3))/3+0*dd;dc=np.maximum(dc,.4)
head=dc*(.55+.45*np.minimum(1,x/.95)**2.2);lum=.55*dc*(1+.30*np.minimum(1,x)**2);tg=head+(lum-head)*z_((R-5.2)/1.9);u_=tg-nat;soft=.5*(u_+np.sqrt(u_*u_+.35))   # inside: foam to one even depth, flat across, running on below the fold
fill=soft*z_((AA+.6)/1.9)*(1-z_((R-8.3)/3.2))*(1-z_((w-.88)/.14))
X=np.abs(M[...,0]);d=A[:,None]-fold+0*X;end=1-z_((X-9.2)/1.1);inn=end*(.17*np.exp(-(d/.085)**2)+.10*np.exp(-(np.abs(d)/.5)))-.13*(1-z_((X-7.5)/2.5))*np.exp(-((np.abs(d)-1.5)/1.1)**2)+.16*np.exp(-((X-9.5)/.33)**2-(d/.28)**2)
thin=.40*z_((R-12.8)/2.6)*(1-.6*z_((np.abs(K)-.62)/.25));UV=np.stack([Lx,AA*1.0],-1);inn=inn+thin;side=side+thin*.75;inn=inn-thin*.75;padded(s,M,N,TH,TW,UV,seam=(inn-fill+side,side),rim=np.ones_like(M[...,0]),rimp=.62,SQ=2.3,puff=.05,flip=True)
si=inn-fill+side;IN=M-N*(h-si)[...,None];OUT=M+N*(h-thin[...,None]*0)
# dark dust cover under the seat
J=np.where((R[:,0]>14.1)&(R[:,0]<16.75))[0];ii=np.linspace(0,nu-1,nu).astype(int);ii=ii[np.abs(np.linspace(-1,1,nu))<.50];sub=np.ix_(J,ii);padded(s,(M+N*(h+.06-thin*.75)[...,None])[sub],N[sub],.16,CI,UV[sub],puff=0,flip=True)
# ---------------------------------------------------------------- seat: one full cushion that sits against the arms and the back
zs=15.35;O=[]
for i in range(nu//2,nu):
    z=IN[:,i,2];j=np.where((z[:-1]>=zs)&(z[1:]<zs))[0]
    if len(j)==0:break
    j=j[0];f=(z[j]-zs)/(z[j]-z[j+1]);p=IN[j,i]*(1-f)+IN[j+1,i]*f;O.append(p[:2])
O=np.array(O);O=O[O[:,1]>-12.6];O[:,0]+=.10;x1,y1=O[-1];fr=[];XF=x1+.15                                                  # then round the front corner
for t in np.linspace(0,1,40)[1:]:a=t*np.pi/2;fr.append((XF*np.cos(a)**(2/3.4) if t<1 else 0,y1-(y1+15.25)*np.sin(a)**(2/2.6)))
H_=np.r_[O,np.array(fr)];Oq=np.r_[H_,(H_*[-1,1])[::-1][1:-1]]
def even(P,n):L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];t=np.linspace(0,L[-1],n,endpoint=False);return np.stack([np.interp(t,L,np.r_[P,P[:1]][:,k]) for k in(0,1)],1)
ns=340;Oq=even(Oq,ns)
for _ in range(14):Oq=.5*Oq+.25*(np.roll(Oq,1,0)+np.roll(Oq,-1,0))
if ((np.roll(Oq,-1,0)-Oq)[:,1]*Oq[:,0]).sum()<0:Oq=Oq[::-1]
C0=np.array([0,-4.]);v=Oq-C0;ln=np.linalg.norm(v,axis=1)
top=lambda x,y:17.40-.055*(y+8)-.0092*x*x-.075*np.maximum(-11.2-y,0)**2+.0*x;mid=lambda x,y:14.98+.0052*x*x-.055*(y+8)-.02*np.maximum(-10-y,0)**2;bot=lambda x,y:mid(x,y)-1.15
def ring(d,sd,RR=2.0):
    p=C0+v*(1-d/ln)[:,None];f=max(0,1-(1-min(d,RR)/RR)**2.3)**(1/2.1);m_=mid(p[:,0],p[:,1]);t=(top if sd>0 else bot)(p[:,0],p[:,1]);return np.c_[p,m_+(t-m_)*f]
ds=[2.0*(1-math.cos(a)) for a in np.linspace(0,np.pi/2,14)]+[2.7,3.6,4.7,6.];deep=lambda sd:[np.c_[(p:=C0+(v*(1-6./ln)[:,None])*k),(top if sd>0 else bot)(p[:,0],p[:,1])] for k in(.85,.68,.5,.32,.16,.03)]
def halfc(R_,off,flip):
    R_=np.array(R_);k=14;uv=R_[...,:2].copy();dr=nz(R_[0][:,:2]-R_[k][:,:2])
    for j in range(k-1,-1,-1):uv[j]=uv[j+1]+dr*np.linalg.norm(R_[j]-R_[j+1],axis=1)[:,None]
    cl=lambda x:np.concatenate([x,x[:,:1]],1);s.grid(cl(R_),TW,cl(uv)+off,flip=flip);s.add(R_[-1],[range(ns) if flip is False else list(range(ns))[::-1]],TW,uv=uv[-1]+off)
halfc([ring(d,1) for d in ds]+deep(1),[0,200],False);halfc([ring(d,-1) for d in ds]+deep(-1),[60,200],True)
# ---------------------------------------------------------------- frame: bent rod, the rail lies against the shell at 18.1 in
r=.31;zr=18.1;HP=[]
for i in range(nu//2,nu):
    z=OUT[:,i,2];j=np.where((z[:-1]>=zr)&(z[1:]<zr))[0]
    if len(j):j=j[0];f=(z[j]-zr)/(z[j]-z[j+1]);HP.append(OUT[j,i]*(1-f)+OUT[j+1,i]*f)
HP=np.array(HP)[:,:2];t=nz(np.gradient(HP,axis=0));n=np.stack([-t[:,1],t[:,0]],1);n*=np.sign((n*(HP-[0,2])).sum(1))[:,None];HP=HP+n*(r+.02);HP=HP[HP[:,1]>9.5+OY];HP[0,0]=0;HP=np.array([p for i,p in enumerate(HP) if i%3==0 or i==len(HP)-1])
def smooth(P,n):                                             # even points on a curve through P
    P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];Q=np.stack([np.interp(np.linspace(0,L[-1],n),L,P[:,k]) for k in range(P.shape[1])],1)
    for _ in range(3):Q[1:-1]=.5*Q[1:-1]+.25*(Q[2:]+Q[:-2])
    return Q
half_=[(14.05,1.62+OY,0.02),(13.72,4.45+OY,16.2)]+[(13.72-.02*k,4.45+OY+d_,z) for k,(d_,z) in enumerate(((.25,17.0),(.75,17.65),(1.45,18.02),(2.2,zr)))];xe=half_[-1][0];half_+=[(p[0],p[1],zr) for p in HP[::-1]]
P=np.array(half_+[(-p[0],p[1],p[2]) for p in half_[::-1]][1:]);tube(s,smooth(P,260),r,BL,closed=False,k=16)
def rod(P,r,n=24,k=14):tube(s,smooth(P,n),r,BL,closed=False,k=k)
q=HP[np.argmin(np.abs(HP[:,1]-OY-22.2))]
for x in(-1,1):
    tp=np.array([x*(q[0]-.05),q[1],zr]);ft=np.array([x*11.85,26.4+OY,.02]);rod([ft,tp],r,16,16);m=ft+(tp-ft)*(6.75/zr);rod([m,(x*8.4,19.4+OY,8.1),(x*7.85,18.4+OY,8.38),(x*7.7,17.0+OY,8.75),(x*7.7,3.9+OY,12.2)],.27,60)
    for fx,fy in((14.05,1.62+OY),(11.85,26.4+OY)):s.lathe([(.325,0),(.325,.3)],'S_U02_BlackPlastic',x*fx,fy,20)
rod([(-13.8,3.85+OY,12.45),(13.8,3.85+OY,12.45)],.28,8)
s.finish()
