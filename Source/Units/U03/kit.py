"""Kit: the fixed parts made for U02 as reusable functions that take a wall, a position and a size. Loaded by a unit's models file; the U02 scripts are read, never changed.

Local frame of every wall part: x runs left to right for someone facing the wall, y=0 is the wall face and +y comes into the room, z is height above the floor. Centimetres.
s.put(x, y, yaw, part, ...) places a part on a wall in Unreal room coordinates:
  wall seen looking -Y (north): yaw 0 | looking +X (east): yaw 90 | looking +Y (south): yaw 180 | looking -X (west): yaw -90
mir=True mirrors left and right. ox, oy: the point of the part that lands on (x, y).
Check that the kit still rebuilds U02: blender -b --factory-startup -P kit.py -- check"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));U2=os.path.join(os.path.dirname(HERE),'U02');_me,_arg=__file__,sys.argv
__file__=os.path.join(U2,'l_models.py');exec(open(__file__,encoding='utf-8').read().split('\nALLL=dict(')[0]);__file__=_me;OUT=os.path.join(HERE,'fbx')
FR,DARK,GL='S_U02_Frame','S_U02_LedgeEdge','M_U02_Glass'
class U(C_):
    def put(s,x,y,yaw,fn,*a,ox=0,oy=0,z=0,mir=False,**k):
        i=len(s.o);fn(s,*a,**k);m=.01
        X=Matrix.Translation((x*m,-y*m,z*m))@Matrix.Rotation(-math.radians(yaw),4,'Z')@Matrix.Diagonal((-1 if mir else 1,1,1,1))@Matrix.Translation((-ox*m,oy*m,0))
        for o in s.o[i:]:
            o.data.transform(X)
            if mir:o.data.flip_normals()
            o.data.update()
        return s
# ------------------------------------------------------------------ kitchen and built-in cabinets (same planes, gaps and heights as U02)
F1,FC,F2,FT=60.5,64.4,35.9,64.5                              # door faces: base, counter edge, wall cabinets, tall cabinets
WB0,SF0=154.,260.                                           # underside of wall cabinets, top of all cabinets
def fronts(s,L,F,m=None):                                   # L: (x0,x1,z0,z1)
    for x0,x1,z0,z1 in L:front(s,x0,x1,z0,z1,F) if not m else s.b(x0+.16,x1-.16,F-1.9,F,z0+.16,z1-.16,m,.12)
def pulls(s,L,F):                                           # L: (x,z,vertical[,length])
    for p in L:pull(s,p[0],p[1],F,p[2],*(p[3:]))
def base(s,x0,x1,F=F1,top=88,kick=10,m=None):q=F-1.95;s.b(x0,x1,0,q-4,0,kick,DK,0);s.b(x0,x1,0,q,kick,top,m or CB,0)
def wallcab(s,x0,x1,doors,pl,F=F2,z0=WB0,z1=SF0):s.b(x0,x1,0,F-1.95,z0,z1,CB,0);fronts(s,[(a,c,z0-.1,z1-.2) for a,c in doors],F);pulls(s,[(x,z0+15,True) for x in pl],F)
def tallcab(s,x0,x1,px,split=184.,F=FT,z1=SF0,low=111,up=15,kick=10):
    s.b(x0,x1,0,F-1.95,kick,z1,CB,0);s.b(x0,x1,0,F-5,0,kick,DK,0);fronts(s,[(x0,x1,split,z1-.2),(x0,x1,kick,split)],F);pulls(s,[(px,split+up,True),(px,low,True)],F)
def counter(s,x0,x1,hole=None,d=FC,m=None):                 # hole: x of the sink centre
    if hole is None:return s.b(x0,x1,0,d,88,92,m or QW,0)
    a,c,e,f=hole-29,hole+29,11.9,53.4;slabhole(s,x0,x1,0,d,88,92,[(a,c,e,f,2.2)],m or QW);basin(s,a-.35,c+.35,e-.35,f+.35,87.98,67.2,S3,hole,28.4,2.4);drain(s,hole,28.4,66.3,4.6,S3)
def splash(s,x0,x1,z1=WB0+.5,z0=92,t=.9):s.b(x0,x1,0,t,z0,z1,QW,0)
def soffit(s,x0,x1,d,z0=SF0,z1=304.7,m='S_U02_Putty'):s.b(x0,x1,0,d,z0,z1,m,0)
def fridge(s,W=79.):                                        # bottom freezer; placed point: middle of the back wall
    src=open(U2+'/i_models.py',encoding='utf-8').read().split('def fridge3():')[1].split('def hood3():')[0];src=src[src.index('\n')+1:]
    src=swap(src,("s=J('SM_B_Fridge3');x0,x1=332.9,411.9","x0,x1=332.9,%s"%(332.9+W)),(';s.finish()',''));exec('def fr(s):\n'+src,globals());fr(s)
def microdrawer(s,x0,x1,z0,z1,F):                           # drawer microwave: tilted control strip, steel front, wide dark window
    s.b(x0+.6,x1-.6,2,F-2,z0+.3,z1-.3,BK,0);h=z1-7.6
    s.b(x0,x1,F-2,F+.6,h+.25,z1,S3,.25);s.b(x0+2.2,x0+17,F+.5,F+.75,h+1.5,z1-1.4,BG,.05)
    plate(s,x0,x1,z0,h,F-2,F+2.6,S3,hole=(x0+5.6,x1-5.6,z0+9.5,h-7.6),r=.4,hr=.6,bv=.25,hd=.6);s.b(x0+5.2,x1-5.2,F-1.9,F+2.1,z0+9.1,h-7.2,BG,0)
def winefridge(s,x0,x1,F,z0=10.,z1=86.5):                   # undercounter wine fridge: glass door in a steel frame, tall round handle on the left, louvred kick
    s.b(x0+.4,x1-.4,2,F-5.2,0,z1+1.5,BK,0);k=4.4
    s.b(x0+1,x1-1,F-7,F-5.6,1.2,z0-.8,BK,0)
    for i in range(6):s.b(x0+3,x1-3,F-5.7,F-5.1,2.2+i*1.15,2.75+i*1.15,SD,0)
    plate(s,x0+.2,x1-.2,z0,z1,F-4.8,F,S3,hole=(x0+k,x1-k,z0+k,z1-k),r=.3,hr=.4,bv=.2,hd=.7);s.b(x0+k-.4,x1-k+.4,F-4.6,F-.5,z0+k-.4,z1-k+.4,BG,0)
    X=x0+3.;s.r([(X,F+4.6,z0+4,1.15),(X,F+4.6,z1-6,1.15)],S3,28)
    for z in(z0+9,z1-11):s.r([(X,F-.2,z,.8),(X,F+4.6,z,.8)],S3,20)
    s.cy((x0+k+3.4,F-.5,z0+k+38),(0,1,0),[(.18,0),(.18,.06),(.01,.06)],'S_U02_White',12)
def shelves(s,x0,x1,Z,d,t,m):[s.b(x0,x1,0,d,z,z+t,m,.12) for z in Z]
# ------------------------------------------------------------------ bathrooms
LIP=2.                                                      # bathroom tops, from 8671, 8672 and the L10 video: 2 cm of stone at the basin, then porcelain; the 8 cm edge is a folded-down apron. 0 = as built up to v22
_slab,_bowl=slabhole,basin
def lipslab(s,X0,X1,Y0,Y1,z0,z1,holes,m):                   # slabhole, but hollow underneath: thin at the openings, full height only along the edges
    xs=[X0]+[(a[1]+c[0])/2 for a,c in zip(holes,holes[1:])]+[X1];zl=z1-LIP;w=2.
    for h,(a,c) in zip(holes,zip(xs,xs[1:])):
        P=rrect(h[0],h[1],h[2],h[3],h[4]);cx,cy=(h[0]+h[1])/2,(h[2]+h[3])/2;n=len(P)//4;O=[]
        for j,(x,y) in enumerate(P):                        # each rounded corner of the opening reaches its own corner of the stone, wherever the basin sits
            k,i=divmod(j,n);X=c if k in(0,3) else a;Y=Y1 if k<2 else Y0;side=(i<n//2)==(k%2==0);O.append((X,Y) if i==n//2 else (X,y) if side else (x,Y))
        I=[(min(max(x,X0+w),X1-w),min(max(y,Y0+w),Y1-w)) for x,y in O]
        J_=lambda Q,z,k=0:[((x+(k if x>cx else -k))*K,-(y+(k if y>cy else -k))*K,z*K) for x,y in Q]
        s.rings([J_(O,z1),J_(P,z1,.22),J_(P,z1-.07,.06),J_(P,z1-.25),J_(P,zl+.1),J_(P,zl,.1),J_(I,zl),J_(I,z0),J_(O,z0),J_(O,z1)],m,(False,False),smooth=False)
def lipbowl(s,x0,x1,y0,y1,zt,zb,m,dx,dy,r=2.2,taper=.7,fr=3.,dr=4.4,slope=.9):_bowl(s,x0,x1,y0,y1,87-LIP-.2,zb,m,dx,dy,r,2.2,2.6,dr,slope)   # sloping sides, small cove, flat floor; the 2 mm gap is the dark line under the stone
def thin(on):
    global slabhole,basin;slabhole,basin=(lipslab,lipbowl) if on and LIP else (_slab,_bowl)
def vanity(s,x0,x1,XS,paper=None,d=53,stone=None):          # floating. One basin: drawers, two doors, drawers. Two basins: doors, drawers, doors
    global QZ;q=QZ;QZ=stone or QZ;thin(True);vanity2(s,x0,x1,0,XS,paper,d);thin(False);QZ=q
def shower(s,o,dep,wid,Wd,Dp,H=257.,door=60,top=209,hinges=(38,122,190),furr=True,ribs=True):
    """o: back corner on the hinge side (furred wall included, 9.8 cm). dep, wid: axes from the back wall to the glass and from hinges to plumbing."""
    src=open(U2+'/g_rooms.py',encoding='utf-8').read().split('def shower(')[1].split('def skirt(')[0];src=src[src.index('"""',src.index('"""')+3)+4:]
    src=src[:src.index("    m=Dp*.42;zz=208")]+"    showerset(s,P,Dp*.42,c,206)\n";src=swap(src,('dw=60.','dw=%g.'%door),('209','%s'%top),('(38,122,190)',str(tuple(hinges))))
    src=swap(src,('s.b(a[0],c[0],a[1],c[1],z0,z1,m,bev)','s.b(*sorted((a[0],c[0])),*sorted((a[1],c[1])),z0,z1,m,bev)'))
    if not furr:src=swap(src,("B(0,Dp+1.5,0,J-t,0,H,'S_U02_Wall',0);",""))
    if not ribs:a=src.index("    for k in range(9):q=t+6");src=src[:a]+src[src.index('\n',a)+1:]
    g=dict(globals(),TW='S_U02_TileWall');exec('def sh(s,o,dep,wid,Wd,Dp,H):\n'+src,g);g['sh'](s,o,dep,wid,Wd,Dp,H)
def towelbar(s,x0,x1,z):s.b(x0,x1,3.3,4.5,z-.8,z+.8,ST,.3);[s.b(x-1.4,x+1.4,0,3.6,z-1.4,z+1.4,ST,.2) for x in(x0+2,x1-2)]
def towelring(s,x,z,g=1):                                   # open towel hook, measured from the U03 photos: post straight out of the wall (no plate), short bar above, longer bar below with a round end
    q=lambda a:x+g*a;H=lambda a,c,z0,z1,y0=5.25,y1=6.75,b=.42:s.b(*sorted((q(a),q(c))),y0,y1,z0,z1,ST,b);T,B=z+6.4,z+.1;r=.75
    H(-r,r,T-r,T+r,0);H(-r,2.75,T-r,T+r);H(2.5,3.1,T-r+.1,T+r-.1,5.35,6.65,0);H(2.85,9.2,T-r,T+r);H(7.7,9.2,B-r,T+r);H(-8.,9.2,B-r,B+r);s.r([(q(-7.8),6,B,1.02),(q(-8.3),6,B,1.02)],ST,24)
def paperholder(s,x,z,g=1,roll=True):
    s.b(x-2.4,x+2.4,0,1.2,z-2.4,z+2.4,ST,.2);s.b(x-.7,x+.7,1,7.6,z-.7,z+.7,ST,.1);q=lambda a:x+g*a;s.b(q(-.7),q(.6),6.4,7.6,z-7,z+.7,ST,.1);s.b(q(-.7),q(13.5),6.4,7.6,z-7.6,z-6.4,ST,.15)
    if roll:s.r([(q(1.6),7,z-8.4,2.),(q(1.6),7,z-8.4,5.4),(q(11.8),7,z-8.4,5.4),(q(11.8),7,z-8.4,2.)],'S_U02_Paper',40)
def hook(s,x,z):s.b(x-1.5,x+1.5,0,1.,z-2.5,z+2.5,ST,.2);s.b(x-.8,x+.8,.8,5,z-.4,z+1.2,ST,.15);s.b(x-.8,x+.8,3.8,5,z+.6,z+3,ST,.15)
def mirror(s,x0,x1,z0,z1,band,y=1.6,edge=3.6,w=5.2):        # band: 'frame' lit on all four sides, 'bars' two upright bars
    s.b(x0+4,x1-4,0,y-.6,z0+4,z1-4,'S_U02_White',0);s.b(x0,x1,y-.6,y-.02,z0,z1,'S_U02_GlassEdge',0);s.b(x0+.15,x1-.15,y-.1,y,z0+.15,z1-.15,'Mirror',0)
def litband(s,x0,x1,z0,z1,band,y=1.6,edge=3.6,w=5.2):       # separate piece: it keeps the lit strip material the light buttons already drive
    a,c,e,f=x0+edge,x1-edge,z0+edge,z1-edge;B=lambda *q:s.b(q[0],q[1],y-.05,y+.12,q[2],q[3],'Mirror_Strip',0)
    if band=='frame':B(a,c,f-w,f);B(a,c,e,e+w);B(a,a+w,e+w,f-w);B(c-w,c,e+w,f-w)
    else:B(a,a+w,e,f+edge);B(c-w,c,e,f+edge)
def wallplate(s,x,z,gangs,flat=False,y=0.):                 # gangs: s switch, o outlet, d dimmer pad; flat: turned on its side
    n=len(gangs);W=7.2+(n-1)*4.6;H=11.6;m='S_U02_White';D='S_U02_LedgeEdge'
    def B(a,c,o0,o1,e,f,m,bev=.08):s.b(x+e,x+f,y+o0,y+o1,z+a,z+c,m,bev) if flat else s.b(x+a,x+c,y+o0,y+o1,z+e,z+f,m,bev)
    B(-W/2,W/2,0,.55,-H/2,H/2,m,.2)
    for i,g in enumerate(gangs):
        q=(i-(n-1)/2)*4.6;B(q-1.7,q+1.7,.5,.62,-3.45,3.45,D,0);B(q-1.62,q+1.62,.5,.9 if g!='o' else .78,-3.35,3.35,m,.1)
        if g=='o':
            for zz in(-1.7,1.7):[B(q+i_*.6-.12,q+i_*.6+.12,.77,.82,zz-.45,zz+.45,D,0) for i_ in(-1,1)]
def tub(s,L=160.,W=81.,H=58.):                              # freestanding oval tub: flat rim, sides drawn in towards the floor. Origin: centre of the floor
    m='S_U02_Porcelain'
    def ring(a,b,z):                                        # half-circle ends, straight sides with the slightest swell
        q=a-b;A=[pi*(i/44-.5) for i in range(45)];E=[(q+b*cos(t),b*math.sin(t)) for t in A];D=[(q*(1-2*i/16),b+.35*(b/40)*math.sin(pi*i/16)) for i in range(1,16)]
        H_=E+D;return [(x*K,-y*K,z*K) for x,y in H_+[(-x,-y) for x,y in H_]]
    a,b=L/2,W/2;H1=H-1.1;R=[ring(a*.70,b*.69,0),ring(a*.715,b*.705,.5)]
    for f in range(1,15):t=f/14;R.append(ring(a*(.715+.283*t),b*(.705+.29*t),.5+t*(H1-.8)))
    R+=[ring(a,b,H1),ring(a,b,H-.45),ring(a-.12,b-.12,H-.12),ring(a-.45,b-.45,H),ring(a-.8,b-.8,H),ring(a-4.4,b-4.4,H),ring(a-4.8,b-4.8,H),ring(a-5.1,b-5.1,H-.12),ring(a-5.25,b-5.25,H-.5),ring(a-5.4,b-5.4,H-1.2)]
    for f in range(1,13):t=f/12;R.append(ring((a-5.4)*(1-.21*t),(b-5.4)*(1-.2*t**1.2),H-1.2-t*(H-21)))
    for q,z in((.985,17.6),(.95,15.4),(.88,14.),(.78,13.4),(.5,13.15),(.2,13.05),(.02,13.)):R.append(ring((a-5.4)*.79*q,(b-5.4)*.8*q,z))
    s.rings(R,m);s.l([(3.4,0),(3.4,.3),(3.,.45),(.01,.4)],ST,0,-0,13.,36);s.cy((0,-(b-5.9)*.99+.3,H-9),(0,1,0),[(2.6,0),(2.6,.35),(2.2,.5),(.01,.5)],ST,32)
def tubfiller(s,h=84.):                                     # floor-mounted gooseneck with hand shower; the spout reaches along +y
    s.l([(4.7,0),(4.7,.7),(4.3,1.1),(2.2,1.3),(2.1,2)],ST,0,0,.55,40);s.r([(0,0,1,1.75),(0,0,h+3,1.75)],ST,32);s.r([(-6.8,0,h,2.3),(6.8,0,h,2.3)],ST,32)
    r=9.6;A=[(0,0,h+2),(0,0,h+14)]+[(0,r*(1-cos(t)),h+14+r*math.sin(t)) for t in[pi*k/24 for k in range(1,25)]]+[(0,2*r+.4,h+10)];s.r([(*p,1.45) for p in A],ST,28)
    for x in(-8.4,):s.r([(x+1.8,0,h,1.5),(x,0,h,1.5)],ST,24);s.r([(x,-4.6,h,.55),(x,4.6,h,.55)],ST,16);s.r([(x,0,h-4.6,.55),(x,0,h+4.6,.55)],ST,16)
    s.r([(6.6,0,h,1.3),(8.6,0,h+1,1.3),(8.6,.6,h+3,1.5)],ST,20);s.r([(8.6,-2.2,h+1,.95),(8.6,-.6,h+7,1.5),(8.6,5.2,h+27,1.6),(8.6,5.4,h+27.7,1.3)],ST,28)
    H=[(8.6,-2.4,h+.6),(8.4,-5.2,h-9),(6.8,-6.6,h-32),(3.2,-6.2,h-46),(.6,-4.6,h-34),(0,-2.6,h-12),(0,-1.4,h-6)];P=[tuple(p) for p in cr(H,24)] if 0 else H
    s.tube(P,.62,ST,7,14,8)
def washer(s,W,z0,H,dryer=False,D=69.):                     # front loader: white ring door, dark window, black key strip
    m='S_U02_White';y=D;c=W/2;s.b(0,W,2,y,z0+1.2,z0+H-.3,m,1.6);[s.cy((x,q,z0),(0,0,1),[(2.4,0),(2.4,1.6)],BK,20) for x in(5,W-5) for q in(8,D-6)]
    zc=z0+(47. if not dryer else 54.);R=26.5;g=16.5 if not dryer else 18.
    s.cy((c,y-.6,zc),(0,1,0),[(R+.6,0),(R+.6,1.2),(R,2.6),(R-2,4.6),(g+3.2,5.4),(g+1.2,4.9),(g+.4,3.4),(g,2.2),(.01,2.2)],m,96)
    s.cy((c,y+1.4,zc),(0,1,0),[(g+.5,0),(g+.4,1.2),(g-1.6,2.6),(g*.72,3.5),(g*.35,3.9),(.01,4.)],BG,72)
    zt=z0+H-10.2;s.b(20,W-22,y-.4,y+.35,zt+.6,zt+6.4,BG,.2)
    s.b(W-20.2,W-13,y-.4,y+.3,zt+1.2,zt+5.6,'S_U02_PrintGrey',.15);[s.b(W-11.6+j*2.6,W-10.2+j*2.6,y-.2,y+.12,zt+1.4+i*1.6,zt+1.9+i*1.6,'S_U02_PrintGrey',0) for i in range(3) for j in range(3)]
    if not dryer:s.b(1.8,18.6,y-.2,y+.12,zt-.6,zt+7.6,'S_U02_PrintGrey',0);s.b(1.9,18.5,y-.3,y+.5,zt-.5,zt+7.5,m,.25)
    a,e=(W-26,W-4) if dryer else(W*.28,W*.72);f,h=(z0+7,z0+23) if dryer else(z0+4.5,z0+10);s.b(a,e,y-.2,y+.1,f,h,'S_U02_PrintGrey',0);s.b(a+.1,e-.1,y-.3,y+.35,f+.1,h-.1,m,.3)
# ------------------------------------------------------------------ closets
def closetrod(s,x0,x1,y,z):
    s.r([(x0,y,z,1.3),(x1,y,z,1.3)],S3,20);[s.cy((x,y,z),(g,0,0),[(2.6,0),(2.6,.5),(1.7,.7),(.01,.7)],S3,24) for x,g in((x0,1),(x1,-1))]
def closetwall(s,W,d=35.,top=213.,a=None,b=None,Z=(10,49,88,127,166)):   # dark wood system, left to right: short hanging corner, shelf tower (a to b, shelves at Z), double hanging
    m='S_U02_Cabinet2';t=1.9;A,Bx=a or W*.295,b or W*.557;P=lambda x,z0=0.:s.b(x,x+t,0,d,z0,top,m,.08);H=lambda a,c,z,dd=d:s.b(a,c,0,dd,z,z+t,m,.08)
    P(0,168);P(A);P(Bx);P(W-t);H(t,A,top-t);H(t,A,177);H(A+t,Bx,top-t);H(Bx+t,W-t,top-t)
    s.b(t,A,0,1.6,179,top-t,m,0);s.b(A+t,Bx,0,1.6,top-22,top-t,m,0);s.b(Bx+t,W-t,0,1.6,top-22,top-t,m,0);closetrod(s,t,A,d*.62,171.5)
    for z in Z:H(A+t,Bx,z,d-.4)
    s.b(A+t,Bx,2,d-3,0,10,m,0);H(Bx+t,W-t,104,d-.4);s.b(Bx+t,W-t,0,1.6,84,104,m,0);closetrod(s,Bx+t,W-t,d*.62,203.5);closetrod(s,Bx+t,W-t,d*.62,97.5)
    for x in(A+t,Bx-.06):
        for y in(5,d-5):
            for i in range(26):s.b(x,x+.06,y-.25,y+.25,20+i*7.,20.5+i*7.,'S_U02_LedgeEdge',0)
def shelfrod(s,W,D,z=172.):s.b(0,W,0,32,z,z+1.9,'S_U02_Trim',.1);s.b(0,W,0,1.9,z-7,z,'S_U02_Trim',.1);[s.b(x,x+1.9,0,31,z-7,z,'S_U02_Trim',.1) for x in(0,W-1.9)];closetrod(s,1.9,W-1.9,27,z-5.)
def spots(s,caps=(),smokes=()):                             # concealed sprinkler covers and smoke detectors, as in U02
    src=open(U2+'/j_models.py',encoding='utf-8').read().split('def ceilbits(s):')[1].split('    for x,y in((280')[0];g=dict(globals());exec('def cb(s):'+src+'    return cap,smoke\n',g);cap,smoke=g['cb'](s);[cap(*p) for p in caps];[smoke(*p) for p in smokes]
def thermostat(s,x,z):                                      # same model as U02, on a wall seen looking south
    i=len(s.o);thermo(s);X=Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((-8.802,-3.955,0));X=Matrix.Translation((x*.01,0,(z-122)*.01))@X
    for o in s.o[i:]:o.data.transform(X)
def fan(s,x,y,z,h=14.):                                     # bath exhaust grille in the ceiling
    s.b(x-h,x+h,y-h,y+h,z-1.1,z+.1,'S_U02_White',.35);s.b(x-h+3,x+h-3,y-h+3,y+h-3,z-1.6,z-1.0,'S_U02_White',.25)
    for q in((x-h+2.2,x+h-2.2,y-h+2.2,y-h+2.8),(x-h+2.2,x+h-2.2,y+h-2.8,y+h-2.2),(x-h+2.2,x-h+2.8,y-h+2.2,y+h-2.2),(x+h-2.8,x+h-2.2,y-h+2.2,y+h-2.2)):s.b(*q,z-1.14,z-1.05,'S_U02_LedgeEdge',0)
# ------------------------------------------------------------------ added for L10
W2='S_U02_Cabinet2'
def baybase(s,x0,x1,F=F1,floor=42.,back=2.):                # base cabinet: open bay on top, one drawer below; open front, so nothing fills the bay
    t=1.9;s.b(x0,x1,back,F-5.95,0,10,DK,0);s.b(x0,x1,back,F-1.95,10,floor-t,CB,0);s.b(x0,x1,back,F-.2,floor-t,floor,CB,.08);s.b(x0,x1,back,back+t,floor,88,CB,0)
    for q in((x0,x0+t),(x1-t,x1)):s.b(*q,back+t,F-.2,floor,88,CB,.08)
    fronts(s,[(x0,x1,10,floor-t)],F);pulls(s,[((x0+x1)/2,floor-t-6.5,False)],F)
def microwave(s,x0,x1,z0,z1,F,D=40.):                       # countertop microwave: steel frame, wide dark window, narrow key strip with a door button
    s.b(x0+.4,x1-.4,F-D,F-2.2,z0+1.,z1-.2,BK,.3);[s.b(x,x+3,y,y+3,z0-.05,z0+1.1,BK,0) for x in(x0+3,x1-6) for y in(F-D+3,F-8)]
    k=x0+(x1-x0)*.79;e=4.4
    plate(s,x0,k-.12,z0+1,z1,F-2.2,F,S3,hole=(x0+2.6,k-1.4,z0+1+e+.8,z1-e),r=.3,hr=.5,bv=.2,hd=.5);s.b(x0+2.2,k-1.,F-2.1,F-.4,z0+1+e+.4,z1-e+.4,BG,0)
    plate(s,k+.12,x1,z0+1,z1,F-2.2,F,S3,hole=(k+1.2,x1-1.4,z0+1+e+2.2,z1-e),r=.3,hr=.4,bv=.2,hd=.5);s.b(k+.8,x1-1.,F-2.1,F-.4,z0+1+e+1.8,z1-e+.4,BG,0)
    s.b(k+1.4,x1-1.6,F-.1,F+.35,z0+2.2,z0+1+e+.9,S3,.2);s.cy(((x0+k)/2,F-.05,z0+1+e/2+.3),(0,1,0),[(1.05,0),(1.05,.1),(.85,.16),(.01,.16)],SD,28)
def vanitycols(s,x0,x1,xs,cols,d=53.5,stone=None,z0=33.):   # floating vanity, one basin at xs. cols: (left,right,'d' two drawers | 'p' pair of doors)
    q_=stone or QZ;T0,T1=79.,87.;c0,c1=x0+1,x1-1;F=d-2.2;sw,sd,cy=24.5,16.,30.;P=lambda a,c,e,f:s.b(a+.15,c-.15,F,F+1.9,e+.15,f-.15,W5,.12)
    s.b(c0,c1,0,F,z0,69,W5,.1);[s.b(*q,68.9,T0,W5,0) for q in((c0,c0+2,0,F),(c1-2,c1,0,F),(c0+2,c1-2,0,2),(c0+2,c1-2,F-2,F))]
    for a,c,k in cols:
        if k=='p':m=(a+c)/2;P(a,m,z0,T0);P(m,c,z0,T0);pulls(s,[(m-4.5,62,True),(m+4.5,62,True)],F+1.9)
        else:P(a,c,z0,56);P(a,c,56,T0);L=min(18,(c-a)*.62);pulls(s,[((a+c)/2,49,False,L),((a+c)/2,72,False,L)],F+1.9)
    thin(True);slabhole(s,x0,x1,0,d,T0,T1,[(xs-sw,xs+sw,cy-sd,cy+sd,1.6)],q_);s.b(x0,x1,0,2,T1,T1+10,q_,.1)
    src=open(U2+'/j_models.py',encoding='utf-8').read().split('src=src[:a]+"""    for xs in XS:\n')[1].split('"""+src[e:]')[0];g=dict(globals());exec('def bf(s,XS,yw,cy,sw,sd,T0,T1):\n    for xs in XS:\n'+src,g);g['bf'](s,(xs,),0,cy,sw,sd,T0,T1);thin(False)
def oncounter(s,x0,x1,z0,z1,d,px,pz=112.):                  # tall cabinet that stands on a counter; px: pull
    s.b(x0,x1,0,d-1.95,z0,z1,W2,0);s.b(x0+.1,x1-.1,d-1.9,d,z0+.4,z1-.2,W2,.12);pull(s,px,pz,d,True,26)
def roundhook(s,x,z):s.b(x-1.6,x+1.6,0,.9,z-2.6,z+2.6,ST,.2);s.b(x-.7,x+.7,.8,3.4,z-.7,z+.7,ST,.1);s.r([(x,4.3,z-5.6,1.45),(x,4.3,z+5.6,1.45)],ST,32)
def paperloop(s,x,z,g=1):                                   # open square paper holder: long arm above, short arm back below
    s.b(x-2.4,x+2.4,0,1.2,z+1.6,z+6.4,ST,.2);s.b(x-.7,x+.7,1,7.4,z+3.3,z+4.7,ST,.1);q=lambda a,c:sorted((x+g*a,x+g*c));s.b(*q(-.7,15),6.2,7.4,z+3.3,z+4.7,ST,.15);s.b(*q(13.8,15),6.2,7.4,z-4.2,z+4.7,ST,.15);s.b(*q(4,15),6.2,7.4,z-4.8,z-3.5,ST,.15)
def hangbay(s,W,d=35.,top=213.,low=104.,foot=84.):          # double hanging between two hung side panels
    m='S_U02_Cabinet2';t=1.9;[s.b(x,x+t,0,d,foot,top,m,.08) for x in(0,W-t)];s.b(t,W-t,0,d,top-t,top,m,.08);s.b(t,W-t,0,d-.4,low,low+t,m,.08)
    for z0,z1 in((top-22,top-t),(foot,low)):s.b(t,W-t,0,1.6,z0,z1,m,0)
    closetrod(s,t,W-t,d*.62,top-9.5);closetrod(s,t,W-t,d*.62,low-6.5)
def coatwall(s,W,split,d=30.,top=212.,foot=26.,Z=(26,58,89,120,151,181),hang=175.):   # coat closet: rod under a shelf on the left, hung shelf tower on the right
    m='S_U02_Cabinet2';t=1.9;[s.b(x,x+t,0,d,foot,top,m,.08) for x in(split,W-t)];s.b(0,W,0,d,top,top+t,m,.08);s.b(0,split,0,d-.4,hang,hang+t,m,.08)
    for z0,z1 in((top-9,top),(hang-7,hang)):s.b(0,split,0,1.6,z0,z1,m,0)
    for z in Z:s.b(split+t,W-t,0,d-.4,z,z+t,m,.08)
    closetrod(s,0,split,d*.66,hang-7.5)
def wirepanel(s,x0,x1,z0,z1):                               # white cover of the wiring box: a slotted seam down the middle, small clips
    c=(x0+x1)/2;s.b(x0,x1,0,1.4,z0,z1,'S_U02_White',.2);n=int((z1-z0-6)/5.2);[s.b(c-.35,c+.35,1.35,1.46,z0+4+i*5.2,z0+7.2+i*5.2,DARK,0) for i in range(n)]
    for x in(x0+1.4,x1-2.2):
        for z in(z0+4,(z0+z1)/2,z1-7):s.b(x,x+.8,1.3,1.75,z,z+3,'S_U02_PrintGrey',.1)
def grille(s,x0,x1,z0,z1):                                  # supply grille, same build as the ones in U02
    s.b(x0+2,x1-2,-.1,.35,z0+2,z1-2,DARK,0);[s.b(q[0],q[1],-.1,1.1,q[2],q[3],TR,.12) for q in((x0,x0+2.6,z0,z1),(x1-2.6,x1,z0,z1),(x0+2.5,x1-2.5,z0,z0+2.6),(x0+2.5,x1-2.5,z1-2.6,z1))]
    n=max(3,int((z1-z0-6)/3.2));h=(z1-z0-5.6)/n;[s.b(x0+2.5,x1-2.5,.35,1.,z0+2.8+k*h+.6,z0+2.8+k*h+h*.55+.6,TR,.05) for k in range(n)]
def accesspanel(s,x0,x1,z0,z1,g=1):                         # flush metal door painted like the wall, small latch; g: latch side
    s.b(x0,x1,0,.2,z0,z1,'S_U02_PrintGrey',0);s.b(x0+.9,x1-.9,0,.5,z0+.9,z1-.9,'S_U02_Putty',.12);x=x1-4 if g>0 else x0+4;z=(z0+z1)/2;s.b(x-1.1,x+1.1,.5,.8,z-1.6,z+1.6,ST,.15);s.b(x-.2,x+.2,.75,.86,z-1.,z+1.,DARK,0)
def closeddoor(s,x0,x1,top=233.7,lever=1):                  # a door that never opens: white slab in its frame, lever on side `lever`
    s.b(x0,x1,-1.,.5,.8,top,'S_U02_Door',.1);x=x1-6 if lever>0 else x0+6;s.cy((x,.4,102),(0,1,0),[(2.6,0),(2.6,.7),(1.,.9),(1.,3.4),(.01,3.5)],ST,28);a,c=sorted((x+.9,x-lever*11));s.b(a,c,2.7,4.,101.2,102.8,ST,.3)
# ------------------------------------------------------------------ windows: W lists stretches along the wall. y=0 is the wall origin, +y the room; the glass is 8 cm outside
Z0,Z1,SOF=55.88,247.,255.;S0=3.91;GS=8.
def window(s,W,L):
    back=-(GS+1.5);b=lambda a,c,y0,y1,z0=Z0,z1=Z1,m=FR,bev=.12:s.b(a,c,y0,y1,z0,z1,m,bev)
    for a,c in W.get('mull',()):m=(a+c)/2;b(a,m-.4,back,S0);b(m+.4,c,back,S0);b(m-.4,m+.4,back,S0-1.2,m=DARK,bev=0)
    for a,c in W.get('jamb',()):b(a,c,back,S0)
    for a,c in W.get('panel',()):b(a,c,S0-3.4,S0-.4);b(a,c,back,S0-3.4,bev=0)
    for a,c in W.get('pane',()):
        for q in((a,a+.8,Z0,Z1),(c-.8,c,Z0,Z1),(a+.8,c-.8,Z0,Z0+1),(a+.8,c-.8,Z1-.8,Z1)):b(q[0],q[1],-GS,.9-GS,q[2],q[3],DARK,0)
    for a,c in W.get('sash',()):
        f=S0-6.5
        for q in((a,a+.7,Z0,Z1),(c-.7,c,Z0,Z1),(a+.7,c-.7,Z0,Z0+.7)):b(q[0],q[1],back,f-.8,q[2],q[3],DARK,0)
        for q in((a+.7,a+4.7,Z0+.7,Z1),(c-4.7,c-.7,Z0+.7,Z1),(a+4.7,c-4.7,Z0+.7,Z0+5.2),(a+4.7,c-4.7,Z1-3,Z1)):b(q[0],q[1],back,f,q[2],q[3])
        m=(a+c)/2;z=Z0+3.1;s.b(m-3.4,m+3.4,f,f+1.3,z-1.5,z+1.5,'S_U02_Steel',.5);s.tube([(m-1,f+1,z),(m-1,f+4.6,z+.3),(m-1,f+5,z+3.6),(m+4,f+5.2,z+4.2),(m+11.5,f+5.2,z+3.6)],.85,'S_U02_Steel',1.6,14)
    s.b(0,L,-GS-1.2,-GS,Z0-.5,249.1,GL,0);s.b(0,L,-9.5,S0-.1,52.9,Z0,FR,0);s.b(0,L,-9.5,S0,Z1,255.4,FR,0)
def ledge2(s,L,edge,chains=(),x0=0.,sd=2.):                 # deep window ledge over a painted low wall, soffit and roller-shade housing. chains: where the shade cords hung; left out since 2026-12-25 (the owner)
    P='S_U02_Putty';Z=55.95;T=54.1
    s.b(x0,L,-9.5,S0-.07,T,Z,'S_U02_Ledge',0);s.b(x0,L,S0+.07,edge,T,Z,'S_U02_Ledge',.25);s.b(x0,L,S0-1,S0+1,T-.3,Z-.5,'S_U02_LedgeEdge',0)
    s.b(x0,L,-6.6,edge-.35,0,T+.05,P,0);s.b(x0,L,-1,edge-sd,SOF,304.95,P,0)
    s.b(x0+.4,L-.4,9.7,10.5,Z1,SOF-.2,DARK,.1);s.b(x0+.4,L-.4,S0,9.7,Z1+1.2,Z1+2,DARK,0)
# ------------------------------------------------------------------ rebuild U02 with the kit and compare corner by corner
def corners(o):
    from mathutils.kdtree import KDTree
    P=[v.co*100 for v in o.data.vertices];k=KDTree(len(P));[k.insert(p,i) for i,p in enumerate(P)];k.balance();return P,k
def apart(a,c):                                             # largest distance from any corner to the nearest corner of the other piece, both ways
    w=0
    for (P,_),(_,k) in((a,c),(c,a)):
        for p in P:
            w=max(w,k.find(p)[2])
            if w>.03:return w
    return w
def check():
    global LIP;LIP=0                                         # U02's own scripts still build the thick stone of v9
    import collections
    def dump(fn):
        got=[];f=U.finish;g=C_.finish
        def fin(s,*a,**k):got.append((s.name,s.o));s.o=[]
        U.finish=C_.finish=J.finish=R.finish=Item.finish=fin
        try:fn()
        finally:del J.finish,R.finish;Item.finish=IF;U.finish,C_.finish=f,g
        return got[0][1]
    IF=Item.finish;ok=True
    def cmp(n,A,Bs,total=True):
        A=[(o.data.materials[0].name,corners(o)) for o in A];B_=[(o.data.materials[0].name,corners(o)) for o in Bs];left=list(range(len(A)));hit=0;worst=0
        for m,c in B_:
            for i in left:
                if A[i][0]==m and len(A[i][1][0])==len(c[0]):
                    d=apart(A[i][1],c)
                    if d<.03:left.remove(i);hit+=1;worst=max(worst,d);break
        print('KIT',n,'kit pieces',len(B_),'found in U02',hit,'of',len(A),'largest difference %.3f cm'%worst,'unmatched U02:',dict(collections.Counter(A[i][0] for i in left)));return hit==len(B_) and (not total or not left)
    def there(fn,x=0,y=0,yaw=0,**k):                         # place it on another wall and come back, so the placing itself is tested too
        s=U('t');fn(s);X=Matrix.Translation((3.1,-7.7,0))@Matrix.Rotation(-math.radians(yaw),4,'Z')
        for o in s.o:o.data.transform(X);o.data.transform(X.inverted())
        return s.o
    r=[]
    r.append(cmp('vanity, two basins',dump(van1),there(lambda s:s.put(0,-966.7,0,vanity,721.1,919,XT,1),yaw=90)))
    r.append(cmp('vanity, one basin',dump(van2),there(lambda s:s.put(0,-664,0,vanity,880.7,1012.2,(948.5,),-1),yaw=180)))
    r.append(cmp('shower',dump(shw2),there(lambda s:shower(s,(649.5,-664),(1,0),(0,1),148.7,92),yaw=-90)))
    def kc(s):
        A=lambda fn,*a,**k:s.put(0,KB,0,fn,*a,**k)
        A(fronts,[(22.4,74,10,42),(22.4,74,42,70.5),(22.4,74,70.5,87.6),(74,144,72.5,87.6),(74,109,10,72.5),(109,144,10,72.5),(144,206.4,10,87.6),(283.4,330.1,72,87.6),(283.4,330.1,10,72)],F1)
        A(pulls,[(48.2,35.5,False),(48.2,64,False),(48.2,81.1,False),(104.6,60,True),(113.4,60,True),(175,80.5,False,20),(306.5,80.5,False,20),(288.5,58,True)],F1);A(counter,21.2,206.5,109.);A(counter,283.3,331.9);A(tallcab,413.2,478.9,418.6);A(fronts,[(52,103.5,153.9,259.8),(103.5,155,153.9,259.8),(155,206.6,153.9,259.8),(283.2,330.1,153.9,259.8)],F2);A(pulls,[(x,169,True) for x in(99.4,107.6,202.4,287.4)],F2);A(soffit,330.2,480.6,69.9)
    r.append(cmp('kitchen fronts, pulls, counter, sink, tall cabinet, soffit',dump(kitcab4),there(kc,yaw=90),False))
    print('KIT','all kit pieces match U02' if all(r) else 'MISMATCH')
if __name__=='__main__' and os.path.basename(_arg[_arg.index('-P')+1])=='kit.py':check()
