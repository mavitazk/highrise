"""Step 2: hand-shaped towers and city extras, in the same triangle + UV format as city.py. -> work/new_City.npz (towers replaced), work/new_Extras.npz, work/new_Trees_*.npz
Extra styles: 16 lit crown, 17 red roof light, 18 red and white mast, 19 crane orange, 20 ship/ferry white, 21 ship hull red, 22 evergreen, 23 bare tree, 24 street lamp or lit ring, 25 dark metal roof, 26 containers, 27 ferry cabin, 28 funnel, 29 pier deck on piles"""
import numpy as np,pickle,math,sys,cv2
sys.path.insert(0,'../Units/U02');import geo_u02 as G,osm
from city import BAY,FH,ground,SEA
D=pickle.load(open('work/main.pkl','rb'));nm=np.array(D['name'],object)
XB=list(BAY)+[2.]*14;XF=list(FH)+[3.]*14
class Soup:
    def __init__(s):s.P=[];s.U=[];s.V=[]
    def tri(s,F,u,style,r,z0):
        F=np.asarray(F,float);s.P.append(F);s.U.append(np.asarray(u,float));v=np.zeros((len(F),3,2));v[:,:,0]=style+r;v[:,:,1]=F[:,:,2]-z0;s.V.append(v)
    def prism(s,ring,z0,z1,style,r=.5,street=None,top=None,base=None,curved=False,nowin=False,roofstyle=None):
        """ring: Nx2 counter-clockwise. top: ring at the top (tapers). base: where floor counting starts."""
        a=np.asarray(ring,float);b=a if top is None else np.asarray(top,float);n=len(a);st=street if street is not None else z0;ba=base if base is not None else st;fh=XF[int(style)];L=np.linalg.norm(np.roll(a,-1,0)-a,axis=1);cum=np.r_[0,np.cumsum(L)]/XB[int(style)]
        F=[];U=[]
        for i in range(n):
            j=(i+1)%n;p=[(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)]
            if curved:u0,u1=cum[i],cum[i+1]
            else:u0,u1=0,max(1,round(L[i]/XB[int(style)]))
            if nowin or (not curved and L[i]<XB[int(style)]*.55):u0=u1=-1
            v0,v1=(z0-ba)/fh,(z1-ba)/fh;q=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
            for k in((0,1,2),(0,2,3)):F.append([p[x] for x in k]);U.append([q[x] for x in k])
        s.tri(F,U,style,r,st);c=b.mean(0);F=[[(*c,z1),(*b[i],z1),(*b[(i+1)%n],z1)] for i in range(n)];F=np.array(F);s.tri(F,F[:,:,:2],style if roofstyle is None else roofstyle,r,st)
    def box(s,cx,cy,wx,wy,z0,z1,style,yaw=0,**k):s.prism(rect(cx,cy,wx,wy,yaw),z0,z1,style,**k)
    def save(s,f):np.savez(f,p=np.concatenate(s.P).astype('f'),u0=np.concatenate(s.U).astype('f'),u1=np.concatenate(s.V).astype('f'));print(f,sum(map(len,s.P)))
def rect(cx,cy,wx,wy,yaw=0):
    p=np.array([(-wx/2,-wy/2),(wx/2,-wy/2),(wx/2,wy/2),(-wx/2,wy/2)]);c,s=math.cos(yaw),math.sin(yaw);return p@np.array([[c,s],[-s,c]])+(cx,cy)
def notch(cx,cy,w,d):       # square with notched corners
    h=w/2;return np.array([(-h+d,-h),(h-d,-h),(h-d,-h+d),(h,-h+d),(h,h-d),(h-d,h-d),(h-d,h),(-h+d,h),(-h+d,h-d),(-h,h-d),(-h,-h+d),(-h+d,-h+d)])+(cx,cy)
def circle(cx,cy,r,n=40,a0=0):a=a0+np.arange(n)*2*math.pi/n;return np.stack([cx+r*np.cos(a),cy+r*np.sin(a)],1)
def third(s):
    """1201 Third Avenue, levels measured on the owner's photos. A 51 m square of granite with solid corners and four bowed glass bays; from -72 m up only a cross of four arms, with lower corner boxes to -60; barrel-vaulted arms, a square drum, the stepped pyramid and its lantern."""
    X,Y,st=170.3,-150.,-232.;kw=dict(street=st,base=st);O=np.array([X,Y]);C,E,A,B,DR=25.5,15.3,24.3,13.2,13.
    ax=[(np.array([math.cos(i*math.pi/2),math.sin(i*math.pi/2)]),np.array([-math.sin(i*math.pi/2),math.cos(i*math.pi/2)])) for i in range(4)]
    def ring(f):return np.concatenate([[O+d*x+e*y for x,y in f] for d,e in ax])      # one side's outline, repeated on the four sides
    def bow(o=0.):R=34.3;g=np.linspace(-1,1,13)*math.asin(E/R);return [(27.2+o-R+R*math.cos(q),(R+o)*math.sin(q)) for q in g]
    def cross(o=0.):return ring([(A+o,-B-o),(A+o,B+o),(B+o,B+o)])
    def pier(t,w,f0,f1,z0,z1,style=3,r=.31):
        for i,(d,e) in enumerate(ax):s.box(*(O+d*(f0+f1)/2+e*t),f1-f0,w,z0,z1,style,yaw=i*math.pi/2,r=r,nowin=True,street=st)
    def strips(q,style=3,r=.31,f=None):          # flat quads on each side, given as corner lists (across, up)
        for d,e in ax:
            F=[]
            for c in q:p=[(*(O+d*f(t)+e*t),z) for t,z in c];F+=[[p[0],p[1],p[2]],[p[0],p[2],p[3]]]
            F=np.array(F);n=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0])[:,:2]@d;F[n<0]=F[n<0][:,::-1];s.tri(F,np.full((len(F),3,2),-1.),style,r,st)
    def cross_panel(t,z,w,h,k=.16):              # window panel with an X, as on the shaft's top band and up the arms
        L=math.hypot(w,h);a,b=w/L*k,h/L*k;x0,x1,z0,z1=t-w/2,t+w/2,z-h/2,z+h/2
        return [[(x0-b,z0+a),(x0+b,z0-a),(x1+b,z1-a),(x1-b,z1+a)],[(x0-b,z1-a),(x0+b,z1+a),(x1+b,z0+a),(x1-b,z0-a)],[(x0,z1-k),(x1,z1-k),(x1,z1+k),(x0,z1+k)],[(x0,z0-k),(x1,z0-k),(x1,z0+k),(x0,z0+k)],[(x0-k,z0),(x0+k,z0),(x0+k,z1),(x0-k,z1)],[(x1-k,z0),(x1+k,z0),(x1+k,z1),(x1-k,z1)]]
    # shaft
    s.prism(ring([(23.6,-E)]+bow()+[(23.6,E)]),st,-73,0,r=.44,curved=True,**kw)
    c=(C+E)/2
    for sx in(-1,1):
        for sy in(-1,1):s.box(X+sx*c,Y+sy*c,C-E,C-E,st,-83.5,3,r=.31,**kw);s.box(X+sx*c,Y+sy*c,C-E,C-E,-83.5,-60.6,0,r=.44,**kw);s.box(X+sx*c,Y+sy*c,C-E+.6,C-E+.6,-61.6,-60,3,r=.31,nowin=True,street=st)
    for sx in(-1,1):
        for sy in(-1,1):
            for t in(-4.75,-1.5,1.5,4.75):
                w=.9 if abs(t)>4 else .55
                s.box(X+sx*(C+.1),Y+sy*c+t,.5,w,-83.5,-61,3,r=.31,nowin=True,street=st);s.box(X+sx*c+t,Y+sy*(C+.1),w,.5,-83.5,-61,3,r=.31,nowin=True,street=st)
    outer=lambda o:ring([(C+o,-E-.0),(26.0+o-1.2,-E)]+bow(o)+[(26.0+o-1.2,E),(C+o,E),(C+o,C+o)])
    for z0,z1,o in((-84.6,-82.6,.35),(-75.2,-72.4,.55),(st+14,st+16,.4)):s.prism(outer(o),z0,z1,3,r=.31,nowin=True,street=st)
    yy=lambda t:27.2-34.3+math.sqrt(34.3**2-t*t)
    for t in(-10.6,-5.,5.,10.6):pier(t,1.5 if abs(t)<6 else 1.1,yy(abs(t)+.7)-.8,yy(t)+.45,st,-72.6)
    strips([q for t in(-2.3,2.3) for q in cross_panel(t,-79,4.1,5.4,.2)]+[q for t in(-7.8,7.8) for q in cross_panel(t,-79,3.4,5.4,.2)],f=lambda t:yy(t)+.2)
    # the four arms
    s.prism(cross(),-73,-28.6,0,r=.72,**kw)
    for z0,z1,o in((-40.2,-38.2,.35),(-30.3,-28.4,.45)):s.prism(cross(o),z0,z1,3,r=.31,nowin=True,street=st)
    for t in(-B+.6,B-.6):pier(t,1.5,A-1,A+.3,-73,-29)
    for t in(-2.5,2.5):pier(t,1.15,A-.6,A+.4,-73,-29)
    for t in(-10.2,-7.6,-5.,5.,7.6,10.2):pier(t,.28,A-.3,A+.16,-73,-29,3,.31)
    for sg in(-1,1):          # inner corners: the dark returns with thin upright bars
        for f in(15.8,18.2,20.6):
            for d,e in ax:q=O+d*f+e*sg*(B+.04);s.box(*q,.3 if abs(d[0])>.5 else .36,.36 if abs(d[0])>.5 else .3,-60,-30,3,r=.31,nowin=True,street=st)
    strips([q for i in range(8) for q in cross_panel(0,-42.4-i*3.97,3.2,1.9,.11)],f=lambda t:A+.12)
    n=18;arc=[(math.cos(math.pi*i/n),math.sin(math.pi*i/n)) for i in range(n+1)];z0=-28.4;W,H=B,8.9
    for d,e in ax:
        w=lambda f,t,z:(*(O+d*f+e*t),z)
        def add(F,out,style,r):
            F=np.array(F);nn=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]);k=(nn@np.array([*d,0.]) if isinstance(out,str) else (nn*(F.mean(1)-out)).sum(1))<0;F[k]=F[k][:,::-1];s.tri(F,np.full((len(F),3,2),-1.),style,r,st)
        p=[(W*x,z0+H*y) for x,y in arc];q=[((W-1.25)*x,z0+.7+(H-1.9)*y) for x,y in arc];mid=np.array([*(O+d*18),z0-6]);F=[];G_=[];R=[];K_=[]
        for i in range(n):
            F.append([w(A-.5,0,z0+.7),w(A-.5,*q[i]),w(A-.5,*q[i+1])])
            G_+=[[w(A+.45,*p[i]),w(A+.45,*p[i+1]),w(A+.45,*q[i+1])],[w(A+.45,*p[i]),w(A+.45,*q[i+1]),w(A+.45,*q[i])]]
            R+=[[w(A+.45,*p[i]),w(A-2.8,*p[i]),w(A-2.8,*p[i+1])],[w(A+.45,*p[i]),w(A-2.8,*p[i+1]),w(A+.45,*p[i+1])]];K_.append([w(A-2.8,0,z0),w(A-2.8,*p[i]),w(A-2.8,*p[i+1])])
        add(F,'d',16,.2);add(G_,'d',16,.34);add(R,mid,16,.31);add(K_,'d',3,.31);s.P[-1]=s.P[-1][:,::-1]
        for t in(-7.5,7.5):s.box(*(O+d*17.2+e*t),abs(d[0])*8.6+abs(e[0])*1.1,abs(d[1])*8.6+abs(e[1])*1.1,-24.4,-22.9,3,r=.31,nowin=True,street=st)
    for t in(-9,-6.4,-3.8,3.8,6.4,9):pier(t,.2,A-.6,A-.3,-28,-28.4+.7+(H-1.9)*math.sqrt(1-(t/(W-1.25))**2),3,.31)
    pier(0,5.2,A-.8,A+.3,-28.6,-25.4);pier(0,3.6,A-.8,A+.3,-25.4,-22.2);pier(0,2.2,A-.8,A+.42,-27.4,-24.4,16,.6)
    # drum, stepped pyramid, lantern
    q=lambda h:np.array([(-h,-h),(h,-h),(h,h),(-h,h)])+O
    s.prism(q(DR),-29,-19.6,16,r=.33,nowin=True,street=st);s.prism(q(DR+1.),-20.4,-18.3,16,r=.75,nowin=True,street=st);h0,h1,k=DR+.5,3.4,7;dz=11./k
    for i in range(k):
        a,b=h0+(h1-h0)*i/k,h0+(h1-h0)*(i+1)/k;z=-18.3+i*dz
        s.prism(q(a-.5),z,z+.32,25,r=.5,nowin=True,street=st);s.prism(q(a-.15),z+.32,z+1.2,16,r=.36,top=q(b+.45),nowin=True,street=st);s.prism(q(b+.55),z+1.2,z+dz,16,r=.95,nowin=True,street=st)
    s.box(X,Y,5.6,5.6,-7.4,-6.7,16,r=.9,nowin=True,street=st);s.box(X,Y,4.5,4.5,-6.7,-2.4,16,r=.27,nowin=True,street=st);s.box(X,Y,5.2,5.2,-2.4,-1.7,16,r=.9,nowin=True,street=st)
    for x in(-2.2,0,2.2):
        for d,e in ax:s.box(*(O+d*2.25+e*x),.45,.45,-6.7,-2.4,16,r=.9,nowin=True,street=st)
    for t in(-2,2):s.box(X+t,Y+t,.45,.45,-1.7,-.9,17,r=.5,nowin=True,street=st)
def waterfront(R):
    """Pier decks on piles (style 29, outlines from shore.py), lamps along the decks and the promenade, marinas, the grain terminal."""
    from shore import earclip,dense,normals
    D_=pickle.load(open('work/decks.pkl','rb'));Q=pickle.load(open('work/shore.pkl','rb'));top=SEA+2.62;rg=np.random.default_rng(9);kw=dict(nowin=True,street=SEA+2.6)
    def lamp(p,h=6.):R.box(*p,.22,.22,top,top+h,25,r=.5,**kw);R.box(*p,.62,.62,top+h,top+h+.42,24,r=.5,**kw)
    for a in D_:
        ar=sum(a[i-1,0]*a[i,1]-a[i,0]*a[i-1,1] for i in range(len(a)));a=a if ar>0 else a[::-1];n=len(a);F=[]
        for i in range(n):p,q=a[i],a[(i+1)%n];F+=[[(*p,SEA-3),(*q,SEA-3),(*q,top)],[(*p,SEA-3),(*q,top),(*p,top)]]
        R.tri(F,np.full((2*n,3,2),-1.),29,.5,SEA);T=np.array([[(*a[i],top) for i in t] for t in earclip(a)]);R.tri(T,T[:,:,:2],29,.5,SEA)
        for i in range(n):       # lamps just inside the outer edge
            p,q=a[i],a[(i+1)%n];L=np.linalg.norm(q-p)
            if L<9:continue
            e=(q-p)/L;m=int(L//24)+1
            for k in range(m):
                c=p+e*(k+.5)*L/m+np.array([-e[1],e[0]])*1.3
                if c[1]<np.interp(c[0],Q['wall'][:,0],Q['wall'][:,1])-6:lamp(c,5.)
    for p in dense(Q['prom'],27.):lamp(p)
    def boat(x,y,yaw,L):
        c,sn=math.cos(yaw),math.sin(yaw);h=np.array([(-L/2,-L*.15),(L*.2,-L*.16),(L/2,0),(L*.2,L*.16),(-L/2,L*.15)]);R.prism(h@np.array([[c,sn],[-sn,c]])+(x,y),SEA,SEA+L*.1,20,r=.4,street=SEA,nowin=True)
        if rg.random()<.65:R.box(x,y,.22,.22,SEA+L*.1,SEA+L*1.25,20,r=.4,nowin=True,street=SEA)
        else:R.box(x-c*L*.05,y-sn*L*.05,L*.42,L*.2,SEA+L*.1,SEA+L*.27,20,yaw,r=.4,nowin=True,street=SEA)
    def marina(o,u_,n,len_,gap=34.,size=(9,15),fill=.8):       # n floating docks from line o+u*gap, boats on both sides
        o=np.array(o,float);u_=np.array(u_,float);u_/=np.linalg.norm(u_);v=np.array([-u_[1],u_[0]]);yw=math.atan2(u_[1],u_[0])
        for i in range(n):
            b=o+u_*gap*i;R.box(*(b+v*len_/2),2.2,len_,SEA-.5,SEA+.55,29,yw,r=.5,nowin=True,street=SEA)
            for t in np.arange(5,len_-3,5.6):
                for sd in(-1,1):
                    if rg.random()<fill:L=rg.uniform(*size);boat(*(b+v*t+u_*sd*(1.5+L/2)),yw+(math.pi if sd<0 else 0),L)
    # Bell Harbor, beside Pier 66
    marina((-716,-822),(108,33),4,30,27.,(9,14),.75)
    # Elliott Bay Marina under Magnolia, behind its breakwater
    a,b=np.array(G.xy(47.6290,-122.3965)),np.array(G.xy(47.6283,-122.3885));d=b-a;L=np.linalg.norm(d);d/=L;v=np.array([-d[1],d[0]]);land=np.array(G.xy(47.6330,-122.3920));v=v*np.sign((land-a)@v);sg=np.sign(d[0]*v[1]-d[1]*v[0]);o,uu=(a,d) if sg>0 else (b,-d)
    marina(o,uu,int(L/62),190,62.,(12,22),.85)
    for i in range(int(L/24)+4):p=a+d*(i*24-40)-v*45;R.box(*p,26,9,SEA-3,SEA+3.2,13,math.atan2(d[1],d[0]),r=.25,nowin=True,street=SEA-3)
    # grain terminal, Pier 86: silos, head house, gallery to the ship
    c=np.array(G.xy(47.6266,-122.3757));e=np.array(G.xy(47.6256,-122.3745))-c;e/=np.linalg.norm(e);f_=np.array([-e[1],e[0]]);w=np.array(G.xy(47.6250,-122.3790))-c;f_=f_*np.sign(f_@w);yw=math.atan2(e[1],e[0]);z=float(ground(c))
    for i in range(8):
        for j in(0,1):R.prism(circle(*(c+e*(i*14-49)+f_*j*14),7.1,16),z-3,z+38,20,r=.4,nowin=True,street=z)
    R.box(*(c+f_*7),112,12,z+38,z+44,20,yw,r=.4,nowin=True,street=z);R.box(*(c-e*62+f_*7),18,22,z,z+66,20,yw,r=.4,nowin=True,street=z)
    q=c+f_*150;R.box(*(c+f_*85),3.5,140,z+30,z+34,20,yw,r=.4,nowin=True,street=z);R.box(*q,230,12,SEA-3,SEA+4,29,yw,r=.5,nowin=True,street=SEA)
    for i in range(5):R.box(*(q+e*(i*36-72)),4,4,SEA+4,SEA+34,20,yw,r=.4,nowin=True,street=SEA)
    R.box(*q,190,3.5,SEA+30,SEA+34,20,yw,r=.4,nowin=True,street=SEA)
    for i in range(9):lamp(q+e*(i*25-100)+f_*4,9.)
def main():
    Z=np.load('work/new_City.npz');s=Soup();gone=[2220,2222,2235,2249,1895];m=np.load('work/City_Buildings_v4.npz')
    # drop replaced parts by position: every triangle whose centre lies inside the old part's box
    P=Z['p'];c=P.mean(1);k=np.ones(len(P),bool)
    for g in gone:lo,hi=D['lo'][g]-.3,D['hi'][g]+(8 if g==1895 else 6);k&=~((c>lo)&(c<hi)&(c[:,2:3]>(D['hi'][1892][2]+.2 if g==1895 else -1e9))).all(1)
    print('dropped',(~k).sum())
    third(s)
    # U.S. Bank Centre: dark sloped roof on stepped stone
    a=D['lo'][1892],D['hi'][1892];cx,cy=(a[0]+a[1])[:2]/2;w=(a[1]-a[0])[:2];z=a[1][2]
    s.prism(rect(cx,cy,w[0]-3,w[1]-3),z,z+15,25,r=.5,top=rect(cx,cy,w[0]*.52,w[1]*.34),street=-224,nowin=True)
    # Westlake Center: the octagonal tower gets its pitched glass roof
    v=m['v'][D['l']==1468];t=v[v[:,2]>-155][:,:2];print('westlake top',t.min(0),t.max(0),len(t));lo,hi=t.min(0),t.max(0);cx,cy=(lo+hi)/2;wx,wy=(hi-lo)*.96;z=-153.
    r0,r1=(cx-wx*.46,cy,z+13),(cx+wx*.46,cy,z+13);q=[(cx-wx/2,cy-wy*.4,z),(cx+wx/2,cy-wy*.4,z),(cx+wx/2,cy+wy*.4,z),(cx-wx/2,cy+wy*.4,z)]
    F=np.array([[q[0],q[1],r1],[q[0],r1,r0],[q[2],q[3],r0],[q[2],r0,r1],[q[1],q[2],r1],[q[3],q[0],r0]]);s.tri(F[:4],F[:4][:,:,:2],25,.93,-227);s.tri(F[4:],np.full((2,3,2),-1.),3,.05,-227)
    # red lights on tall roofs
    R=Soup();hh=D['gt'][D['grp']]-D['street'];
    for i in np.flatnonzero((hh>95)&(D['hi'][:,2]>D['gt'][D['grp']]-.5)&(D['foot']>150)):
        L,H=D['lo'][i],D['hi'][i];q=m['v'][D['l']==i];q=q[q[:,2]>H[2]-1.];
        if len(q)<3 or 215<np.hypot(*(q.mean(0)[:2]-(170,-150)))<0 or np.hypot(*(q.mean(0)[:2]-(170.3,-150)))<30:continue
        o=q.mean(0)[:2];a=q[np.argmax((q[:,:2]-o)@(1,.3))][:2];b=q[np.argmin((q[:,:2]-o)@(1,.3))][:2]
        for e in(a,b):R.box(*(o+(e-o)*.9),.55,.55,H[2]-.2,H[2]+1.5,17,r=.5,nowin=True,street=D['street'][i])
    def join(Zk,k,s,f):np.savez(f,p=np.concatenate([Zk['p'][k]]+s.P).astype('f'),u0=np.concatenate([Zk['u0'][k]]+s.U).astype('f'),u1=np.concatenate([Zk['u1'][k]]+s.V).astype('f'))
    join(Z,k,s,'work/new_City2.npz');print('city',k.sum()+sum(map(len,s.P)))
    # masts on Queen Anne hill
    for lat,lon,h in((47.6319,-122.3537,170),(47.6329,-122.3500,175),(47.6381,-122.3560,180)):
        x,y=G.xy(lat,lon);z=float(ground([x,y]))
        for i in range(12):R.box(x,y,3.6-i*.2,3.6-i*.2,z+h*i/12,z+h*(i+1)/12,18,r=.25+.5*(i%2),nowin=True,street=z)
        for f in(.35,.68,1.):R.box(x,y,3.4,3.4,z+h*f,z+h*f+2.2,17,r=.5,nowin=True,street=z)
    # port cranes: Harbor Island, Terminal 18, 30 and 46
    def crane(x,y,yaw):
        z=SEA+3;c,sn=math.cos(yaw),math.sin(yaw);P=lambda a,b:(x+a*c-b*sn,y+a*sn+b*c)
        for a in(-12,12):
            for b in(-9,9):R.box(*P(a,b),1.6,1.6,z,z+42,19,yaw,r=.5,nowin=True,street=z)
        R.box(*P(8,0),78,3.2,z+40,z+43,19,yaw,r=.5,nowin=True,street=z);R.box(*P(-6,0),3,16,z+43,z+62,19,yaw,r=.5,nowin=True,street=z);R.box(*P(-18,0),9,7,z+43,z+48,20,yaw,r=.5,nowin=True,street=z)
        for a in(-28,0,28,44):R.box(*P(a,0),1.2,1.2,z+38.6,z+39.8,24,yaw,r=.5,nowin=True,street=z)
    for la0,lo0,la1,lo1,k,side in((47.5870,-122.3475,47.5760,-122.3470,9,0),(47.5945,-122.3425,47.5905,-122.3425,4,0),(47.5860,-122.3590,47.5790,-122.3590,5,math.pi),(47.5830,-122.3625,47.5790,-122.3625,3,math.pi)):
        a,b=np.array(G.xy(la0,lo0)),np.array(G.xy(la1,lo1));e=(b-a)/np.linalg.norm(b-a);yaw=math.atan2(e[1],e[0])+math.pi/2+side
        for i in range(k):crane(*(a+(b-a)*(i+.5)/k),yaw)
    # container rows
    rg=np.random.default_rng(4)
    for la0,lo0,la1,lo1 in((47.5865,-122.3505,47.5745,-122.3485),(47.5930,-122.3410,47.5900,-122.3400),(47.5835,-122.3610,47.5760,-122.3595)):
        a,b=np.array(G.xy(la0,lo0)),np.array(G.xy(la1,lo1));L=np.linalg.norm(b-a);e=(b-a)/L;f=np.array([-e[1],e[0]]);yaw=math.atan2(e[1],e[0])
        for i in range(int(L/22)):
            for j in range(-3,4):
                if rg.random()<.75:p=a+e*(i*22+11)+f*j*20;R.box(*p,13,rg.choice([5,7.5,10]),SEA+2.6,SEA+2.6+2.6*rg.integers(1,5),26,yaw,r=rg.random()*.98+.01,nowin=True,street=SEA+2.6)
    # Great Wheel at the end of its pier
    x,y=G.xy(47.6061,-122.3428);z=SEA+4+26.5;yaw=math.atan2(*(np.array(G.xy(47.6061,-122.3428))-np.array(G.xy(47.6090,-122.3455)))[::-1]);ex=np.array([math.cos(yaw),math.sin(yaw)]);n=42
    for i in range(n):
        a=2*math.pi*i/n;p=np.array([x,y])+ex*24.5*math.cos(a);R.box(*p,2.6,.9,z+24.5*math.sin(a)-.9,z+24.5*math.sin(a)+.9,24,yaw,r=.3,nowin=True,street=SEA+3)
        if i%2==0:
            p=np.array([x,y])+ex*26.*math.cos(a);R.box(*p,1.8,1.8,z+26*math.sin(a)-1.2,z+26*math.sin(a)+1.2,20,yaw,r=.4,nowin=True,street=SEA+3)
        for t in(.33,.66):p=np.array([x,y])+ex*24.5*t*math.cos(a);R.box(*p,.5,.5,z+24.5*t*math.sin(a)-.5,z+24.5*t*math.sin(a)+.5,24,yaw,r=.3,nowin=True,street=SEA+3)
    for t in(-9,9):p=np.array([x,y])+ex*t;R.prism(rect(*p,1.4,4,yaw),SEA+3,z,20,r=.4,top=rect(x+ex[0]*t*.1,y+ex[1]*t*.1,1.4,3,yaw),nowin=True,street=SEA+3)
    # ferries and a bulk carrier
    def ship(lat,lon,brg,L,W,kind):
        x,y=G.xy(lat,lon);x1,y1=G.xy(lat+.01*math.cos(math.radians(brg)),lon+.01*math.sin(math.radians(brg))/math.cos(math.radians(lat)));yaw=math.atan2(y1-y,x1-x);hull=np.array([(-L/2,-W*.35),(-L/2+6,-W/2),(L/2-W*.9,-W/2),(L/2,0),(L/2-W*.9,W/2),(-L/2+6,W/2),(-L/2,W*.35)])
        if kind=='ferry':hull=np.array([(-L/2,-W*.2),(-L/2+14,-W/2),(L/2-14,-W/2),(L/2,-W*.2),(L/2,W*.2),(L/2-14,W/2),(-L/2+14,W/2),(-L/2,W*.2)])
        c,sn=math.cos(yaw),math.sin(yaw);Rr=np.array([[c,sn],[-sn,c]]);r=hull@Rr+(x,y);f=lambda a,b:tuple(np.array([a,b])@Rr+(x,y));z=SEA
        if kind=='ferry':
            R.prism(r,z,z+7,20,r=.2,street=z,nowin=True);R.prism(r*.93+np.array([x,y])*.07,z+7,z+13,27,r=.5,street=z,curved=True);R.prism(r*.7+np.array([x,y])*.3,z+13,z+17,27,r=.5,street=z,curved=True)
            for a in(-L*.33,L*.33):R.box(*f(a,0),7,9,z+17,z+20.5,27,yaw,r=.5,street=z)
            R.box(*f(0,0),9,5,z+17,z+26,28,yaw,r=.5,nowin=True,street=z)
        else:
            R.prism(r,z,z+9,21,r=.5,street=z,nowin=True);R.box(*f(-L*.42,0),L*.09,W*.8,z+9,z+28,20,yaw,r=.4,street=z,nowin=True)
            for a in np.linspace(-L*.3,L*.36,7):R.box(*f(a,0),L*.065,W*.6,z+9,z+11,21,yaw,r=.2,nowin=True,street=z)
            for a in np.linspace(-L*.26,L*.3,4):R.box(*f(a,0),1.6,1.6,z+9,z+24,20,yaw,r=.4,nowin=True,street=z)
            for a in np.linspace(-L*.4,L*.45,9):R.box(*f(a,0),.9,.9,z+13,z+14,24,yaw,r=.5,nowin=True,street=z)
    ship(47.6040,-122.3600,265,140,27,'ferry');ship(47.6120,-122.4050,95,140,27,'ferry');ship(47.6020,-122.3412,250,120,24,'ferry');ship(47.6270,-122.4050,330,225,32,'bulk');ship(47.5960,-122.3850,120,200,30,'bulk')
    waterfront(R)
    R.save('work/new_Extras.npz')
if __name__=='__main__':main()
