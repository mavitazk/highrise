"""Blu Dot Heads Up lounge chair with wood base, from the maker's front and side drawing (33 x 36 x 42 in), pictures he1-*, photos 8702 and 8703.
blender -b --factory-startup -P headsup.py [-- nopillow] -> fbx/SM_B_HeadsUp4.fbx.  y in the comments: inches behind the front of the seat; the model's middle is at 14.5."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from padded import *
bpy.ops.wm.read_factory_settings(use_empty=True);PIL='nopillow' not in sys.argv;s=Mesh('SM_B_HeadsUp4' if PIL else 'SM_B_HeadsUp4_photo');GR,OAK='M_B_WoolGrey','M_B_OakWarm';O=np.array([0,-14.5,0])
def soft(x,y,sg):                                           # the same curve with its corners rounded over sg inches
    q=np.linspace(x[0]-3*sg,x[-1]+3*sg,900);v=np.interp(q,x,y);v[q<x[0]]=y[0]+(q[q<x[0]]-x[0])*(y[1]-y[0])/(x[1]-x[0]);v[q>x[-1]]=y[-1]+(q[q>x[-1]]-x[-1])*(y[-1]-y[-2])/(x[-1]-x[-2]);d=q[1]-q[0];k=np.exp(-.5*(np.arange(-int(3*sg/d),int(3*sg/d)+1)*d/sg)**2);k/=k.sum();w=np.convolve(np.pad(v,len(k)//2,mode='edge'),k,'valid');return lambda z:np.interp(z,q,w)
def solve(th0,lf,bend,yc,ye,xe):                             # wing angle that brings the edge to the drawn width
    a,b=.6,1.55
    for _ in range(30):
        m=(a+b)/2;l,X,Y=bent(th0,m,lf,bend);x=np.interp(-(ye-yc),-Y[0],X[0])
        if x>xe:a=m
        else:b=m
    return m
# ---------------------------------------------------------------- wing back: one bent panel
T=1.35;h=T/2;zt=np.linspace(18,44,27);rear=lambda z:28.6+.338*(z-20.2);yc=lambda z:rear(z)-h*1.05
lf=np.interp(zt,[20,29,42],[9.6,9.9,10.9]);th0=np.interp(zt,[20,30,42],[.52,.36,.26]);bd=np.full(27,4.2)
EY=([20.2,20.5,21.0,21.9,23.6,25.4,26.6,27.8,29.3,33,39.1,40.6,41.6,42.0],[25.6,24.6,23.55,22.55,21.35,20.15,19.6,19.35,19.45,20.7,22.8,23.7,25.0,26.5])       # front edge of the wing, side view
XE=lambda z:np.interp(z,[21,23.8,26.5,29.6,40.2],[11.7,13.2,14.4,15.15,16.25])
nd=np.array([22.5,24,26,28,30,33,36,39.]);t1=np.array([solve(np.interp(z,zt,th0),np.interp(z,zt,lf),4.2,yc(z),np.interp(z,*EY)+h,XE(z)-h*.55) for z in nd]);print('wing angles',np.degrees(t1).round(1));c=np.polyfit(nd,t1,1)
P=Panel(zt,th0,np.polyval(c,zt),lf,bd,yc);inset=(ZW:=np.linspace(20.2,42,90),soft(*EY,.55)(ZW)+h)
M,D,Z=leaf(P,lambda l,y:20.2+h*.9+0*l,lambda l,y:42.1-h*.9+0*l,inset,nw=81,nu=241,keep=10,extra=[e+k for e in(10.4,) for k in(-.3,-.15,-.08,-.04,0,.04,.08,.15,.3)])
N=normals(M);N=N*np.sign((N[30,len(N[0])//2]*[0,1,0]).sum())
sl=np.interp(Z,[24.2,25.2,28.6,30.0,42],[15.6,13.6,10.7,10.25,10.95]);g=groove((np.abs(D)-sl)*np.interp(Z,[29,31],[.36,1.]),.10)      # seam down the fold, then out to the edge
padded(s,M+O,N,T,GR,np.stack([D,Z*1.05],-1),seam=(g,g*0),rim=np.ones_like(D),rimp=.8)
# ---------------------------------------------------------------- arms and lower back: second bent panel
T2=1.3;h=T2/2;zt=np.linspace(7,23,17);rear2=lambda z:20.8+.72*(z-9.2);yc2=lambda z:rear2(z)-h*1.2
lf=np.interp(zt,[9,20],[8.2,10.2]);bd=np.full(17,5.2);th0=np.full(17,.58)
ZT_=soft([1,6,8,14,20,23,28.3],[17.9,18.8,19.05,19.6,20.2,20.5,20.85],1.6);ZT=lambda l,y:ZT_(y);ZB=lambda l,y:np.interp(y,[3.4,4.6,18.6,21],[13.45,13.25,9.6,9.0])
EY2=([9,13.2,13.5,14.2,15.4,16.5,17.3,18.2,18.75],[4.9,4.7,3.8,3.45,3.9,4.55,5.3,6.6,8.4])
nd=np.array([11.5,13.,14.5,16,17.5,18.5]);xe=np.interp(nd,[11.4,14,16,18.3],[13.0,13.85,14.55,15.1]);t1=np.array([solve(.58,np.interp(z,zt,lf),5.2,yc2(z),5.2+h,x-h) for z,x in zip(nd,xe)]);print('arm angles',np.degrees(t1).round(1));c=np.polyfit(nd,t1,1)
P2=Panel(zt,th0,np.polyval(c,zt),lf,bd,yc2);M,D,Z=leaf(P2,lambda l,y:ZB(l,y)+h*.8,lambda l,y:ZT(l,y)-h*.9,(ZQ:=np.linspace(9,18.75,60),soft(*EY2,.42)(ZQ)+h),nw=33,nu=201,keep=5,extra=[9.9+k for k in(-.3,-.15,-.08,-.04,0,.04,.08,.15,.3)])
N=normals(M);N=N*np.sign((N[16,len(N[0])//2]*[0,1,0]).sum());g=groove(np.abs(D)-np.interp(Z,[9,20],[8.6,10.3]),.10)
padded(s,M+O,N,T2,GR,np.stack([D,Z*1.05+30],-1),seam=(g,g*0),rim=np.ones_like(D),uv0=(0,150),rimp=.8)
# ---------------------------------------------------------------- seat: padded slab between the arms, bowed front with full corners
def inner(y,z):l=P2.end(z,y);p=P2.at(np.array([l]),np.array([float(z)]))[0];return p[0]-h
ys=np.linspace(6.5,17.6,14);xs=np.array([inner(y,14.6-.16*(y-6)) for y in ys])+.12;back=[(x,y) for x,y in zip(xs,ys)]
fr=[(12.75-.0,3.1),(12.35,1.75),(11.3,.95),(9.5,.55),(6.5,.22),(3,.04),(0,0)];side=fr[::-1]+[(12.75,4.6)]+back+[(xs[-1]*.86,19.3),(xs[-1]*.6,20.3),(xs[-1]*.3,20.7),(0,20.8)]
A=np.array(side);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];q=np.linspace(0,t[-1],260);A=np.stack([np.interp(q,t,A[:,k]) for k in(0,1)],1)
Oq=np.r_[A,(A*[-1,1])[::-1][1:-1]]
for _ in range(12):Oq=.5*Oq+.25*(np.roll(Oq,1,0)+np.roll(Oq,-1,0))
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Oq,Oq[:1]],axis=0),axis=1))];ns=360;t=np.linspace(0,L[-1],ns,endpoint=False);Oq=np.stack([np.interp(t,L,np.r_[Oq,Oq[:1]][:,k]) for k in(0,1)],1)
C0=np.array([0,10.3]);v=Oq-C0;ln=np.linalg.norm(v,axis=1)
top=lambda x,y:16.65-.215*np.maximum(y-5.,0)+.55*np.exp(-((y-12)/7)**2)-.0135*np.maximum(5.-y,0)**2.05+.0052*x*x-.034*np.maximum(np.abs(x)-9,0)**2
bot=lambda x,y:13.35-.215*y+.012*np.maximum(np.abs(x)-8,0)**2+.05*np.maximum(2.5-y,0)
TH=3.7;RR=TH/2
def ring(d,sd):
    p=C0+v*(1-d/ln)[:,None];f=max(0,1-(1-min(d,RR)/RR)**2.5)**(1/2.2);a,b=top(p[:,0],p[:,1]),bot(p[:,0],p[:,1]);m_=(a*.46+b*.54);return np.c_[p,m_+(a-m_ if sd>0 else b-m_)*f]
ds=[RR*(1-math.cos(q)) for q in np.linspace(0,np.pi/2,13)]+[2.6,3.4,4.4,5.8,7.4]
def deep(sd):
    o=[]
    for k in(.82,.62,.42,.22,.04):p=C0+v*(1-7.4/ln)[:,None];p=C0+(p-C0)*k;o.append(np.c_[p,(top if sd>0 else bot)(p[:,0],p[:,1])])
    return o
if ((np.roll(Oq,-1,0)-Oq)[:,1]*(Oq[:,0])).sum()<0:v=v[::-1];ln=ln[::-1];Oq=Oq[::-1]
def half(R,off,flip):                                         # weave flat on top, rolled down over the edge
    R=np.array(R);k=13;uv=R[...,:2].copy();dr=nz(R[0][:,:2]-R[k][:,:2])
    for j in range(k-1,-1,-1):uv[j]=uv[j+1]+dr*np.linalg.norm(R[j]-R[j+1],axis=1)[:,None]
    cl=lambda x:np.concatenate([x,x[:,:1]],1);s.grid(cl(R+O),GR,cl(uv)+off,flip=flip);s.add(R[-1]+O,[range(ns) if flip is False else list(range(ns))[::-1]],GR,uv=uv[-1]+off)
up=[ring(d,1) for d in ds]+deep(1);dn=[ring(d,-1) for d in ds]+deep(-1);half(up,[0,240],False);half(dn,[60,240],True)
# ---------------------------------------------------------------- oak base
def round_bar(p,q,r0,r1,cap=.18):                             # turned leg with softly rounded ends
    p,q=np.array(p,float)+O,np.array(q,float)+O;d=nz(q-p);a=nz(np.cross(d,[0,1,.2]));b=np.cross(d,a);Ln=np.linalg.norm(q-p);t=np.linspace(0,2*np.pi,28,endpoint=False);R=[]
    for u,k in((0,1-cap),(cap*.35,1-cap*.35),(cap,1)):R.append((u,r0*k))
    for u in np.linspace(.1,.9,7):R.append((Ln*u,r0+(r1-r0)*u))
    for a_ in np.linspace(0,np.pi/2*.96,8):R.append((Ln-r1*.8+r1*.8*math.sin(a_),r1*math.cos(a_)))
    G=np.array([p+d*u+np.outer(np.cos(t),a)*k+np.outer(np.sin(t),b)*k for u,k in R]);per=np.linspace(0,2*np.pi*r0,29);uv=np.array([[(u,x) for x in per] for u,k in R]);s.grid(np.concatenate([G,G[:,:1]],1),OAK,uv,flip=False);s.add(G[0],[list(range(28))[::-1]],OAK);s.add(G[-1],[list(range(28))],OAK)
def rail(p,q,hh,w):                                          # flat bar on edge between two points, hh high, w thick
    p,q=np.array(p,float)+O,np.array(q,float)+O;d=nz(q-p);sd=nz(np.cross(d,[0,0,1]));upv=np.cross(sd,d);Ln=np.linalg.norm(q-p);f=lambda k:(lambda e:tuple(p+d*e[0]+upv*e[1]+sd*k))
    s.solid([(0,-hh/2),(Ln,-hh/2),(Ln,hh/2),(0,hh/2)],f(-w/2),f(w/2),OAK,.12)
for x in(-1,1):
    round_bar((x*11.05,2.35,.12),(x*8.95,5.25,13.0),.70,.72);round_bar((x*11.85,26.75,.12),(x*9.95,22.0,15.75),.70,.74)
    for a,b,y in((11.05,0,2.35),(11.85,0,26.75)):s.lathe([(.45,0),(.45,.16)],'M_B_CoverInk',x*a,y+O[1],20)
    rail((x*9.35,5.1,11.75),(x*10.45,23.6,7.75),2.1,.85)
rail((-9.2,5.0,11.55),(9.2,5.0,11.55),2.5,.85)
if PIL:old_part(s,D_:=os.path.dirname(os.path.abspath(__file__))+'/../../Units/U02/fbx-b/SM_B_HeadsUp3.fbx',['M_B_Ivory'],(0,PY,PZ) if (PY:=.4) and (PZ:=.2) else 0)
if PIL:s.V=[tuple(np.array(v,float)-[0,3.39,0]) for v in s.V]   # centred front to back like SM_B_HeadsUp3, so it stands where the old one stood (the _photo version keeps the camera-match origin)
s.finish()
