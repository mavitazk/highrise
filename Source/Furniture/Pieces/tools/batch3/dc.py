import numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
W,H=5712,4284;px=lambda *P:np.array([(430+x/.95,2600+y/.95) for x,y in P],float)
T=np.linspace(0,2*np.pi,1441);circ=lambda r,z:np.c_[r*np.cos(T),r*np.sin(T),0*T+z]
def pj(c,X):
    C=(np.atleast_2d(X)-c[3:6])@Ro.from_rotvec(c[:3]).as_matrix().T;return np.c_[W/2+c[6]*C[:,0]/C[:,2],H/2+c[6]*C[:,1]/C[:,2]]
def near(c,crv,o):
    P=pj(c,crv);d=P[None]-o[:,None];k=(d**2).sum(-1).argmin(1);return d[np.arange(len(o)),k]
top=px((645,268),(1830,190),(1110,388),(731,345),(1490,350),(1400,83),(1000,118),(1680,108),(900,372));ft=px((866,1140),(1170,1278),(1340,914),(1490,935),(1100,965),(1480,1215),(920,1212),(1560,960))
ax=px((1250,430),(1256,900))
def rc(c):return np.r_[near(c,circ(18,29),top).ravel(),near(c,circ(11.75,.25),ft).ravel(),(pj(c,[(0,0,27.5),(0,0,4)])-ax)[:,0],(c[6]-3950)/40]/4
best=None
for d in(70,100,130):
  for h in(50,62):
    e=np.array([0,-d,h]);z=np.array([0,0,20.])-e;z/=np.linalg.norm(z);x=np.array([1.,0,0]);y=np.cross(z,x);r=Ro.from_matrix(np.array([x,y,z])).as_rotvec()
    s=least_squares(rc,np.r_[r,e,3950],x_scale=np.r_[.1,.1,.1,20,20,20,100],max_nfev=300)
    if best is None or s.cost<best.cost:best=s
c=best.x;c0=c;print('cam rms px',(np.sqrt((best.fun[:-1]**2).mean())*4).round(2),'eye',c[3:6].round(1),'f',c[6].round());np.save('dcam.npy',c)
# chair: q = x,y,yaw | wf,wft,yf,yft,zt | wr,yr | wk,yk,zk | wp,yp,zp | R,al,yc,zc,h
nm='x y yaw wf wft yf yft zt wr yr wk yk zk wp yp zp R al yc zc h'.split()
g0=dict(x=-26,y=-8,yaw=0,wf=9,wft=8.7,yf=-8.6,yft=-8,zt=17.5,wr=9,yr=10,wk=8.3,yk=7.6,zk=16.5,wp=7.5,yp=9,zp=24.5,R=11,al=1.2,yc=-1,zc=26.2,h=1.8)
sg=dict(wf=.6,wft=.6,yf=.8,yft=.8,zt=1,wr=.8,yr=.9,wk=.6,yk=.8,zk=1,wp=.8,yp=.9,zp=.8,R=2,al=.25,yc=2,zc=.4,h=.2)
PX={k:px(v)[0] for k,v in dict(A=(106,1400),C=(1075,1358),D=(724,1148),Ct=(1022,748),Bk=(505,948),Ak=(214,860),Bp=(461,708),Ap=(212,700),Rt=(634,612),Lt=(256,455)).items()}
bl=px((505,1000),(497,1250),(488,1580));te=px((92,480),(120,522),(160,547),(250,558),(350,560),(450,552));be=px((180,695),(260,719),(350,724),(500,708))
def model(q):
    d=dict(zip(nm,q));cs,sn=np.cos(d['yaw']),np.sin(d['yaw']);w=lambda P:np.array([(d['x']+cs*p[0]-sn*p[1],d['y']+sn*p[0]+cs*p[1],p[2]) for p in np.atleast_2d(P)])
    arc=lambda t,z:np.c_[d['R']*np.sin(t),d['yc']+d['R']*np.cos(t),0*t+z];return d,w,arc
def rq(q,s,full=False):
    d,w,arc=model(q);t=np.linspace(-d['al'],d['al'],400);sa=s
    # chair faces the table (+x in photo): local front=-y. s: which side (+x/-x local) is nearest the camera
    L=dict(A=(-sa*d['wr'],d['yr'],0),C=(sa*d['wf'],d['yf'],0),D=(-sa*d['wf'],d['yf'],0),Ct=(sa*d['wft'],d['yft'],d['zt']),Bk=(sa*d['wk'],d['yk'],d['zk']),Ak=(-sa*d['wk'],d['yk'],d['zk']),Bp=(sa*d['wp'],d['yp'],d['zp']),Ap=(-sa*d['wp'],d['yp'],d['zp']))
    E={k:(pj(c0,w(v))[0]-PX[k]) for k,v in L.items()};E['Rt']=pj(c0,w(arc(np.array([sa*d['al']]),d['zc'])))[0]-PX['Rt'];E['Lt']=pj(c0,w(arc(np.array([-sa*d['al']]),d['zc'])))[0]-PX['Lt']
    B=w([(sa*(d['wr']*(1-k)+d['wk']*k),d['yr']*(1-k)+d['yk']*k,d['zk']*k) for k in np.linspace(-.1,1,200)])
    E['bl']=near(c0,B,bl);E['te']=near(c0,w(arc(t[40:-40],d['zc']+d['h'])),te);E['be']=near(c0,w(arc(t[40:-40],d['zc']-d['h'])),be)
    if full:return E
    return np.r_[np.concatenate([np.ravel(v) for v in E.values()])/5,[(d[k]-g0[k])/sg[k]*.6 for k in sg],(d['zc']+d['h']-28)/.15]
if __name__=='__main__':
    b=None
    for s in(1,-1):
      for x,y in((-24,-14),(-20,-22),(-28,-6)):
        for yaw in np.radians([60,90,120,-60,-90,-120]):
            g=dict(g0,x=x,y=y,yaw=yaw);r=least_squares(rq,[g[k] for k in nm],args=(s,),x_scale=[5,5,.3]+[1]*13+[2,.3,2,1,1],max_nfev=200)
            if b is None or r.cost<b[0].cost:b=(r,s)
    r,s=b;print('chair cost',r.cost.round(2),'side',s);print({k:round(float(v),2) for k,v in zip(nm,r.x)});print({k:np.round(np.atleast_2d(v),0).tolist() for k,v in rq(r.x,s,True).items()});json.dump(dict(q=dict(zip(nm,map(float,r.x))),s=s),open('dc.json','w'))
