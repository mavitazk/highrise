"""v28: the owner's desk (Herman Miller Renew, 58 x 29 in) with its real legs, and the desk chair (Herman Miller Cosm, Low Back, no arms).
Leg places measured from photo 8704 (camera solved from the desktop's corners); chair outline traced from Herman Miller's side and rear views and checked against 8667 and 8704.
blender -b --factory-startup -P office.py [-- view dir] -> fbx/SM_B_Desk4, SM_B_TaskChair3"""
import sys;ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
exec(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/L10/sinks.py',encoding='utf-8').read().split("ONLY=")[0])
import math
g=load('U02/k_models.py');G=g;K=g['K'];Vector=g['Vector'];spl=g['spl'];C_=g['C_'];WH='M_B_DeskWhite';GR='M_B_ChairGrey';BK='M_B_CoverInk'
def loft(s,S,m):s.rings([[(x*K,-y*K,z*K) for x,y,z in q] for q in S],m)
def rrect(w,h,r=.6,n=4):                                    # rounded rectangle, centred, as (a,b)
    r=min(r,w/2-.01,h/2-.01);o=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return o
def strap(s,P,N,w,t,m,r=.45,loop=False):                    # flat bar along P; N = the way its flat face looks; w, t numbers or lists
    P=[Vector(p) for p in P];n=len(P);W=w if isinstance(w,(list,tuple)) else [w]*n;T=t if isinstance(t,(list,tuple)) else [t]*n;S=[]
    for i,p in enumerate(P):
        a=P[(i-1)%n] if loop or i else P[0];b=P[(i+1)%n] if loop or i<n-1 else P[-1];d=(b-a).normalized();q=Vector(N[i] if isinstance(N,list) else N);q=(q-d*q.dot(d)).normalized();x=d.cross(q);S.append([tuple(p+x*u+q*v) for u,v in rrect(W[i],T[i],r)])
    if loop:S.append(S[0])
    loft(s,S,m)
def path(C,n):return [Vector(spl(C,i/n)) for i in range(n+1)]
# ------------------------------------------------------------------ desk
def renew(s):
    X=67.                                                  # posts and feet, from the middle of the desk
    for x in(-X,X):
        F=[(-27.4,1.6,4.3,4.4),(-27.0,1.2,4.7,4.8),(-14,1.2,5.6,6.6),(-3.5,1.2,5.7,6.6),(12,1.2,5.0,6.0),(37.0,1.2,4.0,5.2),(37.6,1.6,3.6,4.8)]          # y, bottom, top, width
        loft(s,[[(x+u,y,(a+b)/2+v) for u,v in rrect(w,b-a,.5)] for y,a,b,w in F],WH)
        for y in(-24,34):s.l([(2.0,0),(2.2,.15),(2.2,.9),(1.2,1.3)],BK,x,y,0,28)
        s.b(x-2.9,x+2.9,-13.6,-4.0,5.0,59,WH,.45);s.b(x-2.6,x+2.6,-13.3,-4.3,58.8,59.5,BK,.1);s.b(x-2.45,x+2.45,-13.1,-4.5,59.3,72.6,WH,.4)
        loft(s,[[(x+u,y,73.7-h/2+v) for u,v in rrect(6.2,h,.3)] for y,h in((-33,.9),(-16,3.4),(-2,3.4),(31,.9))],WH)          # bracket under the top
    s.b(-X,X,-12.2,-5.4,69.8,73.7,WH,.3);s.b(60,67.5,30.5,37.4,71.6,73.7,'M_B_CoverGrey',.5)                                     # beam, height paddle
def desk4():
    t=open(R+'Source/Units/U02/g_furn.py',encoding='utf-8').read();t='def dk():'+t.split('def desk():')[1].split('def taskchair():')[0];t=t.replace("F('SM_B_Desk')","C_('SM_B_Desk4')");t=t[:t.index("    s.r([(20,-34,76,1.5)")]
    a=t.index("    for x in(-58,58):");e=t.index("s.b(-50,22,-2,30,76.2");t=t[:a]+"    renew(s);"+t[e:];x="s.b(30,38,31,36,70.6,73.6,W,.5)";assert t.count(x)==1;t=t.replace(x,"0")
    g['renew']=renew;g['run'](t+"    s.finish()\n",'dk')
# ------------------------------------------------------------------ chair, front +Y
# one strip of mesh: down over the front lip, back along the seat, up the back, over the top and down behind to the V.  y, z, half width
PR=[(26.3,40.6,24.4),(25.3,43.8,24.8),(23.2,46.8,25.2),(20.2,49.2,25.6),(16.0,51.2,26.0),(9.3,52.4,26.4),(.8,51.9,26.6),(-6.2,50.6,26.4),(-12.6,49.6,26.1),(-16.6,50.3,25.9),(-18.6,52.6,25.7),(-18.7,55.2,25.5),(-17.2,58.4,25.0),(-14.8,62.4,24.4),(-13.3,66.6,24.0),(-13.2,70.8,23.8),(-14.2,76.4,23.6),(-15.5,82.8,23.3),(-17.0,88.6,23.0),(-18.6,92.3,22.8),(-20.9,94.0,22.6),(-23.2,92.6,22.4),(-25.0,88.8,22.2),(-26.8,84.0,22),(-28.3,79.2,22)]
NP=len(PR)-1;QF,QT=3.6/NP,20/NP                            # where the side edge starts behind the lip; the top of the fold
def prof(q):return spl(PR,min(1,max(0,q)))
def nrm(q):a,b=prof(q-.008),prof(q+.008);d=Vector((0,b[0]-a[0],b[1]-a[1])).normalized();return Vector((0,d.z,-d.y))                 # toward the sitter
def ends(ax):
    t=min(1,ax);q0=QF*(1-math.sqrt(max(0,1-t**4)));c=max(0,(t-.74)/.26);return q0,QT+(1-QT)*max(0,1-math.sqrt(t*t+.008)/.86)*1.1-2.2/NP*(1-math.sqrt(max(0,1-c*c)))
def pt(x,q,off=0.):
    y,z,w=prof(q);n=nrm(q);i=q*NP;k=1-x*x;s=1.5*k*min(1,max(0,(i-3)/4))*min(1,max(0,(20-i)/3));dip=1.6*k*math.exp(-((i-20)/3.2)**2);return Vector((x*w,y-n.y*(s+off),z-n.z*(s+off)-dip))
def sheet(u,v):x=math.sin((u-.5)*math.pi);a,b=ends(abs(x));return tuple(pt(x,a+(b-a)*v))
def edge(n=150,m=60):                                      # the outline, with the way in along the mesh and the way out of its face
    o=[(0,j/n) for j in range(n+1)]+[(i/m,1) for i in range(1,m+1)]+[(1,1-j/n) for j in range(1,n+1)]+[(1-i/m,0) for i in range(1,m)];P=[Vector(sheet(*q)) for q in o];N=len(P);R_=[]
    for i,p in enumerate(P):
        d=(P[(i+1)%N]-P[i-1]).normalized();u,v=o[i];a=Vector(sheet(.5+(u-.5)*.86,.5+(v-.5)*.975))-p;x=math.sin((u-.5)*math.pi);e=ends(abs(x));f=nrm(e[0]+(e[1]-e[0])*v);a=a-f*a.dot(f);a=(a-d*a.dot(d)).normalized();R_.append((p,a,f,d))
    return R_
def inset(p,a,h,off):                                       # h cm in from the edge ALONG the mesh (it folds over at the top), off cm behind it
    q=min(((Vector((p.x,)+tuple(pt(p.x/prof(i/600)[2] if abs(p.x)<prof(i/600)[2] else math.copysign(1,p.x),i/600))[1:])-p).length,i/600) for i in range(601))[1]
    A,B=prof(q-.01),prof(q+.01);T=(B[1]-A[1],B[0]-A[0]);L=math.hypot(*T);dq=min(1,q+.01)-max(0,q-.01);q2=min(1,q+(a.z*T[0]+a.y*T[1])/L*h/(L/dq));return pt(max(-1,min(1,(p.x+a.x*h)/prof(q)[2])),q2,off),nrm(q2)
SPY=[(79.3,-26.9),(76,-26.5),(71,-25.8),(65,-25.0),(57,-24.6),(52,-24.3),(47.5,-23.0),(43,-18.5),(39.4,-12.0),(37.4,-7.5)]                       # back frame seen from the side: z, y
def spy(z):
    for (a,p),(b,q) in zip(SPY,SPY[1:]):
        if z>=b:return p+(q-p)*max(0,min(1,(a-z)/(a-b)))
    return SPY[-1][1]
def spn(z):d=Vector((0,spy(z-1.2)-spy(z+1.2),-2.4)).normalized();return Vector((0,d.z,-d.y))                                                 # its face, looking back
def band(s,S,m,r=.5):loft(s,[[tuple((a+b)/2+(b-a).normalized()*u+(n-(b-a).normalized()*n.dot((b-a).normalized())).normalized()*v) for u,v in rrect((b-a).length,t,r)] for a,b,n,t in S],m)       # flat band given by its two edges
def cosm(s):
    s.surf(sheet,48,150,'M_B_Mesh',.28);E=edge()
    strap(s,[p-f*.3 for p,a,f,d in E],[f for _,_,f,_ in E],1.45,1.0,GR,.42,True)                                       # edge band
    V=[];F=[]                                              # stitched seam just inside it
    L=[0]
    for i in range(1,len(E)):L.append(L[-1]+(E[i][0]-E[i-1][0]).length)
    t=0;i=0
    while t<L[-1]-.4:
        while L[i+1]<t:i+=1
        p,a,f,d=E[i];p=p.lerp(E[i+1][0],(t-L[i])/(L[i+1]-L[i]));q=p+a*.62+f*.2;b=len(V);V+=[(k.x*K,-k.y*K,k.z*K) for k in(q-d*.22-a*.09,q+d*.22-a*.09,q+d*.22+a*.09,q-d*.22+a*.09)];F.append((b,b+1,b+2,b+3));t+=.8
    s.raw(V,F,BK)
    for g_ in(-1,1):
        H=(E[:181] if g_<0 else E[180:361][::-1]);S=[]                                                                       # white frame: under the seat, up the back, round the corner, down the arm of the Y, spine, feet
        for i,(p,a,f,d) in enumerate(H):
            if i<16:continue
            k=min(1,max(0,(i-62)/18));top=min(1,max(0,(i-120)/18));w=2.4+2.0*k-1.2*top;off=1.75+.35*math.exp(-((i-150)/9)**2)
            if i>150 and abs(p.x)<9.2:break
            c,n=inset(p,a,w,off);e,_=inset(p,a,.1,off);S.append((e,c,n,1.4))
        e0,c0,n0,_=S[-1];R0=H[i:];z1=R0[-1][0].z-.4;I=[e0]+[inset(p,a,.1,1.75)[0] for p,a,f,d in R0[:-1]]+[Vector((-g_*.7,spy(z),z)) for z in(z1,75.5,71,65,59,53.5,50.6)]
        O=[(c0.x*g_,c0.z)];m=len(I)-1;OP=[O[0],(5.0,77.6),(3.75,74.8),(3.2,71.5),(3.1,66),(3.25,59),(3.7,54),(4.6,50.8)];q=[0,.22,.38,.5,.64,.78,.9,1]
        def ow(t):
            j=max(k for k in range(8) if q[k]<=t+1e-9);j=min(j,6);k=(t-q[j])/(q[j+1]-q[j]);a,b=OP[j],OP[j+1];return a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k
        cum=[0]
        for a,b in zip(I,I[1:]):cum.append(cum[-1]+(b-a).length)
        I2=path(I,60);O2=path([Vector((x*g_,spy(z) if z<79 else c0.y+(spy(79)-c0.y)*min(1,max(0,(c0.z-z)/(c0.z-79+1e-6))),z)) for x,z in[ow(j/16) for j in range(17)]],60)
        for j in range(1,61):
            a,b=I2[j],O2[j];n1=spn(min(78,b.z));S.append((a,b,(-n0 if n0.dot(n1)<0 else n0).lerp(n1,min(1,j/14)).normalized()*(-1 if n0.dot(n1)<0 else 1),1.4+.8*min(1,max(0,(j-10)/20))))
        sg=-1 if n0.dot(spn(78))<0 else 1;a0,b0=S[-1][0],S[-1][1];FI=path([a0]+[Vector((g_*x,spy(z),z)) for x,z in((.5,48.9),(2.9,46.0),(5.6,42.8),(8.0,39.6),(8.6,37.6))],26);FO=path([b0]+[Vector((g_*x,spy(z)-.0,z)) for x,z in((6.4,48.2),(8.9,45.0),(11.2,41.8),(12.7,39.2),(12.8,37.4))],26)
        for a,b in zip(FI[1:],FO[1:]):S.append((a,b,spn(b.z)*sg,2.2))
        band(s,S,WH)
        def tie(P,w,t):q=path(P,20);strap(s,q,[Vector((-g_,0,.55)) if i<8 else Vector((-g_,0,0)).lerp(Vector((-g_,0,.55)),max(0,(12-i)/5)) for i in range(21)],[w[0]+(w[1]-w[0])*i/20 for i in range(21)],t,WH,.55)
        tie([(g_*24.6,14.5,47.9),(g_*20,14.9,46.3),(g_*15.4,15.4,42.6),(g_*12.8,15.2,38),(g_*11.2,14,34.4)],(4.4,5.6),2.0);tie([(g_*24.4,-6.6,47.2),(g_*20,-7.4,45.4),(g_*15,-8.6,42),(g_*12,-9.4,38.6),(g_*10.8,-9,36)],(4.2,5.4),2.0)
        for y,z in((14.5,47.7),(-6.6,47.0)):s.cy((g_*25.4,y,z),(g_,0,0),[(1.0,-.9),(1.0,.05),(.85,.15),(.45,.15),(.4,-.1),(.01,-.1)],'S_U02_Chrome',20)
        s.cy((g_*11.2,-10.4,36.8),(g_,0,0),[(2.1,-2),(2.1,1.2),(1.85,1.5),(1.35,1.5),(1.3,1.3)],WH,28);s.cy((g_*11.2,-10.4,36.8),(g_,0,0),[(1.32,.4),(1.32,1.35),(.6,1.1),(.01,1.1)],BK,24)                                     # pivot
        s.b(g_*18.4-3.1,g_*18.4+3.1,1.0,8.2,42.4,43.8,GR,.6);s.r([(g_*17,4.6,42.9,.55),(g_*9,4.2,38.2,.55)],WH,12)                                       # paddles
    Q=lambda x,a,b,z:[(-x,a,z),(x,a,z),(x,b,z),(-x,b,z)];v=Q(5.6,-7,10,30.4)+Q(8.6,-10,13.4,32.6)+Q(11,-12,15.6,36)+Q(10.6,-11.6,15.2,38.6)          # tilt housing
    s.raw([(x*K,-y*K,z*K) for x,y,z in v],[(3,2,1,0),(12,13,14,15)]+[(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(3) for i in range(4)],WH,False,[('BEVEL',dict(width=.011,segments=4))])
    s.b(-8.8,8.8,-9,12.4,38.2,40.2,GR,.8)
    s.r([(0,0,20,1.35),(0,0,31.4,1.35)],BK,28);s.l([(2.4,21.6),(2.5,22.6),(2.2,23.3),(1.3,23.5)],BK,0,0,0,32);s.l([(2.3,3.2),(2.6,3.5),(2.75,14),(3.0,20),(2.9,21.6),(2.2,22.1),(.01,22.1)],GR,0,0,0,36)
    for k in range(5):
        a=math.radians(90+72*k);c,d=math.cos(a),math.sin(a);S=[]
        for t in range(15):
            f=t/14;r=1.2+32.9*f;zt=21.9-10.3*f;zb=12.9-3.6*f+(.0 if f<.9 else -(f-.9)*2);w=4.7-1.8*f;S.append([(c*r-d*u,d*r+c*u,(zt+zb)/2+v) for u,v in rrect(w,zt-zb,.55)])
        loft(s,S,GR);s.b(-1.45,1.45,-1.35,1.5,5.8,11.0,GR,.5,math.degrees(a)-90,(33.0*c,33.0*d,0));x,y=33.*c,33.*d;s.r([(x,y,6.4,.7),(x,y,4,.7)],BK,12)
        q=math.radians(35+72*k*1.7);e=(math.cos(q),math.sin(q));cx,cy_=x-e[1]*1.7,y+e[0]*1.7
        for h in(-1,1):s.cy((cx+e[0]*.5*h,cy_+e[1]*.5*h,3.1),(e[0]*h,e[1]*h,0),[(3.0,0),(3.1,.3),(3.1,1.6),(2.75,2.0),(1.2,2.0),(1.1,1.8),(.01,1.8)],BK,36)
        s.b(-1.2,1.2,-3.1,2.4,3.9,6.3,BK,.9,math.degrees(q),(cx,cy_,0))
def chair3():s=C_('SM_B_TaskChair3');cosm(s);s.finish()
if __name__=='__main__' and not ARG:desk4();chair3()
