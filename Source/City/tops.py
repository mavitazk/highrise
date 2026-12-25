"""Tower tops, from the owner's photos (IMG_0464, 0468, 8682, 8799): work/new_City2.npz -> work/new_CityT.npz (SM_Ext_CityT, used from v94; older maps keep SM_Ext_City).
By hand: 1201 Third lantern and gable windows, Qualtrics Tower canopy, JPMorganChase crown, West Edge and 1521 Second roofs. Every other high roof nearby gets a parapet, plant and a window-washing crane."""
import numpy as np,math,cv2
from heroes import Soup,rect,circle,D,nm,SEA
Z=np.load('work/new_City2.npz');P=Z['p'].astype(float);U1=Z['u1'];c=P.mean(1);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);AR=np.linalg.norm(N,axis=1)/2;UP=N[:,2]>1.9*AR
k=np.ones(len(P),bool);s=Soup();kw=dict(nowin=True,street=-225.);A=lambda h:h+SEA      # A: height above the sea -> model height
LIGHT,MID,DARK,PALE=(4,.35),(13,.35),(25,.5),(2,.35)
def tone(v):       # a random number whose colour comes out near brightness v (0..1), see frac(r*43.7) in city.hlsl
    r=np.arange(3,253)/256.;return float(r[np.argmin(abs(r*43.7%1-v)+.6*abs(r*17.3%1-.75))])
LIGHT=(4,tone(.75));MID=(13,tone(.75));GREY=(13,tone(.3));PALE=(2,tone(.6))
def box(x,y,wx,wy,z0,z1,m,yaw=0):s.box(x,y,wx,wy,A(z0),A(z1),m[0],yaw,r=m[1],**kw)
def lamp(x,y,z,w=.35,h=.35):s.box(x,y,w,w,A(z),A(z)+h,24,r=.5,**kw)
def drop(x0,x1,y0,y1,z):global k;m=(P[:,:,0].min(1)>x0)&(P[:,:,0].max(1)<x1)&(P[:,:,1].min(1)>y0)&(P[:,:,1].max(1)<y1)&(P[:,:,2].max(1)>A(z));k&=~m;return int(m.sum())
def quad(p,m,out):  # flat piece from 4 corners in space, facing 'out'
    p=np.array(p,float);F=np.array([[p[0],p[1],p[2]],[p[0],p[2],p[3]]]);n=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]);f=n@np.array(out,float)<0;F[f]=F[f][:,::-1];s.tri(F,np.full((2,3,2),-1.),m[0],m[1],-225.)
def fan(o,out,e,r):  # round fan seen from outside: dark disc with light blades
    o,out,e=(np.array(q,float) for q in(o,out,e));u=np.cross(out,e);n=24
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;p=lambda t,q,h=0.:o+out*h+(e*math.cos(t)+u*math.sin(t))*q
        for F,m in(([p(a,0),p(a,r),p(b,r)],GREY if i%2 else DARK),([p(a,r,.12),p(b,r,.12),p(b,r*1.14,.12)],MID),([p(a,r,.12),p(b,r*1.14,.12),p(a,r*1.14,.12)],MID)):
            F=np.array([F]);n_=np.cross(F[0,1]-F[0,0],F[0,2]-F[0,0]);F=F if n_@out>0 else F[:,::-1];s.tri(F,np.full((1,3,2),-1.),m[0],m[1],-225.)
def crane(x,y,z,yaw,L=11.):      # window-washing crane: base, mast, stepped jib with cables, counterweight
    d=np.array([math.cos(yaw),math.sin(yaw)]);q=lambda t:(x+d[0]*t,y+d[1]*t)
    box(x,y,3.2,2.4,z,z+1.,DARK,yaw);box(x,y,1.3,1.3,z+1,z+3.1,GREY,yaw);box(*q(L*.27),L*.62,1.,z+2.6,z+3.5,GREY,yaw);box(*q(L*.8),L*.46,.5,z+3.3,z+3.8,DARK,yaw);box(*q(-2.9),4.4,1.5,z+2.5,z+3.7,GREY,yaw)
    for t in(.72,.98):box(*q(L*t),.09,.09,z+1.2,z+3.4,DARK,yaw)
    box(*q(L*.86),2.6,.8,z+.6,z+1.3,MID,yaw)
def plant(x,y,z,kind,yaw,rg):
    d=np.array([math.cos(yaw),math.sin(yaw)])
    if kind==0:
        box(x,y,6.4,3.2,z+.4,z+3.,MID,yaw);box(x,y,6.6,3.4,z+.0,z+.4,DARK,yaw)
        for t in(-1.6,1.6):s.prism(circle(x+d[0]*t,y+d[1]*t,1.25,14),A(z+3),A(z+3.6),13,r=GREY[1],roofstyle=25,**kw)
    elif kind==1:
        box(x,y,7.,.9,z+.5,z+1.3,MID,yaw)
        for t in(-3,0,3):box(x+d[0]*t,y+d[1]*t,.2,1.,z,z+.5,DARK,yaw)
    elif kind==2:box(x,y,2.,1.7,z,z+rg.uniform(1.2,2.),MID if rg.random()<.6 else GREY,yaw)
    else:s.prism(circle(x,y,.28,8),A(z),A(z+rg.uniform(1.2,2.2)),13,r=MID[1],**kw)
SIZE=[(7.4,4.2),(7.6,1.8),(2.8,2.5),(1.6,1.6)]
# ---- 1201 Third Avenue
X,Y=170.3,-150.;O=np.array([X,Y]);AX=[(np.array([math.cos(i*math.pi/2),math.sin(i*math.pi/2)]),np.array([-math.sin(i*math.pi/2),math.cos(i*math.pi/2)])) for i in range(4)];STONE=(16,.9)
def window(d,e,f,t,z,w,h,b=.13):  # lit square with an upright cross and an X, on the face at distance f
    g=lambda a,q,o=0.:(*(O+d*(f+o)+e*(t+a)),z+q);out=(*d,0);quad([g(-w/2,-h/2),g(w/2,-h/2),g(w/2,h/2),g(-w/2,h/2)],(24,.5),out)
    L=math.hypot(w,h);bar=[((-w/2,-h/2),(w/2,h/2)),((-w/2,h/2),(w/2,-h/2)),((0,-h/2),(0,h/2)),((-w/2,0),(w/2,0))]
    fr=[((-w/2,-h/2),(w/2,-h/2)),((-w/2,h/2),(w/2,h/2)),((-w/2,-h/2),(-w/2,h/2)),((w/2,-h/2),(w/2,h/2))]
    for i,(p,q) in enumerate(bar+fr):
        p,q=np.array(p),np.array(q);v=(q-p)/np.linalg.norm(q-p);n=np.array([-v[1],v[0]])*(b/2 if i<4 else b*.9);quad([g(*(p+n),.05),g(*(q+n),.05),g(*(q-n),.05),g(*(p-n),.05)],DARK,out)
for d,e in AX:
    for t in(-1.1,1.1):window(d,e,2.42,t,-4.55,1.75,2.7)
    for z0,z1 in((-6.7,-5.95),(-3.15,-2.4)):s.box(*(O+d*2.3),*(abs(d)*.2+abs(e)*4.6),z0,z1,STONE[0],r=STONE[1],**kw)
    window(d,e,24.3+.5,0,-25.85,1.7,2.3,.12)
    # upright ribs on the pyramid, ending at its ridges
    for t in np.arange(-12,12.1,1.5):
        a0=13.75;a1=max(3.9,abs(t)+.3);h=lambda a:-18.3+.35+(13.75-a)/(13.75-3.65)*(11.-.2)
        if a0-a1<.5:continue
        g=lambda f,o,w:(*(O+d*(f+o)+e*(t+w)),h(f)+.12);quad([g(a0,0,-.07),g(a0,0,.07),g(a1,0,.07),g(a1,0,-.07)],DARK,(*d,1.))
for z,f in((-1.15,2.55),):          # rail round the lantern's cap
    for d,e in AX:s.box(*(O+d*f),*(abs(d)*.08+abs(e)*5.1),z,z+.1,25,r=.5,**kw);[s.box(*(O+d*f+e*t),.08,.08,-1.7,z,25,r=.5,**kw) for t in np.linspace(-2.5,2.5,6)]
for a in(-1,1):
    for b in(-1,1):s.box(X+a*22,Y+b*22,.35,.35,-60,-59.3,24,r=.5,**kw)
# ---- Qualtrics Tower: roof slab with lights under its edge, sunken plant well with the crane
print('qualtrics',drop(155,182.6,-243.6,-230,174.65))
R=np.array([(140.3,-250.7),(171.4,-256.5),(195.2,-256.6),(195.3,-224.6),(180.6,-221.7),(140.5,-221.5)]);m0=R.mean(0);s.prism(m0+(R-m0)*1.045,A(172.85),A(174.6),13,r=GREY[1],roofstyle=13,**kw)
def pen(x0,x1,y0,y1,z0,z1,m,t=.35):
    for q in((x0+t/2,(y0+y1)/2,t,y1-y0),(x1-t/2,(y0+y1)/2,t,y1-y0),((x0+x1)/2,y0+t/2,x1-x0,t),((x0+x1)/2,y1-t/2,x1-x0,t)):box(*q,z0,z1,m)
pen(156.9,181.9,-242.9,-230.9,174.6,176.9,MID);box(169.4,-236.9,24.2,11.2,174.6,174.7,DARK);box(164.5,-237.4,2.6,2.6,174.7,175.9,GREY);crane(164.5,-237.4,175.9,.12,15.)
rg=np.random.default_rng(3)
for x,y,q in((171.5,-240.4,0),(178,-236.5,1),(173,-233.6,2),(177.5,-239.5,2),(168,-233.4,3)):plant(x,y,174.7 if q else 173.7,q,0,rg)
for x in(142.2,145,148,152.3,163.6,166.4,172,174.8,177.6,180.2):lamp(x,-221.1,171.75,.42,.42)
for x in(151.5,157.2,163.4):lamp(x,-221.2,170.3,.3,.3)
for y in np.linspace(-225,-249.6,9):lamp(140.6,y,172.,.42,.42)
def pane(p,q,z0,z1,out,n,m=(16,.28)):       # glass that is lit after dark, with bars
    p,q,o=np.array(p,float),np.array(q,float),np.array(out,float);quad([(*(p+o*.12),A(z0)),(*(q+o*.12),A(z0)),(*(q+o*.12),A(z1)),(*(p+o*.12),A(z1))],m,(*o,0))
    for i in range(n+1):b=p+(q-p)*i/n+o*.16;box(*b,.16,.16,z0,z1,DARK)
    for z in np.linspace(z0,z1,4)[1:-1]:box(*((p+q)/2+o*.16),*(np.abs(q-p)+.1),z-.06,z+.06,DARK)
pane((147.7,-243.8),(147.7,-231.6),166.5,172.7,(-1,0),9);pane((147.8,-231.),(150.7,-231.),166.5,172.7,(0,1),2)
for z in(171.7,170.1,168.4):          # ceiling lights behind that glass
    for y in np.linspace(-242.9,-232.5,8):s.box(147.42,y,.14,.55,A(z),A(z)+.2,24,r=.5,**kw)
import sys;sys.path.insert(0,'work')
from tops_solve import proj,fit
q,_=fit(['jpmTL','jpmTR','jpmL','qFar','qNear']);xx=np.linspace(140,196,1000);sx=float(xx[np.argmin(abs(proj(q,np.stack([xx,0*xx-221.5,0*xx+A(160)-SEA],1))[:,0]-952))]);print('light strip at x',round(sx,1))
for z in np.arange(162.6,52,-3.95):s.box(sx,-221.45,.26,.3,A(z),A(z+2.5),24,r=.5,**kw)
# ---- JPMorganChase Center: louvred screen with posts and a glass band; machinery on the terrace in front
print('jpm',drop(7,69.3,-247,-235.5,186.4));x0,x1,y0,y1=7.6,68.8,-246.2,-236.2;cx,cy=(x0+x1)/2,(y0+y1)/2
box(cx,cy,x1-x0-.5,y1-y0-.5,186,195.6,(13,tone(.55)))
for z in np.arange(186.6,195.6,1.12):      # wide slats: finer ones shimmer at this distance
    for y in(y0,y1):box(cx,y,x1-x0,.24,z,z+.62,MID)
    for x in(x0,x1):box(x,cy,.24,y1-y0,z,z+.62,MID)
for y in(y0,y1):
    box(cx,y,x1-x0,.08,195.8,198.1,PALE);box(cx,y,x1-x0+.3,.35,198.1,198.3,MID);box(cx,y,x1-x0+.3,.35,195.6,195.85,MID)
    for i,x in enumerate(np.linspace(x0,x1,51)):
        if i%5==0:box(x,y+(.22 if y==y1 else -.22),.42,.5,186.1,198.3 if y==y1 else 199.7,PALE if y==y1 else GREY)
        else:box(x,y+(.08 if y==y1 else -.08),.09,.12,195.8,198.1 if y==y1 else 199.2,MID)
for z in(198.9,199.5):box(cx,y0-.1,x1-x0,.16,z,z+.16,GREY)
for x in(x0,x1):box(x,cy,.08,y1-y0,195.8,198.1,PALE);box(x,cy,.35,y1-y0,198.1,198.3,MID)
for x in(19,33,47):plant(x,-241,195.6,0,0,rg)
for yy,z in((-233.6,187.),(-232.9,187.),(-233.2,187.7)):box(63,yy,20,.38,z,z+.38,MID)
box(52.8,-233.2,.5,3.2,186.1,188.4,DARK);box(72.6,-233.2,.5,3.2,186.1,188.4,DARK)
for x in(49.5,45.2,38.6):
    box(x,-232.6,3.8,3.6,186.1,189.7,GREY);fan((x,-230.78,A(187.95)),(0,1,0),(1,0,0),1.45)
box(33.5,-232.4,4.4,3.,186.1,188.4,MID);box(26,-232.5,8,1.1,186.8,187.8,MID);box(20,-232.2,2.6,2.6,186.1,188.1,GREY)
# ---- West Edge Tower: open screen box with the plant inside
print('west edge',drop(-126,-98.8,-189.3,-174,164.));box(-112.3,-181.65,26,14.3,152.3,159.8,(1,.3))
pen(-125.6,-99.,-189.1,-174.2,157.4,164.5,PALE)
for x,y,q in((-120.5,-185,0),(-120,-178.5,0),(-111,-185.4,1),(-110.5,-178,0),(-104,-184,0),(-111.5,-181.8,1),(-103,-178.2,2),(-115.5,-182,2),(-106.5,-181,3)):plant(x,y,159.8,q,0,rg)
# ---- 1521 Second Avenue: tall pale screens on both long sides, dark plant between, crane on top
print('1521',drop(-218.6,-197.5,-249.3,-233.8,171.4));yw=math.radians(-5.);d,e=np.array([math.cos(yw),math.sin(yw)]),np.array([-math.sin(yw),math.cos(yw)]);o=np.array([-208.2,-241.4]);w=lambda a,b:o+d*a+e*b
box(*w(0,0),17,10.6,171,175.6,GREY,yw);box(*w(1,0),12,7,175.6,176.7,DARK,yw)
box(*w(-1,7.),21,.45,171,177.6,PALE,yw);box(*w(1,-7.),21,.45,171,178.2,PALE,yw);box(*w(9.3,3.6),.45,7,171,176.4,PALE,yw);box(*w(-9.3,-3.6),.45,7,171,176.4,PALE,yw);crane(*w(1.5,.5),176.4,yw+math.pi-.3,10.)
# ---- every other high roof within 1 km
RES=.25;done=0;made=[]
def handmade(x,y,z):return (np.hypot(x-X,y-Y)<45) or (np.hypot(x-168,y+239)<40) or (np.hypot(x+98,y-135)<40) or (np.hypot(x-616,y-140)<45)      # 1201 Third, Qualtrics, U.S. Bank Centre, Municipal Tower (curved)
grp=D['grp'];LO,HI=D['lo'],D['hi']
Pk,Nk,ck=P[k],N[k],c[k];up=UP[k];ARk=AR[k];zc=ck[:,2]-SEA;near=np.hypot(ck[:,0],ck[:,1])<1000;U1k=U1[k]
for g in np.unique(grp[(HI[:,2]-SEA>168)&(np.hypot(*((LO+HI)/2)[:,:2].T)<1000)]):
    b=np.flatnonzero(grp==g);lo,hi=LO[b].min(0)[:2]-3,HI[b].max(0)[:2]+3;inn=up&near&(ck[:,0]>lo[0])&(ck[:,0]<hi[0])&(ck[:,1]>lo[1])&(ck[:,1]<hi[1])
    if (hi-lo).max()>160 or nm[b[0]]=='':continue
    sh=((hi-lo)/RES).astype(int)+1;H=np.full((sh[1],sh[0]),-999.,np.float32);px=lambda v:np.round((v-lo)/RES*16).astype(np.int32)
    i=np.flatnonzero(inn);i=i[np.argsort(zc[i])]
    for j in i:cv2.fillConvexPoly(H,px(Pk[j][:,:2]),float(zc[j]),shift=4)
    at=lambda q:H[min(max(int((q[1]-lo[1])/RES),0),sh[1]-1),min(max(int((q[0]-lo[0])/RES),0),sh[0]-1)]
    top=D['gt'][g]-SEA;zs=np.unique(zc[i].round(1));zs=zs[(zs>max(150,top-75))]
    for z in zs:
        w_=i[abs(zc[i]-z)<.06];ar=ARk[w_].sum()
        if ar<60:continue
        o=Pk[w_].mean((0,1));
        if handmade(*o[:2],z):continue
        st=int(U1k[w_[0],0,0]);r=float(U1k[w_[0],0,0]-st);sty=(st,r);made.append(w_)
        # parapet along the outside edges
        v=Pk[w_].reshape(-1,3)[:,:2];_,ix,inv=np.unique((v*10).round().astype(int),axis=0,return_index=True,return_inverse=True);inv=inv.ravel().reshape(-1,3);E={}
        for t in inv:
            for a,b_ in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):key=(min(a,b_),max(a,b_));E[key]=E.get(key,0)+1
        vv=v[ix];nr=0;hp=1.1 if ar>200 else .8
        for (a,b_),n_ in E.items():
            p,q_=vv[a],vv[b_];L=np.linalg.norm(q_-p)
            if n_>1 or L<.6:continue
            t=(q_-p)/L;nn=np.array([-t[1],t[0]]);side=[at((p+q_)/2+nn*sg*.6) for sg in(1,-1)];ok=[abs(h-z)<.3 for h in side]
            if ok[0]==ok[1]:continue
            if side[1 if ok[0] else 0]>z+.4:continue
            inw=nn if ok[0] else -nn;m=(p+q_)/2+inw*.18;s.box(*m,L+.05,.36,A(z)-.05,A(z)+hp,sty[0],math.atan2(t[1],t[0]),r=sty[1],**kw);nr+=1
        # plant on the free part
        M=(abs(H-z)<.12).astype('u1');M=cv2.erode(np.pad(M,1),np.ones((9,9),'u1'))[1:-1,1:-1];yaw=float(D['dirn'][b[np.argmax(D['foot'][b])]])%(math.pi/2);yaw=0. if min(yaw,math.pi/2-yaw)<.06 else yaw;ty,tx=np.nonzero(M);cnt=0;big=False
        if not len(tx):continue
        def place(size,kind,tries=60):
            for _ in range(tries):
                j=rg.integers(len(tx));x,y=lo+np.array([tx[j]+.5,ty[j]+.5])*RES;yy=yaw+(math.pi/2 if rg.random()<.5 else 0);f=np.zeros_like(M);cv2.fillPoly(f,[np.round((rect(x,y,*size,yy)-lo)/RES).astype(np.int32)],1)
                if (M[f>0]==0).any() or f.sum()<.8*size[0]*size[1]/RES**2:continue
                M[cv2.dilate(f,np.ones((5,5),'u1'))>0]=0;return x,y,yy
        if ar>330 and z>185:
            q_=place((5.5,5.5),9)
            if q_:crane(q_[0],q_[1],z,q_[2]+math.pi*rg.integers(2),10.);cnt+=1
        for kind,n_ in((0,min(4,int(ar/260))),(1,min(4,int(ar/180))),(2,min(6,int(ar/90))),(3,min(8,int(ar/70)))):
            for _ in range(n_):
                q_=place(SIZE[kind],kind)
                if q_:plant(q_[0],q_[1],z,kind,q_[2],rg);cnt+=1
        done+=1;print('%-30s %.0f m  %4.0f m2  parapet %d pieces, plant %d'%(nm[b[0]][:30],z,ar,nr,cnt))
# masts on Columbia Center
for x,y,h in((626,34,15.),(641,30,11.)):
    for i in range(5):s.box(x,y,.7-.1*i,.7-.1*i,A(327.5)+(6+h)*i/5,A(327.5)+(6+h)*(i+1)/5,18,r=.25,**kw)
    s.box(x,y,.8,.8,A(327.5)+6+h,A(327.5)+7+h,17,r=.5,**kw)
np.savez('work/new_CityT.npz',p=np.concatenate([Z['p'][k]]+s.P).astype('f'),u0=np.concatenate([Z['u0'][k]]+s.U).astype('f'),u1=np.concatenate([U1[k]]+s.V).astype('f'));print('roofs',done,'removed',(~k).sum(),'added',sum(map(len,s.P)),'total',k.sum()+sum(map(len,s.P)))
