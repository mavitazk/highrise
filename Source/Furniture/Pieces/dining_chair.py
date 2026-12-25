"""Room & Board Erwin dining chair (the owner's: black ash frame, grey FABRIC seat, not the leather of the listing). Measured in photo 8655: camera solved from the Aria table, then the chair's points placed in the room.
blender -b --factory-startup -P dining_chair.py -> fbx/SM_B_DiningChair3.fbx"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
bpy.ops.wm.read_factory_settings(use_empty=True);s=Mesh('SM_B_DiningChair3');WD,FB='M_B_ErwinAsh','M_B_ErwinWool';OY=-8.9
sm=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
def rod(P,r,off=0,k=28,bend=2,n=60,dome=.10):               # turned leg: P centre line, r radius along it, wood grain runs along the length
    P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,L[-1],n);C=np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1);R=np.interp(t,L,r)
    for _ in range(bend):C[1:-1]=.25*C[:-2]+.5*C[1:-1]+.25*C[2:]
    d=nz(np.gradient(C,axis=0));C=np.r_[C[:1],C[:1]+d[:1]*dome*.3,C[:1]+d[:1]*dome,C[1:-1],C[-1:]-d[-1:]*dome,C[-1:]-d[-1:]*dome*.3,C[-1:]];d=np.r_[d[:1],d[:1],d,d[-1:],d[-1:]];R=np.r_[R[0]-dome,R[0]-dome*.3,R,R[-1]-dome*.3,R[-1]-dome]
    a=np.linspace(0,2*np.pi,k+1);x=nz(np.cross([0,1,0],d));y=np.cross(d,x);G=C[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    uv=np.stack([l[:,None]+0*a[None]+off,0*l[:,None]+a[None]*R.mean()+off*.37],-1);s.grid(G,WD,uv,sharp=60)
    for j in(0,-1):q=G[j,:-1];s.add(q,[list(range(k))[::-1] if j==0 else list(range(k))],WD,uv=q[:,:2]+off)
for x in(-1,1):
    rod([(x*9.24,0+OY,0),(x*8.6,.9+OY,17.86)],[.74,.62],off=20+x*9)
    rod([(x*9.55,17.85+OY,0),(x*7.62,15.35+OY,16.3),(x*7.5,16.45+OY,23.3),(x*7.5,16.36+OY,24.0),(x*7.5,16.22+OY,24.9)],[.70,.78,.68,.58,.30],off=60+x*13,n=90,bend=6)
# ---------------------------------------------------------------- rails under the seat: deep at the legs, rising out of sight towards the middle
def rail(p,q,off):
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);d=(q-p)/L;n=np.array([-d[1],d[0]]);o=[(0,16.95),(0,14.95)]+[(4.6,16.75),(L-4.6,16.75)]+[(L,14.95),(L,16.95)]
    f=lambda e:(lambda c:(*(p+d*c[0]+n*e),c[1]));s_=len(s.UV);s.solid(o,f(-.36),f(.36),WD,.09)
    for i in range(s_,len(s.UV)):                            # grain along the rail
        s.UV[i]=[(((s.V[v][0]-p[0])*d[0]+(s.V[v][1]-p[1])*d[1]+off)*I,(s.V[v][2]+((s.V[v][0]-p[0])*n[0]+(s.V[v][1]-p[1])*n[1])+off*.3)*I) for v in s.F[i]]
F1,F2,B1,B2=(-8.2,1.2+OY),(8.2,1.2+OY),(-7.3,15.1+OY),(7.3,15.1+OY);rail(F1,F2,5);rail(B2,B1,37);rail(F2,B2,71);rail(B1,F1,103)
# ---------------------------------------------------------------- back rail: bent band with full round ends
RO,TH,HH,ZC=10.66,.74,1.98,25.5;yc=8.94+OY;half=math.asin(9.95/RO);n=210;M_=40;G=[];U=[];arc=RO*half
tt=np.sin(np.linspace(-np.pi/2,np.pi/2,n));tt=np.sign(tt)*(1-(1-np.abs(tt))**1.0);k=np.linspace(0,2*np.pi,M_+1);cx=np.sign(np.cos(k))*np.abs(np.cos(k))**.45;cz=np.sign(np.sin(k))*np.abs(np.sin(k))**.22
for t in tt:
    e=arc*(1-abs(t));h=HH*math.sqrt(max(1e-5,1-(1-min(1,e/HH))**2));th=TH/2*(.35+.65*math.sqrt(max(0,1-(1-min(1,e/.3))**2)));a=t*half;ed=np.clip((HH-np.abs(h*cz))/.5,0,1)
    r=RO-TH/2+th*cx+.05*h*cz;G.append(np.c_[r*math.sin(a),yc+r*math.cos(a),ZC+h*cz]);U.append(np.c_[0*k+t*arc+150,h*cz+np.where(cx>0,0,7)*0+cx*th])
G=np.array(G);G[:,-1]=G[:,0];s.grid(G,WD,np.array(U),flip=False,sharp=60)
for j in(0,-1):q=np.array(G[j][:-1]);s.add(q,[list(range(M_))[::-1] if j==0 else list(range(M_))],WD,uv=np.array(U[j][:-1]))
# ---------------------------------------------------------------- seat: soft pad, corners tucked in behind the leg tops, edges bellying down between the legs
ns=360;ph=np.linspace(0,2*np.pi,ns,endpoint=False);cc,ss=np.cos(ph),np.sin(ph);nn=np.where(ss<0,5.4,4.2);rr=(np.abs(cc)**nn+np.abs(ss)**nn)**(-1/nn);X,Y=rr*cc,rr*ss
yy=8.0+Y*8.25;hw=9.4-2.2*sm((yy-6.5)/9.6);Oq=np.c_[X*hw,yy+OY]
def even(P,n):L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];t=np.linspace(0,L[-1],n,endpoint=False);return np.stack([np.interp(t,L,np.r_[P,P[:1]][:,j]) for j in(0,1)],1)
Oq=even(Oq,ns)
for _ in range(10):Oq=.5*Oq+.25*(np.roll(Oq,1,0)+np.roll(Oq,-1,0))
C0=np.array([0,8.+OY]);v=Oq-C0;ln=np.linalg.norm(v,axis=1);sq=lambda p:(p-C0)/[9.0,8.25]
cor=lambda p:np.clip(np.abs(sq(p)[:,0]*sq(p)[:,1]),0,1)       # 0 in the middle of an edge, near 1 at a corner
top=lambda p:18.45-.30*cor(p)**1.5+.34*(1-np.clip((np.abs(sq(p))**2.5).sum(1),0,1))-.20*np.exp(-((sq(p)[:,0])/.55)**2)*np.clip(-sq(p)[:,1],0,1)**3
fr=lambda p:.35+.65*sm((.25-sq(p)[:,1])/.8)           # 1 at the front corners, near 0 at the back
bot=lambda p:15.70+1.45*(cor(p)/.80)**1.8*fr(p)
def ring(d,sd,RR):
    p=C0+v*(1-d/ln)[:,None];f=max(0,1-(1-min(d,RR)/RR)**2.2)**(1/2.2);b,t=bot(p),top(p);m=b+(t-b)*.50;return np.c_[p,m+((t if sd>0 else b)-m)*f]
def halfc(sd,RR,off,flip):
    ds=[RR*(1-math.cos(a)) for a in np.linspace(0,np.pi/2,16)]+[RR+.5,RR+1.2,RR+2.2];R_=[ring(d,sd,RR) for d in ds]
    for q in(.55,.44,.33,.22,.11,.02):p=C0+v*q;R_.append(np.c_[p,(top if sd>0 else bot)(p)])
    R_=np.array(R_);k=15;uv=R_[...,:2].copy();dr=nz(R_[0][:,:2]-R_[k][:,:2])
    for j in range(k-1,-1,-1):uv[j]=uv[j+1]+dr*np.linalg.norm(R_[j]-R_[j+1],axis=1)[:,None]
    cl=lambda x:np.concatenate([x,x[:,:1]],1);s.grid(cl(R_),FB,cl(uv)+off,flip=flip,sharp=180);s.add(R_[-1],[list(range(ns)) if not flip else list(range(ns))[::-1]],FB,uv=uv[-1]+off,sharp=180)
halfc(1,1.15,[0,0],False);halfc(-1,1.5,[60,40],True)
s.finish()
