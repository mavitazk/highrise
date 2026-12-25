"""Blu Dot Close Encounter swivel chair, from the maker's front and side drawing (33 x 30.7 x 30 in) and pictures ec1-swvlng*.
blender -b --factory-startup -P swivel_chair.py  -> fbx/SM_B_Swivel6.fbx
One leaning shell: every level cut is a round-backed U, wider and deeper toward the top. Its side outline is a D: long top and bottom edges joined by a half ellipse at the front of each arm."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
bpy.ops.wm.read_factory_settings(use_empty=True);s=Mesh('SM_B_Swivel6');BO,BL,BK='M_B_Boucle','M_B_Steel','S_U02_BlackPlastic'
T=2.35;EX=2.15                                               # padded thickness; roundness of the U
ZW=np.array([9.,11,12.6,14.18,17.38,20.35,23.72,26.01,28,31]);XW=np.array([11.2,11.95,12.47,13.,14.,15.,15.97,16.45,16.72,16.95])
c3=np.polyfit(ZW,XW,3);Xw=lambda z:np.polyval(c3,z)+.04;Yb=lambda z:9.85+.381*(z-12.2)
zt=lambda y:28.32+.1*y;zb=lambda y:12.17-.1237*y;YC,FR=-7.8,6.86     # sloping top and bottom edge; where the round front starts, how far it reaches
def outer(L,z):                                              # L: 0 at the middle of the back, 1 at the widest point, then inches forward / 7 ; signed for the side
    a=np.abs(L);th=np.clip(1-a,0,1)*np.pi/2;x=Xw(z)*np.cos(th)**(2/EX);y=Yb(z)*np.sin(th)**(2/EX);f=np.maximum(a-1,0)*7;y=y-f;x=x-.55*(f/14.6)**2
    return np.stack([np.sign(L)*x,y,z],-1)
# even spacing along the level cut at mid height
q=np.linspace(0,3.2,16001);Q=outer(q,np.full_like(q,20.4));AL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];toL=lambda d:np.sign(d)*np.interp(np.abs(d),AL,q);dist=lambda L:np.interp(L,q,AL)
yof=lambda d:np.interp(np.abs(d),AL,Q[:,1])
h=T/2;R1=FR-h;dC=float(dist(1+(-YC)/7));dF=dC+R1             # arc length where the round front starts and ends (middle of the padding)
SEAM=float(dist(1-np.arcsin(.63**(EX/2))/(np.pi/2)))          # back corner seams
def surf(d,w):                                               # d: signed distance from the middle of the back, w: -1 bottom .. 1 top, on the outside face
    y=yof(d);lean=.93;lo,hi=zb(np.maximum(y,YC))+h*lean,zt(np.maximum(y,YC))-h*lean
    for _ in range(3):                                       # the back leans, so its height sets how far back it is
        z=(lo+hi)/2+(hi-lo)/2*w;P=outer(toL(d),z);y=P[...,1];yy=np.maximum(y,YC);lo,hi=zb(yy)+h*lean,zt(yy)-h*lean
    return P
def normal(d,w,e=.02):
    w0,w1=np.clip(w-e,-1,1),np.clip(w+e,-1,1);return nz(np.cross(surf(d,w1)-surf(d,w0),surf(d+e*4,w)-surf(d-e*4,w)))     # points out of the chair
nw=41;w=np.sin(np.linspace(-np.pi/2,np.pi/2,nw))
u=np.linspace(-1,1,181);u=np.sort(np.r_[u,[g*(SEAM/dF+k/dF) for g in(-1,1) for k in(-.42,-.3,-.24,-.2,-.16,-.1,-.05,0,.05,.1,.16,.3,.42)]]);keep=np.r_[True,np.diff(u)>.0012];u=u[keep]
UU,WW=np.meshgrid(u,w);end=R1*(1-np.sqrt(np.maximum(0,1-WW**2)));DD=UU*dF;a=np.abs(DD);DD=np.sign(DD)*np.where(a>dC-6,dC-6+(a-(dC-6))*(R1+6-end)/(R1+6),a)
O=surf(DD,WW);Nn=normal(DD,WW);MID=O-Nn*h
sm=lambda x:x*x*(3-2*x)
def seams(d):                                                # stitched seam: a fine groove with a second row of stitches beside it
    g=np.zeros_like(d)
    for k in(-1,1):t=(d-k*SEAM)*k;g+=.08*np.exp(-(t/.06)**2)+.05*np.exp(-((t+.24)/.05)**2)+.05*np.exp(-(t/.7)**2)
    return g
puff=.06*(1-WW**4)
UVo=np.stack([DD,O[...,2]*1.05],-1)
s.grid(MID+Nn*(h+puff-seams(DD))[...,None],BO,UVo,flip=True);s.grid(MID-Nn*(h+puff*.6-seams(DD))[...,None],BO,UVo+[90,0])
# round edge all the way round
nj,ni=O.shape[:2];loop=[(0,i) for i in range(ni)]+[(j,ni-1) for j in range(1,nj)]+[(nj-1,i) for i in range(ni-2,-1,-1)]+[(j,0) for j in range(nj-2,0,-1)]
J=np.array([p[0] for p in loop]);K=np.array([p[1] for p in loop]);Bp,Bn=MID[J,K],Nn[J,K];d=np.linalg.norm(np.roll(Bp,-1,0)-Bp,axis=1);ok=d>1e-4;J,K,Bp,Bn=J[ok],K[ok],Bp[ok],Bn[ok]
tan=nz(np.roll(Bp,-1,0)-np.roll(Bp,1,0))
for _ in range(6):tan=nz(tan+.5*(np.roll(tan,1,0)+np.roll(tan,-1,0)))
E=nz(np.cross(Bn,tan));ctr=MID.reshape(-1,3).mean(0)
dB,wB=DD[J,K],WW[J,K];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Bp,axis=0),axis=1))];g0=seams(dB);pf=.06*(1-wB**4)
SQ=2.5;ph=np.sort(np.r_[np.linspace(-np.pi/2,np.pi/2,33),.74+np.array([-.1,-.06,-.03,0,.03,.06,.1])])            # the padded edge is a little squarer than a half circle
front=np.clip((np.abs(dB)-SEAM)/3.,0,1);front=sm(front)      # the edge seam runs along each arm and fades at the back corner
rows=[]
for p in ph:
    c,q_=np.cos(p)**(2/SQ),np.sign(p)*abs(np.sin(p))**(2/SQ);g=g0+front*(.07*np.exp(-((p-.74)/.045)**2)+.03*np.exp(-((p-.74)/.22)**2));k=pf*np.abs(q_)*(1 if q_>0 else .6);rows.append(Bp+E*(c*(h-g))[:,None]+Bn*(q_*(h-g)+np.sign(q_)*k)[:,None])
rows=np.array(rows);uvr=np.stack([np.broadcast_to(arc,(len(ph),len(arc))),np.broadcast_to((ph*h)[:,None],(len(ph),len(arc)))],-1)+[0,60]
rows=np.concatenate([rows,rows[:,:1]],1);uvr=np.concatenate([uvr,uvr[:,-1:]+[.2,0]],1);s.grid(rows,BO,uvr,flip=True)
# ------------------------------------------------------------------ seat: one padded, dished slab that slopes back
TH,YF=2.95,-11.9
def outline(n=360):
    zS=16.2;t=np.linspace(-1,1,n);L=t*(1+11./7);P=outer(L,np.full(n,zS));e=1e-3;t2=nz(outer(L+e,np.full(n,zS))-outer(L-e,np.full(n,zS)));N=np.stack([t2[:,1],-t2[:,0]],1);N=N*np.sign((N*P[:,:2]).sum(1))[:,None];p=P[:,:2]-N*(T-.18)
    x0,x1=p[0],p[-1];rc=1.6;fr=[]                            # rounded front corners and a slightly bowed front
    X=p[-1][0];Yk=p[-1][1]
    for q in np.linspace(0,np.pi/2,14)[1:]:fr.append((X-rc+rc*math.cos(q)-.0,Yk-rc*.9*math.sin(q)))
    x2,y2=fr[-1];xs=np.linspace(x2,-x2,90)[1:-1];mid=[(x,y2-.55*(1-(x/x2)**2)) for x in xs];return np.array(list(map(tuple,p))+fr+mid+[(-a,b) for a,b in fr[::-1]])
Oq=outline();L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Oq,Oq[:1]],axis=0),axis=1))];ns=320;t=np.linspace(0,L[-1],ns,endpoint=False);Oq=np.stack([np.interp(t,L,np.r_[Oq,Oq[:1]][:,k]) for k in(0,1)],1)
for _ in range(3):Oq=.5*Oq+.25*(np.roll(Oq,1,0)+np.roll(Oq,-1,0))
C0=np.array([0,-2.5]);v=Oq-C0;ln=np.linalg.norm(v,axis=1)
top=lambda x,y:17.2+.0115*np.minimum(np.abs(x),10.5)**2-.075*(y-YF)-.018*np.clip(y-YF-8,0,99)**1.2+.25*np.exp(-((y-YF-4)/4)**2)
bot=lambda x,y:14.3+.0100*x*x-.075*(y-YF)
def sring(d,side,f0=None):
    p=C0+v*(1-d/ln)[:,None];rr=TH/2;f=math.sqrt(max(0,1-(1-min(d,rr)/rr)**2)) if f0 is None else f0
    a,b_=top(p[:,0],p[:,1]),bot(p[:,0],p[:,1]);m=(a+b_)/2;hh=(a-b_)/2;return np.c_[p,m+side*hh*f]
ds=[TH/2*(1-math.cos(q)) for q in np.linspace(0,np.pi/2,11)]
near=[2.2,3.2,4.4,5.8,7.2]
def deep(side):
    out=[]
    for k in(.82,.6,.4,.2,.03):p=C0+v*(1-7.2/ln)[:,None];p=C0+(p-C0)*k;out.append(np.c_[p,(top if side>0 else bot)(p[:,0],p[:,1])])
    return out
up=[sring(x,1) for x in ds]+[sring(x,1) for x in near]+deep(1);SF=[(1-math.sqrt(1-f*f))*TH/2+g for f,g in((.60,.0),(.625,.035),(.64,.055),(.655,.035),(.68,.0))];FF=[.60,.625,.64,.655,.68]          # stitched seam low on the front
dn=[r_ for _,r_ in sorted([(math.sqrt(1-(1-x/(TH/2))**2),sring(x,-1)) for x in ds[1:] if not .58<math.sqrt(1-(1-x/(TH/2))**2)<.70]+[(f,sring(d_,-1,f)) for f,d_ in zip(FF,SF)],key=lambda q:q[0])]+[sring(x,-1) for x in near]+deep(-1)
if ((np.roll(Oq,-1,0)-Oq)[:,1]*Oq[:,0]).sum()<0:up=[r[::-1] for r in up];dn=[r[::-1] for r in dn]
def half(R,off,flip):                                         # weave laid flat on the top (or underside) and rolled down over the rim without stretching; R from the rim inwards
    R=np.array(R);k=min(range(len(R)),key=lambda i:abs(np.linalg.norm(R[i][:,:2]-R[0][:,:2],axis=1).mean()-3.2));uv=R[...,:2].copy();dr=nz(R[0][:,:2]-R[k][:,:2])
    for j in range(k-1,-1,-1):uv[j]=uv[j+1]+dr*np.linalg.norm(R[j]-R[j+1],axis=1)[:,None]
    cl=lambda x:np.concatenate([x,x[:,:1]],1);s.grid(cl(R),BO,cl(uv)+off,flip=flip);s.add(R[-1],[range(ns) if flip is False else list(range(ns))[::-1]],BO,uv=uv[-1]+off)
half(up,[0,120],False);half([up[0]]+dn,[60,120],True)
# ------------------------------------------------------------------ steel: spider under the seat, column, four legs
s.lathe([(.93,3.02),(1.0,3.1),(1.0,11.2),(.95,11.27)],BL);s.lathe([(.86,11.2),(.86,11.36)],BL);s.lathe([(.95,11.3),(1.0,11.36),(1.0,11.9),(.72,12.0),(.72,13.05)],BL)
for k in range(4):
    a=np.pi/4+k*np.pi/2;c,q_=math.cos(a),math.sin(a);zu=lambda r:float(bot(c*r,q_*r))
    def bar(poly,w_,m,bev=.05):s.solid(poly,lambda p:(c*p[0]+q_*w_/2,q_*p[0]-c*w_/2,p[1]),lambda p:(c*p[0]-q_*w_/2,q_*p[0]+c*w_/2,p[1]),m,bev)
    bar([(.6,11.42),(9.2,zu(9.2)-.42),(9.2,zu(9.2)+.02),(.6,13.0)],.34,BL,.03);bar([(8.5,zu(9.2)-.62),(9.7,zu(9.2)-.62),(9.7,zu(9.2)+.1),(8.5,zu(9.2)+.1)],1.1,BL)
    rt=15.05;bar([(.55,3.1),(rt-1.1,.26),(rt-.02,.26),(rt,1.22),(rt-.09,1.42),(rt-.3,1.55),(.55,4.67)],.92,BL,.07)
    bar([(rt-1.12,0),(rt-.1,0),(rt-.06,.3),(rt-1.2,.3)],.8,BK,.04)
s.finish()
