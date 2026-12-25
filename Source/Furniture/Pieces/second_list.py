"""Second list of the furniture pass, measured from the owner's photos (camera solved): blender -b --factory-startup -P second_list.py -- console bench mushroom side dining
console: Room & Board Coles 60 (8634, 8654). bench: Blu Dot Amicable Split 60 with pads (8670, 8761, 8762). mushroom: office side table with the beehive lamp (8667, 8704). side: Blu Dot Swole small (maker's drawing, 8638). dining: Room & Board Aria 36 (8482, 8755)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from cushion import *
def plank(s,O,L,A,B,m,bev=.05,uv0=(0,0),seg=3):              # box from corner O along L (the grain), A and B; eased edges, picture runs with the grain
    O,L,A,B=(np.asarray(v,float) for v in(O,L,A,B));l,a,b=(np.linalg.norm(v) for v in(L,A,B));el,ea,eb=L/l,A/a,B/b
    if np.cross(ea,eb)@el<0:A,B,a,b,ea,eb=B,A,b,a,eb,ea
    q=[(math.radians(90*k/seg)) for k in range(seg+1)];Q=[]
    for cx,cy,t0 in((a-bev,bev,-90),(a-bev,b-bev,0),(bev,b-bev,90),(bev,bev,180)):Q+=[(cx,cy,math.cos(math.radians(t0)+k),math.sin(math.radians(t0)+k)) for k in q]
    Q=np.array(Q);ring=lambda i,t:O+el*t+(Q[:,0]+(bev-i)*Q[:,2])[:,None]*ea+(Q[:,1]+(bev-i)*Q[:,3])[:,None]*eb
    st=[(bev*(1-math.sin(k)),bev*(1-math.cos(k))) for k in q];R=[ring(i,t) for i,t in st]+[ring(i,l-t) for i,t in st[::-1]];T=[t for i,t in st]+[l-t for i,t in st[::-1]];R=np.array(R);cl=lambda V:np.concatenate([V,V[:,:1]],1)
    P=np.c_[Q[:,0]+bev*Q[:,2],Q[:,1]+bev*Q[:,3]];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];n=len(P)
    s.grid(cl(R),m,np.stack([np.broadcast_to(np.array(T)[:,None],(len(T),n+1)),np.broadcast_to(arc,(len(T),n+1))],-1)+np.array(uv0),sharp=50)
    for j,f in((0,list(range(n))[::-1]),(-1,list(range(n)))):s.add(R[j],[f],m,uv=np.c_[P[:,1]*.5,P[:,0]]+np.array(uv0))
def new(n):bpy.ops.wm.read_factory_settings(use_empty=True);return Mesh(n)
def console():
    s=new('SM_B_Coles2');W='M_B_BlackAsh';K='M_B_Steel';H0,H1=9.1,24.;r=np.random.default_rng(4);u=lambda:tuple(r.uniform(0,30,2));X=lambda x0,x1,y0,y1,z0,z1,b=.05,m=W:plank(s,(x0,y0,z0),(x1-x0,0,0),(0,y1-y0,0),(0,0,z1-z0),m,b,u())
    X(-30,30,-9,9,H1-.75,H1,.045);X(-30,30,-9,9,H0,H0+.8,.045)
    for x in(-30,29.25):plank(s,(x,-7.55,H0+.8),(0,0,H1-H0-1.55),(.75,0,0),(0,16.55,0),W,.02,u())
    X(-29.25,29.25,8.3,8.7,H0+.8,H1-.75,.01)                 # back
    D=59.3/3
    for x in(-29.65+D,-29.65+2*D):plank(s,(x-.35,-7.3,H0+.8),(0,0,H1-H0-1.55),(.7,0,0),(0,15.6,0),W,.02,u())
    for k,z in enumerate((17.7,17.7,17.7)):x0=-29.65+k*D;X(x0+.45,x0+D-.45,-6.6,8.3,z,z+.7,.03)
    for k in range(3):
        x0,x1=-29.65+k*D+.035,-29.65+(k+1)*D-.035;a=2.35 if k==0 else 2.;b=2.35 if k==2 else 2.
        for xa,xb in((x0+(.33 if k==0 else 0.03),x0+a),(x1-b,x1-(.33 if k==2 else .03))):plank(s,(xa,-8.33,H0+.95),(0,0,H1-H0-1.8),(xb-xa,0,0),(0,.75,0),W,.025,u())
        for i in range(11):z=H1-.87-i*1.262-.47;X(x0,x1,-8.95,-8.32,z,z+.47,.035)
    L,Z=26.4,8.2                                             # steel frame: legs carry a rail front and back, three wedge shaped bars hold the case above it
    for x in(-1,1):
        for y in(-1,1):plank(s,(x*L-(0 if x<0 else .9),(-7.85 if y<0 else 7.05),0),(0,0,Z+.06),(.9,0,0),(0,.8,0),K,.06)
    for y in(-7.8,7.1):plank(s,(-L+.5,y,Z-1.45),(2*L-1,0,0),(0,.7,0),(0,0,1.45),K,.05)
    for x in(-21.3,0,21.3):s.solid([(x-.6,Z-.05),(x+.6,Z-.05),(x+1.25,H0+.02),(x-1.25,H0+.02)],lambda p:(p[0],-7.35,p[1]),lambda p:(p[0],7.35,p[1]),K,.03)
    s.finish()
def bench():
    s=new('SM_B_Bench4');W='M_B_GreyOak2';r=np.random.default_rng(6);u=lambda:tuple(r.uniform(0,30,2));T=1.75;g=.26;w=7.5-g;ln=1.0
    for y in(-1,1):
        plank(s,(-30,(-7.5 if y<0 else g),18-T),(60,0,0),(0,w,0),(0,0,T),W,.06,u())
        for x in(-30,30-T):plank(s,(x,(-7.5 if y<0 else g)+y*ln,0),(0,-y*ln,18-T),(0,w,0),(T,0,0),W,.06,u())
    for x in(-18,0,18):plank(s,(x-.6,-1.6,15.95),(0,3.2,0),(1.2,0,0),(0,0,.32),'M_B_Steel',.03)     # joining plates under the seat (best guess)
    a,b,c,d=bumps(3,6,5,16),bumps(4,6,6,22),bumps(5,5,3,8),bumps(9,5,9,30)
    def h(x,y,e):
        seam=np.exp(-(np.abs(y+.05*d(x))/.34)**1.5);f=y<0;q=.42*(1-np.exp(-e*2.6))+.10*(1-np.exp(-e/2.2));return np.maximum(.03,q*(1-.80*seam)+.045*a(x*1.0+y*.25)*(1-np.exp(-e))*(1-seam)*np.where(f,1.2,.7)+.034*c(x+.5*y)*(1-np.exp(-e))*(1-seam)*np.where(f,1,.35))
    def xf(P):P=P.copy();P[:,1]+=.10*d(P[:,0]);P[:,0]+=.06*c(P[:,1]*1.3+4)*np.sign(P[:,0])*(np.abs(P[:,0])>24);return P
    cushion(s,'M_B_PadWeave',axis(-28.7,28.9,(),.34),axis(-6.95,7.05,(0,),.30),h,18.42,18.07,xf=xf,rc=.8,bulge=.17,pipe=0,seed=5,under=.4)
    s.finish()
def mushroom():
    s=new('SM_B_Mushroom2');G='M_B_GlossWhite';P=np.array([(5.92,0),(6.06,.12),(6.05,.35),(5.72,2.5),(5.45,4.3),(5.2,6.),(4.95,8.),(4.76,9.4),(4.6,10.4),(4.36,11.2),(3.95,11.8),(3.45,12.15),(3.02,12.42),(2.86,12.72),(3.02,13.0),(3.7,13.2),(4.7,13.5),(5.7,14.0),(6.6,14.65),(7.15,15.3),(7.42,16.0),(7.5,16.36)])
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];from_=np.r_[t[:3],np.linspace(t[2],t[-1],64)[1:]];Q=np.stack([np.interp(from_,t,P[:,k]) for k in(0,1)],1)
    for _ in range(3):Q[4:-1]=.25*Q[3:-2]+.5*Q[4:-1]+.25*Q[5:]
    s.lathe(list(map(tuple,Q))+[(7.47,16.45),(7.38,16.5),(5,16.5),(2.5,16.5),(.3,16.5)],G,n=128,sharp=50)
    # beehive lamp: round dome leaning a little away from its doorway, fine slanting ridges
    C=np.array([3.45,-.75]);ax=np.array([-.97,-.24]);ax/=np.linalg.norm(ax);n3=np.array([.85,-.32,.95]);n3/=np.linalg.norm(n3);z0=16.5
    pr=np.array([(0,4.18),(1,4.25),(2.2,4.27),(3.5,4.15),(4.8,3.88),(6.1,3.38),(7.2,2.75),(8.1,2.0),(8.75,1.25),(9.1,.65),(9.25,0)]);pr=pr*[.945,.965];A=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))];nz_=170;nt=330;q=np.linspace(0,A[-1],nz_);z=np.interp(q,A,pr[:,0]);rr=np.interp(q,A,pr[:,1])
    for _ in range(40):z[1:-1]=.25*z[:-2]+.5*z[1:-1]+.25*z[2:];rr[1:-1]=.25*rr[:-2]+.5*rr[1:-1]+.25*rr[2:]
    dz,dr=np.gradient(z),np.gradient(rr);l=np.hypot(dz,dr);nr,nzv=dz/l,-dr/l;a=np.linspace(0,2*np.pi,nt,endpoint=False);V=[]
    for j in range(nz_-1):
        p=np.c_[rr[j]*np.cos(a),rr[j]*np.sin(a),np.full(nt,z[j])];N=np.c_[nr[j]*np.cos(a),nr[j]*np.sin(a),np.full(nt,nzv[j])];ph=(p@n3)/.33*2*np.pi;w=(.5+.5*np.sin(ph))**.8;soft=np.linalg.norm(np.cross(N,n3),axis=1);door=np.clip((np.linalg.norm(p-np.r_[ax*4.2,1.2],axis=1)-1.6)/2.2,0,1);p=p+N*(.12*(w-.5)*np.clip(soft*1.4,0,1)*(.35+.65*door))[:,None]
        sh=.62*(z[j]/9.25)**1.7;p[:,:2]-=ax*sh;V.append(np.c_[p[:,0]+C[0],p[:,1]+C[1],p[:,2]+z0])
    top=np.r_[C-ax*.62,z0+z[-1]];V=np.array(V);F=[(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(nz_-2) for i in range(nt)];nv=(nz_-1)*nt;F+=[((nz_-2)*nt+i,(nz_-2)*nt+(i+1)%nt,nv) for i in range(nt)]+[tuple(range(nt))[::-1]]
    me=bpy.data.meshes.new('d');me.from_pydata(np.r_[V.reshape(-1,3),top[None]].tolist(),[],F);d=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(d)
    hw,ht=1.42,2.15;pf=[(-hw,-.5),(hw,-.5)]+[(hw*math.copysign(abs(math.cos(t))**.8,math.cos(t)),ht-1.25+1.25*abs(math.sin(t))**.8) for t in np.linspace(0,np.pi,25)];side=np.array([-ax[1],ax[0]]);k=len(pf);v=[]
    for e in(-6,6):v+=[(C[0]+ax[0]*e+side[0]*p,C[1]+ax[1]*e+side[1]*p,z0+h) for p,h in pf]
    m2=bpy.data.meshes.new('c');m2.from_pydata(v,[],[tuple(range(k)),tuple(range(k,2*k))[::-1]]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]);b=bmesh.new();b.from_mesh(m2);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m2);b.free();c=bpy.data.objects.new('c',m2);bpy.context.scene.collection.objects.link(c)
    mo=d.modifiers.new('b','BOOLEAN');mo.object=c;mo.operation='DIFFERENCE';mo.solver='EXACT';ev=d.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();vs=np.array([q.co[:] for q in ev.vertices]);fs=[list(p.vertices) for p in ev.polygons];s.add(vs,fs,'M_B_Cream',uv=vs[:,:2],sharp=50)
    # small white air monitor with a grey screen
    f=np.array([-.69,-.72,0]);f/=np.linalg.norm(f);e=np.array([-f[1],f[0],0]);c0=np.array([-5.1,.05,16.5]);up=np.array([-.10*f[0],-.10*f[1],1.]);up/=np.linalg.norm(up);nn=np.cross(e,up);nn=nn if nn@f>0 else -nn
    plank(s,c0-e*1.35-nn*.94,up*2.72,e*2.7,nn*.94,'M_B_ShelfWhite',.13);plank(s,c0-e*.72-nn*.02+up*.95,up*1.35,e*1.44,nn*.035,'M_B_PaperGrey',.01)
    for i,(w,h) in enumerate(((.8,.34),(1.1,.09),(1.1,.09))):plank(s,c0-e*w/2+nn*.012+up*(1.75-i*.28),up*h,e*w,nn*.012,'M_B_CoverInk',.004)
    s.finish()
SWOLE=[9.985, 9.962, 9.985, 10.031, 10.104, 10.181, 10.238, 10.231, 10.108, 9.866, 9.435, 8.974, 8.567, 8.229, 7.945, 7.73, 7.564, 7.449, 7.384, 7.357, 7.38, 7.434, 7.53, 7.653, 7.806, 8.01, 8.244, 8.506, 8.798, 9.097, 9.378, 9.562, 9.654, 9.712, 9.758, 9.808, 9.904, 10.023, 10.142, 10.173, 10.046, 9.869, 9.608, 9.266, 8.917, 8.559, 8.252, 7.979, 7.76, 7.587, 7.472, 7.372, 7.322, 7.318, 7.357, 7.449, 7.564, 7.73, 7.914, 8.179, 8.498, 8.851, 9.216, 9.604, 9.939, 10.192, 10.315, 10.315, 10.242, 10.173, 10.108, 10.038]     # half widths every 5 degrees, read off the maker's top view (20 x 15 in)
def side():                                                  # post and foot placed as in the maker's side view
    s=new('SM_B_Swole2');G='M_B_Gloss';N=256;t=np.linspace(0,2*np.pi,N,endpoint=False);r=np.interp(t,np.radians(np.arange(0,361,5)),SWOLE+SWOLE[:1])
    for _ in range(6):r=.25*np.roll(r,1)+.5*r+.25*np.roll(r,-1)
    T=np.c_[r*np.cos(t),r*np.sin(t)];B=np.c_[1.36+7*np.cos(t),7*np.sin(t)];S=(6.32,0)
    def plate(P,z0,z1,e):
        n=nz(np.roll(P,-1,0)-np.roll(P,1,0));n=np.stack([n[:,1],-n[:,0]],1);R=[np.c_[P*k,np.full(N,z0)] for k in(.1,.4,.75)] if 0 else [];c=P.mean(0);q=[(e*(1-math.sin(a)),e*(1-math.cos(a))) for a in np.linspace(0,np.pi/2,5)];sh=lambda k,z:np.c_[c+(P-n*e-c)*k,np.full(N,z)]
        s.rings([sh(k,z0) for k in(.08,.4,.75)]+[np.c_[P-n*i,np.full(N,z0+j)] for i,j in q]+[np.c_[P-n*i,np.full(N,z1-j)] for i,j in q[::-1]]+[sh(k,z1) for k in(.75,.4,.08)],G,sharp=50)
    plate(T,19.8,20.,.05);plate(B,0,.28,.06);s.lathe([(.785,.25),(.785,19.85)],G,S[0],S[1],48);s.finish()
def dining():
    s=new('SM_B_DiningTable2');n=160;t=np.linspace(0,2*np.pi,n,endpoint=False);U=lambda R:np.stack([R[...,0]+18.11,R[...,1]+18.11],-1);ring=lambda r,z:np.c_[r*np.cos(t),r*np.sin(t),np.full(n,z)];cl=lambda A:np.concatenate([A,A[:,:1]],1)
    R=np.array([ring(17.95,28.975)]+[ring(17.9,29.)]+[ring(r,29.) for r in(14,9,4,.6)]);s.grid(cl(R),'M_B_DarkStone2',cl(U(R)));s.add(R[-1],[list(range(n))],'M_B_DarkStone2',uv=U(R[-1]))
    E=[ring(17.95,28.975),ring(18.,28.92),ring(18.,28.69),ring(17.95,28.64),ring(17.8,28.63)];s.grid(np.array(E[::-1]),'M_B_GlassEdge',loop=True)       # glass edge with a sea green tint
    Q=[ring(17.8,28.63),ring(17.8,28.33),ring(17.7,28.27),ring(9,28.27),ring(4.7,28.27)];s.grid(np.array(Q[::-1]),'M_B_Steel',loop=True);s.add(Q[-1],[list(range(n))[::-1]],'M_B_Steel')
    s.lathe([(2.2,27.95),(2.25,28.0),(2.25,28.28)],'M_B_Steel',n=64);f=np.array([(11.2,.42),(8.5,.58),(6.,.78),(4.3,1.0),(3.2,1.28),(2.4,1.75),(1.9,2.4),(1.6,3.3),(1.47,4.6),(1.45,7.)]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(f,axis=0).T))];u=np.linspace(0,L[-1],60);f=np.stack([np.interp(u,L,f[:,k]) for k in(0,1)],1)
    for _ in range(12):f[1:-1]=.25*f[:-2]+.5*f[1:-1]+.25*f[2:]
    for a in(45,135,225,315):e=np.array([math.cos(math.radians(a)),math.sin(math.radians(a)),0]);g=np.array([-e[1],e[0],0]);plank(s,e*1.2-g*.5+[0,0,27.0],e*13.6,g*1.,(0,0,1.0),'M_B_Steel',.05)   # support arms (maker's detail picture)
    s.lathe([(11.6,0),(11.72,.06),(11.75,.18),(11.7,.29),(11.55,.37)]+list(map(tuple,f))+[(1.45,28.05)],'M_B_Steel',n=128,sharp=50);s.finish()
for k in sys.argv[sys.argv.index('--')+1:]:globals()[k]()
