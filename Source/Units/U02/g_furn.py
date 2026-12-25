"""G: bedroom, office and hall furniture for U02. Unreal centimetres, front faces +Y, origin on the floor at the actor pivot.
blender -b --factory-startup -P g_furn.py [-- NAME ...]"""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_f=sys.argv;exec(open(D+'/g_rooms.py',encoding='utf-8').read().split('\nALL=dict(')[0])
class F(R):
    def cu(s,w,d,h,m,x,y,z,rx=0,ry=0,rz=0,**k):return s.cushion(w*K,d*K,h*K,m,(x*K,-y*K,z*K),(rx,ry,-rz),**k)       # rx>0 lifts the back edge
    def pi(s,w,h,t,m,x,y,z,rx=0,ry=0,rz=0,**k):return s.pillow(w*K,h*K,t*K,m,(x*K,-y*K,z*K),(rx,ry,-rz),**k)
    def tb(s,m,P,zb,shrink,flare,lean,th,yc=0):return s.tub(m,[(x*K,-y*K,z*K) for x,y,z in P],zb*K,shrink,flare,lean,th*K,yc=-yc*K)
    def surf(s,fn,nu,nv,m,th=.1,uw=False):                   # fn(u,v)->(x,y,z) cm; solid sheet
        v=[];f=[]
        for j in range(nv+1):
            for i in range(nu+1):
                x,y,z=fn(i/nu,j/nv);v.append((x*K,-y*K,z*K))
                if i and j:c=j*(nu+1)+i;q=(c-nu-2,c-nu-1,c,c-1);f.append(q[::-1] if uw else q)
        return s.raw(v,f,m,True,[('SOLIDIFY',dict(thickness=th*.01,offset=0))])
    def bk(s,x,y,z,w,d,h,m,rz=0,flat=True):                  # one book: flat stack, or upright with the spine to +Y
        s.b(-w/2,w/2,-d/2,d/2,0,h,m,.12,rz,(x,y,z))
from mathutils import noise as _n
def wrinkle(X,Y,f,h,z):                                    # soft cloth creases, roughly 0..h
    q=Vector((X*f,Y*f*1.25,z));q=q+.8*_n.noise_vector(q*.7);return h*(.75*min(1.6,_n.ridged_multi_fractal(q,.9,2.05,3,1.,1.6))-.45)
ns=lambda x,y,t:sin(1.7*x+2.3*y+t)*.5+sin(3.1*x-1.9*y+2*t)*.3+sin(5.3*x+4.7*y+3*t)*.2
COV=['M_B_CoverWhite']*3+['M_B_CoverSand']+['M_B_CoverWhite','M_B_CoverInk','M_B_CoverRed','M_B_CoverBlue','M_B_CoverGreen','M_B_CoverSand','M_B_CoverWhite','M_B_CoverInk','M_B_CoverGrey','M_B_CoverMustard']
def bed():                                                  # headboard at -Y
    s=F('SM_B_Bed');w=84
    s.b(-w,w,-109.5,-107,20,80,'M_B_Birch',.3);s.b(-79,79,-107,106,17.5,20.3,'M_B_Birch',.25);s.b(-66,66,-100,88,3,17.5,'M_B_CoverInk',.3)
    for x in(-66,60):
        for y in(-100,80):s.b(x,x+6,y,y+6,0,3,'M_B_CoverInk',.1)
    s.cu(144,198,22,'M_B_Sheet',0,-4,32,n=9,seg=24)
    a=77;r=9;zt=48.5                                        # duvet: dropped cloth with folds
    def cloth(x0,y0,half,drop,seed,amp):
        q=abs(x0);sg=1 if x0>=0 else -1;flat_=half-r;arc=r*pi/2
        if q<=flat_:x=q;h=0
        elif q<=flat_+arc:t=(q-flat_)/r;x=flat_+r*sin(t);h=-r*(1-cos(t))
        else:x=half;h=-r-(q-flat_-arc)
        return sg*x,h,(1 if q>flat_+arc else 0)
    def duvet(u,v):
        S=a-r+r*pi/2+17;X=(2*u-1)*S;L0=-52;L1=102;Y=L0+(L1-L0+17+3)*v;x,hx,sx=cloth(X,Y,a,17,1,1)
        yy=max(Y,0);y,hy,sy=(Y,0,0) if Y<0 else cloth(yy,0,L1,17,1,1);h=hx if hx<hy else hy
        g=max(0,1-(abs(X)/S)**6);puff=5.2*g*(1-max(0,(Y-70)/60)**2 if Y>70 else 1)
        fold=wrinkle(X,Y,.016,3.4,2)
        z=zt+h+puff+fold*(1 if not(sx or sy) else .35);w_=2.4*sin(.13*Y+.8*sin(.05*Y))*sx+0;x+=(1 if x>=0 else -1)*w_*sx;y+=2.2*sin(.12*X+1)*sy
        return x,y,max(z,19.5+1.2*sin(.2*X+.17*Y))
    s.surf(duvet,150,130,'M_B_Duvet',1.6)
    def sheet(u,v):                                        # turned-back top sheet
        S=a-r+r*pi/2+20;X=(2*u-1)*S;Y=-66+30*v+4*sin(2.4*X/S+.5)*v;x,h,sx=cloth(X,Y,a+1.5,0,1,1);puff=5.4*max(0,1-(abs(X)/S)**6)
        cr=wrinkle(X,Y,.035,1.5,7)
        return x+(1 if x>0 else -1)*sx*1.6*sin(.3*Y),Y,max(20,zt+3.4+h+puff+cr*(1 if not sx else .4)-6*max(0,(.12-v)/.12))
    s.surf(sheet,150,44,'M_B_Sheet',.5)
    for x,y,z,rx,rz,sd in((-38,-91,60,-40,5,1),(38,-89,59,-36,-6,2)):s.cu(68,44,17,'M_B_Sheet',x,y,z,rx,0,rz,n=3.2,crown=2.0*K,wr=1.5*K,seg=54,seed=sd)
    s.finish()
def bedrug():
    s=F('SM_B_BedRug');s.b(-131,131,-83,83,0,1.7,'M_B_CreamRug',.4);s.finish()
def legs(s,m,P,r=.95):
    for a,c in P:s.r([(*a,r),(*c,r)],m,12)
def bedchair():
    s=F('SM_B_BedChair')
    s.tb('M_B_Tweed',[(0,-33,90),(15,-32.6,89.4),(24.5,-29.5,86),(29.5,-22,72),(33.5,-10,58),(35.5,6,54),(35,21,49.5),(30.5,32,41.5)],27,.55,.05,.16,4.2,yc=2)
    s.cu(62,62,13,'M_B_Tweed',0,3,37,-3,n=4,crown=1.2*K,seg=44);s.cu(53,40,4.5,'M_B_Tweed',0,-24,66,-79,n=4,crown=.6*K,seg=30)
    P=[((x*33,30,0),(x*30,25,33)) for x in(-1,1)]+[((x*30,-31,0),(x*26,-22,33)) for x in(-1,1)];legs(s,'M_B_Steel',P)
    for x in(-1,1):s.r([(x*30,25,32.5,.95),(x*27,-22,32.5,.95)],'M_B_Steel',12);s.r([(x*31.4,27.5,17,.8),(x*28.2,-26.8,17,.8)],'M_B_Steel',12)
    s.r([(-30,25,32.5,.95),(30,25,32.5,.95)],'M_B_Steel',12);s.finish()
def bedlamp(pole,head):                                    # pole and shade positions relative to the actor, in its own frame
    s=F('SM_B_BedLamp');m='M_B_Nickel';x,y=pole;hx,hy=head;s.l([(13,0),(13.2,.3),(13.2,1.3),(12.6,1.7),(1.2,1.9)],m,x,y,0,56)
    L=math.hypot(hx-x,hy-y);d=((hx-x)/L,(hy-y)/L);q=lambda t,z,r=.85:(x+d[0]*t,y+d[1]*t,z,r)
    pts=[q(0,1.5),q(0,122)]+[q(3.2*(1-cos(t)),122+3.4*sin(t)) for t in(.4,.8,1.2)]+[q(L*.35,128.6),q(L*.62,133),q(L*.8,133.6),q(L*.93,131),q(L*.99,126),q(L,120)]
    s.r(pts,m,14);s.r([(hx,hy,121,1.3),(hx,hy,117,1.5)],m,20);pr=[(6.6,118.5),(7.4,117.8),(12.2,98.2),(11.9,98.2),(7,117.2),(.01,117.4)]
    s.l(pr[::-1],m,hx,hy,0,56);s.l([(3,104),(3.2,107),(2.4,111),(1.6,115)],'M_B_CoverWhite',hx,hy,0,24);s.finish()
def books(s,x0,x1,yf,z,hmax,rng,fill=1.):                   # upright books with spines at yf (toward +Y)
    x=x0
    while x<x0+(x1-x0)*fill:
        t=rng.uniform(1.5,4.2);h=min(hmax,rng.uniform(17,27));d=rng.uniform(13,19)
        if x+t>x1:break
        s.b(x+.05,x+t-.05,yf-d-rng.uniform(0,2),yf-rng.uniform(0,1.2),z,z+h,rng.choice(COV),.12)
        if rng.random()<.5:s.b(x+.25*t,x+.75*t,yf-1.3,yf+.02,z+h*.2,z+h*.7,rng.choice(COV),0) if 0 else None
        x+=t
def bedshelf():                                            # three bays, leaning ash uprights, white shelves
    s=F('SM_B_BedShelf');rng=random.Random(11);X=[-108,-36,36,108]
    for x in X:
        s.raw([((x+a)*K,-(y)*K,z*K) for z,yy in((0,20.5),(172,3.5)) for a,y in((-1.6,yy-4.6),(1.6,yy-4.6),(1.6,yy),(-1.6,yy))],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],'M_B_AshPale',False,[('BEVEL',dict(width=.25*.01,segments=2))])
        s.b(x-1.6,x+1.6,-20.5,-16,0,170,'M_B_AshPale',.25)
    Z=[12,40,72,103,133,162]
    for k in range(3):
        a,c=X[k]+1.8,X[k+1]-1.8
        for i,z in enumerate(Z):
            yf=20.5-17*z/172+2.5;s.b(a-1.5,c+1.5,-16,yf,z,z+1.3,'M_B_ShelfWhite',.2);s.b(a-1.5,c+1.5,yf-.9,yf,z-2.2,z+1.3,'M_B_ShelfWhite',.2)
    box=lambda x,z,w=33,h=17:(s.b(x,x+w,-14,16,z,z+h,'M_B_ShelfWhite',.4),s.b(x-.3,x+w+.3,-14.3,16.3,z+h-2.5,z+h,'M_B_ShelfWhite',.3),s.l([(1.2,0),(1.2,.3)],'M_B_CoverInk',0,0,0,4) if 0 else None,s.r([(x+w/2,15.9,z+h*.55,1.5),(x+w/2,16.4,z+h*.55,1.5)],'M_B_CoverInk',20))
    s.mx=True                                              # contents below are written with +X at the mirror end
    for x in(38.5,1.0,-34.5):
        for z in(13.3,):box(x,z);[box(x,z+17.5,33,8.5)] if 0 else None
    s.b(74,76.8,-10,13,13.3,33,'M_B_CoverInk',.1);[s.b(76+i*3,78.4+i*3,-9,13,13.3,35-i%2*2,'M_B_CoverInk',.1) for i in range(8)]
    for k,(i,fl) in enumerate(((1,.95),(2,.9),(3,.62))):books(s,39,105,17-3*i,Z[i]+1.3,26,rng,fl)
    for i,fl in((1,.55),(2,.35),(3,.95)):books(s,-34,34,17-3*i,Z[i]+1.3,26,rng,fl)
    for i,fl in((1,.95),(2,.5),(3,.4)):books(s,-106,-39,17-3*i,Z[i]+1.3,26,rng,fl)
    for x in(12,21):s.b(x,x+8,-9,16,Z[1]+1.3,Z[1]+28,'M_B_ShelfWhite',.3);s.b(x+2,x+6,15.9,16.1,Z[1]+8,Z[1]+11,'M_B_CoverInk',0)
    for x in(-52,-61):s.b(x,x+8,-9,13,Z[2]+1.3,Z[2]+28,'M_B_ShelfWhite',.3)
    s.b(-85,-58,-8,11,Z[1]+1.3+0,Z[1]+1.4,'M_B_CoverSand',0);s.b(-20,2,-6,12,Z[2]+1.3,Z[2]+7,'M_B_CoverBlue',.3)
    for j,(w,h,m) in enumerate(((33,2.6,'M_B_CoverWhite'),(31,2.2,'M_B_CoverInk'),(28,1.8,'M_B_CoverWhite'),(24,1.6,'M_B_CoverGrey'))):s.bk(76,-2,Z[4]+1.3+[0,2.6,4.8,6.6][j],w,23,h,m,3*j-4)
    s.bk(12,-1,Z[4]+1.3,24,17,1.6,'M_B_CoverWhite');s.bk(12,-1,Z[4]+2.9,22,16,1.4,'M_B_CoverSand',4);s.b(-28,-12,-8,4,Z[4]+1.3,Z[4]+19,'M_B_ShelfWhite',1);s.b(-90,-58,-10,6,Z[4]+1.3,Z[4]+14,'M_B_CoverWhite',.4)
    f=lambda u,v:(-78+16*cos(pi*u)*(1-.0*v),-6+14*(v-.5),Z[5]+1.4+13*sin(pi*u)**.8);s.surf(f,28,4,'M_B_ShelfWhite',.8)      # curved white object on top
    s.finish()
def bednight():                                            # world coordinates relative to BR1-05: drum table, branches, bowl
    s=F('SM_B_Nightstand');s.l([(24.5,0),(25,.4),(25,1.2),(24.6,1.6)],'M_B_ShelfWhite',0,0,0,64)
    def drum(u,v):t=math.radians(90+48)+math.radians(360-96)*u;return 25*cos(t),25*sin(t),1.5+45.5*v
    s.surf(drum,60,2,'M_B_ShelfWhite',1.4);s.l([(24,22),(24,23.4)],'M_B_ShelfWhite',0,0,0,48);s.l([(25.3,46.6),(25.8,47),(25.8,48.8),(25.3,49.2)],'M_B_AshPale',0,0,0,72);s.l([(25.95,46.4),(25.95,48)],'M_B_ShelfWhite',0,0,0,64)
    s.bk(0,3,23.5,18,24,2,'M_B_CoverInk',5);s.bk(0,3,25.5,17,22,1.6,'M_B_CoverWhite',-4)
    s.l([(3,0),(6.2,1.2),(8.4,4.4),(8.2,6.8),(7.4,8.2),(7,8),(7.6,6.4),(7.4,4.6),(5,1.8),(.01,1.4)],'M_B_Porcelain',6,-5,49.2,48);s.b(-15,-9,4,12,49.2,50.6,'M_B_CoverInk',.4);s.b(-9,-3,-14,-8,49.2,57,'M_B_CoverWhite',.8)
    vx,vy=31,-10;s.l([(6,0),(8,1),(8.6,8),(8.4,24),(6.5,31),(3.4,35),(3.2,41),(3.9,42),(3.0,41.5),(2.6,35)],'M_B_Porcelain',vx,vy,0,56);rng=random.Random(6)
    for i in range(6):
        a=rng.uniform(0,6.3);e=rng.uniform(12,36);h=rng.uniform(72,112);p0=Vector((vx,vy,36));p1=Vector((vx+e*.35*cos(a),vy+e*.3*sin(a)*.5,(36+h)/2+8));p2=Vector((vx+e*cos(a),vy+e*.4*sin(a),h));s.r([(*p0,.45),(*p1,.38),(*p2,.2)],'M_B_Twig',7)
        for k in range(13):
            t=rng.uniform(.25,1);c=p1.lerp(p2,t)+Vector([rng.uniform(-3,3) for _ in 'xyz']);s.r([(*p1.lerp(p2,t),.12),(*c,.1)],'M_B_Twig',5);s.cu(2.6,2.6,2.0,'M_B_CoverWhite',*c,n=2.2,seg=6)
    s.finish()
def bedstool():                                            # stool with books and the oval white panel lamp
    s=F('SM_B_BedStool');s.l([(17.8,42.6),(18.2,43),(18.2,44.4),(17.8,44.8)],'M_B_AshPale',0,0,0,64)
    for k in range(3):
        a=math.radians(90+120*k);c,d=cos(a),sin(a);s.r([(17*c,17*d,0,1.5),(11*c,11*d,42.7,2.2)],'M_B_ShelfWhite',12)
    for j,(w,h) in enumerate(((23,2.4),(22,2),(20,1.8))):s.bk(1,4,44.8+[0,2.4,4.4][j],w,16,h,'M_B_CoverWhite',6*j-5)
    s.r([(0,-7,44.8,4),(0,-7,58,4)],'M_B_ShelfWhite',28)
    for a,c,y,z in((14.5,24,-9.5,71),(8.5,13.5,-6.2,66)):
        f=sq(1,1,2.6);s.rings([[((f(i/72)[0]*(a+q))*K,-(y+o)*K,(z+f(i/72)[1]*(c+q))*K) for i in range(72)] for o,q in((-1.1,-.6),(-.7,0),(.7,0),(1.1,-.6))],'M_B_ShelfWhite')
    s.finish()
# ------------------------------------------------------------------ office
def desk():                                                # window end is -X
    s=F('SM_B_Desk');W='M_B_DeskWhite';s.b(-74,74,-37,37,73.6,76.2,W,.35)
    for x in(-58,58):
        s.b(x-4.5,x+4.5,-34,34,0,3.4,W,.8);s.b(x-4,x+4,-5,3,3.2,45,W,.5);s.b(x-3.2,x+3.2,-4.2,2.2,44,72,W,.5);s.b(x-3,x+3,-30,30,71,73.7,W,.3)
    s.b(-58,58,-4,2,69,73,W,.3);s.b(-50,22,-2,30,76.2,76.6,'M_B_Mat',.1);s.b(30,38,31,36,70.6,73.6,W,.5)
    # monitor on an arm, gently curved
    def scr(u,v):x=(u-.5)*89;return x-20,-21+x*x*.0022*1,97+38*v
    s.surf(scr,24,2,'M_B_Bezel',1.6);s.surf(lambda u,v:((u-.5)*87-20,-20.05+((u-.5)*87)**2*.0022,98+36*v),24,2,'M_B_Screen',.06);s.b(-32,-8,-26,-22,106,126,'M_B_Bezel',1)
    s.r([(-20,-33,76,2.2),(-20,-33,112,2.2)],W,20);s.b(-23,-17,-33,-24,110,116,W,.8);s.l([(4.5,0),(4.5,1.6)],W,-20,-33,76.2,32);s.b(-26,-14,-23,-19,135.6,138.6,'M_B_CoverInk',.6);s.r([(-23.5,-19.2,137.2,.9),(-23.5,-18.6,137.2,.9)],'M_B_Screen',14)
    # keyboard, mouse, cup, laptop on a stand, boom with microphone
    s.b(-46,-14,2,14,76.6,78.4,'M_B_CoverGrey',.4)
    for r_ in range(4):
        for c in range(14):s.b(-45+c*2.2,-43.1+c*2.2,3+r_*2.7,5.2+r_*2.7,78.3,78.9,'M_B_CoverInk',.1)
    s.cu(6.4,11,3.8,'M_B_CoverInk',11,17,78.3,n=2.6,seg=14);s.l([(3.2,0),(3.9,9),(3.7,9),(3.1,.6)],'M_B_Coffee',4,-8,76.2,28)
    lx=45;s.b(lx-13,lx+13,-14,10,76.2,76.9,'M_B_CoverGrey',.3)
    for q in(-9,9):s.r([(lx+q,8,77,.6),(lx+q,-8,90,.6)],'M_B_CoverGrey',8)
    xf=(lx,-6,91);s.surf(lambda u,v:(lx+(u-.5)*34,-14+24*v*.93,95-8*v),2,2,'M_B_CoverGrey',1.4);s.surf(lambda u,v:(lx+(u-.5)*30,-11+11*v,95-4.0*v),2,2,'M_B_CoverInk',.35);s.surf(lambda u,v:(lx+(u-.5)*34,-14.5-6*v,95.5+22*v),2,2,'M_B_CoverGrey',.8,True);s.surf(lambda u,v:(lx+(u-.5)*32.6,-14.1-5.7*v,96.5+20.4*v),2,2,'M_B_Screen',.1)
    s.r([(20,-34,76,1.5),(20,-34,100,1.5)],'M_B_CoverInk',14);s.r([(20,-34,99,1.1),(2,-20,104,1.1)],'M_B_CoverInk',12);s.r([(2,-20,104,1.1),(-22,-9,99.5,1.1)],'M_B_CoverInk',12);s.r([(-22,-9,99,1),(-22,-9,103,1)],'M_B_CoverInk',12);s.r([(-22,-9,103,2.4),(-22,-9,112,2.5),(-22,-9,114,2.5),(-22,-9,117.5,2.2),(-22,-9,119,1)],'M_B_CoverInk',24)
    # white printer shelf under the window end
    for x in(-73,-38):
        for y in(-28,14):s.b(x,x+1.8,y,y+1.8,0,58,W,.2)
    for z in(9,34,57):s.b(-73,-36.2,-28,15.8,z,z+1.6,W,.2)
    s.b(-69,-41,-24,10,35.6,53,'M_B_CoverInk',1);s.b(-66,-46,-22,6,10.6,26,'M_B_CoverInk',1);s.finish()
def taskchair():
    s=F('SM_B_TaskChair');W='M_B_ChairGrey'
    def prof(t):                                           # seat front edge to back top, side view (y forward, z up)
        P=[(25,43),(21,46.6),(8,45.2),(-8,44.2),(-18,47),(-23.5,55),(-25,66),(-25.5,78),(-29,90),(-33,99)];n=len(P)-1;q=t*n;i=min(n-1,int(q));f=q-i;g=lambda k:P[max(0,min(n,k))]
        return [.5*(2*g(i)[c]+(g(i+1)[c]-g(i-1)[c])*f+(2*g(i-1)[c]-5*g(i)[c]+4*g(i+1)[c]-g(i+2)[c])*f*f+(3*g(i)[c]-g(i-1)[c]-3*g(i+1)[c]+g(i+2)[c])*f**3) for c in(0,1)]
    wd=lambda t:24.5-1.5*(t<.08)-4*max(0,(.5-abs(t-.52))/.5)**2*(1 if .3<t<.8 else .6)-(8*((t-.72)/.28)**1.6 if t>.72 else 0)
    def sh(u,v):x=(2*u-1);y,z=prof(v);w=wd(v);c=x*x*(5 if v>.42 else 3.2);k=min(1,max(0,(v-.3)/.2));return x*w,y+c*k,z+c*(1-k)
    s.surf(sh,20,46,'M_B_Mesh',.5)
    for sg in(-1,1):s.r([(*(lambda p:(p[0],p[1],p[2]))(sh((1+sg)/2,j/40)),1.25) for j in range(41)],W,10)
    for e in(0,1):s.r([(*sh(i/14,e),1.25) for i in range(15)],W,10)
    s.r([(0,-24.5,57,2.2),(0,-28,64,2.0),(0,-30,78,1.7),(0,-30,88,1.4)],W,14);s.r([(-20,-23,72,1.1),(0,-29.5,74,1.6),(20,-23,72,1.1)],W,12)
    s.b(-11,11,-12,12,37,42.5,W,2);s.r([(-20,2,43.5,1.6),(-8,0,40,2.2),(8,0,40,2.2),(20,2,43.5,1.6)],W,12);s.r([(0,-10,41,2.6),(0,-20,46,2.6),(0,-24.5,57,2.3)],W,14)
    s.r([(0,0,12,2.6),(0,0,37,2.6)],'M_B_CoverInk',24);s.l([(4.6,7),(4.4,13),(3,14.5)],W,0,0,0,32)
    for k in range(5):
        a=math.radians(90+72*k);c,d=cos(a),sin(a);s.r([(3*c,3*d,11,2.4),(16*c,16*d,9.6,2.0),(31*c,31*d,7.4,1.5)],W,12)
        x,y=31*c,31*d;s.r([(x,y,8,.8),(x,y,4,.8)],'M_B_CoverInk',10)
        for q in(-1,1):s.r([(x-d*q*.5,y+c*q*.5,2.9,2.9),(x-d*q*2.3,y+c*q*2.3,2.9,2.8)],'M_B_CoverInk',20)
    s.finish()
def wing():
    s=F('SM_B_WingChair');m='M_B_HeatherGrey'
    s.tb(m,[(0,-27,54),(14,-26.5,54),(25,-22,53.5),(33,-9,52.5),(37,8,50.5),(36,24,46.5),(29,36,41)],27,.62,.05,.12,4.0,yc=3)
    s.cu(66,64,11,m,0,7,38,-3,n=3.6,crown=1.0*K,seg=44)
    def back(u,v):                                         # tall faceted wing back, wide at the top
        x=2*u-1;w=25+13.5*min(1,v/.45)**.8-11*max(0,(v-.72)/.28)**2.4;ax=abs(x);fw=0 if ax<.42 else ((ax-.42)/.58)**1.15*15
        return x*w*(1-.03*fw/15),-22-13*v+fw*(.35+.65*min(1,v*1.8))*(1 if v<.9 else 1-.15*(v-.9)/.1),42+63*v-5*ax**4*max(0,v-.6)/.4
    s.surf(back,56,40,m,3.6,True)
    for x in(-1,1):s.prism((x*30*K,-29*K,0),(x*25*K,-22*K,31*K),3.4*K,3.4*K,'M_B_Oak',.03);s.prism((x*27*K,28*K,0),(x*22*K,20*K,31*K),3.4*K,3.4*K,'M_B_Oak',.03);s.b(x*24-1.5,x*24+1.5,-20,22,27.5,30.5,'M_B_Oak',.3)
    s.b(-24,24,20.6,23.6,27.5,30.5,'M_B_Oak',.3)
    s.pi(46,28,12,'M_B_Ivory',2,-7,56,-24,4,0,seed=3);rx=math.radians(-24)
    for i in range(22):                                    # soft ribs
        u=(i+.5)/22*2-1
        def rib(t,u=u):
            y=t;g=max(0,(1-u*u)*(1-y*y));X=23*u*(1-.075*(1-y*y)*u*u);Y=6*g**.4+.45;Zz=14*y*(1-.075*(1-u*u)*y*y);return 2+X,-7+Y*cos(rx)-Zz*sin(-rx),56+Zz*cos(rx)+Y*sin(-rx)*-1
        s.r([(*rib(-.93+1.86*j/8),.42) for j in range(9)],'M_B_Ivory',6)
    s.finish()
def readlamp(head):                                        # actor frame; head centre relative to the pivot
    s=F('SM_B_ReadLamp');m='M_B_Putty';hx,hy=head;L=math.hypot(hx,hy);d=(hx/L,hy/L);bx,by=-d[0]*4,-d[1]*4;s.l([(12.4,0),(12.6,.3),(12.6,1),(12.2,1.3)],m,bx,by,0,64)
    q=lambda t,z,r=.95:(bx+d[0]*t,by+d[1]*t,z,r);T=L+4;s.r([q(0,1),q(0,62),q(-1.5,68),q(-9,94),q(-9.6,97.5),q(-8.4,100),q(-5,100.6),q(T,102.5)],m,16);s.r([(hx,hy,98.8,5.6),(hx,hy,99.2,6),(hx,hy,106,6),(hx,hy,106.4,5.6)],m,44);s.r([(hx,hy,106.3,1),(hx,hy,107.2,1)],m,18);s.r([(hx,hy,98.6,5),(hx,hy,98.75,5)],'M_B_CoverWhite',36);s.finish()
def offshelf():                                            # black steel, X braces front and back
    s=F('SM_B_OffShelf');m='M_B_BlackSteel';W,Dp=53,22;Z=[3,44,88,132]
    for x in(-W,W-1.6):
        for y in(-Dp,Dp-1.6):s.b(x,x+1.6,y,y+1.6,0,185,m,.1)
    for z in Z:s.b(-W,W,-Dp,Dp,z,z+2.4,m,.12)
    for q in((-W,W,-Dp,-Dp+1.6),(-W,W,Dp-1.6,Dp),(-W,-W+1.6,-Dp,Dp),(W-1.6,W,-Dp,Dp),(-20,-18.4,-Dp,Dp),(18.4,20,-Dp,Dp)):s.b(*q,182.6,185,m,.1)
    s.r([(-18,Dp-.4,184,.95),(24,Dp-.4,4,.95)],m,4);s.r([(18,-Dp+.4,184,.95),(-24,-Dp+.4,4,.95)],m,4)
    s.mx=True;z=Z[3]+2.4                                   # contents below are written with +X at the door end
    s.oval([(z,30,-1,6,5,8),(z+13,30,-1,14,11,8),(z+13.2,30,-1,13.4,10.4,8),(z+1.2,30,-1,5.6,4.6,8)],'M_B_ShelfWhite',6);s.oval([(z+6,30,-1,6,5,8),(z+20,30,-1,11,8.5,8),(z+20.2,30,-1,10.4,8,8)],'M_B_ShelfWhite',6)
    s.l([(13,0),(13.3,.3),(13.3,1.3),(12.8,1.6)],'M_B_CoverGrey',-28,0,z,56);V=(-28,0,z+1.6);n=112
    for sg in(0,):
        pr=[(5.5,0),(8.4,1.6),(10.2,6),(10,11),(7,16.5),(5.6,20),(6.2,24.5),(5.8,24.4),(5,20)]
        s.rings([[((V[0]+r_*(1+.035*cos(28*2*pi*i/n)*(r_>5))*cos(2*pi*i/n)*(1+.10*(c>18)))*K,-(V[1]+r_*(1+.035*cos(28*2*pi*i/n))*sin(2*pi*i/n)*(1-.3*(c>17)))*K,(V[2]+c-(3.2*abs(sin(2*pi*i/n))**2 if c>22 else 0))*K) for i in range(n)] for r_,c in pr],'M_B_Clay',(True,False))
    z=Z[2]+2.4;kn=(28,2,z+11.5);T=[]                        # knot cushion: one tube wound as a torus knot
    N=220
    for i in range(N):
        a=2*pi*i/N;r0=7.2+3.0*cos(4*a*1.0);p=Vector((r0*cos(3*a),r0*sin(3*a)*.92,5.6*sin(4*a)));T.append(p)
    RR=[]
    for i in range(N+1):
        p=T[i%N];t=(T[(i+1)%N]-T[(i-1)%N]).normalized();a=t.cross(Vector((.02,.03,1))).normalized();c=t.cross(a);RR.append([tuple((Vector((kn[0],-kn[1],kn[2]))+Vector((p.x,-p.y,p.z))+3.6*(cos(2*pi*k/16)*Vector((a.x,-a.y,a.z))+sin(2*pi*k/16)*Vector((c.x,-c.y,c.z))))*K) for k in range(16)][::-1])
    s.rings(RR,'M_B_KnotGrey',(False,False))
    s.bk(-24,0,z,34,25,3.2,'M_B_CoverWhite',2);s.bk(-25,0,z+3.2,29,21,3.6,'M_B_CoverInk',-5)
    z=Z[1]+2.4;s.b(32,45,-6,6,z,z+17,'M_B_ShelfWhite',3);s.b(-46,-14,-13,12,z,z+10,'M_B_Navy',.6);s.b(-46,-14,-13,12,z+10.3,z+13,'M_B_Navy',.6)
    s.cu(24,17,8,'M_B_CoverInk',8,2,z+4.2,n=2.6,seg=18);s.r([(8+9*cos(a),2+7*sin(a),z+8+2*sin(2*a),1.6) for a in[i*pi/8 for i in range(17)]],'M_B_CoverInk',10)
    z=Z[0]+2.4;s.cu(84,38,18,'M_B_Ivory',0,0,z+9.4,n=2.9,crown=1*K,seg=40)
    for i in range(9):                                     # line pattern drawn just above the pillow
        x=-34+i*8.4
        for sg in(-1,1):s.r([(x+t*7*sg*(1 if i%2 else -1),t*15*sg*1.0,z+18.9-7.2*(abs(t)**2.4)*1.0-7.5*(abs(x+t*7)/42)**3.2,.35) for t in(0,.25,.5,.75,.95)],'M_B_CoverInk',5)
    s.finish()
def mushroom():
    s=F('SM_B_Mushroom');s.l([(13.6,0),(14.2,.6),(14,4),(12,18),(9.2,29),(7.6,33),(7.6,35.2),(10,37),(17.6,38.6),(19.2,39.6),(19.2,41),(18.4,41.8),(17,41.9)],'M_B_GlossWhite',0,0,0,80)
    n=96;L=[]                                              # ribbed dome lamp with an arched opening
    for j in range(19):
        t=j/18;z=21.5*sin(t*pi/2);r_=11.2*cos(t*pi/2)**.62 if j<18 else .02;L.append([((3+r_*(1+.0*i))*K*0+(-3+r_*cos(2*pi*i/n))*K,-(-5+r_*.8*sin(2*pi*i/n))*K,(41.9+z+.0)*K) for i in range(n)])
    s.rings(L,'M_B_Cream');
    for j in range(1,17):t=j/18*pi/2*.98;s.r([(-3+11.35*cos(t)**.62*cos(a),-5+.8*11.35*cos(t)**.62*sin(a),41.9+21.5*sin(t),.32) for a in[i*2*pi/48 for i in range(49)]],'M_B_Cream',5)
    s.b(-6.6,.6,3.2,4.6,42,50,'M_B_CoverInk',2.5);s.b(8,14,6,7.4,42,50,'M_B_ShelfWhite',.4);s.finish()
def offdecor():                                            # world coordinates; leaning frames by the window
    s=F('SM_B_OffDecor')
    for k,(y,m) in enumerate(((-27.5,'M_B_AshPale'),(-31.5,'M_B_ShelfWhite'))):
        x0,x1=888-3*k,942-3*k;h=60-6*k;t=.12
        for a in((x0,x1,0,2.6),(x0,x1,h-2.6,h),(x0,x0+2.6,2.6,h-2.6),(x1-2.6,x1,2.6,h-2.6)):
            f=lambda z,o:y-5.5+z*t+o;s.raw([(x*K,-f(z,o)*K,z*K) for z in(a[2],a[3]) for x,o in((a[0],0),(a[1],0),(a[1],2.6),(a[0],2.6))],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],m,False)
        s.surf(lambda u,v:(x0+2+(x1-x0-4)*u,y-4.6+(2+(h-4)*v)*t,2+(h-4)*v),2,2,'M_B_CoverWhite' if k else 'M_B_CoverSand',.3)
    s.finish()
# ------------------------------------------------------------------ hall
def bench():
    s=F('SM_B_Bench');m='M_B_GreyOak';s.b(-76,76,-18,18,41.5,45,m,.3)
    for x in(-1,1):s.raw([((x*q+o)*K,-y*K,z*K) for z,q in((0,72),(41.6,66)) for o,y in((-2,-16.5),(2,-16.5),(2,16.5),(-2,16.5))],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],m,False,[('BEVEL',dict(width=.3*.01,segments=2))])
    s.cu(146,35,4.6,'M_B_FeltGrey',0,0,47,n=9,seg=30)
    for x in range(-60,61,20):s.b(x-.2,x+.2,-17,17,48.4,49.3,'M_B_CoverInk',0)
    s.bk(-40,0,49.3,24,16,.8,'M_B_CoverWhite',14);s.bk(-37,2,50.1,20,12,.5,'M_B_CoverWhite',-10);s.l([(6,0),(8,2.4),(7.7,2.4),(5.6,.5),(.01,.5)],'M_B_StoolSeat',-58,2,49.3,32)
    def shoe(x,y,rz,m,so='M_B_CoverWhite'):
        a=math.radians(rz);w=lambda p,q:(x+p*cos(a)-q*sin(a),y+p*sin(a)+q*cos(a))
        for z0,z1,k,mm in((0,2.4,1.,so),(2.2,5.4,.93,m)):
            L=[]
            for z,e in((z0,.97),(z0+.4,1),(z1-.5,1),(z1,.94)):
                r_=[]
                for i in range(40):
                    t=2*pi*i/40;u,v=14*cos(t),(4.6+.7*cos(t)-.6*sin(t*2)**2)*sin(t);g=w(v*k*e,u*k*e);r_.append((g[0]*K,-g[1]*K,z*K))
                L.append(r_[::-1])
            s.rings(L,mm)
        g=w(0,-4);s.cu(8.2,16,9.5,m,g[0],g[1],7.0,-10,0,rz,n=2.8,seg=14)
    shoe(-22,24,12,'M_B_CoverWhite');shoe(-9,25,4,'M_B_CoverWhite');shoe(26,0,3,'M_B_CoverInk','M_B_CoverInk');shoe(38,1,-4,'M_B_CoverInk','M_B_CoverInk');s.finish()
def halldecor():                                           # world: end-wall artwork (simplified) and entry mat
    s=F('SM_B_HallDecor');x=1193.8;y0,y1,z0,z1=-486,-410,86,204;s.b(x-3.4,x,y0,y1,z0,z1,'M_B_ArtPale',.15);n=12;h=(z1-z0-8)/n
    for i in range(n):
        z=z0+4+i*h;s.b(x-3.55,x-3.3,y0+2,y1-2,z+.8,z+h*.42,'M_B_ArtGreen',0)
        for k in range(4):
            c=y0+11+k*18+(9 if i%2 else 0)-3
            if c<y1-6:s.b(x-3.75,x-3.3,c-2.6,c+2.6,z+h*.42,z+h*.60,'M_B_ArtRed',.2);s.b(x-3.75,x-3.3,c+1.2,c+2.2,z+h*.56,z+h*.84,'M_B_ArtRed',.2);s.b(x-3.75,x-3.3,c-4.2,c-2.2,z+h*.50,z+h*.56,'M_B_CoverInk',0)
    s.b(1043,1130,-1019,-958,0,1,'M_B_Mat',.3)
    for i in range(14):s.b(1046+i*6,1048.4+i*6,-1016,-961,.95,1.15,'M_B_CoverGrey',0)
    s.finish()
# ------------------------------------------------------------------ bathroom and kitchen objects (world)
def towel(s,xw,yc,w,zt,h):                                  # folded over a bar near the wall at xw
    def f(u,v,d=1.5,L=1.):
        t=v*(h*(1+.72*L)+3);a=1.4+d
        if t<h:X,Z=xw-2.2-a,zt-h+t
        elif t<h+3:q=(t-h)/3*pi;X,Z=xw-2.2-a*cos(q),zt+1.6*sin(q)
        else:X,Z=xw-2.2+min(a,1.9),zt-(t-h-3)
        return X-.35*sin(9*u+.05*Z)*(1 if t<h else 0),yc+(u-.5)*w+.25*sin(.3*Z),Z
    s.surf(f,18,60,'M_B_Sheet',.7);s.surf(lambda u,v:f(.5+(u-.5)*.98,v*.98+.01,.8),18,60,'M_B_Sheet',.6)
    for k in range(3):s.b(xw-2.2-3.4,xw-2.2-2.9,yc-w/2+.3,yc+w/2-.3,zt-h+3+k*1.3,zt-h+3.6+k*1.3,'M_B_Sheet',.1)
def bathdecor():
    s=F('SM_B_BathDecor')
    def stool(x,y,rz):                                     # white bench with one arch below
        a=math.radians(rz);g=lambda u,v:(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
        def P(f,nu,nv,th):s.surf(lambda u,v:(lambda q:(*g(q[0],q[1]),q[2]))(f(u,v)),nu,nv,'S_U02_Porcelain',th)
        P(lambda u,v:((u-.5)*44,(v-.5)*26,43+3*(2*u-1)**2),16,2,2.2);P(lambda u,v:(17.5*cos(pi*(1-u))*(1-.12*sin(pi*u)),(v-.5)*24,3+37.5*sin(pi*u)**.62),32,2,2)
    stool(679,-618,84);bt=lambda x,y,z,m:(s.l([(3.2,0),(3.4,.4),(3.4,11.5),(2.8,13.4),(1.2,14.4),(1.2,16)],m,x,y,z,28),s.r([(x,y,z+16,.35),(x,y,z+18.6,.35)],'M_B_CoverInk',8),s.b(x-.7,x+3.4,y-.6,y+.6,z+18.3,z+19.4,'M_B_CoverInk',.2))
    bt(676,-617,44.3,'M_B_CoverInk');bt(680,-610,44.3,'M_B_CoverInk');bt(674,-625,44.5,'M_B_StoolSeat')
    x0,x1,y0,y1=752,804,-622,-540;s.b(x0,x1,y0,y1,.55,1.5,'M_B_Pages',.3)
    for i in range(20):y=y0+2+i*4.05;s.b(x0+.4,x1-.4,y,y+1.9,1.35,1.62,'M_B_CoverGrey',0)
    s.l([(10,0),(10.4,.4),(11.4,24),(11.6,24.4)],'S_U02_Porcelain',812,-649,.55,48);s.l([(11.9,0),(12,1),(11.4,2.4),(6,3.6),(.01,3.8)],'S_U02_Porcelain',812,-649,24.9,48);s.b(808.5,815.5,-638,-632,1,2.4,'M_B_Nickel',.5)
    s.l([(7,0),(7,1)],'M_B_Nickel',772,-650,.55,32);s.r([(772,-650,1,.5),(772,-650,42,.5)],'M_B_Nickel',10);[s.l([(2,0),(5.6,0),(5.6,9.6),(2,9.6)],'S_U02_Paper',772,-650,1.6+k*9.8,36) for k in(0,1)]
    z=87;vx,vy=893,-647;s.l([(4.8,0),(5.4,.8),(5.6,13),(4.6,17),(2.3,19.5),(2.1,25),(2.5,25.6),(1.9,25.2),(1.7,20)],'S_U02_Porcelain',vx,vy,z,48);rng=random.Random(3)
    for i in range(30):
        a=rng.uniform(0,6.28);e=rng.uniform(1,10);h=rng.uniform(40,53);p=(vx,vy,z+23);q=(vx+e*cos(a),vy+e*.7*sin(a),z+h);m=[(p[k]*.35+q[k]*.65) for k in range(3)];s.r([(*p,.12),(*m,.12)],'M_B_Twig',5);s.r([(m[k]+(q[k]-m[k])*t for k in range(3)) and (*[m[k]+(q[k]-m[k])*t for k in range(3)],w) for t,w in((0,.12),(.2,.36),(.5,.42),(.8,.3),(1,.1))],'M_B_Lavender',6)
    for x,y in((906,-650),(917,-645)):s.l([(4,0),(4.1,.3),(4.1,7),(3.9,7),(3.8,.6),(.01,.5)],'S_U02_ShowerGlass',x,y,z,36);s.l([(3.2,.7),(3.4,3.6),(.01,4.4)],'M_B_CoverWhite',x,y,z,20);s.l([(4.2,7),(4.3,7.3),(4.3,8.4),(4,8.7)],'M_B_StoolSeat',x,y,z,36)
    for x in(962,973):bt(x,-647,z,'M_B_CoverSand')
    for q in((984,1008,-655,-653.8),(984,1008,-640.2,-639),(984,985.2,-655,-639),(1006.8,1008,-655,-639),(984,1008,-655,-639)):s.b(*q,z+.1,z+(8 if q[3]-q[2]<2 or q[1]-q[0]<2 else 1),'M_B_ShelfWhite',.2)
    s.b(986,1006,-653,-641,z+1,z+6.2,'M_B_CoverSand',1.5)
    towel(s,1011.9,-581,24,136,40)
    s.b(1009.4,1010.6,-598,-562,131.4,132.6,'M_B_Nickel',.3);[s.b(1010,1012.3,yy-1,yy+1,131,133,'M_B_Nickel',.2) for yy in(-596,-564)]
    # main bathroom: two towels and a plain mat (assumed)
    s.b(885,940,-862,-812,.55,1.6,'M_B_Pages',.4);towel(s,1012,-857,42,120.5,46);bt(860,-950,87,'M_B_CoverSand');s.finish()
def kitdecor():
    s=F('SM_B_KitDecor');z=148.8                            # open shelf left of the wall cabinets
    s.cu(9,9,8,'S_U02_Porcelain',32,-575,z+4.4,n=3.4,seg=16);s.l([(4.6,0),(5.4,2),(3,9),(2.6,10.5),(5.4,18),(5.2,18)],'S_U02_ShowerGlass',44,-575,z,40);s.l([(3.1,8.6),(3.3,10),(3.1,12.4)],'M_B_StoolSeat',44,-575,z,30)
    z=197.3
    for x,r_,h in((31,5.6,14),(43,5.2,15.5)):s.l([(r_,0),(r_+.4,.8),(r_*.86,h*.86),(r_*.6,h),(1.2,h+1),(1.4,h+2.6),(.01,h+3)],'M_B_CoverInk',x,-576,z,36)
    s.r([(31,-570,z+4,1),(33,-560.5,z+7,.8),(33,-557.5,z+13,.6)],'M_B_CoverInk',10);s.finish()
def closet():                                              # walk-in: shelf tower, rails, dark clothes, basket, bedding
    s=F('SM_B_Closet');rng=random.Random(8);m='M_B_CoverInk';X0,X1,Y0,Y1=446.6,700,-966.4,-740.5
    s.b(X0,699,Y0,Y0+42,198,200,m,.2);s.b(X0,699,Y1-42,Y1,198,200,m,.2)
    for x in(X0+1,566,640):s.b(x,x+2,Y0,Y0+42,0,198,m,.2)
    for z in(40,80,120,160):s.b(566,642,Y0,Y0+42,z,z+2,m,.2)
    G=['M_B_CoverInk','M_B_CoverGrey','M_B_Navy','M_B_CoverWhite','M_B_CoverSand','M_B_CoverInk','M_B_Throw']
    def rail(x0,x1,y,z):
        s.r([(x0,y,z,1.3),(x1,y,z,1.3)],'M_B_Nickel',12);x=x0+4
        while x<x1-4:
            t=rng.uniform(2.6,5.2);h=rng.uniform(62,86);w=rng.uniform(19,23);ry=rng.uniform(-6,6);m2=rng.choice(G)
            s.raw([((x+a*t/2*k+rng.uniform(-.4,.4))*K,-(y+b_*w*q)*K,zz*K) for zz,q,k in((z-h,1.05,1.1),(z-22,1,1),(z-5,.86,.8),(z-2,.3,.5)) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3),(15,14,13,12)]+[(4*j+(i+1)%4,4*j+i,4*j+4+i,4*j+4+(i+1)%4) for j in range(3) for i in range(4)],m2,False,[('BEVEL',dict(width=.5*.01,segments=2))]);x+=t+rng.uniform(.3,1.6)
    rail(X0+4,564,Y0+24,190);rail(X0+4,564,Y0+24,100);rail(X0+6,694,Y1-24,190)
    for z in(42,82,122,162):
        for x in(571,592,613):s.b(x,x+18,Y0+6,Y0+38,z,z+rng.uniform(8,22),rng.choice(G),1.2)
    for x in(460,500,545,590,640):s.b(x,x+30,Y0+4,Y0+38,200,200+rng.uniform(14,30),rng.choice(G),1)
    s.l([(15,0),(17,2),(18.5,46),(18.8,47),(17.6,47),(16,4)],'M_B_StoolSeat',470,Y1-22,0,40);[s.cu(56,34,14,'M_B_CoverSand' if k%2 else 'M_B_CoverGrey',535,Y1-24,8+13*k,n=3,seg=20,wr=.5) for k in range(3)];s.b(505,640,-868,-810,0,1.2,'M_B_FeltGrey',.3);s.finish()
def swivel2():
    s=F('SM_B_Swivel2');I_=2.54
    s.tb('M_B_Boucle',[(0,-12.2*I_,30*I_),(6.5*I_,-11.6*I_,29.4*I_),(11.6*I_,-8.4*I_,27.4*I_),(13.9*I_,-3*I_,26*I_),(14.3*I_,3*I_,26*I_),(13.4*I_,8.4*I_,24.6*I_),(10.8*I_,12.4*I_,20.8*I_)],10.8*I_,.34,.16,.10,2.4*I_,yc=1*I_)
    s.cushion(25.5,23.5,6.2,'M_B_Boucle',(0,-2.0,15.0),(3,0,0),n=3.2,crown=.7,seg=40);s.lathe([(1.1,1.2),(1.1,11.2)],'M_B_Steel',24)
    for k in range(4):
        a=pi/4+k*pi/2;c,q=cos(a),sin(a);n=(-q,c);w=.62;v=[]
        for r_,z0,z1 in((.6,1.5,2.7),(13.6,.35,1.25)):v+=[(c*r_+n[0]*w*i,q*r_+n[1]*w*i,z) for z in(z0,z1) for i in(-1,1)]
        s.raw(v,[(0,1,3,2),(5,4,6,7),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],'M_B_Steel',False,[('BEVEL',dict(width=.1*I,segments=2))]);s.lathe([(.55,0),(.55,.4)],'M_B_Steel',14,c*13,q*13)
    s.pi(44,30,13,'M_B_PillowDark',3,-15,59,-26,3,0,seed=6);s.finish()
def textiles3():                                           # same poses as v2; new covers after 8695 and 8696
    src=open(D+'/b_build.py',encoding='utf-8').read().split('def textiles():')[1].split('def book(')[0].replace("'SM_B_Textiles_v2'","'SM_B_Textiles_v3'").replace("'Ivory',(38.7,2.9,24.8)","'Boucle',(38.7,2.9,24.8)").replace(",dots='Ink'","")
    g=dict(globals());exec('def textiles():'+src.replace('    p=W(725.3',"    dash(s);p=W(725.3",1),g);g['textiles']()
def dash(s):                                               # black stitches in columns on the back cream pillow
    w=h=19;t=5.6;xf=Matrix.Translation((42.1,10.6,25.6))@Euler([math.radians(q) for q in(-34.6,3.0,-59.3)]).to_matrix().to_4x4()
    for i in range(16):
        for j in range(26):
            u=-.93+1.86*i/15;y=-.95+1.9*j/25;g=max(0,(1-u*u)*(1-y*y));x=w/2*u*(1-.075*(1-y*y)*u*u);z=h/2*y*(1-.075*(1-u*u)*y*y)-.025*h*g
            for sg in(-1,1):Y=sg*(t/2*g**.40+.12*g*sin(6*u+4*y+8)+.03);s.box(x-.07,Y-.05,z-.17,x+.07,Y+.05,z+.17,'Ink',0,xf)
LAMPS=dict(bed=((0,0),(0,20)),read=(0,9))
def lamps():
    c=lambda loc,yaw,p:(lambda a,dx,dy:(dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a)))(math.radians(yaw),p[0]-loc[0],p[1]-loc[1])
    bedlamp(c((109,-927),109,(102,-953)),c((109,-927),109,(103,-930)));readlamp(c((1117.7,-143.1),9.6,(1103,-122)))
ALL=dict(bed=bed,bedrug=bedrug,bedchair=bedchair,lamps=lamps,bedshelf=bedshelf,bednight=bednight,bedstool=bedstool,desk=desk,taskchair=taskchair,wing=wing,offshelf=offshelf,mushroom=mushroom,offdecor=offdecor,bench=bench,halldecor=halldecor,bathdecor=bathdecor,kitdecor=kitdecor,closet=closet,swivel2=swivel2,textiles3=textiles3)
if os.path.basename(_f[_f.index('-P')+1])=='g_furn.py':
    import traceback
    for n in(_f[_f.index('--')+1:] if '--' in _f else ALL):
        try:ALL[n]()
        except Exception:print('BUILT FAIL',n,traceback.format_exc()[-600:].replace('\n',' | '))
