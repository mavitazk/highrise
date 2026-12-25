"""I: third modelling pass - chairs, stools and appliances rebuilt from the makers' own drawings and the owner's photos.
blender -b --factory-startup -P i_models.py [-- NAME ...]   Chairs: inches, front = -Y. Appliances: room centimetres (as h_models.py).
New mesh names throughout, so Main_U02_v5 keeps its own models."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_i=sys.argv;_src=open(D+'/h_models.py',encoding='utf-8').read().split('\nif os.path.basename(_h[')[0];exec(_src)
V3=Vector;TW='M_B_AcreTweed';GR='M_B_HeatherGrey';BL='M_B_Steel';OAK='M_B_Oak';BO='M_B_Boucle'
def cr(P,t,loop=False):                                     # Catmull-Rom through tuples
    n=len(P);i=int(math.floor(t));f=t-i;g=(lambda k:P[k%n]) if loop else (lambda k:P[max(0,min(n-1,k))])
    a,c,e,h=g(i-1),g(i),g(i+1),g(i+2);return [.5*(2*c[k]+(e[k]-a[k])*f+(2*a[k]-5*c[k]+4*e[k]-h[k])*f*f+(3*c[k]-a[k]-3*e[k]+h[k])*f**3) for k in range(len(c))]
class J(H):
    def raw(s,v,f,m,*a,**k):                                # every part must face outwards: signed volume about its own centre
        c=V3((0,0,0))
        for q in v:c+=V3(q)
        c/=len(v);w=0
        for p in f:
            for i in range(1,len(p)-1):x,y,z=V3(v[p[0]])-c,V3(v[p[i]])-c,V3(v[p[i+1]])-c;w+=x.dot(y.cross(z))
        if w<0:s.flipped=getattr(s,'flipped',0)+1;f=[tuple(p)[::-1] for p in f]
        return super().raw(v,f,m,*a,**k)
    def skin(s,G,h,m,closed,rim,nrm=None):
        """Upholstered sheet: grid G[j][i], half thickness h(j,i) -> (front, back); `rim` = which edges get a round lip."""
        nj,ni=len(G),len(G[0]);W=lambda j,i:G[max(0,min(nj-1,j))][i%ni if closed else max(0,min(ni-1,i))];N=[]
        for j in range(nj):
            r=[]
            for i in range(ni):
                q=(W(j,i+1)-W(j,i-1)).cross(W(j+1,i)-W(j-1,i));r.append(q.normalized() if q.length>1e-9 else V3((0,0,1)))
            N.append(r)
        return N
    def bowl(s,m,C,zc,Q,th=2.,nt=64,ns=26,seams=(),dent=None,cap=1.0):
        """Closed-rim shell. Q: half loop back centre -> front centre of (x,y,z, tx,ty,tz, kx,ky,kz): rim point, tangent leaving the rim
        (length = strength), and the lower handle (kx,ky as a share of the rim position from C, kz absolute height)."""
        L=[tuple(q) for q in Q];mir=[(-q[0],q[1],q[2],-q[3],q[4],q[5],*q[6:]) for q in L[1:-1]][::-1];P=L+mir;n=len(P);S=[]
        for i in range(n):
            for k in range(ns):S.append(i+k/ns)
        for a in seams:
            for w in(-.045,-.02,0,.02,.045):S.append((a+w)%n);S.append((-(a+w))%n)
        S=sorted(set(round(x,5) for x in S));C=V3((0,C,zc));R=[]
        # clustered rows: fine at the rim, even below
        T=[(j/nt)**1.15 for j in range(nt+1)]
        prof=[cr(P,q,True) for q in S]
        for t in T:
            r=[]
            for q in prof:
                p=V3(q[:3]);a=p+V3(q[3:6]);c=V3((C.x+(p.x-C.x)*q[6],C.y+(p.y-C.y)*q[7],q[8]));t1=t*cap;r.append(p*(1-t1)**3+a*3*t1*(1-t1)**2+c*3*t1*t1*(1-t1)+C*t1**3)
            R.append(r)
        nj,ni=len(R),len(S);W=lambda j,i:R[max(0,min(nj-1,j))][i%ni];h=th/2;O=[];I_=[];E=[];NN=[]
        for j in range(nj):
            r=[]
            for i in range(ni):q=(W(j,i+1)-W(j,i-1)).cross(W(j+1,i)-W(j-1,i));r.append(q.normalized() if q.length>1e-9 else V3((0,0,-1)))
            NN.append(r)
        # outward = away from the seat
        flip=-1 if NN[2][0].y<0 else 1;sd=lambda i:min([min(abs(S[i]-a%n),abs(S[i]-(-a)%n)) for a in seams] or [9])
        for j in range(nj):
            O.append([W(j,i)+NN[j][i]*flip*(h-.13*math.exp(-(sd(i)/.018)**2)) for i in range(ni)])
            I_.append([W(j,i)-NN[j][i]*flip*(h-.13*math.exp(-(sd(i)/.018)**2)+(dent(W(j,i)) if dent else 0)) for i in range(ni)])
        for k in range(1,10):
            a=pi*k/10;r=[]
            for i in range(ni):up=(W(0,i)-W(1,i)).normalized();r.append(W(0,i)+NN[0][i]*flip*h*cos(a)+up*h*sin(a))
            E.append(r)
        A=O[::-1]+E+I_;s.rings([[tuple(p) for p in r] for r in A],m,(False,False));s.inner=(I_,S);return I_
    def slab(s,fn,nu,nv,th,m,U=None,Vv=None,lip=None,crease=(),dent=None,dirn=V3((0,-1,0)),cfix=0,ths=None,relax=()):
        """Padded panel: fn(u,v)->(x,y,z) inches, thickness th with fully rounded edges."""
        U=U or [.5-.5*cos(pi*i/nu)*.35-.65*(.5-i/nu) for i in range(nu+1)];Vv=Vv or [.5-.5*cos(pi*i/nv)*.35-.65*(.5-i/nv) for i in range(nv+1)];G=[[V3(fn(u,v)) for u in U] for v in Vv];nj,ni=len(G),len(U)
        W=lambda j,i:G[max(0,min(nj-1,j))][max(0,min(ni-1,i))];lip=lip or th*.55;F_=[];B_=[]
        def dist(j,i):
            a=sum((W(j,k+1)-W(j,k)).length for k in range(0,i)) if i<14 else 9;c=sum((W(j,k+1)-W(j,k)).length for k in range(i,ni-1)) if i>ni-15 else 9
            e=sum((W(k+1,i)-W(k,i)).length for k in range(0,j)) if j<14 else 9;f=sum((W(k+1,i)-W(k,i)).length for k in range(j,nj-1)) if j>nj-15 else 9;return min(a,c,e,f)
        for j in range(nj):
            a=[];c=[]
            for i in range(ni):
                y,x=j,i
                if cfix and min(j,nj-1-j)<cfix and min(i,ni-1-i)<cfix:y=max(cfix,min(nj-1-cfix,j));x=max(cfix,min(ni-1-cfix,i))   # rows and columns run parallel in a round corner
                q=(W(y,x+1)-W(y,x-1)).cross(W(y+1,x)-W(y-1,x));q=q.normalized() if q.length>1e-9 else V3((0,1,0))
                e=1-min(1,dist(j,i)/lip);h=th/2*math.sqrt(max(0,1-e*e))*(ths(U[i],Vv[j]) if ths else 1);g=sum(.09*math.exp(-((U[i]-k)/.004)**2) for k in crease)
                a.append(W(j,i)+q*(h-g*(h>g)));c.append(W(j,i)-q*(h-g*(h>g)))
            F_.append(a);B_.append(c)
        for jc,ic,rad,it in [(jj,ii,*r) for jj,r in zip((0,nj-1),relax) for ii in(0,ni-1)]:      # round the grid corners: smooth both skins together
            c=F_[jc][ic].copy();N_=[(j,i,max(0,1-(W(j,i)-c).length/rad)) for j in range(nj) for i in range(ni) if (W(j,i)-c).length<rad]
            for _ in range(it):
                new=[]
                for j,i,g in N_:
                    ed=j in(0,nj-1) or i in(0,ni-1);nb=[(j+a,i+b) for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)) if 0<=j+a<nj and 0<=i+b<ni];g=.6*g*g*(3-2*g)
                    if ed:q=[X[a][b] for a,b in nb for X in(F_,B_)];m_=sum(q,V3((0,0,0)))/len(q);new.append((j,i,F_[j][i].lerp(m_,g),)*1+(None,))
                    else:
                        mf=sum((F_[a][b] for a,b in nb),V3((0,0,0)))/len(nb);mb=sum((B_[a][b] for a,b in nb),V3((0,0,0)))/len(nb);new.append((j,i,F_[j][i].lerp(mf,g),B_[j][i].lerp(mb,g)))
                for j,i,x,y in new:F_[j][i]=x;B_[j][i]=x.copy() if y is None else y
        s.faces=(F_,B_)
        if dent:                                                # tuck and swell on the side that faces the sitter
            k=ni//2;q=F_[nj//4][k]-B_[nj//4][k];I_=F_ if q.dot(dirn)>0 else B_;O_=B_ if I_ is F_ else F_
            for j in range(nj):
                for i in range(ni):
                    q=I_[j][i]-O_[j][i]
                    if q.length>.4:I_[j][i]=I_[j][i]+q.normalized()*dent(I_[j][i],U[i],Vv[j])
        v=[tuple(p) for r in F_ for p in r]+[tuple(p) for r in B_ for p in r];f=[];o=nj*ni
        for j in range(nj-1):
            for i in range(ni-1):a=j*ni+i;f+=[(a,a+1,a+ni+1,a+ni),(o+a+ni,o+a+ni+1,o+a+1,o+a)]
        # normals must face outwards on both skins
        return s.raw(v,f,m)
    def cush(s,m,out,base,top,bot,nr=40,na=168,seam=.10,wr=None,p=2.6,edge=.0,sm=None):
        """Loose cushion: out(t)->(x,y) outline, base(x,y)->V3 middle surface, top/bot thickness, sewn edge with piping."""
        O=[out(i/na) for i in range(na)];E=2.4;up=[];dn=[];RR=[(math.sin(k/nr*pi/2)) for k in range(nr+1)]
        def nrm(x,y):
            q=(base(x+.05,y)-base(x-.05,y)).cross(base(x,y+.05)-base(x,y-.05));return q.normalized()
        for r in RR:
            a=[];c=[]
            for x0,y0 in O:
                x,y=x0*max(r,1e-3),y0*max(r,1e-3);n=nrm(x,y);f=max(0,1-r**p)**.5;B0=base(x,y);w=wr(x,y,r) if wr else 0
                a.append(tuple(B0+n*(top*f+w*min(1,f*1.6)+edge)));c.append(tuple(B0-n*bot*f))
            up.append(a);dn.append(c)
        s.rings(up[::-1][:-1]+[up[0]],m,(False,True));s.rings(dn[:1]+dn[1:],m,(True,False))
        if seam:P=[tuple(base(*O[i%na])) for i in range(na+1)];s.rod([(*q,seam) for q in P],sm or m,8)
def crease(P,w,d):                                          # soft fold along a polyline, for wrinkled fabric
    def f(x,y):
        o=1e9;L=len(P)-1
        for k,(a,c) in enumerate(zip(P,P[1:])):
            dx,dy=c[0]-a[0],c[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)));o=min(o,math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)+.0*k)
            if k==0 and t==0 or k==L-1 and t==1:pass
        return -d*math.exp(-(o/w)**2)+.55*d*math.exp(-((o-1.7*w)/w)**2)
    return f
def ell(a,bf,bb,n,nb=None):                                 # outline: half width a, front reach bf (-Y), back reach bb
    def f(t):
        c,q=cos(2*pi*t),sin(2*pi*t);e=n if q<0 else (nb or n);return a*math.copysign(abs(c)**(2/e),c),(bf if q<0 else bb)*math.copysign(abs(q)**(2/e),q)
    return f
def rumple(x,y,o=(0,9),A=.34,f=4.0,sd=0,r0=3.,k=3.0):          # soft folds that fan out from a point, as a sat-in cushion shows
    dx,dy=x-o[0],o[1]-y;r=math.hypot(dx,dy);th=math.atan2(dx,dy);w=_n.noise_vector(V3((x*.16+sd,y*.16,2)))
    q=_n.noise_vector(V3((th*f+.9*w[0]+sd,r*.10+.5*w[1],sd*3.+1)))[0];g=max(0,1-abs(q)*k);return -A*g*g*(3-2*g)*min(1,max(0,(r-r0)/4))
def field3():
    s=J('SM_B_Field3')
    Q=[(0,17.6,35.15,0,-5,-12.5,.5,.52,8.2),(5.4,17.45,34.95,0,-5,-12.5,.5,.52,8.2),(9.2,16.9,33.4,.1,-4.8,-12,.53,.52,8.2),(10.3,15.7,30.4,.4,-4.2,-10.8,.58,.52,8.2),(11.0,13.9,26.8,.9,-3.5,-9.6,.64,.52,8.2),(12.1,11.3,23.2,1.5,-2.6,-8.4,.7,.54,8.2),(14.5,7.4,20.9,1.6,-1.4,-7.8,.74,.56,8.3),(16.3,2.4,20.1,1.2,-.5,-7.6,.75,.6,8.6),(16.9,-3.6,19.6,.8,0,-7.2,.75,.62,9.),(16.6,-9.6,18.7,.5,-.1,-6.4,.73,.64,9.6),(14.8,-14.2,16.8,.3,-.4,-4.7,.7,.68,10.4),(10.8,-16.9,14.9,.1,-.5,-3.1,.68,.7,11),(5.2,-18,13.9,0,-.5,-2.2,.6,.7,11.2),(0,-18.2,13.8,0,-.5,-2.2,.6,.7,11.2)]
    s.bowl('Shell',-1,8.9,Q,2.0,52,15)
    seat=lambda x,y:V3((x,y-4.1,15.9-.045*y+.005*x*x-(.030*(-y-7)**2 if y<-7 else 0)))      # broad seat, rounded front, sat-in folds
    s.cush('Cushion',ell(13.9,14.0,10.6,3.9,3.6),seat,3.5,2.6,nr=50,na=200,p=3.4,seam=.12,wr=lambda x,y,r:rumple(x,y,(0,9.5),.33,3.2,1.7)+rumple(x,y,(9,8),.12,4.,5.1)+.22*_n.noise_vector(V3((x*.2,y*.2,3)))[2])
    al=math.radians(68.5);o=V3((0,9.15,25.2));ax=V3((0,cos(al),math.sin(al)));nn=V3((0,-math.sin(al),cos(al)))              # tall back cushion on the reclined shell
    def bk(x,y):return o+V3((1,0,0))*x*(1-.004*y)+ax*y+nn*(.010*x*x-.004*y*y+.35)
    s.cush('Cushion',ell(9.7,10.4,10.6,5.2,4.4),bk,2.2,1.6,nr=30,na=150,p=5,seam=.12,wr=lambda x,y,r:.14*_n.noise_vector(V3((x*.22,y*.16,9)))[2]+(.10*math.sin(x*2.6+math.sin(y))*max(0,(y-7)/3.4)))
    al2=math.radians(60);o2=V3((0,2.5,22.0));a2=V3((0,cos(al2),math.sin(al2)));n2=V3((0,-math.sin(al2),cos(al2)))         # small lumbar pillow
    s.cush('Cushion',ell(8,4.1,4.1,5.5),lambda x,y:o2+V3((x*(1-.012*(16-y*y)*.4),0,0))+a2*y+n2*.006*x*x,2.1,1.7,nr=26,na=130,p=3,seam=.09,wr=lambda x,y,r:rumple(x,y,(-9,0),.14,2.2,3.3,1)+rumple(x,y,(9,0),.14,2.2,7.7,1))
    fz=lambda y:9.6-(y+11.5)*(4.0/23)                       # base: sloping plates, curved gussets, round legs standing proud
    for x in(-1,1):
        ft=[(x*14.9,-14.2,0),(x*13.2,-11.3,13.0)];rr=[(x*13.6,15.2,0),(x*11.6,11.3,9.4)]
        for p,q in(ft,rr):s.rod([(*p,.42),(*V3(p).lerp(V3(q),.04),.52),(*V3(p).lerp(V3(q),.97),.56),(*q,.44)],'Steel',20)
        R_=[];n=30
        for i in range(n+1):                                # plate deepens into each leg and leans with it
            y=-11.6+i/n*22.8;e=max(0,1-(y+11.6)/4.6);g=max(0,1-(11.2-y)/4.6);z1=fz(y)+1.9;d=1.9+3.0*e*e+2.6*g*g;xx=x*(13.15-(y+11.6)*(1.5/22.8));y0=y-.22*d*e+.41*d*g;x0=xx+x*d*(.13*e+.21*g)
            R_.append([(x0-.16,y0,z1-d),(x0+.16,y0,z1-d),(xx+.16,y,z1),(xx-.16,y,z1)])
        s.rings(R_,'Steel',smooth=False,mods=[('BEVEL',dict(width=.05*I,segments=2))])
    s.box(-13.1,-11.75,9.3,13.1,-11.4,11.9,'Steel',.06);s.box(-11.7,10.7,5.6,11.7,11.05,7.5,'Steel',.06)
    s.finish()
def acre():                                                 # traced from the maker's front and side drawing (inches, y from the front edge)
    s=J('SM_B_Acre3');OY=-15.
    # rows run from the spine of the shell (centre back, then the underside) out to its open edge: (cy,cz, rx,ry,rz, fullness p1, wall p2, corner q)
    T=[(28.4,37.95,9.2,27.5,36.85,.50,.93,.05),(28.2,36.7,9.95,26.5,35.75,.50,.90,.20),(27.85,34.7,10.2,25.2,34.0,.48,.86,.31),(27.4,32,10.45,24.2,31.8,.48,.87,.32),(26.9,29,10.8,23.2,28.9,.50,.89,.31),(26.4,26.2,11.15,22.1,26.1,.55,.93,.28),
       (26,24.2,11.4,20.7,23.9,.64,1.0,.22),(25.6,22.8,11.75,18.4,22.75,.72,1.02,.18),(25.1,21.5,12.3,14,22.35,.80,1.03,.14),(24.5,20.1,12.6,9,22,.85,1.04,.12),(23.8,18.4,12.7,5,21.65,.87,1.04,.12),(22.9,16.3,12.65,2.9,20.55,.86,1.04,.13),
       (21.9,14,12.5,1.7,18.9,.82,1.03,.15),(20.7,11.8,12.3,1.15,17.2,.76,1.01,.19),(18,10.15,12.,.85,15.9,.72,1.0,.24),(13,11.2,11.8,.65,15.1,.72,.98,.28),(7,12.75,11.6,.5,14.6,.70,.96,.34),(.1,13.95,11.1,.35,14.15,.62,.90,.45)]
    N=len(T)-1
    def fn(u,v):
        cy,cz,rx,ry,rz,a,b,q=cr(T,min(v,.99999)*N);w=2*u-1;k=abs(w);x=3*k*(1-k)**2*a+3*k*k*(1-k)*b+k**3;h=3*k*k*(1-k)*q+k**3
        return math.copysign(x*rx,w),cy+(ry-cy)*h+OY,cz+(rz-cz)*h
    sm=lambda q:(lambda c:c*c*(3-2*c))(max(0,min(1,q)))
    def dent(p,u,v):                                            # tucked seam with a swell each side; foam fills the hollow beside the head panel
        w=abs(2*u-1);r=v*N;d=(r-6.3)*1.75;q=1-sm((abs(p.x)-7.3)/1.6)
        cy,cz,rx,ry,rz,a,b,g=cr(T,min(v,.99999)*N);x=3*w*(1-w)**2*a+3*w*w*(1-w)*b+w**3;h=3*w*w*(1-w)*g+w**3
        fill=max(0,.30+.70*x**2.6-h)*min(cy-ry,3.7)*sm(r/2.2);o=sm((w-.30)/.28);fill*=(1-o)*(1-sm((r-5.6)/3.6))+o*(1-sm((r-4.9)/3.2))
        return fill+q*(-.42*math.exp(-(d/.22)**2)+.24*math.exp(-((abs(d)-1.4)/1.2)**2))
    ths=lambda u,v:1-.42*sm((v*N-13.5)/3)*(1-sm((abs(2*u-1)-.70)/.22))
    V=sorted(set([round(.5-.5*cos(pi*i/130)*.35-.65*(.5-i/130),5) for i in range(131) if abs((.5-.5*cos(pi*i/130)*.35-.65*(.5-i/130))*N-6.3)>.78]+[round((6.3+math.copysign(.7*(abs(k)/14)**1.35,k))/N,5) for k in range(-14,15)]))
    s.slab(fn,108,len(V)-1,2.0,TW,Vv=V,dent=dent,lip=1.05,cfix=5,ths=ths,relax=((5.4,34),(2.0,6)))
    seat=lambda x,y:V3((x,y+10.4+OY,14.55-.085*(y+8.4)+.0075*x*x-(.03*(-y-7.4)**2 if y<-7.4 else 0)))
    s.cush(TW,ell(11.75,10.45,10.6,4.2,3.0),seat,3.0,1.3,nr=30,na=168,p=2.9,seam=.13)
    # frame: the rail hugs the shell at 18.1 in, found on the shell's own outer face
    r=.31;zr=18.1;F_,B_=s.faces;O=F_ if F_[len(F_)//4][54].y>B_[len(B_)//4][54].y else B_;R=[]
    for i in range(54,109):
        for j in range(len(O)//4,len(O)-1):
            a,b=O[j][i],O[j+1][i]
            if a.z>=zr>b.z:
                f=(a.z-zr)/(a.z-b.z);R.append(a+(b-a)*f);break
    H=[]
    for k,q in enumerate(R):
        g=(R[min(k+1,len(R)-1)]-R[max(0,k-1)]);n=V3((-g.y,g.x,0)).normalized();n=n if n.x>=0 and (n.y>=-.2) else -n;q=q+n*(r*.7)
        if q.y-OY>9.5 and (not H or (V3(H[-1])-q).length>.8):H.append((max(q.x,0),q.y,zr))
    H[0]=(0,H[0][1],zr);side=lambda x:[(x*14.05,1.62+OY,0),(x*13.72,4.45+OY,16.2)]+[(x*(13.72-.02*k),4.45+OY+d,z) for k,(d,z) in enumerate(((.25,17.0),(.75,17.65),(1.45,18.02),(2.2,zr)))]
    P=side(1)+[(q[0],q[1],q[2]) for q in H[::-1]];L=P+[(-q[0],q[1],q[2]) for q in P[::-1]][1:];s.rod([(*q,r) for q in L],BL,16)
    for x in(-1,1):
        q=min(H,key=lambda h:abs(h[1]-OY-22.2));top=V3((x*(q[0]-.05),q[1],zr));foot=V3((x*11.85,26.4+OY,0));s.rod([(*foot,r),(*top,r)],BL,16);m=foot+(top-foot)*(7.35/zr)
        s.rod([(*m,.27),(x*8.4,19.4+OY,8.35,.27),(x*7.85,18.4+OY,8.62,.27),(x*7.7,17.0+OY,9.0,.27),(x*7.7,3.9+OY,12.35,.27)],BL,14)
        s.lathe([(.36,0),(.36,.3)],BL,16,x*14.05,1.62+OY);s.lathe([(.36,0),(.36,.3)],BL,16,foot.x,foot.y)
    s.rod([(-13.8,3.85+OY,12.45,.28),(13.8,3.85+OY,12.45,.28)],BL,16);s.finish()
def headsup():
    s=J('SM_B_HeadsUp3');th=2.6
    Q=[(0,9.6,22.4,0,-.5,-6,.6,.62,11.4),(6,9.3,22.3,.1,-.5,-6,.6,.62,11.4),(10.8,7.4,22,.4,-.4,-6,.66,.62,11.4),(13.7,3.4,21.6,.6,-.1,-6,.7,.62,11.4),(14.9,-1.6,21,.5,.2,-5.6,.72,.62,11.4),(15.15,-6.8,20,.2,1.,-4.4,.72,.62,11.6),(15,-11,18,0,2.2,-2.2,.7,.66,11.8),(14.5,-12.6,15.4,-.3,2.6,-.9,.66,.7,11.9),(13.2,-11.6,13.4,-.8,1.6,-.3,.62,.7,11.9),(9.6,-9.4,12.6,-.6,.8,-.1,.6,.7,11.9),(5,-8.6,12.5,0,.8,-.1,.6,.7,11.9),(0,-8.5,12.5,0,.8,-.1,.6,.7,11.9)]
    s.bowl(GR,-.5,11.6,Q,th,46,15,seams=(1.55,))
    def out(t):                                             # seat outline: fits between the arms, opens out in front of them
        x,y=ell(1,1,1,4.2,2.8)(t);yy=y*(13.6 if y<0 else 11.2);k=max(0,min(1,(-yy-6.5)/4));k=k*k*(3-2*k);return x*(13.3+1.3*k),yy
    seat=lambda x,y:V3((x,y-3.9,15.7-.05*y+.004*x*x-(.018*(-y-7.5)**2 if y<-7.5 else 0)))
    s.cush(GR,out,seat,3.0,3.3,nr=40,na=190,p=3.6,seam=0)
    z0,z1=21.2,42.5;fx=8.6                                  # wing back: one panel bent forward along two soft lines
    def w(z):
        q=max(0,min(1,(z-z0)/9.2));a=9.4+4.45*(1-(1-q)**2.1)+.35*max(0,(z-z0-9.2)/(z1-z0-9.2));t=max(0,(z-(z1-1.6))/1.6);return a-1.6*(1-math.sqrt(max(0,1-t*t)))
    def back(u,v):
        z=z0+(z1-z0)*v;x=(2*u-1);W_=w(z);X=x*W_;e=max(0,abs(X)-fx+1.6);q=math.sqrt(e*e+4.)-2.;y=8.3+(z-z0)*.40-q*.86-.004*X*X;return X,y,z+q*.05-.004*X*X*max(0,v-.75)*2
    s.slab(back,90,76,2.1,GR,lip=1.05)
    for x in(-1,1):s.rod([(*(V3(back(.5+x*.5*fx/w(z0+(z1-z0)*j/60),j/60))+V3((0,-1.0,.37))),.05) for j in range(2,59)],GR,6)
    for x in(-1,1):
        for p,q in(((x*14.2,-14.4,0),(x*11.6,-9.0,13.0)),((x*14.0,14.6,0),(x*11.4,8.6,15.6))):s.rod([(*p,.5),(*V3(p).lerp(V3(q),.03),.56),(*V3(p).lerp(V3(q),.95),.82),(*q,.6)],OAK,24)
        a=V3((x*12.05,-10.2,11.0));c=V3((x*12.75,11.7,7.4));s.rod([(*a,.52),(*c,.46)],OAK,18)
    s.box(-11.8,-10.2,9.8,11.8,-9.4,11.5,OAK,.15);s.box(-11.6,7.9,9.6,11.6,8.7,11.2,OAK,.15)
    f=onpillow(s,48,29,13,'M_B_Ivory',(2,-5,59),(-22,4,0),3)
    for i in range(24):u=-.95+1.9*i/23;s.rod([(*f(u,-.93+1.86*k/16,-1,.02),.17) for k in range(17)],'M_B_Ivory',8)      # corduroy ribs
    s.finish()
def swivel4():
    s=J('SM_B_Swivel4');th=3.3
    Q=[(0,12.9,28.3,0,-1.2,-7.5,.5,.55,10.9),(6.8,12.2,28.25,-.2,-1.2,-7.5,.5,.55,10.9),(11.5,9.3,27.8,-.4,-.9,-7.4,.52,.55,10.9),(14,4.6,27,-.4,-.5,-7.2,.54,.55,10.9),(14.9,-.8,26,-.3,0,-7,.56,.55,10.9),(14.95,-6,24.6,-.2,.8,-6.4,.56,.55,10.9),(14.7,-10,22.2,-.4,2.4,-4.4,.56,.55,11),(14.1,-11.9,18.9,-.9,3.0,-2.6,.56,.58,11),(13.1,-11.1,15.6,-1.4,2.6,-1.6,.55,.6,11.1),(11.4,-8.6,13.4,-1.2,1.8,-.8,.55,.6,11.1),(7.4,-6.4,12.4,-.5,1.2,-.3,.5,.6,11.1),(0,-5.6,12.1,0,1.2,-.3,.5,.6,11.1)]
    s.bowl(BO,0,10.7,Q,th,56,16,seams=(2.35,))
    seat=lambda x,y:V3((x,y-3.0,15.0-.03*y+.004*x*x-(.026*(-y-6)**2 if y<-6 else 0)))
    s.cush(BO,ell(12.0,11.6,8.4,3.1,2.3),seat,2.4,2.2,nr=30,na=150,p=2.8,seam=0)
    s.lathe([(.95,.9),(.95,10.2),(2.6,10.6),(3.4,11.2)],BL,28)
    for k in range(4):                                      # four flat arms on small feet
        a=pi/4+k*pi/2;c,q=cos(a),sin(a);n=(-q,c);v=[]
        for r_,z0,z1,w in((.4,1.45,2.35,.62),(14.6,.4,1.1,.5)):v+=[(c*r_+n[0]*w*i,q*r_+n[1]*w*i,z) for z in(z0,z1) for i in(-1,1)]
        s.raw(v,[(0,1,3,2),(5,4,6,7),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],BL,False,[('BEVEL',dict(width=.1*I,segments=3))]);s.lathe([(.45,0),(.5,.1),(.5,.42)],BL,14,c*14.0,q*14.0)
    s.pi(43,27,12,'M_B_PillowDark',2,-12,55.5,-26,3,0,seed=6);s.finish()
def stool2():
    s=J('SM_B_Stool2');m='M_B_WarmWood';N=132                # carved mango seat: raised ends, thigh dip in front (+Y), undercut rim
    def ring(t):
        a=2*pi*t;c,q=cos(a),sin(a);x=20.2*math.copysign(abs(c)**.84,c);y=14.6*math.copysign(abs(q)**.88,q);return x,y-(3.6*max(0,1-(x/13.5)**2)**2 if q>0 else 0)
    def top(x,y):r=x/20.2;return 64.6+3.9*abs(r)**2.2+1.7*max(0,-y/14.6)**2-1.5*max(0,1-(x/15.5)**2-((y+1)/10.5)**2)-.8*max(0,y/14.6)**3*(1-r*r)
    R_=[]
    for k,dz in((.02,-4.3),(.45,-4.2),(.64,-3.95),(.80,-3.3),(.91,-2.4),(.965,-1.9),(.99,-1.3),(1.,-.85),(1.,-.6),(.992,-.28),(.975,-.07),(.94,0),(.86,0),(.72,0),(.55,0),(.38,0),(.2,0),(.02,0)):R_.append([((ring(i/N)[0]*k)*K,-(ring(i/N)[1]*k)*K,((top(ring(i/N)[0]*k,ring(i/N)[1]*k)+dz) if dz>-.9 else 60.9+(top(*ring(i/N))-2.7-60.9)*k**3.2)*K) for i in range(N)])
    s.rings(R_,m);zz=22.4
    F_=lambda sx,sy,z:(sx*(8.4+(60.6-z)/60.6*8.8),sy*(10.2+(60.6-z)/60.6*6.8))
    for sx in(-1,1):                                         # each side: one bent rod under the seat, two splayed legs
        P=[(*F_(sx,-1,.4),.4),(*F_(sx,-1,60.6),60.6),(*F_(sx,1,60.6),60.6),(*F_(sx,1,.4),.4)];s.tube(P,.72,BL,3.0,16,9)
        for sy in(-1,1):s.l([(.95,0),(1.0,.1),(1.0,.9),(.75,1.)],BK,*F_(sx,sy,.2),0,16)
    for sy in(-1,1):s.r([(-8.4,sy*5.5,60.8,.6),(8.4,sy*5.5,60.8,.6)],BL,10)
    a,c=F_(1,1,zz);rr=math.hypot(a,c)+.35;g=math.atan2(c,a);A0=-pi+g;  # foot ring, open at the back between the two rear legs
    s.r([(rr*cos(q),rr*sin(q),zz,.6) for q in[(-g)+(2*g+pi)*k/72 for k in range(73)]],BL,12)
    s.finish()
def loop(x0,x1,z0,z1,y,r,n=6):                              # rounded rectangle in the XZ plane, room cm
    o=[]
    for cx,cz,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for k in range(n+1):q=math.radians(a+90*k/n);o.append((cx+r*cos(q),y,cz+r*sin(q)))
    return o
def plate(s,x0,x1,z0,z1,yb,yf,m,hole=None,r=.5,hr=.6,bv=.3,hd=None):
    """One-piece steel face, front +Y (or -Y if yf<yb); optional window hole with a returned edge."""
    g=1 if yf>yb else -1;L=[loop(x0,x1,z0,z1,yb,r),loop(x0,x1,z0,z1,yf-g*bv,r)]
    for k in(1,2,3):a=k*pi/6;e=bv*(1-cos(a));L.append(loop(x0+e,x1-e,z0+e,z1-e,yf-g*bv*(1-math.sin(a)),max(.05,r-e)))
    if hole:
        a,c,e,f=hole
        for k in(3,2,1):q=k*pi/6;i=.2*(1-cos(q));L.append(loop(a-.2+i,c+.2-i,e-.2+i,f+.2-i,yf-g*.2*(1-math.sin(q)) if k<3 else yf,hr))
        L.append(loop(a,c,e,f,yf-g*.2,hr));L.append(loop(a,c,e,f,yf-g*(hd or 1.4),hr))
    return s.rings([[(x*K,-y*K,z*K) for x,y,z in l] for l in L],m,(True,not hole),smooth=False)
S3='S_U02_Steel3'
def rng3():
    s=J('SM_B_Range3');x0,x1=207.,282.8;F=-534.5;c=(x0+x1)/2;Y=-532.9;zk=81.7
    s.b(x0+.4,x1-.4,-594,-540,10.5,88,SD,.2);s.b(x0+3,x1-3,-590,-562,3,10.6,BK,0)
    for x in(x0+6.5,x1-6.5):s.cy((x,-541.5,0),(0,0,1),[(2.45,0),(2.55,.2),(2.55,1.4),(2.45,1.6),(2.45,10.2)],S3,32)
    plate(s,x0+.2,x1-.2,9.6,14.9,-541,-535.4,S3)                                        # lower strip
    s.b(x0,x1,-594,-533.4,88.4,91.4,S3,.45)                                              # worktop slab, square front edge
    for a,e in((x0,x0+1.4),(x1-1.4,x1)):s.b(a,e,-594,-533.6,91,92.4,S3,.35)
    s.b(x0,x1,-534.9,-533.4,91,92.4,S3,.35)
    s.b(x0,x1,-541,-534.2,75.4,88.6,S3,.2);plate(s,x0,x1,75.2,88.5,-535,-532.6,S3,hole=(x0+1.1,x1-1.1,76.1,87.5),r=.35,hr=.35,hd=.55);s.b(x0+.8,x1-.8,-534,-533.1,76,87.6,S3,0)
    s.b(x0,x1,-596,-592,90,95.6,S3,.3)                                                   # low vented back guard
    for q in(x0+9,x0+42):
        for k in range(12):s.b(q+k*2.1,q+k*2.1+1.2,-592.4,-591.9,92.6,94.8,BK,.05);s.b(q+k*2.1,q+k*2.1+1.2,-595.2,-592.8,95.5,95.66,BK,0)
    Y=-533.05
    for i,x in enumerate((214.6,224.2,254.4,261.7,269.,276.3)):                          # hollow barrel knobs: thick ring, black centre, flat tab
        s.cy((x,Y,zk),(0,1,0),[(2.55,0),(2.55,.3),(2.35,.42),(2.2,.5),(2.2,3.0),(2.05,3.2),(1.45,3.25),(1.35,3.1),(1.35,2.5)],S3,40);s.cy((x,Y+2.4,zk),(0,1,0),[(1.36,0),(1.36,.35),(1.1,.5),(.01,.5)],BK,28)
        s.b(x-.8,x+.8,Y+.7,Y+3.1,zk+1.7,zk+4.0,S3,.35)
        for w_,h_,dz in((.9,.16,4.55),(.35,.5,5.0)):s.b(x-w_/2,x+w_/2,Y-.02,Y+.03,zk+dz-h_/2,zk+dz+h_/2,BK,0)
        for a in(-150,-120,-60,-30):q=math.radians(a);s.b(-.28,.28,Y-.02,Y+.03,-.09,.09,BK,0,0,(x+3.35*cos(q),0,zk+3.35*math.sin(q)))
    gx=237.4;s.cy((gx,Y-.1,zk+.1),(0,1,0),[(4.75,0),(4.75,1.2),(4.5,1.7),(4.15,1.8),(3.95,1.5),(3.9,.9),(.01,.9)],CH,64);s.cy((gx,Y+.75,zk+.1),(0,1,0),[(3.9,0),(3.9,.12),(.01,.12)],BG,48)
    for k in range(27):
        a=math.radians(225-k*270/26);r0=2.6 if k%5==0 else 2.95;s.r([(gx+r0*cos(a),Y+.95,zk+.1+r0*sin(a),.07),(gx+3.4*cos(a),Y+.95,zk+.1+3.4*sin(a),.07)],WH,5)
    s.r([(gx+.8,Y+1.05,zk+.25,.14),(gx-2.6,Y+1.05,zk-.45,.06)],'M_B_CoverRed',6);s.cy((gx,Y+.9,zk+.1),(0,1,0),[(.45,0),(.4,.3),(.01,.35)],BK,16)
    s.b(x0+.4,x1-.4,-539,-536.2,73.2,75.6,BK,0)                                          # vent gap over the door
    for k in range(5):s.b(x0+9+k*12,x0+18+k*12,-536.3,-535.9,74.1,74.7,SD,.05)
    dz0,dz1=15.2,73.1;w=(217.4,272.4,31.4,62.6)                                          # one-piece door, window as drawn by the maker
    plate(s,x0+.2,x1-.2,dz0,dz1,-540,F,S3,hole=w,r=.5,hr=.9,bv=.35,hd=1.);s.b(w[0]-.6,w[1]+.6,-537.6,-535.4,w[2]-.6,w[3]+.6,BG,0);plate(s,w[0]+.05,w[1]-.05,w[2]+.05,w[3]-.05,-535.6,-535.05,BK,hole=(w[0]+1.1,w[1]-1.1,w[2]+1.1,w[3]-1.1),r=.85,hr=.7,bv=.1,hd=.5)
    for z in(39.5,46.5,54.5):
        s.r([(w[0]+1.4,-535.35,z,.07),(w[1]-1.4,-535.35,z,.07)],SD,6)
        if z<50:
            for k in range(19):x=w[0]+3+k*2.72;s.b(x-.05,x+.05,-535.4,-535.3,z,z+1.0,SD,0)
    hx0,hx1=212.6,277.2                                                                 # wide flat handle, chamfered, returned at both ends
    P=[(-1.1,-1.55),(-.75,-1.9),(.75,-1.9),(1.1,-1.55),(1.1,1.55),(.75,1.9),(-.75,1.9),(-1.1,1.55)]
    s.rings([[(x*K,-(-527.6+a)*K,(67.7+q)*K) for a,q in P] for x in(hx0,hx1)],S3,smooth=False,mods=[('BEVEL',dict(width=.0012,segments=2))])
    for x in(hx0,hx1-3.2):s.b(x,x+3.2,F-.3,-527.4,65.85,69.55,S3,.35)
    s.cy((c,F-.05,23.4),(0,1,0),[(3.5,0),(3.5,.22),(3.3,.34),(3.15,.32),(3.15,.2)],CH,56);s.cy((c,F+.1,23.4),(0,1,0),[(3.15,0),(3.15,.12),(.01,.12)],BK,48);s.cy((c,F+.2,23.4),(0,1,0),[(1.7,0),(1.7,.06),(1.55,.06),(1.55,0)],CH,36);s.cy((c,F+.2,23.4),(0,1,0),[(.6,0),(.6,.06),(.4,.06),(.4,0)],CH,24)
    [s.b(c+q*.65,c+q*1.45,F+.2,F+.26,23.3+k*.22,23.42+k*.22,CH,0) for q in(-1,1) for k in(0,1,2)]
    def burner(x,y,r):                                                                  # steel well, brass ring, black cap, brass centre
        s.l([(r+4.6,0),(r+4.6,.2),(r+3.6,.42),(r+1.6,.12),(r+1.0,.3)],S3,x,y,91.3,56);s.l([(r*.9,0),(r,.3),(r,1.7),(r*.94,2.0),(r*.8,2.05)],BR,x,y,91.5,56);s.l([(r*.90,0),(r*.96,.15),(r*.93,.75),(r*.7,.95),(.01,1.0)],IR if r>2.5 else BR,x,y,93.5,56)
        for k in range(28):a=2*pi*k/28;s.b(-.1,.1,-.2,.2,0,.9,BK,0,0,(x+(r+.02)*cos(a),y+(r+.02)*sin(a),92))
    B=[(223.5,-550.5,5.0),(223.5,-577.,2.3),(266.3,-549.5,2.9),(266.3,-576.,3.9)]
    for q in B:burner(*q)
    h0,h1=95.0,96.5;w=1.05;ya,yb=-590,-537.2;ym=(ya+yb)/2
    def fin(x,y,ax,sg):                                                                 # cast fingers rise to a point at the outer frame
        v=[(0,h1-.3),(4.2,h1-.3),(1.1,h1+1.5),(0,h1+1.7)];q=[]
        for e in(-w/2+.08,w/2-.08):
            for d,z in v:q.append(((x+(sg*d if ax else e))*K,-(y+(e if ax else sg*d))*K,z*K))
        s.raw(q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],IR,False,[('BEVEL',dict(width=.0012,segments=1))])
    G=[(x0+1.9,238.2,B[0],B[1]),(238.9,250.9,None,None),(251.6,x1-1.9,B[2],B[3])]
    for a,e,f,g in G:
        for y in(ya,yb-w):s.b(a,e,y,y+w,93.2,h1,IR,.3)
        for x in(a,e-w):s.b(x,x+w,ya,yb,93.2,h1,IR,.3)
        s.b(a,e,ym-w/2,ym+w/2,h0,h1,IR,.3)
        for x in(a,e-w):
            for y in(ya,yb-w,ym-w/2):s.b(x,x+w,y,y+w,91.2,h1-.1,IR,.25)
        if f:
            for bx,by,r in(f,g):
                y0,y1=(ym,yb) if by>ym else(ya,ym);k=r*.8+.9
                s.b(a,bx-k,by-w/2,by+w/2,h0,h1+.1,IR,.3);s.b(bx+k,e,by-w/2,by+w/2,h0,h1+.1,IR,.3);s.b(bx-w/2,bx+w/2,y0,by-k,h0,h1+.1,IR,.3);s.b(bx-w/2,bx+w/2,by+k,y1,h0,h1+.1,IR,.3)
                fin(a+.1,by,True,1);fin(e-.1,by,True,-1);fin(bx,(yb-.1 if by>ym else ya+.1),False,(-1 if by>ym else 1))
        else:
            for y in(ya+13,yb-13):s.b(a,e,y-w/2,y+w/2,h0,h1+.1,IR,.3);fin(a+.1,y,True,1);fin(e-.1,y,True,-1)
    x,y,_=B[1];s.r([(x+5.6*cos(2*pi*i/48),y+5.6*math.sin(2*pi*i/48),97.6,.55) for i in range(49)],IR,10);s.b(x-5.6,x+5.6,y-.45,y+.45,97.1,98,IR,.2);s.b(x-.45,x+.45,y-5.6,y+5.6,97.1,98,IR,.2);s.l([(1.1,0),(1.1,1.1),(.9,1.3),(.01,1.3)],IR,x,y,97,20)
    x,y,_=B[3];N=64;s.rings([[((x+(9.6+.7*cos(2*pi*j/10))*cos(2*pi*i/N))*K,-(y+(9.6+.7*cos(2*pi*j/10))*sin(2*pi*i/N))*K,(97.7+.7*sin(2*pi*j/10))*K) for j in range(10)] for i in range(N+1)],IR,(False,False))
    for k in range(4):a=pi/4+k*pi/2;s.b(-1.7,1.7,-.42,.42,96.6,99.6,IR,.3,-math.degrees(a),(x+9.4*cos(a),y+9.4*sin(a),0))
    s.finish()
def fridge3():                                              # 31 in bottom-freezer: 79.4 wide by the maker's drawing, heights measured from the straight-on photo 8722
    s=J('SM_B_Fridge3');x0,x1=332.9,411.9;F=-520.;z0,zs,z1=6.,75.4,178.6
    s.b(x0+.3,x1-.3,-593,-526.6,2.5,177.6,SD,.4);s.b(x0+2,x1-2,-560,-527.5,0,5,BK,.1)
    s.wavy(x0,x1,F,zs+1.,z1,S3,1,1.3,.16);s.wavy(x0,x1,F,z0,zs-.1,S3,7,1.3,.16);s.b(x0+1,x1-1,-526,-521.8,zs-.4,zs+1.3,BK,0)
    for a,e in((zs+2.6,zs+41.),(zs-40.4,zs-2.2)):                                       # flat pull bars at the hinge-free edge, square returns
        s.b(x0+.5,x0+3.9,F+3.6,F+5.2,a,e,S3,.4)
        for z in(a+.02,e-3.):s.b(x0+.55,x0+3.85,F-.4,F+4.4,z,z+2.98,S3,.35)
    s.b(x1-9,x1-1,-534,-522,177.5,178.9,SD,.4);s.b(x1-7,x1-1.5,F-4,F-.8,zs+.05,zs+.85,CH,.1)
    s.cy((x1-6.6,F-.05,171.4),(0,1,0),[(1.5,0),(1.5,.2),(1.35,.28),(1.2,.26),(1.2,.16),(.01,.16)],CH,40);s.finish()
def hood3():
    s=J('SM_B_Hood3');x0,x1=207.,282.8;yb,yf=KB+1.,-546.;zl=170.6;c=(x0+x1)/2;cw=12.3;cy_=-572.5
    rc=lambda X0,X1,Y1,z,Y0=yb:[(X0*K,-Y0*K,z*K),(X1*K,-Y0*K,z*K),(X1*K,-Y1*K,z*K),(X0*K,-Y1*K,z*K)]
    s.rings([rc(x0+1.4,x1-1.4,yf-1.4,zl+2.4,yb+1.4),rc(x0+1.4,x1-1.4,yf-1.4,zl+.1,yb+1.4),rc(x0,x1,yf,zl),rc(x0,x1,yf,zl+3.1),rc(x0+.5,x1-.5,yf-.5,zl+3.5),rc(c-cw-1.2,c+cw+1.2,cy_+1.1,183.2),rc(c-cw-.45,c+cw+.45,cy_+.4,183.6),rc(c-cw-.45,c+cw+.45,cy_+.4,184.5)],S3,smooth=False,mods=[('BEVEL',dict(width=.0014,segments=2))])
    s.wavy(c-cw,c+cw,cy_,184.4,241.5,S3,4,.3,.03,cy_-yb);s.b(c-cw+.35,c+cw-.35,yb,cy_-.35,241.4,SF-.05,S3,.15)
    MS='S_U02_HoodMesh'                                    # flush mesh filters, light strip and two small square lamps
    for a,e in((x0+2.,c-.25),(c+.25,x1-2.)):
        s.b(a,e,yb+4,yf-9.5,zl+.5,zl+1.6,S3,.12);s.b(a+1.3,e-1.3,yb+5.3,yf-10.8,zl+.38,zl+.7,MS,0);m=(a+e)/2;s.b(m-2.6,m+2.6,yf-13.6,yf-11.6,zl+.2,zl+.6,S3,.1);s.b(m-1.2,m+1.2,yf-13.1,yf-12.1,zl+.1,zl+.3,BK,.05)
    s.b(x0+1.6,x1-1.6,yf-9.4,yf-1.5,zl+.55,zl+1.4,S3,.1);s.b(c-19,c+19,yf-6.4,yf-4.6,zl+.42,zl+.7,WH,.05)
    for k in range(5):s.cy((c-5+k*1.5,yf-.02,zl+1.6),(0,1,0),[(.34,0),(.34,.06),(.01,.06)],BK,14)
    for k in(0,6.4):s.cy((c-7.6+k*1.75,yf-.02,zl+1.6),(0,1,0),[(.42,0),(.42,.06),(.01,.06)],SD,14)
    for k in range(6):s.b(x1-11+k*.95,x1-10.35+k*.95,yf-.02,yf+.03,zl+1.3,zl+1.95,SD,0)   # small plain name badge
    s.finish()
def micro3():
    s=J('SM_B_Microwave3');x0,x1=300.8,357.;z0,z1=40.2,70.;F=-406.6;px=313.4
    s.b(x0+.3,x1-.3,-403.4,-368,z0+.2,z1-.3,BK,.3)
    h=(px+1.0,x1-3.2,z0+5.2,z1-4.4);plate(s,px+.1,x1,z0,z1,-403,F,S3,hole=h,r=.7,hr=1.3,bv=.35,hd=.7);s.b(h[0]-.4,h[1]+.4,F+.4,-403,h[2]-.4,h[3]+.4,BG,0)      # door: one steel face, large black glass
    plate(s,h[0]+2.6,h[1]-3.6,h[2]+2.3,h[3]-2.0,F+.6,F+.36,'S_U02_MicroMesh',r=1.0,bv=.02)
    q=(x0+1.0,px-.9,z0+6.4,z1-3.6);plate(s,x0,px-.1,z0,z1,-403,F,S3,hole=q,r=.7,hr=.7,bv=.35,hd=.6);s.b(q[0]-.3,q[1]+.3,F+.3,-403,q[2]-.3,q[3]+.3,BG,0)
    plate(s,x0+1.4,px-1.4,z0+1.2,z0+4.9,F+.3,F-.12,S3,r=.5,bv=.15);plate(s,x0+1.15,px-1.15,z0+.95,z0+5.15,F+.2,F-.03,BK,r=.6,bv=.03)
    s.b(q[0]+1.2,q[1]-1.2,F+.24,F+.36,q[3]-3.4,q[3]-1.2,BK,0)
    for j in range(8):                                      # tiny printed labels
        for i in range(3):
            if j<4 or j>4:s.b(q[0]+1.3+i*3.0,q[0]+(3.0 if j<4 else 1.9)+i*3.0,F+.26,F+.34,q[2]+1.1+j*1.75,q[2]+1.42+j*1.75,'S_U02_PrintGrey',0)
    c=(px+x1)/2;s.cy((c,F+.05,z0+2.7),(0,-1,0),[(1.25,0),(1.25,.14),(1.1,.2),(1.0,.18),(1.0,.12)],CH,40);s.cy((c,F-.02,z0+2.7),(0,-1,0),[(1.0,0),(1.0,.1),(.01,.1)],BK,32)
    for x in(x0+4,x1-4):
        for y in(-400,-372):s.b(x-1,x+1,y-1,y+1,38.4,z0+.4,BK,0)
    s.finish()
def cowl():                                                # Cowl lamp: 9 in disc, half-inch pole, two flat 15 in blades with a light strip in the outer edge
    s=J('SM_B_CowlLamp');m='M_B_LampGrey';th=math.radians(105);L=lambda dx,dy:(dx*cos(th)+dy*sin(th),-dx*sin(th)+dy*cos(th))
    s.l([(11.2,0),(11.43,.2),(11.43,1.6),(11.2,1.85),(.9,1.9)],m,0,0,0,72);s.r([(0,0,1.5,.64),(0,0,157.5,.64)],m,20)
    for (dx,dy),z0,z1 in(((-.97,-.23),64.8,102.9),((.23,-.97),111.8,149.9)):
        x,y=L(dx,dy);e=Vector((x,y,0)).normalized();n=Vector((-e.y,e.x,0));P=[(-.75,z0),(3.4,z0)]+[(3.4+.8*math.sin(q),z0+.8-.8*cos(q)) for q in[pi/2*k/5 for k in range(1,6)]]+[(3.4+.8*cos(q),z1-.8+.8*math.sin(q)) for q in[pi/2*k/5 for k in range(5)]]+[(3.4,z1),(-.75,z1)]
        for t0,t1,mm,sh in((-.95,-.62,m,0),(.62,.95,m,0),(-.63,.63,m,.55),(-.6,.6,'L_CanLens',.16)):
            R_=[[((e*(d-(sh if d>3 else 0))+n*q)[0]*K,-(e*(d-(sh if d>3 else 0))+n*q)[1]*K,z*K) for d,z in P] for q in(t0,t1)]
            s.rings(R_,mm,smooth=False)
    s.finish()
ALLI=dict(cowl=cowl,field3=field3,acre=acre,headsup=headsup,swivel4=swivel4,stool2=stool2,range3=rng3,fridge3=fridge3,hood3=hood3,micro3=micro3)
#MORE
if os.path.basename(_i[_i.index('-P')+1])=='i_models.py':
    import traceback
    for n in(_i[_i.index('--')+1:] if '--' in _i else ALLI):
        try:ALLI[n]()
        except Exception:print('BUILT FAIL',n,traceback.format_exc()[-900:].replace('\n',' | '))
