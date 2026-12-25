"""H: second modelling pass for U02 - kitchen run and appliances, lamps, chairs, stools. Measured from photos 8629, 8632, 8638, 8642, 8645-8649, 8700-8704.
blender -b --factory-startup -P h_models.py [-- NAME ...]   Unreal centimetres; kitchen parts use room coordinates."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_h=sys.argv;exec(open(D+'/g_furn.py',encoding='utf-8').read().split('\nALL=dict(')[0])
SS='S_U02_SteelBrushed';SD='S_U02_SteelDark';BG='S_U02_BlackGlass';IR='S_U02_CastIron';BR='S_U02_Brass';CB='S_U02_Cabinet';QW='S_U02_Quartz';DK='S_U02_LedgeEdge';BK='S_U02_BlackPlastic';WH='S_U02_White';CH='S_U02_Chrome'
def bend(P,r,n=7):                                         # polyline with rounded corners
    V_=[Vector(p) for p in P];o=[V_[0]]
    for a,c,e in zip(V_,V_[1:],V_[2:]):
        u,w=(a-c),(e-c);q=min(r,u.length*.49,w.length*.49);p0,p1=c+u.normalized()*q,c+w.normalized()*q
        for k in range(n+1):t=k/n;o.append(p0*(1-t)**2+c*2*t*(1-t)+p1*t*t)
    return o+[V_[-1]]
class H(F):
    def rod(s,pts,m,n=14,flat=None):                       # no twist along curves
        P=[Vector(p[:3]) for p in pts];R=[];a=None;N=len(P);loop=N>8 and (P[0]-P[-1]).length<1e-4
        for j,(x,y,z,r) in enumerate(pts):
            i0,i1=(j-1 if j else (N-2 if loop else 0)),(j+1 if j<N-1 else (1 if loop else N-1));t=(P[i1]-P[i0]).normalized()
            if a is None:a=t.cross(Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))).normalized()
            q=a-t*a.dot(t);a=q.normalized() if q.length>1e-5 else t.orthogonal().normalized();c=t.cross(a);R.append([tuple(P[j]+r*(cos(2*pi*i/n)*a+sin(2*pi*i/n)*c)) for i in range(n)])
        return s.rings(R,m)
    def tub2(s,*a,**k):
        src=open(D+'/b_build.py',encoding='utf-8').read().split('    def tub(')[1].split('    def finish(')[0];d={};exec('def tub('+src.replace('min(1,t/.5)*pi/2)**.8','min(1,t/.92)*pi/2)**.72').replace('\n    ','\n'),globals(),d);return d['tub'](s,*a,**k)
    def tube(s,P,rad,m,r=3,n=14,k=7):return s.r([(*p,rad) for p in bend(P,r,k)],m,n)
    def cy(s,p,d,prof,m,n=32):                             # turned part: profile (radius, distance along d) from p
        e=Vector((d[0],-d[1],d[2])).normalized();xf=Matrix.Translation((p[0]*K,-p[1]*K,p[2]*K))@Vector((0,0,1)).rotation_difference(e).to_matrix().to_4x4()
        return s.lathe([(max(a,.003)*K,c*K) for a,c in prof],m,n,xf=xf)
    def frame(s,x0,x1,y0,y1,z0,z1,w,m,bev=.15):            # picture frame in the XZ plane
        t=w if isinstance(w,tuple) else (w,)*4             # left, right, bottom, top
        s.b(x0,x0+t[0],y0,y1,z0,z1,m,bev);s.b(x1-t[1],x1,y0,y1,z0,z1,m,bev);s.b(x0+t[0]-.05,x1-t[1]+.05,y0,y1,z0,z0+t[2],m,bev);s.b(x0+t[0]-.05,x1-t[1]+.05,y0,y1,z1-t[3],z1,m,bev)
    def wavy(s,x0,x1,yf,z0,z1,m,sd,r=1.1,amp=.05,back=5.5): # steel door: rounded sides, faint dents that bend reflections; front faces +Y
        nx,nz=64,90;L=[]
        X=[(x0,yf-back)]+[(x0+r*(1-cos(t)),yf-r+r*sin(t)) for t in[pi/2*k/6 for k in range(7)]]+[(x0+r+(x1-x0-2*r)*k/nx,yf) for k in range(1,nx)]+[(x1-r+r*sin(t),yf-r+r*cos(t)) for t in[pi/2*k/6 for k in range(7)]]+[(x1,yf-back)]
        for j in range(nz+1):
            z=z0+(z1-z0)*j/nz;row=[]
            for x,y in X:
                q=min(1,(x-x0)/7,(x1-x)/7,(z-z0)/6,(z1-z)/6);d=amp*max(0,q)*(_n.noise_vector(Vector((x*.075+sd,z*.013,sd*3)))[0]*2+.5*_n.noise_vector(Vector((x*.05,z*.03+sd,5)))[1]) if y>yf-.01 else 0
                row.append((x*K,-(y+d)*K,z*K))
            L.append(row)
        return s.rings(L,m)
def onpillow(s,w,h,t,m,loc,rot,seed=1,seg=44):            # pillow in cm; returns f(u,v,side,lift) -> Blender-space inches on its face
    s.pi(w,h,t,m,*loc,*rot,seed=seed,seg=seg);w,h,t=w*K,h*K,t*K;xf=Matrix.Translation((loc[0]*K,-loc[1]*K,loc[2]*K))@Euler([math.radians(q) for q in(rot[0],rot[1],-rot[2])]).to_matrix().to_4x4()
    def f(u,y,side=-1,lift=.05):g=max(0,(1-u*u)*(1-y*y));return xf@Vector((w/2*u*(1-.075*(1-y*y)*u*u),side*(t/2*g**.40+.12*g*math.sin(6*u+4*y+seed)+lift),h/2*y*(1-.075*(1-u*u)*y*y)-.025*h*g))
    return f
def front(s,x0,x1,z0,z1,F,g=.16):s.b(x0+g,x1-g,F-1.9,F,z0+g,z1-g,CB,.12)
def pull(s,x,z,F,vert,L=18):
    GM_='S_U02_Gunmetal'
    if vert:s.b(x-.55,x+.55,F+2.3,F+3.4,z-L/2,z+L/2,GM_,.2);[s.b(x-.55,x+.55,F-.1,F+2.6,z+k*(L/2-.6)-.6,z+k*(L/2-.6)+.6,GM_,.1) for k in(-1,1)]
    else:s.b(x-L/2,x+L/2,F+2.3,F+3.4,z-.55,z+.55,GM_,.2);[s.b(x+k*(L/2-.6)-.6,x+k*(L/2-.6)+.6,F-.1,F+2.6,z-.55,z+.55,GM_,.1) for k in(-1,1)]
KB=-596.4;SF=260.;WB=154.                                  # wall, soffit underside, wall cabinet underside
def kitcab():
    s=H('SM_B_KitCab');F1=-535.9;q=F1-1.95
    for a,c in((20.4,206.6),(283.2,330.1)):s.b(a,c,KB,q-4,0,10,DK,0);s.b(a,c,KB,q,10,71 if a<30 else 88,CB,0)
    s.b(20.4,74,KB,q,71,88,CB,0);s.b(144,206.6,KB,q,71,88,CB,0);s.b(74,144,q-1.5,q,71,88,CB,0)
    for z0,z1 in((10,42),(42,70.5),(70.5,87.6)):front(s,20.4,74,z0,z1,F1);pull(s,47,z1-6.5,F1,False)
    front(s,74,144,72.5,87.6,F1);front(s,74,109,10,72.5,F1);front(s,109,144,10,72.5,F1);pull(s,104.6,60,F1,True);pull(s,113.4,60,F1,True)
    front(s,144,206.4,10,87.6,F1);pull(s,175,80.5,F1,False,20)                          # panel-front dishwasher
    front(s,283.4,330.1,72,87.6,F1);front(s,283.4,330.1,10,72,F1);pull(s,306.5,80.5,F1,False,20);pull(s,288.5,58,F1,True)
    # counter with a real sink cut-out
    sx0,sx1,sy0,sy1=81.,135.,-584.,-545.
    for a in((20.4,sx0,KB,-532),(sx1,206.5,KB,-532),(sx0,sx1,KB,sy0),(sx0,sx1,sy1,-532),(283.3,331.9,KB,-532)):s.b(*a,88,92,QW,0)
    zb=70.;e=.8;s.b(sx0-e,sx1+e,sy0-e,sy1+e,zb-e,zb,SS,.1)
    for a in((sx0-e,sx0+.3,sy0-e,sy1+e),(sx1-.3,sx1+e,sy0-e,sy1+e),(sx0,sx1,sy0-e,sy0+.3),(sx0,sx1,sy1-.3,sy1+e)):s.b(*a,zb-e,89.6,SS,.1)
    s.l([(4.2,0),(4.2,.25),(3.3,.4),(3,.15),(.01,.15)],CH,108,-566,zb,36)
    s.b(20.4,330.1,-595.6,-594.4,144.9,WB+1,QW,0)                                       # splash carried up to the raised cabinets
    F2=-560.5;g=F2-1.95                                                                 # wall cabinets
    s.b(52,206.6,KB,g,WB,SF,CB,0);s.b(283.2,330.1,KB,g,WB,SF,CB,0);s.b(20.4,24,KB,F2,WB,SF,CB,.05);s.b(20.4,52,KB,-595,WB,SF,CB,0)
    for z in(WB,205.5,SF-3.8):s.b(24,52,KB,F2,z,z+3.8,CB,.05)
    for a,c in((52,103.5),(103.5,155),(155,206.6),(283.2,330.1)):front(s,a,c,WB-.1,SF-.2,F2)
    for x in(99.4,107.6,202.4,287.4):pull(s,x,WB+15,F2,True)
    F3=-529.8;s.b(330.3,414,KB,F3-1.95,183.5,SF,CB,0);front(s,330.3,372,183.4,SF-.2,F3);front(s,372,414,183.4,SF-.2,F3);pull(s,367.8,198.5,F3,True);pull(s,376.2,198.5,F3,True)
    s.b(330.2,331.9,KB,-536,0,183.5,CB,.05);s.b(332,413,KB,-595.5,0,183.4,BK,0)             # fridge recess
    F4=-531.9;s.b(413.2,478.9,KB,F4-1.95,10,SF,CB,0);s.b(413.2,478.9,KB,F4-5,0,10,DK,0);front(s,413.2,478.9,184,SF-.2,F4);front(s,413.2,478.9,10,184,F4);pull(s,418.6,199,F4,True);pull(s,418.6,111,F4,True)
    s.b(330.2,480.6,KB,-526.5,SF,304.7,'S_U02_Wall',0)      # dropped ceiling over the cabinets
    s.finish()
def rng():
    s=H('SM_B_Range');x0,x1=207.,282.8;F=-534.5;c=(x0+x1)/2
    s.b(x0,x1,KB+1,-539,13,88,SD,.2);s.b(x0+2,x1-2,KB+2,-543,2,14,BK,.1)
    for x in(x0+4,x1-4):s.cy((x,-545,0),(0,0,1),[(2.2,0),(2.2,1),(1.5,1.2),(1.5,3)],SS,24)
    s.b(x0,x1,-594,-534,87.6,91.2,SS,.35);s.b(x0,x1,-536.3,-533,75.2,92.5,SS,.45)        # deck, control panel
    s.b(x0,x0+1.6,-594,-534,91,92.5,SS,.3);s.b(x1-1.6,x1,-594,-534,91,92.5,SS,.3);s.frame(x0+.4,x1-.4,-533.2,-532.5,75.7,88.4,(.9,.9,.7,.7),SS,.2)
    s.b(x0,x1,-596,-591.5,90,96.2,SS,.3)                                                 # rear vent
    for k in range(12):
        for q in(x0+8,x0+42):s.b(q+k*2.1,q+k*2.1+1.3,-595,-592.6,96.15,96.32,BK,0)
    Y=-532.9;zk=81.6
    for x in(214.8,224.4,254.,261.2,268.4,275.6):
        s.cy((x,Y,zk),(0,1,0),[(2.75,0),(2.75,.35),(2.45,.6),(2.05,.75),(2.0,2.9),(1.8,3.2),(1.25,3.3),(1.2,3.0),(.01,3.0)],SS,36);s.cy((x,Y+2.9,zk),(0,1,0),[(1.2,0),(1.2,.25),(.01,.25)],BK,24)
        s.b(x-.5,x+.5,Y+.8,Y+3.7,zk+1.4,zk+3.3,SS,.2);s.b(x-.35,x+.35,Y+.0,Y+.03,zk+4.3,zk+5,BK,0)
        for k in range(-3,4):a=math.radians(90+k*38);s.b(-.12,.12,Y,Y+.03,-.12,.12,BK,0,0,(x+3.3*cos(a),0,zk+3.3*sin(a))) if k else None
    gx=237.4;s.cy((gx,Y-.1,zk+.2),(0,1,0),[(4.7,0),(4.7,1.3),(4.4,1.7),(4.,1.75),(3.8,1.4),(3.8,.9),(.01,.9)],SS,56);s.cy((gx,Y+.8,zk+.2),(0,1,0),[(3.8,0),(3.8,.15),(.01,.15)],BG,48)
    for k in range(27):
        a=math.radians(225-k*270/26);r0=2.6 if k%5==0 else 2.95;s.r([(gx+r0*cos(a),Y+1.0,zk+.2+r0*sin(a),.07),(gx+3.35*cos(a),Y+1.0,zk+.2+3.35*sin(a),.07)],WH,5)
    s.r([(gx+.8,Y+1.08,zk+.35,.14),(gx-2.6,Y+1.08,zk-.35,.06)],'M_B_CoverRed',6);s.cy((gx,Y+.95,zk+.2),(0,1,0),[(.45,0),(.4,.3),(.01,.35)],BK,16)
    s.b(x0+.6,x1-.6,-538,-536,73.4,75.3,BK,0)                                            # shadow line under the panel
    dz0,dz1=15.,73.3;wx0,wx1,wz0,wz1=216.,273.8,29.,61.5                                 # oven door
    s.frame(x0+.2,x1-.2,-539,F,dz0,dz1,(wx0-x0-.2,x1-.2-wx1,wz0-dz0,dz1-wz1),SS,.3);s.b(wx0-1,wx1+1,-537.5,-535.6,wz0-1,wz1+1,BG,0);s.frame(wx0-.1,wx1+.1,-535.7,-534.9,wz0-.1,wz1+.1,.7,BK,.1)
    for z in(38,46,54):s.r([(wx0+1,-535.5,z,.1),(wx1-1,-535.5,z,.1)],SD,6)
    s.b(x0+1.5,x1-1.5,-528.6,-526.6,65.9,69.5,SS,.45)                                    # square bar handle
    for x in(x0+1.5,x1-4):s.b(x,x+2.5,F-.3,-527,66,69.4,SS,.35)
    s.cy((c,F-.1,22),(0,1,0),[(2.1,0),(2.1,.3),(1.8,.4),(.01,.4)],BK,32);s.b(x0+.4,x1-.4,-541,-536.2,4,14.3,SS,.3)
    # burners, brass rings, cast-iron grates
    def burner(x,y,r,wok=False):
        s.l([(r+3.6,0),(r+3.6,.25),(r+2.6,.55),(r+1.2,.4),(r+.9,.3)],SS,x,y,91.1,48);s.l([(r*.9,0),(r,.3),(r,1.7),(r*.94,2.0),(r*.8,2.05)],BR,x,y,91.4,48);s.l([(r*.86,0),(r*.92,.2),(r*.9,.9),(r*.7,1.15),(.01,1.2)],IR,x,y,93.4,48)
        for k in range(24):a=2*pi*k/24;s.b(-.12,.12,-.2,.2,0,.9,BK,0,0,(x+(r+.02)*cos(a),y+(r+.02)*sin(a),91.9))
    B=[(224.5,-549.5,3.0),(224.5,-578,2.4),(265.3,-549.5,2.4),(263.5,-576.5,4.6)]
    for x,y,r in B:burner(x,y,r)
    h0,h1=95.2,96.9
    for a,e in((x0+2.2,c-.45),(c+.45,x1-2.2)):
        ya,yb=-589.5,-537;w=1.25
        for y in(ya,yb-w,(ya+yb)/2-w/2):s.b(a,e,y,y+w,h0,h1,IR,.35)
        for x in(a,e-w):s.b(x,x+w,ya,yb,h0,h1,IR,.35)
        for x in(a,e-w):
            for y in(ya,yb-w,(ya+yb)/2-w/2):s.b(x-.1,x+w+.1,y-.1,y+w+.1,91.1,97.9,IR,.35)
        m=(a+e)/2
        for y0,y1 in((ya,(ya+yb)/2),((ya+yb)/2,yb)):
            cy_=(y0+y1)/2;bx,by,r=min(B,key=lambda b_:abs(b_[0]-m)+abs(b_[1]-cy_));k=r*.75+1.
            s.b(a,bx-k,by-.6,by+.6,h0+.1,h1+.35,IR,.35);s.b(bx+k,e,by-.6,by+.6,h0+.1,h1+.35,IR,.35);s.b(bx-.6,bx+.6,y0,by-k,h0+.1,h1+.35,IR,.35);s.b(bx-.6,bx+.6,by+k,y1,h0+.1,h1+.35,IR,.35)
    x,y,_=B[3];N=56;s.o and s.rings([[((x+(9.6+.75*cos(2*pi*j/10))*cos(2*pi*i/N))*K,-(y+(9.6+.75*cos(2*pi*j/10))*sin(2*pi*i/N))*K,(98.1+.75*sin(2*pi*j/10))*K) for j in range(10)] for i in range(N+1)],IR,(False,False))
    for k in range(4):a=pi/4+k*pi/2;s.b(-1.7,1.7,-.45,.45,97.,100.3,IR,.3,-math.degrees(a),(x+9.4*cos(a),y+9.4*sin(a),0))
    s.finish()
def hood():
    s=H('SM_B_Hood');x0,x1=207.,282.8;yb,yf=KB+1.,-546.;zl=170.6;c=(x0+x1)/2;cw=13.2;cy_=-572.5
    s.frame(0,1,0,1,0,1,.1,BK) if 0 else None
    for a in((x0,x1,yf-1.2,yf),(x0,x0+1.2,yb,yf),(x1-1.2,x1,yb,yf),(x0,x1,yb,yb+1.2)):s.b(*a,zl,zl+4,SS,.15)      # thin lip
    rc=lambda X0,X1,Y1,z:[(X0*K,-yb*K,z*K),(X1*K,-yb*K,z*K),(X1*K,-Y1*K,z*K),(X0*K,-Y1*K,z*K)]
    s.rings([rc(x0+.05,x1-.05,yf-.05,zl+3.9),rc(x0+.9,x1-.9,yf-.9,zl+4.4),rc(c-cw-1.3,c+cw+1.3,cy_+1.2,183.2),rc(c-cw-.5,c+cw+.5,cy_+.4,183.8),rc(c-cw-.5,c+cw+.5,cy_+.4,184.6)],SS,smooth=False,mods=[('BEVEL',dict(width=.0025,segments=2))])
    s.wavy(c-cw,c+cw,cy_,184.4,241.5,SS,4,.3,.035,cy_-yb);s.b(c-cw+.35,c+cw-.35,yb,cy_-.35,241.4,SF-.05,SS,.15)
    s.b(x0+1,x1-1,yb+1,yf-1,zl+2.2,zl+3.2,SD,0);s.frame(0,1,0,1,0,1,.1,BK) if 0 else None                         # underside, filters, lights
    for a,e in((x0+6,c-.6),(c+.6,x1-6)):
        s.b(a,e,yb+9,yf-11,zl+1.5,zl+2.3,SD,.2)
        for k in range(16):q=a+1.5+k*(e-a-3)/16;s.b(q,q+.9,yb+10.5,yf-12.5,zl+1.35,zl+1.55,BK,0)
        s.b((a+e)/2-4,(a+e)/2+4,yf-13.8,yf-12.9,zl+1.1,zl+1.5,SS,.1)
    for x in(x0+18,x1-18):s.cy((x,yf-5.5,zl+2.2),(0,0,-1),[(3,0),(3,.5),(2.5,.6),(.01,.5)],WH,32)
    for k in range(5):s.cy((c-11+k*2.1,yf-.02,zl+2),(0,1,0),[(.42,0),(.42,.1),(.01,.1)],BK,14)
    s.finish()
def fridge():
    s=H('SM_B_Fridge');x0,x1=334.,409.6;F=-520.
    s.b(x0+.4,x1-.4,-593,-526.5,2.5,176.2,SD,.4);s.b(x0+2,x1-2,-560,-527.5,0,6,BK,.1)
    s.wavy(x0,x1,F,74.6,177.6,SS,1);s.wavy(x0,x1,F,6.,73.6,SS,7);s.b(x0+1,x1-1,-526,-521.5,73.4,74.8,BK,0)
    for z0,z1 in((77.5,113),(36,71.5)):                                                  # flat bar handles on the left
        s.b(x0+1.6,x0+4.7,F+3.4,F+5.,z0,z1,SS,.35)
        for z in(z0+.3,z1-3.5):s.b(x0+1.7,x0+4.6,F-.2,F+4,z,z+3.2,SS,.3)
    s.b(x1-9,x1-1,-534,-522,177.4,178.6,SD,.4);s.cy((x1-7.5,F-.05,169),(0,1,0),[(1.55,0),(1.55,.2),(1.35,.3),(.01,.3)],CH,36)
    s.finish()
def micro():
    s=H('SM_B_Microwave');x0,x1=300.8,357.;z0,z1=40.2,70.;F=-406.6                      # faces -Y, controls on the low-X side
    s.b(x0+.3,x1-.3,-403,-368,z0+.2,z1-.3,BK,.3);px=313.2
    s.frame(px+.12,x1,F,-402.8,z0,z1,(3.6,4.4,5.2,3.4),SS,.35);s.b(px+3,x1-3.8,F+.9,-403,z0+4.4,z1-2.6,BG,0);s.frame(px+3.6,x1-4.3,F+.55,F+1.2,z0+5.1,z1-3.3,.5,BK,.1)
    s.frame(x0,px-.12,F,-402.8,z0,z1,(1.1,1.1,5.6,1.1),SS,.35);s.b(x0+.9,px-.9,F+.35,-403,z0+5.4,z1-.9,BG,.1);s.b(x0+1.3,px-1.3,F-.25,F+.6,z0+.9,z0+4.6,SS,.35)
    s.b(x0+2,px-2,F+.28,F+.4,z1-5.4,z1-2.6,BK,0)
    for j in range(7):
        for i in range(3):s.b(x0+2.4+i*2.8,x0+4.2+i*2.8,F+.3,F+.38,z0+7+j*2.15,z0+7.8+j*2.15,SD,0)
    s.cy(((px+x1)/2,F+.05,z0+2.6),(0,-1,0),[(1.15,0),(1.15,.15),(1.,.22),(.01,.22)],BK,32)
    for x in(x0+4,x1-4):
        for y in(-400,-372):s.b(x-1,x+1,y-1,y+1,38.4,z0+.4,BK,0)
    s.finish()
def faucet():
    s=H('SM_B_Faucet');x,y=108.,-589.;z=92.
    s.l([(2.9,0),(2.9,.4),(2.5,.7),(2.35,.8),(2.35,9),(2.1,9.6),(1.4,9.9)],CH,x,y,z,36)
    A=[(x,y,z+9),(x,y,z+31)]+[(x,y+9.5*(1-cos(t)),z+31+9.5*sin(t)) for t in[pi*k/16 for k in range(1,17)]];s.r([(*p,1.25) for p in A]+[(x,y+19,z+27,1.25)],CH,20)
    s.cy((x,y+19,z+27.5),(0,0,-1),[(1.35,0),(1.6,.4),(1.75,2),(1.8,8.5),(1.65,9),(1.3,9),(1.2,8.7),(.01,8.7)],CH,28)
    s.cy((x+2,y,z+6),(1,0,0),[(1.7,0),(1.7,2.6),(1.5,2.9),(.01,2.9)],CH,24);s.r([(x+3.6,y,z+6.6,.55),(x+4.4,y+.4,z+10,.5),(x+5.6,y+.9,z+15,.42)],CH,12)
    s.l([(2.2,0),(2.2,.3),(1.7,.6),(1.7,4.6),(1.5,4.9),(.01,4.9)],CH,x+17,y+.5,z,28);s.l([(1.9,0),(1.9,2.2),(1.6,2.5),(.01,2.5)],CH,x+25,y+.5,z,28)   # soap, disposal button
    s.finish()
def counter():                                             # things on the counter and island (world coordinates)
    s=H('SM_B_Counter');C0,C1,F=286.5,326.,-553.;y0=-586.;zb,zt=93.8,116.2                 # black toaster oven with a gold window line
    w0,w1,h0,h1=293.,322.2,101.6,111.6
    s.b(C0,C1,y0,F-3,zb,zt,'M_B_ToasterBlack',.9);s.b(C0,C1,F-3.2,F,zb,h0,'M_B_ToasterBlack',.7) if 0 else None
    for a in((C0,w0,zb,zt),(w1,C1,zb,zt),(w0-.6,w1+.6,zb,h0),(w0-.6,w1+.6,h1,zt)):s.b(a[0],a[1],F-3.2,F,a[2],a[3],'M_B_ToasterBlack',.12)
    s.b(w0-.1,w1+.1,F-2.9,F-2.3,h0-.1,h1+.1,'S_U02_BlackGlass',0)
    def ring(q,m,r,rad):
        P=[];
        for cx,cz,a0 in((w1+q-r,h1+q-r,0),(w0-q+r,h1+q-r,90),(w0-q+r,h0-q+r,180),(w1+q-r,h0-q+r,270)):P+=[(cx+r*cos(math.radians(a0+t)),F+.02,cz+r*sin(math.radians(a0+t))) for t in range(0,91,15)]
        s.r([(*p,rad) for p in P+P[:1]],m,8)
    ring(.9,'S_U02_Brass',1.6,.15);ring(.15,'M_B_ToasterBlack',1.,.32)
    for k in range(13):x=w0+1.4+k*(w1-w0-2.8)/12;s.r([(x,F-2.2,h0+3,.08),(x,F-2.2,h0+4.2,.08)],'S_U02_Chrome',5)
    s.r([(w0+.4,F-2.2,h0+3,.13),(w1-.4,F-2.2,h0+3,.13)],'S_U02_Chrome',6)
    s.b((C0+C1)/2-5.5,(C0+C1)/2+5.5,F-.2,F+2.4,h1+2.4,h1+3.5,'M_B_ToasterBlack',.4);s.b((C0+C1)/2-8,(C0+C1)/2+8,F-16,F-4,zt-.05,zt+.35,'M_B_ToasterBlack',.15)
    for x in(C0+3.8,C1-3.8):s.cy((x,F-.05,zb+4.4),(0,1,0),[(1.9,0),(1.9,.25),(1.5,.35),(1.45,1.7),(1.25,1.9),(.01,1.9)],'M_B_ToasterBlack',32);[s.b(-.12,.12,F,F+.03,-.12,.12,'M_B_CoverWhite',0,0,(x+2.7*cos(math.radians(a)),0,zb+4.4+2.7*sin(math.radians(a)))) for a in range(-30,211,30)]
    s.b((C0+C1)/2-2.4,(C0+C1)/2+2.4,F,F+.03,zb+3.7,zb+4.3,'S_U02_Brass',0);s.b(C0+2.4,C1-2.4,F-2,F+.25,zb-.7,zb+.15,'S_U02_Chrome',.08)
    for x in(C0+2.5,C1-2.5):
        for y in(y0+2.5,F-3):s.l([(1.4,0),(1.2,1.9)],'S_U02_BlackPlastic',x,y,92,18)
    s.b(144,186,-575,-543,92,95.6,'M_B_Maple',.35,4,(0,0,0)) if 0 else s.b(-21,21,-15.5,15.5,0,3.7,'M_B_Maple',.4,3,(156,-558,92))
    x,y,z=193.5,-584,92.                                     # crock of tools, salt and pepper
    s.l([(5.9,0),(6.3,.4),(6.2,3),(6.2,14.5),(6.7,15),(6.8,16.2),(6.4,16.5),(5.7,16),(5.6,2),(.01,1.6)],'S_U02_Porcelain',x,y,z,56)
    for k,(a,t,m,kind) in enumerate(((20,3.6,'S_U02_BlackPlastic','spat'),(75,2.6,'S_U02_Chrome','ladle'),(140,4.2,'M_B_Maple','spoon'),(200,3.4,'S_U02_Chrome','spoon'),(265,4.4,'S_U02_BlackPlastic','spoon'),(320,3.8,'S_U02_Chrome','spat'))):
        c,q=cos(math.radians(a)),sin(math.radians(a));e=(x+c*(t+3.2),y+q*(t+2.2),z+25+k%3*2);s.r([(x-c*2,y-q*2,z+2.5,.35),(*e,.4)],m,10)
        d=(e[0]+c*.9,e[1]+q*.9,e[2]+4.2)
        if kind=='spat':s.b(-2.8,2.8,-.25,.25,-1,7,m,.2,-a+90,(e[0],e[1],e[2]))
        else:s.r([(e[0],e[1],e[2]-.5,.4),(e[0]+c*.3,e[1]+q*.3,e[2]+1,1.7),(*d,2.5),(d[0]+c*.5,d[1]+q*.5,d[2]+2.4,1.9),(d[0]+c*.6,d[1]+q*.6,d[2]+3.4,.4)],m,18)
    for q in(0,5.3):s.l([(2.,0),(2.,3.4),(1.85,3.6)],'S_U02_BlackPlastic',203-.9*q/5,-590+q+1,z,28);s.l([(1.85,3.5),(1.85,9.6)],'S_U02_SteelDark',203-.9*q/5,-590+q+1,z,28);s.l([(2.05,9.5),(2.05,11.2),(1.95,11.4),(1.95,14.4),(1.6,14.9),(.01,14.9)],'S_U02_Chrome',203-.9*q/5,-590+q+1,z,28)
    s.l([(4.2,0),(4.4,.4),(4.4,7.6),(4.1,8.2),(1.4,8.6),(1.5,9.4),(.01,9.6)],'M_B_CoverGrey',98,-590,z,36)          # small jar
    s.l([(7.6,0),(7.6,1),(1,1.3)],'S_U02_Chrome',67,-582,z,48);s.l([(2.1,1.4),(6.6,1.4),(6.6,28.4),(2.1,28.4)],'M_B_Paper',67,-582,z,56);s.l([(.8,28),(.8,31),(1.6,31.5),(1.6,33),(.01,33.4)],'S_U02_Chrome',67,-582,z,24)
    a0=Matrix.Translation((47*K,583*K,92*K))@Matrix.Rotation(math.radians(-22),4,'X')       # knife block and chrome toaster
    s.box(-5.5*K,-7*K,1.5*K,5.5*K,6*K,20*K,'M_B_Maple',.35*K,a0);s.b(41,53,-592,-574,92,94,'M_B_Maple',.3)
    for i in range(3):
        for j in range(3):s.box((-4.2+i*3.2)*K,(-5+j*3.6)*K,20*K,(-2.6+i*3.2)*K,(-3+j*3.6)*K,(29-j*1.5)*K,'S_U02_BlackPlastic',.3*K,a0)
    s.b(24,40,-588,-560,93,110.5,'S_U02_BlackPlastic',2.2);s.b(25.5,38.5,-560.6,-559.6,96,107,SS,.3);s.b(29.3,30.9,-584,-564,110.3,110.6,'S_U02_LedgeEdge',0);s.b(33.3,34.9,-584,-564,110.3,110.6,'S_U02_LedgeEdge',0);s.b(30.5,33.5,-560,-558,103,104.6,CH,.3);s.b(24.6,39.4,-587,-561,92,93.2,CH,.1)
    x,y,z=222,-352,92.                                       # island: wooden tray with fruit, mat, carafe, mill
    s.l([(15.6,0),(16.2,.5),(16.4,6.4),(16.0,6.8),(15.3,6.4),(15.1,1.6),(.01,1.4)],'M_B_WarmWood',x,y,z,80)
    for i,(dx,dy,r,m) in enumerate(((-6,-3,3.7,'M_B_Orange'),(1.5,-6,3.6,'M_B_Orange'),(5.5,1.5,3.8,'M_B_Orange'),(-2.5,4.5,3.6,'M_B_CoverMustard'))):s.l([(r*sin(pi*k/12)+.003,r-r*cos(pi*k/12)*.95) for k in range(13)],m,x+dx,y+dy,z+1.5,28)
    x=265;s.b(x-22,x+22,y-15,y+15,z,z+.35,'M_B_Mat',.1)
    s.l([(4.6,.4),(5.4,1),(5.5,8),(5.2,14),(3.6,18.5),(3.5,21),(4.2,25),(4.0,25),(3.3,21),(3.4,18.6),(5.,14),(5.3,8),(5.1,1.6),(.01,1.4)],'S_U02_ShowerGlass',x+7,y+2,z,48)
    s.l([(2.6,.4),(2.7,1),(2.2,6),(2.5,11),(2.1,12.4),(2.4,14),(2.3,17),(1.2,18),(.9,19),(.01,19.4)],'M_B_CoverInk',x-7,y-4,z,32);s.l([(3.4,.4),(3.5,.8),(3.5,6.4),(3.2,6.8),(.01,6.9)],'M_B_CoverRed',x-10,y+6,z,36);s.finish()
def sills():                                               # the window-sill pieces of the old Decor mesh, unchanged
    src=open(D+'/b_build.py',encoding='utf-8').read().split('def decor():')[1].split('def paramount():')[0];i=src.index('    q=W(222,-352');g=dict(globals());exec('def decor():'+src[:i].replace("'SM_B_Decor'","'SM_B_Decor2'")+'    s.finish()\n',g);g['decor']()
# ------------------------------------------------------------------ lamps
def floorlamp():                                           # three turned heads on a pole; actor yaw -177
    s=H('SM_B_FloorLamp');m='M_B_Nickel2';th=math.radians(-177);L=lambda dx,dy:(dx*cos(th)+dy*sin(th),-dx*sin(th)+dy*cos(th))
    s.l([(7,0),(7.2,.2),(7.2,21.6),(7,21.9),(1.6,21.95),(1.55,22.4)],m,0,0,0,72);s.r([(0,0,21,1.2),(0,0,170,1.2)],m,24);s.l([(1.2,0),(1.1,.25),(.01,.3)],m,0,0,170,24)
    for (dx,dy),z,tilt,(tx,ty) in(((-7,-16.5),151,4,(0,-1)),((15,8),134,34,(-.35,-.94)),((-9,15),112,26,(.43,.9))):
        hx,hy=L(dx,dy);n=math.hypot(hx,hy);u=(hx/n,hy/n);b_=L(tx,ty);k=math.hypot(*b_);a=math.radians(tilt);ax=Vector((-b_[0]/k*sin(a),-b_[1]/k*sin(a),cos(a)))   # axis points up
        s.cy((u[0]*.6,u[1]*.6,z),(u[0],u[1],0),[(1.55,0),(1.55,1.4),(.62,1.6),(.62,n-8.6),(.95,n-8.4),(.95,n-6.0)],m,20)
        c=Vector((hx,hy,z));o=c-ax*13;s.cy(o,ax,[(5.75,1.0),(5.95,0),(6.2,0),(6.2,22.8),(6.0,23.1),(5.7,23.1),(5.6,22.2),(1.4,22.),(1.3,23.4),(.01,23.5)],m,64);s.cy(o,ax,[(5.75,.8),(5.75,14),(.01,14.2)],'M_B_CoverWhite',48)
        s.cy(o+ax*5,ax,[(.01,0),(2.2,.6),(3,2.6),(2.4,5),(1.3,7.5),(1.3,9)],'L_CanLens',28)
        q=ax.orthogonal().normalized();w=ax.cross(q)
        for i in range(28):e=q*cos(2*pi*i/28)+w*sin(2*pi*i/28);s.cy(o+ax*1.6+e*6.17,e,[(.17,0),(.17,.06),(.01,.06)],'M_B_CoverWhite',6)
        print('LAMP',[round(v,1) for v in o],[round(v,1) for v in c])
    s.finish()
def stick():                                               # slim office light: pole with two offset light bars; actor yaw 105
    s=H('SM_B_StickLamp');m='M_B_ShelfWhite';th=math.radians(105);L=lambda dx,dy:(dx*cos(th)+dy*sin(th),-dx*sin(th)+dy*cos(th))
    s.l([(11.8,0),(12,.25),(12,.9),(11.7,1.15),(1.3,1.3)],m,0,0,0,72);s.r([(0,0,1,.8),(0,0,157,.8)],m,20)
    for (dx,dy),z0,z1 in(((-2.9,-.7),64,102),((.7,-2.9),110,148)):
        x,y=L(dx,dy);s.r([(x,y,z0,1.25),(x,y,z0+.3,1.4),(x,y,z1-.3,1.4),(x,y,z1,1.25)],m,24);e=Vector((x,y,0)).normalized();s.r([(x+e.x*.42,y+e.y*.42,z0+1.2,1.05),(x+e.x*.42,y+e.y*.42,z1-1.2,1.05)],'L_CanLens',20)
        for z in(z0+5,z1-5):s.r([(0,0,z,.4),(x,y,z,.4)],m,10)
    s.finish()
# ------------------------------------------------------------------ seating
def stool():
    s=H('SM_B_Stool');m='M_B_WarmWood';N=96                                             # carved seat: long axis X, dip at the front (+Y), raised ends
    def ring(t):
        a=2*pi*t;c,q=cos(a),sin(a);x=22*math.copysign(abs(c)**.86,c);y=15.5*math.copysign(abs(q)**.9,q);return x,y-(3.4*max(0,1-(x/14)**2)**2 if q>0 else 0)
    def top(x,y):r=x/22;return 66.6+4.6*abs(r)**2.1+2.0*max(0,-y/15)**2-1.3*max(0,1-(x/16)**2-((y+1)/11)**2)
    R_=[]
    for k,dz in((.62,-3.3),(.86,-3.0),(.955,-2.2),(.992,-1.35),(1.,-.8),(.992,-.35),(.965,-.08),(.92,0),(.8,0),(.6,0),(.4,0),(.2,0),(.02,0)):R_.append([((ring(i/N)[0]*k)*K,-(ring(i/N)[1]*k)*K,(top(ring(i/N)[0]*k,ring(i/N)[1]*k)+dz)*K) for i in range(N)])
    s.rings(R_,m);st='M_B_Steel';P=[]
    for sx in(-1,1):
        for sy in(-1,1):p=[(sx*4,sy*6.5,64.2),(sx*12.5,sy*8.8,64.6),(sx*18.2,sy*17.2,.5)];s.tube(p,.75,st,3.2,14);P.append(p)
        s.r([(sx*12.5,-8.6,64.4,.7),(sx*12.5,8.6,64.4,.7)],st,10)
    zz=24.;f=lambda sx,sy:(sx*(12.5+(64.6-zz)/64.1*5.7),sy*(8.8+(64.6-zz)/64.1*8.4));a,c=f(1,1);rr=math.hypot(a,c);s.r([(rr*cos(2*pi*i/64),rr*sin(2*pi*i/64),zz,.62) for i in range(65)],st,10)
    for sx in(-1,1):
        for sy in(-1,1):s.l([(.95,0),(.95,.8)],'S_U02_BlackPlastic',sx*18.2,sy*17.2,0,14)
    s.finish()
def dchair():                                              # same frame as before; smooth curved back rail and rounder joints
    src=open(D+'/b_build.py',encoding='utf-8').read().split('def chair():')[1].split('def table():')[0];i=src.index('    R=[];n=72');g=dict(globals());exec('def chair():'+src[:i].replace("'SM_B_DiningChair'","'SM_B_DiningChair2'").replace("crown=.35,seg=36","crown=.45,seg=44")+'    band(s);s.finish()\n',g);g['chair']()
def band(s):
    R_=[];n=150;M_=26
    for i in range(n+1):
        t=-cos(pi*i/n);a=math.radians(88*t);e=(1-abs(t))*88*pi/180*10.3;H_=2.45;h=H_*math.sqrt(max(1e-4,1-(1-min(1,e/H_))**2));q=min(1,e/.45);th=.44*math.sqrt(max(1e-4,1-(1-q)**2));r=[]
        for k in range(M_):
            c,z=cos(2*pi*k/M_),sin(2*pi*k/M_);c=math.copysign(abs(c)**.6,c);z=math.copysign(abs(z)**.35,z);rad=10.35+th*c+.2*h*z;r.append((rad*sin(a),-.2+rad*cos(a)*.98,25.6+h*z))
        R_.append(r)
    s.rings(R_,'Frame')
def field2():
    s=H('SM_B_Field2')
    s.tub('Shell',[(0,14.2,36.6),(6.5,14.1,36.5),(10.4,13.6,35.4),(12.0,12.7,31.6),(12.9,11.2,27.4),(14.3,8,24.6),(15.9,2.6,23.0),(16.5,-3.6,21.6),(16.0,-9.6,19.6),(13.8,-14,16.4)],10.6,.55,.05,.13,2.0,yc=-1,nt=18)
    s.cushion(29,27,4.5,'Shell',(0,-1.5,12.6),(3,0,0),n=4)
    s.cushion(27.5,27,7.4,'Cushion',(0,-3.9,16.8),(4,0,0),n=3.4,crown=1.35,wr=.75,seg=84)
    s.cushion(21,23.4,5.6,'Cushion',(0,8.9,26.9),(75,0,0),n=5.4,crown=.7,wr=.2,seg=60,seed=2,taper=.05)
    s.cushion(17,8.8,5,'Cushion',(0,3.6,22.6),(64,0,0),n=3.8,crown=.8,wr=.5,seg=48,seed=4)
    P=Matrix.Identity(4)
    def pipe(w,d,loc,rot,n,z,inset=.985,taper=0):                                        # sewn edge
        xf=Matrix.Translation(loc)@Euler([math.radians(q) for q in rot]).to_matrix().to_4x4();q=sq(w/2*inset,d/2*inset,n);p=[xf@Vector((q(i/90)[0]*(1-taper*q(i/90)[1]/(d/2)),q(i/90)[1],z)) for i in range(91)];s.rod([(*v,.1) for v in p],'Cushion',6)
    pipe(21,23.4,(0,8.9,26.9),(75,0,0),5.4,1.9,.985,.05);pipe(27.5,27,(0,-3.9,16.8),(4,0,0),3.4,.2,1.003)
    for x in(-1,1):
        s.rod([(x*14.6,-13.4,0,.42),(x*13.5,-11.7,11.6,.62)],'Steel',18);s.rod([(x*12.9,13.4,0,.42),(x*11.8,11,11.4,.62)],'Steel',18);s.box(x*13-.5,-11.8,9.7,x*13+.5,11.2,11.2,'Steel',.12)
        s.rod([(x*13.65,-12.2,7.6,.45),(x*13.3,-10.6,10.2,.45)],'Steel',12)
    s.box(-13.2,-12.1,9.7,13.2,-11.1,11.2,'Steel',.12);s.box(-12,10.2,9.7,12,11.2,11.2,'Steel',.12);s.finish()
def swivel3():
    s=H('SM_B_Swivel3');T=2.54;P=[(0,-13.0,29.2),(6.4,-12.4,29.3),(12.2,-9,29.7),(15.2,-3.4,30.1),(16.1,2.6,29.7),(15.4,8,27),(13.6,12,22.4),(11.6,13.8,18.4)]
    s.tub2('M_B_Boucle',[(x,-y,z) for x,y,z in P],12.0,.40,.10,.03,2.3,yc=-1,nt=24)
    s.cushion(26,24,6.2,'M_B_Boucle',(0,-1.6,15.4),(3,0,0),n=3.,crown=.9,seg=44);s.lathe([(4.4,12.4),(4.0,11.7),(1.2,11.2),(1.1,1.4)][::-1],'M_B_Steel',28)
    for k in range(4):
        a=pi/4+k*pi/2;c,q=cos(a),sin(a);n=(-q,c);v=[]
        for r_,z0,z1,w in((.4,1.5,2.75,.72),(14.2,.35,1.2,.55)):v+=[(c*r_+n[0]*w*i,q*r_+n[1]*w*i,z) for z in(z0,z1) for i in(-1,1)]
        s.raw(v,[(0,1,3,2),(5,4,6,7),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],'M_B_Steel',False,[('BEVEL',dict(width=.12*I,segments=3))]);s.lathe([(.5,0),(.5,.4)],'M_B_Steel',14,c*13.6,q*13.6)
    s.pi(44,30,13,'M_B_PillowDark',3,-15,59,-26,3,0,seed=6);s.finish()
def roll(s,P,r,m,n=12):s.r([(*p,r) for p in P],m,n)
def wing2():
    s=H('SM_B_WingChair2');m='M_B_HeatherGrey';TH=3.4
    s.tb(m,[(0,-27,52),(14,-26.5,52),(25,-22,52.5),(33,-9,53.5),(37.5,8,52.5),(36.5,24,48),(29.5,37,41)],26.5,.60,.05,.12,3.8,yc=3)
    s.cu(67,65,12,m,0,7,38.5,-3,n=3.4,crown=1.2*K,seg=52)
    def back(u,v):                                         # tall folded back: narrow at the seat, wide near the top, crisp fold lines
        x=2*u-1;ax=abs(x);w=24.5+17.5*min(1,v/.86)**.95;top=max(0,(v-.86)/.14);w-=6.5*(1-math.sqrt(max(0,1-top*top)))
        f=max(0,(ax-.44)/.56);f=math.sqrt(f*f+.0025)-.05 if f>0 else 0;fw=14*f*(.35+.65*min(1,v*1.7));return x*w*(1-.1*f),-21-14.5*v+fw,41+66*v-3.2*f*f*min(1,v*1.4)-2.2*top*top*ax**3
    s.surf(back,96,64,m,TH,True)
    E=[back(0,j/64) for j in range(65)]+[back(i/96,1) for i in range(1,97)]+[back(1,1-j/64) for j in range(1,65)];roll(s,E,TH/2*.985,m,14)
    for x in(-1,1):
        s.r([(x*31,-30,0,1.35),(x*25,-21,31,2.0)],'M_B_Oak',22);s.r([(x*28,29,0,1.35),(x*22.5,20,32,2.0)],'M_B_Oak',22);s.b(x*24-1.5,x*24+1.5,-20,22,28,31,'M_B_Oak',.4)
    s.b(-24,24,19.6,22.6,28,31,'M_B_Oak',.4)
    f=onpillow(s,48,29,13,'M_B_Ivory',(2,-7,57),(-24,4,0),3)
    for i in range(24):u=-.95+1.9*i/23;s.rod([(*f(u,-.93+1.86*k/16,-1,.02),.17) for k in range(17)],'M_B_Ivory',8)      # corduroy ribs
    s.finish()
def spl(P,t):
    n=len(P)-1;q=min(max(t,0),1)*n;i=min(n-1,int(q));f=q-i;g=lambda k:P[max(0,min(n,k))]
    return [.5*(2*g(i)[c]+(g(i+1)[c]-g(i-1)[c])*f+(2*g(i-1)[c]-5*g(i)[c]+4*g(i+1)[c]-g(i+2)[c])*f*f+(3*g(i)[c]-g(i-1)[c]-3*g(i+1)[c]+g(i+2)[c])*f**3) for c in range(len(P[0]))]
def task2():
    s=H('SM_B_TaskChair2');W_='M_B_ChairGrey';ms='M_B_Mesh'
    # y, z, half width, edge forward, edge up  (seat front -> back top)
    P=[(26,41.6,21,0,0),(23.6,45.4,23.4,0,-.6),(14,46.4,25.4,0,.2),(2,45.2,25.6,0,2.0),(-10,45.2,24.6,1.0,4.2),(-19,48.8,21.8,4.2,4.6),(-23.4,57,18.6,6.2,2.2),(-24.4,67,19.2,6.4,.4),(-26,78,22.6,6.4,.2),(-29.4,89,23.8,6.0,.8),(-34,98.5,21.4,4.4,2.6)]
    def sh(u,v):x=2*u-1;y,z,w,f,h=spl(P,v);e=abs(x)**2.3;return x*w,y+f*e,z+h*e+(1.6*math.cos(x*pi)*max(0,(v-.9)/.1) if v>.9 else 0)
    s.surf(sh,48,110,ms,.32)
    E=[sh(0,j/110) for j in range(111)]+[sh(i/48,1) for i in range(1,49)]+[sh(1,1-j/110) for j in range(1,111)]+[sh(1-i/48,0) for i in range(1,48)];s.r([(*p,.62) for p in E+E[:1]],W_,12)
    def rib(u,a,b_,off,w,t=1.):                              # flat strap that follows the sheet from behind
        L=[]
        for j in range(25):
            v=a+(b_-a)*j/24;uu=u(v) if callable(u) else u;p=Vector(sh(uu,v));q=(Vector(sh(uu,min(1,v+.01)))-Vector(sh(uu,max(0,v-.01)))).normalized();n=Vector((0,q.z,-q.y));n=n if (n.y<0 if v>.5 else n.z<0) else -n;c=p+n*off
            L.append([tuple(((c+Vector((sx*w,0,0))+n*sy*t)*K)[i]*(-1 if i==1 else 1) for i in range(3)) for sx,sy in((-1,-.6),(-.7,-1),(.7,-1),(1,-.6),(1,.6),(.7,1),(-.7,1),(-1,.6))])
        s.rings(L,W_)
    for g in(-1,1):rib(lambda v,g=g:.5+g*(.10+.16*max(0,(v-.52)/.4)),.40,.93,1.5,1.7,.6);rib(lambda v,g=g:.5+g*(.16+.12*max(0,(.4-v)/.4)),.10,.42,1.7,2.0,.7)
    for v,a in((.93,.27),(.80,.20)):s.r([(*(Vector(sh(.5+q*a/6,v))+Vector((0,-1.7,0))),.95) for q in range(-6,7)],W_,12)
    s.tube([(0,-26.6,63),(0,-26.8,48),(0,-17,40),(0,-6,38.6)],1.9,W_,6,18)
    for g in(-1,1):s.poly([(g*4,-9),(g*4,10),(g*16,14),(g*21,8),(g*20,2),(g*10,-4)],39.6,41.4,W_,.3);s.r([(g*17,9,40.5,1.6),(g*19,9,44.5,1.3)],W_,14);s.cy((g*12,15.2-3.6,40.6),(0,1,0),[(.9,0),(.9,.4),(.01,.5)],'S_U02_Chrome',16)
    s.b(-9,9,-11,12,35.6,41,W_,1.6);s.b(-5,5,11,15,36.6,39.4,W_,.9)
    s.r([(0,0,13,2.5),(0,0,24,2.5)],'M_B_CoverInk',28);s.r([(0,0,23.5,1.7),(0,0,36,1.7)],'M_B_CoverInk',24);s.l([(4.2,6.4),(5,7),(5.1,12),(4.4,13.6),(2.6,14.2)],W_,0,0,0,40)
    for k in range(5):
        a=math.radians(90+72*k);c,d=cos(a),sin(a);n=(-d,c);L=[]
        for t in range(13):
            f=t/12;r=2.5+29.5*f;w=2.7-1.0*f;zt=13.2-3.6*f-.8*f*f;zb=zt-(4.8-2.3*f);L.append([((c*r+n[0]*w*i)*K,-(d*r+n[1]*w*i)*K,z*K) for i,z in((-.75,zb),(.75,zb),(1,zb+.6),(.8,zt-.5),(.55,zt),(-.55,zt),(-.8,zt-.5),(-1,zb+.6))])
        s.rings(L,W_);x,y=31.6*c,31.6*d;s.r([(x,y,9.2,1.5),(x,y,6.2,1.2)],W_,16);s.r([(x,y,7,.8),(x,y,4,.8)],'M_B_CoverInk',12)
        q=math.radians(35+72*k*1.7);e=(cos(q),sin(q));cx,cy_=x-e[1]*1.6,y+e[0]*1.6
        for g in(-1,1):s.cy((cx+e[0]*.45*g,cy_+e[1]*.45*g,2.95),(e[0]*g,e[1]*g,0),[(2.9,0),(2.95,.3),(2.95,1.6),(2.6,2.1),(1.2,2.1),(1.1,1.8),(.01,1.8)],'M_B_CoverInk',36)
        s.b(-1.2,1.2,-3.,2.4,3.6,6.4,'M_B_CoverInk',.9,math.degrees(q)-90+90,(cx,cy_,0))
    s.finish()
def offshelf2():                                           # shelf as before, with a real flat cushion and its line pattern
    src=open(D+'/g_furn.py',encoding='utf-8').read().split('def offshelf():')[1].split('def mushroom():')[0].replace("'SM_B_OffShelf'","'SM_B_OffShelf2'");i=src.index("    z=Z[0]+2.4;s.cu(84");g=dict(globals());g['F']=H;exec('def offshelf():'+src[:i]+'    linecushion(s);s.finish()\n',g);g['offshelf']()
def linecushion(s):
    s.mx=False;f=onpillow(s,90,46,19,'M_B_Ivory',(0,0,14.2),(-84,0,0),2)
    L=[((-.93,-.9),(.93,.85))]                             # one long diagonal with branches on both sides
    for k in range(-7,8):
        c=k/7.5
        for g in(-1,1):a=Vector((c*.93+.0,c*.9));e=a+Vector((g*.10-.16*g*0+.0,-g*.0))+Vector((.55*(1 if g>0 else -.35),-.9*g if g>0 else .8));L.append((tuple(a),(max(-.95,min(.95,e.x)),max(-.92,min(.92,e.y)))))
    for a,e in L:s.rod([(*f(a[0]+(e[0]-a[0])*q/14,a[1]+(e[1]-a[1])*q/14,-1,.02),.13) for q in range(15)],'M_B_CoverInk',6)
def bedchair2():                                            # tall one-piece shell, one seam across the back, thick seat
    s=H('SM_B_BedChair2');m='M_B_Tweed'
    s.tb(m,[(0,-33.5,99),(12,-33.2,98.4),(19.5,-32,95),(23.4,-29.5,86),(26.4,-25,72),(30.6,-14,60),(34.6,2,54.5),(35,17,50.5),(31,30,42.5)],27,.55,.05,.17,4.4,yc=2)
    s.cu(61,62,13.5,m,0,3.5,37.5,-3,n=3.6,crown=1.7*K,seg=56)
    from mathutils.bvhtree import BVHTree                   # back pad: one skin laid onto the inside of the shell, one sewn seam
    o=max((q for q in b.data.objects if q.type=='MESH'),key=lambda q:q.dimensions.z);T=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    def lerp(z,q):
        for (z0,w0),(z1,w1) in zip(q,q[1:]):
            if z<=z1:return w0+(w1-w0)*(z-z0)/(z1-z0)
        return q[-1][1]
    HW=[(43,28.5),(60,25.6),(72,22.8),(86,20.6),(97,17.2)]
    def pad(u,v):
        z=43+54*v;uu=2*u-1;x=uu*lerp(z,HW)*(1-.35*max(0,(v-.86)/.14)**2.4)
        for k in range(12):                                 # step inwards if the ray passes over the rim
            h=T.ray_cast(Vector((x*.01,-.12,z*.01)),Vector((0,1,0)))
            if h[0]:break
            x*=.96
        y=-h[0].y*100 if h[0] else -30
        e=min(1,(1-abs(uu))/.16)*min(1,(1-v)/.09);e=max(0,1-(1-e)**2)**.5;sm=math.exp(-((z-70)/.75)**2)
        return x,y-.5+e*(3.0+1.1*cos(uu*1.4)*(z<70)+.5*(z>=70))*(1-.55*sm),z
    s.surf(pad,72,150,m,.2)
    P=[((x*33,30,0),(x*30,25,33)) for x in(-1,1)]+[((x*30,-31,0),(x*26,-22,33)) for x in(-1,1)];legs(s,'M_B_Steel',P)
    for x in(-1,1):s.r([(x*30,25,32.5,.95),(x*27,-22,32.5,.95)],'M_B_Steel',12)
    s.r([(-30,25,32.5,.95),(30,25,32.5,.95)],'M_B_Steel',12);s.r([(-26,-22,32.5,.95),(26,-22,32.5,.95)],'M_B_Steel',12);s.finish()
def gsrc(a,z,**r):                                         # reuse a g_furn part with small text changes
    t=open(D+'/g_furn.py',encoding='utf-8').read().split(a)[1].split(z)[0]
    return t
def bedlamp2():
    t=gsrc('def bedlamp(pole,head):','def books(').replace("'SM_B_BedLamp'","'SM_B_BedLamp2'").replace("s=F(","s=H(").replace("m='M_B_Nickel'","m='M_B_Nickel2'")
    t=t.replace("pr=[(6.6,118.5),(7.4,117.8),(12.2,98.2),(11.9,98.2),(7,117.2),(.01,117.4)]","pr=[(4.2,118.6),(4.8,118),(8.4,101.6),(8.15,101.6),(4.5,117.4),(.01,117.6)]").replace("[(3,104),(3.2,107),(2.4,111),(1.6,115)]","[(2.6,105),(2.8,108),(2.1,112),(1.5,115)]")
    g=dict(globals());exec('def bl(pole,head):'+t,g);c=lambda loc,yaw,p:(lambda a,dx,dy:(dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a)))(math.radians(yaw),p[0]-loc[0],p[1]-loc[1]);g['bl'](c((109,-927),109,(102,-953)),c((109,-927),109,(103,-930)))
def softpillow(s,w,h,t,m,loc,rot,seed):                    # linen pillow: full middle, thin seams, creases that run to the corners
    xf=Matrix.Translation((loc[0]*K,-loc[1]*K,loc[2]*K))@Euler([math.radians(q) for q in(rot[0],rot[1],-rot[2])]).to_matrix().to_4x4();nu,nv=84,58;v=[];f=[]
    for sg in(-1,1):
        o=len(v)
        for i in range(nu+1):
            for j in range(nv+1):
                u,y=[sin((2*q/n-1)*pi/2) for q,n in((i,nu),(j,nv))];g=max(0,(1-u*u)*(1-y*y));X=w/2*u*(1-.05*(1-y*y)*u*u);Z=h/2*y*(1-.05*(1-u*u)*y*y)-.03*h*g*(1+u*.4)
                a=math.atan2(y*h,u*w);rr=math.hypot(u*w,y*h)/w;cr=(.9*sin(11*a+seed+5*_n.noise_vector(Vector((u*2,y*2,seed)))[0])*max(0,min(1,(rr-.30)*4))**2+wrinkle(X+seed*40,Z,.045,1.5,seed))*min(1,g*6)*min(1,3*g+.35)
                Y=sg*(t/2*g**.52+.35)+sg*cr*.55+1.0*sin(3*u+seed)*(1-g);v.append((X*K,Y*K,Z*K))
        for i in range(nu):
            for j in range(nv):a=o+i*(nv+1)+j;q=(a,a+nv+1,a+nv+2,a+1);f.append(q if sg<0 else q[::-1])
    L=nu*(nv+1);o=(nu+1)*(nv+1)
    for i in range(nu):
        for j in(0,nv):a,c=i*(nv+1)+j,(i+1)*(nv+1)+j;f.append((a,a+o,c+o,c) if j==0 else (a,c,c+o,a+o))
    for j in range(nv):
        for i in(0,nu):a,c=i*(nv+1)+j,i*(nv+1)+j+1;f.append((a,c,c+o,a+o) if i==0 else (a,a+o,c+o,c))
    s.raw(v,f,m,True,(),xf)
DUVET='''    def duvet(u,v):                                        # rounded, puffy corners at the foot
        S=a-r+r*pi/2+17;arc=r*pi/2;L0,L1,R=-52,102,26;X=(2*u-1)*S;Y=L0+(L1-r+arc+17-L0)*v;sg=1 if X>=0 else -1;dx=max(0,abs(X)-(a-R));dy=max(0,Y-(L1-R));d=math.hypot(dx,dy);lim=R-r;side=0
        q=min(d,S-(a-R))
        if q<=lim:rad,h=q,0
        elif q<=lim+arc:t=(q-lim)/r;rad,h=lim+r*sin(t),-r*(1-cos(t))
        else:rad,h=R,-r-(q-lim-arc);side=min(1,(q-lim-arc)/5)
        ex,ey=(dx/d,dy/d) if d else (0,0);x=min(abs(X),a-R)*sg+sg*ex*rad;y=min(Y,L1-R)+ey*rad
        g=max(0,1-(d/(R+6))**4);fold=wrinkle(X,Y,.016,4.4,2)+wrinkle(X+30,Y*.6,.04,1.3,5);n=_n.noise_vector(Vector((x*.045,y*.045,2)))
        out=(2.6*n[0]+1.6*sin(.16*(x+y)+2*n[1])+.35*fold)*side+1.2*(1-g)*(1-side);z=zt+h+5.6*g*min(1,.35+6*v)+fold*(1-.6*side)
        return x+sg*ex*out,y+ey*out,max(z,19.8+1.0*sin(.2*X+.17*Y))
'''
def bed2():
    t=gsrc('def bed():','def bedrug():');i=t.index('    for x,y,z,rx,rz,sd in(');t=t[:i]+"""    softpillow(s,68,44,17,'M_B_Sheet',(-39,-84,55.5),(-70,2,5),1);softpillow(s,68,44,16,'M_B_Sheet',(39,-82,54.5),(-75,-2,-6),2.4)
    s.finish()
"""
    t=t.replace("'SM_B_Bed'","'SM_B_Bed2'").replace('s=F(','s=H(').replace('wrinkle(X,Y,.016,3.4,2)','(wrinkle(X,Y,.016,4.2,2)+wrinkle(X+30,Y*.6,.04,1.2,5))').replace('s.surf(duvet,150,130','s.surf(duvet,190,170').replace('wrinkle(X,Y,.035,1.5,7)','(wrinkle(X,Y*1.6,.03,1.7,7)+wrinkle(X*.7+Y,Y*1.5,.07,.55,3))').replace('s.surf(sheet,150,44','s.surf(sheet,190,54').replace('Y=-66+30*v+4*sin(2.4*X/S+.5)*v','Y=-66+31*v+(4*sin(2.4*X/S+.5)+1.6*sin(9*X/S)+1.2*sin(23*X/S+1))*v')
    i,j=t.index('    def duvet(u,v):'),t.index('    s.surf(duvet');t=t[:i]+DUVET+t[j:];t=t.replace('s.surf(duvet,190,170','s.surf(duvet,150,150')
    g=dict(globals());exec('def bed():'+t,g);g['bed']()
def curtains2():                                           # soft uneven folds, puddled at the ledge
    s=H('SM_B_Curtains2')
    def panel(t0,t1,b0,b1,m,sd,folds=3.4,x0=9.5,amp=3.6):
        nu,nz=84,46;v=[];f=[]
        for j in range(nz+1):
            q=j/nz;z=246.5-(246.5-56.7)*q;w=q**1.7;a0,a1=t0+(b0-t0)*w,t1+(b1-t1)*w;pd=max(0,(q-.95)/.05)
            for i in range(nu+1):
                u=i/nu;N_=_n.noise_vector(Vector((u*2.2,q*.7,sd*3)));N2=_n.noise_vector(Vector((u*6,q*1.1,sd*5+2)))
                th=2*pi*folds*(u+.10*N_[0])+sd+.5*q*N_[1];r=math.sin(th);r=math.copysign(abs(r)**.8,r);am=amp*(.55+.55*q)*(.75+.7*abs(N_[2]))
                x=x0+am*r+1.1*N2[0]*(.4+q)+pd*pd*(3.4*N2[1]+2.2);y=a0+(a1-a0)*(u+.03*sin(2*th))+.7*N2[2];v.append((x*K,-(y+pd*1.6*N2[0])*K,(z+pd*(.9+1.0*N2[2]))*K))
                if i and j:c=j*(nu+1)+i;f.append((c-nu-2,c-nu-1,c,c-1))
        s.raw(v,f,m,True,[('SOLIDIFY',dict(thickness=.14*.01))])
    C_='M_B_Curtain';panel(-618,-640,-616,-653,C_,.3);panel(-640,-648.5,-640,-650,'M_B_CurtainLining',1.1,1.5,7.5,1.4)
    panel(-737,-759,-739,-775,C_,2.0);panel(-820,-838.5,-798,-841,C_,.9,2.8);panel(-917,-938,-918,-957,C_,3.1);s.finish()
def mirror2():                                             # round office mirror with a thin black rim
    s=H('SM_B_OffMirror');c=152.4;R0=45.7;s.rings([[((R0-.6)*cos(2*pi*i/128)*K,-y*K,(c+(R0-.6)*sin(2*pi*i/128))*K) for i in range(128)] for y in(-1.2,1.)],'F_Mirror',smooth=False);s.cy((0,-1.3,c),(0,1,0),[(R0-.7,0),(R0,0),(R0,2.9),(R0-.75,2.9),(R0-.75,2.0)],'M_B_BlackSteel',128);s.finish()
def kitdecor2():                                           # shelf pieces, raised with the cabinets
    src=open(D+'/g_furn.py',encoding='utf-8').read().split('def kitdecor():')[1].split('def closet():')[0].replace('SM_B_KitDecor','SM_B_KitDecor2').replace('z=148.8','z=157.8').replace('z=197.3','z=209.3');g=dict(globals());exec('def kitdecor():'+src,g);g['kitdecor']()
ALL=dict(kitcab=kitcab,range=rng,hood=hood,fridge=fridge,micro=micro,faucet=faucet,counter=counter,sills=sills,kitdecor2=kitdecor2,offshelf2=offshelf2,bedchair2=bedchair2,bedlamp2=bedlamp2,bed2=bed2,curtains2=curtains2,mirror2=mirror2,floorlamp=floorlamp,stick=stick,stool=stool,dchair=dchair,field2=field2,swivel3=swivel3,wing2=wing2,task2=task2)
if os.path.basename(_h[_h.index('-P')+1])=='h_models.py':
    import traceback
    for n in(_h[_h.index('--')+1:] if '--' in _h else ALL):
        try:ALL[n]()
        except Exception:print('BUILT FAIL',n,traceback.format_exc()[-700:].replace('\n',' | '))
