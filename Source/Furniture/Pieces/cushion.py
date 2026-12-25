"""Boxed cushions with stitched tufting and piping, and padded frame boxes. Inches. Used by sofa.py (and later the bench)."""
from common import *
def axis(a,b,seams=(),st=.42,edge=.5):                       # sample positions: finer at seams and edges
    q=list(np.linspace(a,b,int((b-a)/st)+1))
    for c in seams:q=[v for v in q if abs(v-c)>.62]+[c+k for k in(-.5,-.3,-.17,-.09,-.045,0,.045,.09,.17,.3,.5)]
    q=[v for v in q if v-a>edge and b-v>edge]+[a+k for k in(0,.08,.2,.36)]+[b-k for k in(0,.08,.2,.36)];return np.array(sorted(q))
def bumps(seed,n,lo,hi):                                     # irregular 1D waves, about -1..1
    r=np.random.default_rng(seed);f=r.uniform(lo,hi,n);p=r.uniform(0,6.28,n);a=r.uniform(.5,1,n);a/=np.sqrt((a**2).sum()/2);return lambda x:sum(A*np.sin(2*np.pi*x/L+P) for A,L,P in zip(a,f,p))/1.6
def tube(s,P,r,m,closed=True,k=7,uv0=(0,0)):                 # piping along a line of points
    P=np.asarray(P,float);T=nz(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nz(np.gradient(P,axis=0));up=np.array([0,0,1.]);up=np.where(np.abs(T@up)[:,None]>.9,[[0,1.,0]],[[0,0,1.]]);a=nz(np.cross(T,up))
    if not closed:                                           # carry one frame along the line, so bends do not twist or pinch
        for i in range(1,len(P)):q=a[i-1]-T[i]*(a[i-1]@T[i]);a[i]=q/np.linalg.norm(q)
    b=np.cross(a,T);t=np.linspace(0,2*np.pi,k+1);G=np.array([P+r*(math.cos(q)*a+math.sin(q)*b) for q in t[:-1]]+[P+r*a]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if closed:G=np.concatenate([G,G[:,:1]],1);L=np.r_[L,L[-1]+np.linalg.norm(P[0]-P[-1])]
    s.grid(G,m,np.stack([np.broadcast_to(L,(k+1,len(L))),np.broadcast_to((t*r)[:,None],(k+1,len(L)))],-1)+np.array(uv0),flip=False,sharp=60)
    if not closed:s.add(G[:-1,0],[list(range(k))[::-1]],m);s.add(G[:-1,-1],[list(range(k))],m)
def loop_of(nj,ni):return np.array([(0,i) for i in range(ni)]+[(j,ni-1) for j in range(1,nj)]+[(nj-1,i) for i in range(ni-2,-1,-1)]+[(j,0) for j in range(nj-2,0,-1)])
def cushion(s,m,X,Y,height,ze,zb,xf=lambda P:P,left=None,rc=1.1,bulge=.3,wave=None,pipe=.1,two=None,seed=0,uv0=(0,0),under=.5):
    """height(x,y,d): top above ze, d = distance to the edge. ze: height of the top piping, zb: of the bottom piping. left(y): moves the left edge. wave(arc point x,y)->drop of the edge line. two: height function of the far face for loose cushions"""
    gx,gy=np.meshgrid(X,Y);x0,x1,y0,y1=X[0],X[-1],Y[0],Y[-1];px,py=gx.copy(),gy.copy()
    for sx,cx in((-1,x0+rc),(1,x1-rc)):
        for sy,cy in((-1,y0+rc),(1,y1-rc)):
            a,b=(px-cx)*sx,(py-cy)*sy;k=(a>0)&(b>0);h=np.hypot(a,b)+1e-9;q=np.where(k,np.maximum(a,b)/h,1);px=np.where(k,cx+sx*a*q,px);py=np.where(k,cy+sy*b*q,py)
    if left is not None:w=np.clip((X[0]+8.-gx)/8.,0,1);px=px+left(py)*w
    d=np.minimum(np.minimum(gx-x0,x1-gx),np.minimum(gy-y0,y1-gy));wv=wave(px,py) if wave else np.zeros_like(px)
    ez=np.clip(d/.3,0,1)*(2-np.clip(d/.3,0,1));zt=ze+height(px,py,d)*ez-wv*np.exp(-d/1.2);top=np.stack([px,py,zt],-1);s.grid(xf(top.reshape(-1,3)).reshape(top.shape),m,np.stack([px,py],-1)+np.array(uv0))
    L=loop_of(*px.shape);B=np.stack([px[L[:,0],L[:,1]],py[L[:,0],L[:,1]]],1);W=wv[L[:,0],L[:,1]];n=len(B);t=nz(np.roll(B,-1,0)-np.roll(B,1,0))
    for _ in range(4):t=nz(t+.5*(np.roll(t,1,0)+np.roll(t,-1,0)))
    N=np.stack([t[:,1],-t[:,0]],1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[B,B[:1]],axis=0),axis=1))];a_=arc[:-1];nb=bumps(seed+7,6,2.5,9);lb=bumps(seed+8,5,5,17);T=np.array([0,.03,.08,.16,.28,.42,.58,.72,.84,.92,.97,1.]);R=[];bot=ze-W*.0-(ze-zb)
    for q in T:
        o=bulge*(np.sin(np.pi*q)**.7)*(1+.22*lb(a_))+.05*nb(a_)*(np.exp(-q*5)+np.exp(-(1-q)*5))*np.sin(np.pi*min(q*4,.5))*(1 if 0<q<1 else 0);z=(ze-W)*(1-q)+(zb-.35*W)*q;R.append(np.c_[B+N*o[:,None],z])
    R=np.array(R);cl=lambda A:np.concatenate([A,A[:,:1]],1);U=np.stack([np.broadcast_to(arc,(len(T),n+1)),np.broadcast_to((ze-T*(ze-zb))[:,None],(len(T),n+1))],-1)+np.array(uv0)+[0,200];s.grid(xf(cl(R).reshape(-1,3)).reshape(len(T),n+1,3),m,U,flip=True)
    if two is None:
        I_=np.c_[B-N*under,np.full(n,zb-.02)];G=np.stack([R[-1],I_]);s.grid(xf(cl(G).reshape(-1,3)).reshape(2,n+1,3),m,np.stack([cl(G)[...,0],cl(G)[...,1]],-1)+[0,300],flip=True);s.add(xf(I_),[list(range(n))[::-1]],m,uv=I_[:,:2]+[0,300])
    else:
        zz=zb-two(px,py,d)*ez+(-.35*wv)*np.exp(-d/1.2);bk=np.stack([px,py,zz],-1);s.grid(xf(bk.reshape(-1,3)).reshape(bk.shape),m,np.stack([px,py],-1)+np.array(uv0)+[0,300],flip=True)
    if pipe:
        k=np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.04]
        for z,off in((ze-W+.03,.05),(zb-.35*W-.01,.05)):tube(s,xf(np.c_[B+N*off,z][k]),pipe,m,uv0=(uv0[0],uv0[1]+400))
def pbox(s,m,x0,x1,y0,y1,z0,z1,r=.35,rc=.45,puff=.10,seed=0,uv0=(0,0),pipe=None,st=1.2,top_crown=.12):
    """Upholstered frame box: rounded edges, faces slightly full. pipe: radius of the piping round the top panel"""
    def ring(i):
        a,b,c,d=x0+i,x1-i,y0+i,y1-i;q=max(rc-i,.03);P=[]
        for cx,cy,t0 in((b-q,c+q,-90),(b-q,d-q,0),(a+q,d-q,90),(a+q,c+q,180)):P+=[(cx+q*math.cos(math.radians(t0+k*15)),cy+q*math.sin(math.radians(t0+k*15))) for k in range(7)]
        return np.array(P)
    def dens(P):                                             # same number of points on every ring
        o=[];n=len(P);R0=ring(0)
        for k in range(n):
            a,b=P[k],P[(k+1)%n];m_=max(1,int(np.linalg.norm(R0[(k+1)%n]-R0[k])/st));o+=[a+(b-a)*j/m_ for j in range(m_)]
        return np.array(o)
    B=dens(ring(0));n=len(B);t=nz(np.roll(B,-1,0)-np.roll(B,1,0));N=np.stack([t[:,1],-t[:,0]],1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[B,B[:1]],axis=0),axis=1))];lx,ly=x1-x0,y1-y0
    fx,fy=(B[:,0]-x0)/lx*2-1,(B[:,1]-y0)/ly*2-1;hor=np.where(np.abs(N[:,0])>.7,1-np.abs(fy)**6,np.where(np.abs(N[:,1])>.7,1-np.abs(fx)**6,0));lb=bumps(seed+3,5,6,22)
    R=[];U=[]
    for k in range(6):a=math.pi/2*k/5;R.append((r*(1-math.sin(a)),z0+r*(1-math.cos(a))))
    for z in np.linspace(z0+r,z1-r,max(4,int((z1-z0)/1.4)))[1:-1]:R.append((0,z))
    for k in range(6):a=math.pi/2*k/5;R.append((r*(1-math.cos(a)),z1-r*(1-math.sin(a))))
    G=[]
    for i,z in R:v=(z-z0)/(z1-z0)*2-1;P=dens(ring(i));o=puff*(1-abs(v)**5)*hor*(1+.3*lb(arc[:-1]));G.append(np.c_[P+N*o[:,None],np.full(n,z)])
    G=np.array(G);cl=lambda A:np.concatenate([A,A[:,:1]],1);U=np.stack([np.broadcast_to(arc,(len(R),n+1)),np.broadcast_to(np.array([z for _,z in R])[:,None],(len(R),n+1))],-1)+np.array(uv0);s.grid(cl(G),m,U)
    w=min(lx,ly)/2;T=[G[-1]]
    for i in(.25,.55,.9):
        i=r+(w-r)*i;P=dens(ring(i));T.append(np.c_[P,np.full(n,z1+top_crown*(1-(1-i/w)**2))])
    T=np.array(T);s.grid(cl(T),m,cl(T)[...,:2]+np.array(uv0)+[0,60]);s.add(T[-1],[list(range(n))],m,uv=T[-1][:,:2]+np.array(uv0)+[0,60]);s.add(G[0],[list(range(n))[::-1]],m,uv=G[0][:,:2])
    if pipe:tube(s,np.c_[dens(ring(r*.12)),np.full(n,z1-r*.16)],pipe,m,uv0=(uv0[0],uv0[1]+90))
