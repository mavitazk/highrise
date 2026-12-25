"""Blu Dot Field Lounge Chair, from the maker's drawing and 27 pictures (cams.py, spin.py, fit.py give shell.npy and views.json).
blender -b --factory-startup -P field_chair.py [-- render folder]  -> fbx/SM_B_Field5.fbx. Inches in the drawing's axes: x right, y back from the front edge, z up; the model's origin is the middle of the footprint, front = -Y."""
import bpy,bmesh,json,math,os,sys
import numpy as np
from mathutils import noise
from mathutils.bvhtree import BVHTree
D=os.path.dirname(os.path.abspath(__file__));ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];I=.0254;OY=19.2;NAME='SM_B_Field5';sys.path.insert(0,D)
from edge_ev import patch,RIM
bpy.ops.wm.read_factory_settings(use_empty=True)
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
V=[];F=[];MI=[];UVL=[];MATS=['Shell','Cushion','Steel','S_U02_BlackPlastic']
def add(P,Fs,m,uv=None):                                    # points, faces, material; uv(face number, corner) in metres, else by the side a face looks to
    P=np.asarray(P,float);o=len(V);V.extend(P)
    for k,f in enumerate(Fs):
        F.append([o+i for i in f]);MI.append(MATS.index(m));q=P[list(f)]
        if uv is not None:UVL.append([uv(k,j) for j in range(len(f))])
        else:
            n=np.cross(q[1]-q[0],q[2]-q[0]) if len(f)<5 else sum(np.cross(q[i],q[(i+1)%len(q)]) for i in range(len(q)));a=[c for c in range(3) if c!=int(np.argmax(np.abs(n)))];UVL.append([tuple(p[a]*I) for p in q])
def grid(P,m,loopu=False,flip=False,uv=None):                # P[j][i]; uv(j,i,cell j,cell i)
    nj,ni=P.shape[:2];Fs=[];C=[]
    for j in range(nj-1):
        for i in range(ni if loopu else ni-1):
            c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)];c=c[::-1] if flip else c;Fs.append([a*ni+b%ni for a,b in c]);C.append((j,i,c))
    add(P.reshape(-1,3),Fs,m,None if uv is None else lambda k,t:uv(*C[k][2][t],C[k][0],C[k][1]))
def vnormals(P,loopu):
    a=(np.roll(P,-1,1)-np.roll(P,1,1)) if loopu else np.gradient(P,axis=1);b=np.gradient(P,axis=0);return nz(np.cross(a,b))
# ------------------------------------------------------------------ shell
def bw(t,m,per):
    t=np.asarray(t,float);i=np.floor(t).astype(int);f=t-i;w=[(1-f)**3/6,(3*f**3-6*f*f+4)/6,(-3*f**3+3*f*f+3*f+1)/6,f**3/6];B=np.zeros((len(t),m));r=np.arange(len(t))
    for a,k in zip(w,range(-1,3)):
        c=i+k
        if per:np.add.at(B,(r,c%m),a);continue
        ok=(c>=0)&(c<m);np.add.at(B,(r[ok],c[ok]),a[ok])
        lo=c<0;np.add.at(B,(r[lo],0*c[lo]),2*a[lo]);np.add.at(B,(r[lo],0*c[lo]+1),-a[lo]);hi=c>m-1;np.add.at(B,(r[hi],0*c[hi]+m-1),2*a[hi]);np.add.at(B,(r[hi],0*c[hi]+m-2),-a[hi])
    return B
H=np.load(D+'/shell.npy');NR,NU,_=H.shape;TH=1.45
def cam(nm,X):
    c=json.load(open(D+'/views.json'))[nm];az,el=c[0],c[1];f=np.array([-math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),-math.sin(el)]);r=np.array([math.cos(az),math.sin(az),0]);R=np.array([r,np.cross(f,r),f]);q=(X-np.array(c[4:7]))@R.T;z=q[...,2]+c[2];return .5+c[3]*q[...,0]/z,.5+c[3]*q[...,1]/z,R[2]
def ev(tv,tu,raw=False):                                              # tu per row or one list for all
    tu=np.asarray(tu);R=bw(tv,NR,False)@H.reshape(NR,-1);R=R.reshape(len(tv),NU,3)
    P=np.einsum('ui,vic->vuc',bw(tu,NU,True),R) if tu.ndim==1 else np.stack([bw(t,NU,True)@r for t,r in zip(tu,R)]);return P if raw else patch(tv,tu%NU,P)
def panel():                                                # the seam from the back's corner down to the frame: traced in two pictures, put on the surface
    tv=np.arange(4,8.61,.04);tu=np.arange(3,16,.03);best=[]
    for sg,nm,P,ox,oy,s,n in((-1,'EV_3',[(78,140),(90,230),(110,320),(150,440),(200,550),(270,670),(340,765),(430,830)],600,1200,1,2800),(-1,'EV_4',[(188,262),(195,350),(210,450),(240,610),(290,760),(350,880),(420,970),(500,1030)],800,780,1040/1950,1920)):
        X=ev(tv,NU-tu,True);N=vnormals(X,False);c=X.reshape(-1,3).mean(0);N*=np.sign(((X-np.array([0,17,16]))*N).sum(-1)).mean();x,y,f=cam(nm,X);vis=(N@f)<-.05
        for a,b in P:d=np.hypot(x-(ox+a*s)/n,y-(oy+b*s)/n)+(~vis)*9;j,i=np.unravel_index(d.argmin(),d.shape);best.append((tv[j],tu[i],d.min()*1920))
    best=[b for b in best if b[2]<4];b=np.array(best);print('panel seam',np.round(b[np.argsort(b[:,0])],2).tolist());c=np.polyfit(b[:,0]-4,b[:,1],2);return lambda v:np.polyval(c,np.clip(np.asarray(v)-4,0,b[:,0].max()-4))
IN=np.load(D+'/inner.npz')                                # the inside of the bucket, from inner.py
us=panel();U0=float(us(4.));UF=18.05                        # columns: the back seam and the front corner seam
def shell():
    base=np.r_[np.arange(0,NU,1/6)];k=np.array([-.17,-.11,-.065,-.03,0,.03,.065,.11,.17])
    S=np.r_[base,U0+k,NU-U0+k,UF+k,NU-UF+k];S=np.unique(np.round(S,4));S=S[np.r_[True,np.diff(S)>.012]]
    kv=np.array([-.36,-.24,-.15,-.08,-.035,0,.035,.08,.15,.24,.36]);tv=np.unique(np.round(np.r_[RIM,4+kv[6:],np.arange(4.45,5.4,.1),np.arange(5.5,8,.14),np.arange(8,10.01,.25)],4))
    TU=[]
    for v in tv:                                            # columns bend so that one of them runs along the panel seam
        d=float(us(v))-U0 if v>4 else 0.;s=np.where(S>NU/2,NU-S,S);g=np.where(s<U0,s/U0,np.maximum(0,1-(s-U0)/(UF-U0)));TU.append(np.where(S>NU/2,S-d*g,S+d*g))
    P=ev(tv,np.array(TU));N=vnormals(P,True);c=np.array([0,17,17.]);ro=np.searchsorted(tv,6);N*=np.sign(((P[ro]-c)*N[ro]).sum(-1).mean())
    s=np.where(S>NU/2,NU-S,S);sc=np.linalg.norm(np.roll(P,-1,1)-P,axis=-1)/np.maximum(np.diff(np.r_[S,S[0]+NU]),1e-6);sv=np.linalg.norm(np.gradient(P,axis=0),axis=-1)/np.gradient(tv)[:,None];qa,qb=nz(np.roll(P,-1,1)-np.roll(P,1,1)),nz(np.concatenate([P[1:]-P[:-1],P[-1:]-P[-2:-1]]));qs=np.sqrt(np.maximum(1-(qa*qb).sum(-1)**2,.01));sv=sv*qs;sc=sc*qs      # widths square to the seams, the grid leans
    gr=lambda d:np.exp(-(d/.055)**2)*.085-np.exp(-((np.abs(d)-.2)/.12)**2)*.018                          # sewn seam: a narrow valley between two soft swells, inches
    P0=P.copy();g=np.where(tv[:,None]>=1.2,gr((tv[:,None]-4)*sv),0);a=np.where(tv[:,None]>=4,gr((s-U0)*sc)*np.clip((8.6-tv[:,None])/.6,0,1),0);b=np.where((tv[:,None]<=4)&(tv[:,None]>.9),gr((s-UF)*sc)+gr((s-U0)*sc),0);P=P-N*np.maximum(np.maximum(g,a),b)[...,None]
    # inside: the sheet from inner.py, with its two seams per side and the crease across the seat
    Z=IN['Z'].copy();assert len(IN['S'])==len(S) and np.abs(IN['S']-S).max()<1e-3;n=len(S);Nz=vnormals(Z,True);Nz*=np.sign((Nz[len(Z)//2]*(c-Z[len(Z)//2])).sum(-1).mean());cz=np.linalg.norm(np.roll(Z,-1,1)-Z,axis=-1)/np.maximum(np.diff(np.r_[S,S[0]+NU]),1e-6);lz=np.r_[np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(Z,axis=0),axis=2),0)];off=(lz[-1]-lz)
    gz=np.maximum(gr((s-U0)*cz),gr((s-UF)*cz))*np.clip(off/1.5,0,1)*.6;Z=Z-Nz*gz[...,None];Z[...,2]-=.16*np.exp(-(off/.16)**2);Z[0]=P[0]
    G=np.concatenate([Z[:0:-1],P]);k0=len(Z)-1;global DECK;m_=len(Z);DECK=BVHTree.FromPolygons([tuple(p) for p in Z.reshape(-1,3)],[(a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b) for a in range(m_-1) for b in range(n)])
    # cloth follows the sewn pieces: rim strip, back, two sides, underside
    ct=P[:,0];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ct,axis=0),axis=1))];sr=int(np.searchsorted(tv,4-1e-6));rim=P[sr];al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rim,axis=0),axis=1))];Lt=al[-1]+np.linalg.norm(rim[0]-rim[-1]);n=len(S);UZ=IN['UV'];rl=np.concatenate([np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(P[:sr+1],axis=0),axis=2),0)])
    c0=P0[:,0];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c0,axis=0),axis=1))];prof=c0[sr:,1:];Lp=L[sr:];G0=np.concatenate([Z[:0:-1],P0])      # cloth is laid out before the seams are pressed in
    def along(p):d=np.linalg.norm(prof-p[1:],axis=1);i=int(d.argmin());j=min(max(i,1),len(prof)-2);e=prof[j+1]-prof[j-1];t=((p[1:]-prof[j-1])@e)/(e@e);return Lp[j-1]+t*(Lp[j+1]-Lp[j-1])
    AL={}
    def uv(j,i,cj,ci):
        q=G0[j,i%n];sc_=(S[ci]+(S[ci+1] if ci+1<n else NU))/2;h=min(sc_,NU-sc_)
        if cj<k0+sr:
            pn=0 if h<U0 else 2 if h>UF else 1 if sc_<NU/2 else 3;w=UZ[pn,k0+sr-j,i%n]                             # the roll belongs to the same piece as the inside below it
            return tuple(w*I)
        if h<U0+0 if tv[min(cj-k0,len(tv)-1)]<4 else h<(us(tv[cj-k0])*0+U0):
            if (j,i%n) not in AL:AL[j,i%n]=along(q)
            return(q[0]*I,AL[j,i%n]*I)
        if h>UF or cj-k0>np.searchsorted(tv,8.2):return(q[0]*I,q[1]*I)
        return((q[1]*math.copysign(1,q[0]))*I,(q[2]+.35*abs(q[0]))*I)
    f=G[k0+ro:k0+ro+2,0:2];nn=np.cross(f[0,1]-f[0,0],f[1,0]-f[0,0]);grid(G,'Shell',True,flip=(nn@(f[0,0]-c))<0,uv=uv)
    return P,tv,S
# ------------------------------------------------------------------ cushions
def ring(P,n):                                              # closed smooth outline through points, right half given, evenly spaced
    P=[tuple(p) for p in P];Q=np.array(P+[(-x,y) for x,y in P[::-1] if x>1e-6]);m=len(Q);o=[]
    for i in range(m):
        a,b,c,d=(Q[(i+k)%m] for k in(-1,0,1,2))
        for f in np.arange(0,1,1/40):o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    o=np.array(o);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([o,o[:1]]),axis=0),axis=1))];o=np.vstack([o,o[:1]]);t=np.linspace(0,L[-1],n+1)[:-1];return np.stack([np.interp(t,L,o[:,k]) for k in(0,1)],1),L[-1]
def cushion(out,base,top,bot,frame,n=240,nr=44,p=(3.,3.),q=(2.2,2.2),ctr=(0,0),pucker=.05,folds=None,seed=0,seam=.075,soft=1.,rest=False):
    """Sewn cover: outline in the cushion's own plane, base(x,y) height of the seam, padding above and below. Gathers run in from the seam."""
    O,per=ring(out,n);c=np.array(ctr);t=np.arange(1,nr+1)/nr;r=np.sin(t*np.pi/2)**.9;r[-1]=1;X=[]
    r=np.unique(np.r_[r,[1-f**2.1/4. for f in(.012,.024,.036,.05,.07,.1,.14,.2)]])
    ex,ey,ez,o=[np.array(a,float) for a in frame];sides=[]
    rad=np.linalg.norm(O-c,axis=1)
    for s,h,pp,qq in((1,top,p[0],q[0]),(-1,bot,p[1],q[1])):
        R=[]
        for rr in np.r_[1e-3,r]:
            row=[]
            for i,(x0,y0) in enumerate(O):
                f=max(0,1-rr**pp)**(1/qq);d=(1-rr)*rad[i];k=rr-seam*math.exp(-(h*f/.075)**2)/rad[i];x,y=c[0]+(x0-c[0])*k,c[1]+(y0-c[1])*k;a=i/n*per
                w=pucker*(noise.noise((a*.95,d*.10+seed,s*3.+seed))+.55*noise.noise((a*2.1,d*.2,seed+7.*s)))*math.exp(-d/1.9)*min(1,d/.25+.35)*2*rr*rr
                if folds and s>0:w+=folds(x,y)*min(1,d/1.5)
                w+=.10*soft*noise.noise((x*.16+seed,y*.16,s*5.))*min(1,d/2)
                z=base(x,y)+s*(h*f+w*min(1,f*2.2));row.append(o+ex*x+ey*y+ez*z)
            R.append(row)
        R=np.array(R);R[0]=R[0].mean(0);sides.append(R)
    A,B=sides;mid=(A[-1]+B[-1])/2;A[-1]=mid;B[-1]=mid
    if rest:                                                # the underside settles onto the shell, its own weight closes the gap; the seam follows a little
        gap=lambda q:(lambda h:np.nan if h[0] is None else q[2]-h[0][2])(DECK.ray_cast((q[0],q[1],45.),(0,0,-1)))
        gs=np.array([[gap(q) for q in r_] for r_ in B]);g0=np.nan_to_num(gs);d_=(1-np.linalg.norm(B[...,:2]-c,axis=2)/rad);w_=np.clip(d_*rad/1.4,0,1);w_=w_*w_*(3-2*w_);B[...,2]-=np.clip(g0+.04,0,1.5)*w_
        ga=np.array([gap(q) for q in A[-1]]);yy=O[:,1];fr_=yy<5;print('SEAT seam above the shell, front: %.2f to %.2f, all round: %.2f to %.2f; underside gap before %.2f, sunk %.2f'%(np.nanmin(ga[fr_]),np.nanmax(ga[fr_]),np.nanmin(ga),np.nanmax(ga),np.nanmax(gs),np.nanmin(gs)))
    G=np.concatenate([A,B[::-1][1:]]);dr=(O-c)/rad[:,None]                                                       # cloth: laid out from the middle, so it does not stretch down the sides
    La,Lb=[np.r_[np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(X_,axis=0),axis=2),0)] for X_ in(A,B)];LL=np.concatenate([La,Lb[::-1][1:]]);nA=len(A)
    def uvc(j,i,a,b):
        l=LL[j,i%n] if a>=nA-1 and j>nA-1 or a<nA-1 else Lb[-1,i%n];i%=n
        return tuple((l*dr[i]+c)*I+(.31 if a>=nA-1 else 0))
    f=np.cross(A[9,1]-A[9,0],A[10,0]-A[9,0]);grid(G,'Cushion',True,flip=(f@ez)<0,uv=uvc)
def fold(P,w,d):                                            # soft crease along a line
    P=np.array(P,float)
    def g(x,y):
        m=9.
        for a,b in zip(P,P[1:]):e=b-a;t=max(0,min(1,((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e)));m=min(m,math.hypot(x-a[0]-t*e[0],y-a[1]-t*e[1]))
        return -d*math.exp(-(m/w)**2)+.4*d*math.exp(-((m-1.8*w)/w)**2)
    return g
def cushions():
    zb=lambda y:15.45-.175*max(0,y-7)-.012*max(0,min(1,(y-4)/6))*0
    def seat(x,y):return zb(y)+.0009*x*x-.15*max(0,(5-y)/5)
    fs=[fold(P,.55,.05) for P in([(9.5,5),(6.5,9),(5.5,14)],[(-10,6),(-7,10)],[(2.5,4),(1.5,8)],[(-3.5,3.8),(-3,8)],[(11.5,10),(8,14)])]
    cushion([(0,1.6),(5,1.8),(9.2,2.7),(12.2,4.4),(14.0,7.2),(14.7,11),(14.3,15),(13.2,19),(11.4,22.5),(8,24.3),(3.5,24.8),(0,24.9)],seat,2.5,2.2,((1,0,0),(0,1,0),(0,0,1),(0,0,0)),n=300,p=(4.4,3.4),q=(2.2,2.0),ctr=(0,13),pucker=.10,folds=lambda x,y:sum(f(x,y) for f in fs),seed=1.7,rest=True)
    a=math.radians(65.6);cushion([(0,11.6),(4.5,11.45),(7.7,10.95),(9.5,9.5),(10.25,7.3),(10.9,3.5),(11.6,-1.5),(12.4,-7),(12.75,-10.6),(11.9,-12.1),(6,-12.4),(0,-12.4)],lambda x,y:.0085*x*x-.95,2.95,2.1,((1,0,0),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a)),(0,28.2,24.8)),n=300,p=(5.5,4.),q=(2.1,2.),pucker=.12,folds=lambda x,y:-.05*max(0,y-2),seed=4.2,soft=.7)
    a=math.radians(62.5);cushion([(0,4.9),(4,4.9),(7.4,5.0),(8.35,4.85),(8.6,4.0),(8.45,1.5),(8.4,-1.5),(8.55,-4.0),(8.3,-4.85),(7.4,-5.0),(4,-4.9),(0,-4.9)],lambda x,y:0.,2.15,1.5,((1,0,0),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a)),(0,21.25,19.1)),n=220,nr=36,p=(2.7,2.7),q=(1.9,1.9),pucker=.095,seed=9.1,soft=.8)
# ------------------------------------------------------------------ steel frame
LG=json.load(open(D+'/legs.json'))['legs'];FT=[LG[0:3],LG[3:6]];RT=[LG[6:9],LG[9:12]]
def axis(L,z):a,b=np.array(L[0],float),np.array(L[1],float);return a+(b-a)*((z-a[2])/(b[2]-a[2]))
def turned(p,q,prof,m,n=28):                                # prof: (radius, inches along p->q)
    p,q=np.array(p,float),np.array(q,float);d=nz(q-p);a=nz(np.cross(d,[0,1,0]));b=np.cross(d,a);t=np.arange(n)*2*np.pi/n;P=np.array([[p+d*h+r*(a*math.cos(k)+b*math.sin(k)) for k in t] for r,h in prof]);f=P[:2];nn=np.cross(P[1,1]-P[1,0],P[2,0]-P[1,0]);grid(P,m,True,flip=(nn@(P[1,0]-p-d*prof[1][1]))<0)
def fx(z,y):                                                # how far the side plate stands from the middle: it leans with the legs, and folds outwards above the line between the notches
    a,b=axis(FT,z),axis(RT,z);t=(y-a[1])/(b[1]-a[1]);zf=9.94-.236*(y-7.25);e=z-zf;s=.18;return a[0]+(b[0]-a[0])*t-.22+KF*(s*math.log1p(math.exp(min(40,e/s)))-s*math.log1p(math.exp(-6)) if e>-6*s else 0)
KF=.42
def plate(sg):
    B=lambda y:8.52-.2165*(y-4.3);T=lambda y:11.72-.2383*(y-9.4)
    PR=[((1.45,5.75),(2.35,10.95)),((1.72,6.45),(2.6,10.93)),((2.05,7.2),(2.9,10.83)),((2.55,7.9),(3.3,10.72)),((3.3,8.4),(3.8,10.6)),((4.3,8.52),(4.6,10.4)),((5.6,B(5.6)),(5.75,10.12)),((6.6,B(6.6)),(6.6,9.96)),((7.3,B(7.3)),(7.3,9.97)),((7.9,B(7.9)),(7.85,10.1)),((8.4,B(8.4)),(8.35,10.4)),((8.8,B(8.8)),(8.72,10.8)),((9.05,B(9.05)),(8.97,11.25)),((9.25,B(9.25)),(9.13,11.76)),((9.6,B(9.6)),(9.5,T(9.5)))]
    PR+=[((y,B(y)),(y,T(y))) for y in np.arange(10.5,18.2,1.)]+[((18.45,B(18.45)),(18.42,T(18.42))),((18.6,B(18.6)),(18.5,8.85)),((18.8,B(18.8)),(18.6,8.3)),((19.1,B(19.1)),(18.82,7.82)),((19.5,B(19.5)),(19.2,7.44)),((20.1,B(20.1)),(19.8,7.08)),((20.8,B(20.8)),(20.6,6.84))]+[((y,B(y)),(y,6.84-.2165*(y-20.6))) for y in(21.8,23.)]+[((24.2,B(24.2)),(24.2,6.06)),((24.9,3.98),(24.9,5.9)),((25.5,3.68),(25.45,5.78)),((26.05,3.18),(25.85,5.7)),((26.5,2.68),(26.1,5.64)),((26.95,2.1),(26.3,5.6)),((27.45,1.75),(26.45,5.56))]
    h=.09;W=[]
    for (y0,z0),(y1,z1) in PR:
        L=math.hypot(y1-y0,z1-z0);zf=9.94-.236*(y1-7.25);c=(zf-z0)/(z1-z0);fr=[0,.04/L*2,.35*min(1,c),.7*min(1,c),.88*min(1,c)] ;fr+=([c,c+(1-c)*.12,c+(1-c)*.3,c+(1-c)*.65] if c<.93 else [.91,.94,.96,.975])+[1-.04/L*2,1];W.append([(y0+(y1-y0)*f,z0+(z1-z0)*f) for f in fr])
    M=np.array([[(sg*fx(z,y),y,z) for y,z in r] for r in W]);N=vnormals(M,False);N*=np.sign(N[...,0].mean())*sg*np.sign(sg);nr=M.shape[1];e=np.full(nr,h);e[[0,-1]]=.055;O=M+N*e[None,:,None];Q=M-N*e[None,:,None];R=np.concatenate([O,Q[:,::-1]],1)
    f=np.cross(R[5,3]-R[5,2],R[6,2]-R[5,2]);grid(R,'Steel',True,flip=f@N[5,2]<0)
def slab(P,Q,d,t,m,bev=.05):                                # flat bar between P and Q: d = its height direction (vector), t = thickness
    P,Q,d=[np.array(a,float) for a in(P,Q,d)];x=nz(Q-P);n=nz(np.cross(x,d));h=np.linalg.norm(d)/2;u=nz(d);c=[(-h+bev,-t/2),(h-bev,-t/2),(h,-t/2+bev),(h,t/2-bev),(h-bev,t/2),(-h+bev,t/2),(-h,t/2-bev),(-h,-t/2+bev)];R=np.array([[e+u*a+n*b for a,b in c] for e in(P,Q)]);f=np.cross(R[0,1]-R[0,0],R[1,0]-R[0,0]);grid(R,m,True,flip=f@(R[0,0]-P)<0)
def frame():
    for sg in(-1,1):
        for L in(FT,RT):
            a,b=[np.array(p,float)*(sg,1,1) for p in L];ln=np.linalg.norm(b-a);r=.48
            turned(a,b,[(.004,.0)]+[(r*math.sin(t),.46-.46*math.cos(t)) for t in np.linspace(.2,1.571,8)]+[(r,.5),(r*.97,.53),(.004,.53)],'S_U02_BlackPlastic')
            turned(a,b,[(.004,.5),(r*.93,.5),(r,.56),(r,ln-.05),(r-.045,ln),(.004,ln)],'Steel')
        plate(sg)
    zx=lambda y,z:fx(z,y)-.05
    for (y,z),d in(((6.25,9.0),(0,.33,1.77)),((19.85,6.0),(0,-.58,1.72))):slab((-zx(y,z),y,z),(zx(y,z),y,z),d,.22,'Steel')
# ------------------------------------------------------------------ out
def true_size():                                            # the pictures give the shape, the drawing the size: 35.8 in wide, 38 deep (the fit came out 2.5 % larger); front edge at 0
    P=np.array(V);lo,hi=P.min(0),P.max(0);P[:,0]*=17.91*2/(hi[0]-lo[0]);P[:,1]=(P[:,1]-lo[1])*38./(hi[1]-lo[1]);V[:]=[tuple(p) for p in P]
def finish():
    if 'photo' not in ARG:true_size()                       # 'photo' keeps the fitted size, for laying renders over the pictures
    a=bpy.data.meshes.new(NAME);a.from_pydata([((p[0])*I,(p[1]-OY)*I,p[2]*I) for p in V],[],F)
    for m in MATS:a.materials.append(bpy.data.materials.new(m))
    a.polygons.foreach_set('material_index',MI);uv=a.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for f in UVL for q in f for c in q]);a.polygons.foreach_set('use_smooth',[True]*len(F));a.update()
    b=bmesh.new();b.from_mesh(a);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6);bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges)
    for e in b.edges:
        if len(e.link_faces)==2 and e.link_faces[0].material_index>1 and e.calc_face_angle(0)>math.radians(32):e.smooth=False
    b.to_mesh(a);b.free();a.validate();o=bpy.data.objects.new(NAME,a);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;os.makedirs(D+'/fbx',exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=D+'/fbx/%s.fbx'%(NAME+'_photo'*('photo' in ARG)),use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE');a.calc_loop_triangles();q=list(zip(*[v.co for v in a.vertices]));print('BUILT',NAME,len(a.loop_triangles),'cm',[(round(min(c)*100,1),round(max(c)*100,1)) for c in q]);return o
if __name__=='__main__':
    shell();('bare' in ARG or cushions());frame();o=finish()
    if ARG:exec(compile(open(D+'/look.py',encoding='utf-8').read(),'look.py','exec'))
