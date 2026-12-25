"""K: owner fixes to v7. Floyd shelving with its books, and four pieces rebuilt without the items the owner asked to remove.
blender -b --factory-startup -P k_models.py -- NAME ..."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_v=sys.argv;exec(open(D+'/j_models.py',encoding='utf-8').read().split('\nALLJ=dict(')[0])
CV={k:'M_B_Cover'+v for k,v in dict(W='White',K='Ink',R='Red',G='Green',B='Blue',Y='Mustard',S='Sand',A='Ochre',E='Grey',P='Pink',T='Teal',C='Cream',U='Sky').items()};CV['N']='M_B_Navy'
# ------------------------------------------------------------------ Floyd Shelving System, triple tall: 88 x 13 x 70.5 in. Front = +Y, photo left = -X
PT,PD=3.43,6.6                                              # post: plywood edge faces the front, ash veneer faces the sides
def upright(s,x,y0):
    x0=x-PT/2;s.b(x0,x0+.16,y0,y0+PD,0,179,'M_B_AshPost',0);s.b(x0+PT-.16,x0+PT,y0,y0+PD,0,179,'M_B_AshPost',0);n=9;w=(PT-.32)/n
    for i in range(n):s.b(x0+.16+i*w,x0+.16+(i+1)*w,y0+.02,y0+PD-.02,0,178.98,'M_B_PlyDark' if i%2==0 else 'M_B_PlyLight',0)
def bolt(s,x,y,z,d):s.cy((x,y,z),(d,0,0),[(.55,-.1),(.55,.12),(.42,.2),(.24,.2),(.2,.05),(.01,.05)],'M_B_Nickel3',20)
def shelfplate(s,a,c,z,fixed):
    m='M_B_ShelfWhite';g=.2;yb,yf=-20.5,12.5;p0,p1=yb+PD+g,yf-1.2-PD-g;o=1.15
    s.poly([(a+g,yb),(c-g,yb),(c-g,p0),(c+o,p0),(c+o,p1),(c-g,p1),(c-g,yf),(a+g,yf),(a+g,p1),(a-o,p1),(a-o,p0),(a+g,p0)],z-.28,z,m,.06)
    s.b(a+g,c-g,yf-.3,yf,z-3,z,m,.14);h=(z-4.6,z) if fixed else (z-.28,z+3.8)
    s.b(a+g,c-g,yb,yb+.28,*h,m,.1);s.b(a-o,a-o+.28,p0,p1,*h,m,.1);s.b(c+o-.28,c+o,p0,p1,*h,m,.1)
    if fixed:
        for x,d in((a,1),(c,-1)):                          # bolted tabs against the inside of each post
            for y0 in(yb,yf-1.2-PD):s.b(x,x+d*.28,y0+.6,y0+PD-.2,z-4.4,z-.2,m,.08);bolt(s,x+d*.28,y0+2.1,z-2.0,d);bolt(s,x+d*.28,y0+4.4,z-3.1,d)
        for x in(a+26,a+33):s.b(x,x+.35,yb+.27,yb+.31,z-3.6,z-1.7,'M_B_CoverInk',0)
def ub(s,x,z,t,h,d,m,ti=None,lean=0,yf=10.6):              # upright book: boards, spine, page block, plain title bar; pivots on the corner it leans over
    q=0 if lean<=0 else t;xf=Matrix.Translation(((x+q)*K,0,z*K))@Matrix.Rotation(math.radians(lean),4,'Y');bx=lambda x0,x1,y0,y1,z0,z1,m,e=0:s.box((x0-q)*K,-y1*K,z0*K,(x1-q)*K,-y0*K,z1*K,m,e*K,xf)
    c=min(.28,t*.2);bx(0,c,yf-d,yf-.05,0,h,m,.05);bx(t-c,t,yf-d,yf-.05,0,h,m,.05);bx(.02,t-.02,yf-.35,yf,0,h,m,.09);bx(c,t-c,yf-d+.35,yf-.35,.25,h-.3,'M_B_Pages')
    if ti:
        e_=(h*7.3+t*31)%1;L=[(.46+.12*e_,.84-.05*e_,.38,.62)]+([(.2+.1*e_,.4,.42,.58)] if e_>.45 else [])+([(.06,.1,.34,.66)] if e_<.6 else [])   # plain title, author and publisher marks
        for a,b_,w0,w1 in L:bx(t*w0,t*w1,yf-.05,yf+.012,h*a,h*b_,ti)
def row(s,x,z,spec,lean=0,seed=1):                         # spec: "W22 K19 ..." = colour, height, optional thickness after a slash
    r_=random.Random(seed);k=cos(math.radians(lean))
    for w in spec.split():
        m,_,t=w[1:].partition('/');h=float(m);t=float(t) if t else r_.uniform(1.7,3.1);c=w[0];ti={'W':'K','C':'K','S':'K','P':'W','Y':'K'}.get(c,'W');ti=r_.choice([ti,ti,'A' if c=='W' else ti,None]);ub(s,x,z,t-.06,h,min(19,h*.7)+r_.uniform(-.8,.8),CV[c],CV[ti] if ti else None,lean,10.6+r_.uniform(-.5,.3));x+=t/k
    return x
def fb(s,x,y,z,w,d,h,m,rz=0):                              # book lying flat, spine to the front
    q=lambda x0,x1,y0,y1,z0,z1,m,e=0:s.b(x0,x1,y0,y1,z0,z1,m,e,rz,(x,y,z));c=min(.3,h*.2);w/=2;d/=2
    q(-w,w,-d,d,0,c,m,.05);q(-w,w,-d,d,h-c,h,m,.05);q(-w,w,d-.35,d,.02,h-.02,m,.08);q(-w+.35,w-.35,-d+.35,d-.35,c,h-c,'M_B_Pages');q(-w*.7,w*.35,d-.05,d+.012,h*.32,h*.68,CV['W'] if m!=CV['W'] else CV['K'])
def bin_(s,x,z,w=27.5,h=14.5):                             # white lidded box with a round finger hole
    m='M_B_GlossWhite';cy=-3.2;b_=14.2;s.oval([(z+.02,x,cy,w/2-1.2,b_-1.,16),(z+.7,x,cy,w/2-.8,b_-.6,16),(z+h-2.7,x,cy,w/2-.15,b_-.15,16),(z+h-2.55,x,cy,w/2-.45,b_-.45,16),(z+h-2.35,x,cy,w/2-.45,b_-.45,16),(z+h-2.2,x,cy,w/2,b_,16),(z+h-.35,x,cy,w/2,b_,16),(z+h,x,cy,w/2-.4,b_-.4,16)],m,128)
    s.cy((x,cy+b_-.35,z+h*.62),(0,1,0),[(1.75,.2),(1.75,.42),(1.5,.45),(1.45,.3)],m,28);s.cy((x,cy+b_-.35,z+h*.62),(0,1,0),[(1.5,.1),(1.5,.36),(.01,.36)],'M_B_CoverInk',28)
def magfile(s,x,z,w=8.6):                                  # tall front, top slopes down to the back
    P=[(10.4,0),(10.4,28),(8.6,28),(-13.5,13.5),(-13.5,0)];v=[(q*K,-y*K,(z+h)*K) for q in(x,x+w) for y,h in P];s.raw(v,[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],'M_B_ShelfWhite',False,[('BEVEL',dict(width=.25*.01,segments=2))])
    s.b(x+1.5,x+w-1.5,10.38,10.45,z+6,z+8.8,'M_B_CoverInk',0)
IRL,IRT=(.82,-.57),math.radians(34.7)                      # Hue Iris (maker's drawing: 18.8 wide, 19.4 high, 20.4 deep): lean direction, tilt from upright
def iris(s,x,y,z):                                          # clear bowl on a flat, white band, white stem, recessed lit face with a round centre
    n=math.hypot(*IRL);lx,ly=IRL[0]/n,IRL[1]/n;A=Vector((lx*math.sin(IRT),ly*math.sin(IRT),cos(IRT)));c=Vector((x+lx*3.9,y+ly*3.9,z+14.5));m='M_B_GlossWhite'
    U_=Vector((-ly,lx,0));W_=A.cross(U_)
    def turn(P,mat,n_=96,flat=0,ring=0):                           # P=(radius, depth below the rim); flat trims the underside level with the shelf
        v=[];f=[]
        for r,d in P:
            for k in range(n_):
                q=2*pi*k/n_;p=c-A*d+(U_*cos(q)+W_*math.sin(q))*max(r,.02)
                v.append((p.x*K,-p.y*K,max(p.z,z+flat if flat else -1e9)*K))
        for i in range(len(P)-1+ring):                      # closed solids: the exporter works out which side is outside
            for k in range(n_):k2=(k+1)%n_;i2=(i+1)%len(P);f.append((i*n_+k2,i2*n_+k2,i2*n_+k,i*n_+k))
        if not ring:f+=[tuple(range(n_)),tuple(range((len(P)-1)*n_,len(P)*n_))]
        return s.raw(v,f,mat,True,[])
    turn([(7.9,1.0),(8.35,.75),(8.5,.15),(8.62,0),(8.75,.05),(8.85,.4),(9.15,2.4),(9.38,4.4),(9.37,4.55),(9.33,4.63),(9.24,4.66),(8.95,4.5),(8.0,1.3)],m,ring=1)
    turn([(.02,.95),(5.55,1.0),(5.68,1.12),(5.82,1.0),(8.45,.85),(8.4,1.6),(.02,1.6)],'M_B_HueGlow')
    turn([(.02,4.4),(9.0,4.4),(9.22,4.5),(9.26,4.66),(9.1,4.72),(8.2,5.15),(6.0,6.2),(3.4,6.8),(2.2,7.3),(1.65,8.2),(1.5,9.5),(1.5,14.2),(2.0,14.9),(2.1,15.3),(.02,15.35)],m,64,.35)
    turn([(.02,4.52),(9.28,4.52),(9.33,4.6),(9.4,6),(9.25,8),(8.7,10.1),(7.5,12.4),(5.6,14.3),(3.2,15.5),(.02,15.9)],'M_B_IrisGlass',96,.06)
    p=c-A*15.2;s.tube([(p.x,p.y,z+.8),(p.x-2,p.y+1.2,z+.35),(p.x-5.5,p.y+.4,z+.25),(p.x-7,p.y-5,z+.25),(p.x-6.4,-12.6,z+.25)],.22,'M_B_CoverWhite')
def bedshelf2():
    s=C_('SM_B_BedShelf2');X=[-110.04+73.36*i for i in range(4)];Z=[12.2+31.75*i for i in range(6)]
    for x in X:upright(s,x,-20.5);upright(s,x,12.5-1.2-PD)
    for x,d in((X[0]-PT/2,-1),(X[3]+PT/2,1)):               # bolt heads on the outside
        for z in(Z[0],Z[5]):
            for y0 in(-20.5,12.5-1.2-PD):bolt(s,x,y0+2.1,z-2.0,d);bolt(s,x,y0+4.4,z-3.1,d)
    A=[]
    for k in range(3):
        a,c=X[k]+PT/2,X[k+1]-PT/2;A.append(a)
        for i,z in enumerate(Z):shelfplate(s,a,c,z,i in(0,5))
    panel=lambda x,z:s.b(x,x+.25,-12,8.5,z,z+25,'M_B_CoverGrey',.08)
    a=A[0]                                                  # ---- mirror end
    z=Z[4];fb(s,a+27,-1,z,33,25,3,CV['W'],1);fb(s,a+27,-1,z+3,31,24,2.5,CV['K'],-2);fb(s,a+27.5,-1.5,z+5.5,27,21,1.4,CV['E'],2);fb(s,a+28,-1,z+6.9,24,17,3,CV['E'],-3)
    z=Z[3];row(s,a+4.2,z,'Y27/5.2 K26/2 E24.5/3.8 W24.5/3.8 E25/4.2 G23/3.6',-5,3);s.b(a+39,a+45,2,8,z,z+6.2,'M_B_CoverInk',.25);row(s,a+45.8,z,'C22/3 Y22/1.8 G21/1.8 K22.5/2.2 W24/3 R22/1.6 K23/2 E24/2 W26/2.6 W24/2 E23/1.8 C22/1.8',0,4)
    z=Z[2];x=row(s,a+1,z,'W27/6.6 W23/1.6 K22/1.6 P22/2 W23/2 C21/1.6 R22/2.4 K21/1.8 C20.5/2.2 G21.5/3.4 S20.5/3 E21/2.6 U22/2.2',0,5);panel(x+.4,z);ub(s,x+4.5,z,4.4,24,17,CV['W'],CV['K'],9);panel(x+13.4,z);row(s,x+13.8,z,'S21/1.6 P22/1.6 R22/2 E23/1.8 R22.5/2 W25/2.2 K24/1.8 W26/2.4 R25/1.6 W26/2.2 C25/1.8 T26/1.8 K24/1.4 U25/1.4',0,6)
    z=Z[1];row(s,a+3.6,z,'W24/2 K23.5/3 S23/2 K22.5/3 N23/3 E21/2.2 W21.5/2 C21/2 K21.5/2.4 Y22/2.6 W22.5/2 B23/2 W23/1.8 P22.5/2 P24/2.8 K24/2.6 W24/2.2',-5,7);s.l([(4.6,0),(5.4,.6),(5.8,6),(5.2,11),(3.4,13.6),(3.3,15),(3,15),(3.1,13.6),(.01,13)],'M_B_VaseMatte',a+57,-2,z,48)
    z=Z[0]
    for i in range(7):ub(s,a+5.5+i*2.5,z,2.2,21,14,CV['K'],None,-9,7.5+.3*i)
    for i in(0,1):bin_(s,a+53,z+i*14.6,28,14.5)
    a=A[1]                                                  # ---- middle
    z=Z[4];fb(s,a+17,2,z,27,19,1.7,CV['W'],2);fb(s,a+18,2,z+1.7,23,16,2.4,CV['C'],-2)
    R0,hc=8.4,18;cx,cy_=a+45,-3;H=[(cx+R0*cos(pi/6+i*pi/3),cy_+R0*sin(pi/6+i*pi/3)) for i in range(6)];s.poly(H,z,z+hc,'M_B_ShelfWhite',.15)      # white perforated hexagonal vase
    v=[];f=[]
    for i in range(6):
        p,q=Vector(H[i]),Vector(H[(i+1)%6]);t=(q-p).normalized();n=Vector((t.y,-t.x));n=n if n.dot((p+q)/2-Vector((cx,cy_)))>0 else -n
        for u_ in range(7):
            for w_ in range(14):
                c_=p+(q-p)*((u_+.5+.5*(w_%2))/7.5)+n*.03;o=len(v);v+=[((c_.x+t.x*.2*cos(j*pi/4))*K,-(c_.y+t.y*.2*cos(j*pi/4))*K,(z+1.6+w_*1.15+.2*sin(j*pi/4))*K) for j in range(8)];f.append(tuple(range(o,o+8)) if True else 0)
    dots=s.raw(v,f,'M_B_CoverGrey',False,[('SOLIDIFY',dict(thickness=.0003,offset=0))])
    z=Z[3];x=row(s,a+1.2,z,'K25/2.4 K24/2 E24/1.8 K23/2.6 K22.5/2.4 K22/2',0,8);panel(x+.3,z);ub(s,x+1.6,z,3,22,16,CV['R'],CV['W'],-0.01);panel(x+9,z);row(s,x+9.4,z,'B24/2 K23/2 W24/3 K23/2 C23.5/2.4 K24/2.4 P23/2 R23.5/1.8 K22/2 W23.5/2.4 T23/2 U23/1.8 K24/2.2 W25/2.4 W24.5/2 S24/2 N25/3',0,9)
    z=Z[2];s.b(a+15,a+30,-4,7,z,z+8.6,CV['B'],.25);[s.l([(q,0),(q,.03),(.01,.04)],CV['W'],a+15+dx,-4+dy,z+8.6,20) for dx,dy,q in((3,3,1),(6,7.5,.7),(9,3.5,1.1),(12.5,7,.9),(12,2.4,.6))];[s.cy((a+15+dx,7,z+dz),(0,1,0),[(q,-.1),(q,.03),(.01,.04)],CV['W'],20) for dx,dz,q in((3,5.6,.9),(6,2.8,.7),(9.4,5.4,1),(12.4,3,.8))]
    s.l([(3.3,0),(3.4,.2),(3.4,9.2),(3.55,9.3),(3.55,12.2),(3.4,12.5),(.01,12.5)],CV['S'],a+55,1,z,40)
    z=Z[1];row(s,a+1,z,'W23/2.6 C23/3 E23/2.6 T22.5/2.6 W22/1.8 W23/3 N22/1.8 W23.5/2.2 K24/3.4 W24/2.2 A22/2.4 E24/2 U23/3.2 B24/2.2 U23.5/2 W23/2 N24/2.4 B23/2.2',0,10);magfile(s,a+50.6,z);magfile(s,a+59.6,z)
    z=Z[0]
    for x in(a+14.5,a+41.5):
        for i in(0,1):bin_(s,x,z+i*14.6,25.5,14.5)
    s.r([(a+62.5,-16,z+4.6,4.5),(a+62.5,9,z+4.6,4.5)],'M_B_KnotGrey',36);s.r([(a+62.5,8.9,z+4.6,1),(a+62.5,9.06,z+4.6,1)],'M_B_CoverInk',16)
    a=A[2]                                                  # ---- window end
    z=Z[5];w0,w1=(7.5,6),(15,10.5);c0=(a+16,-4)            # folded white bowl and a round shade resting on it
    v=[((c0[0]+sx*w)*K,-(c0[1]+sy*d_)*K,(z+h)*K) for w,d_,h in((7,5.5,0),(15,10.5,12),(14.7,10.2,12),(6.7,5.2,.5)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];s.raw(v,[(3,2,1,0),(12,13,14,15)]+[(k*4+i,k*4+(i+1)%4,k*4+4+(i+1)%4,k*4+4+i) for k in range(3) for i in range(4)],'M_B_ShelfWhite',False)
    iris(s,a+45,0,z)
    z=Z[4];s.b(a+2,a+41,-10,8,z,z+13,'M_B_ShelfWhite',.3);s.b(a+1.8,a+41.2,-10.2,8.2,z+13,z+14,'M_B_AshPost',.12)
    z=Z[3];s.l([(3.9,0),(4.1,.4),(4.1,9.4),(3.9,9.6),(3.7,9.4),(3.7,1),(.01,.9)],CV['K'],a+42,3,z,40)
    for dx,dy,m in((1.6,.8,'K'),(-1.5,1,'B'),(.4,-1.6,'R'),(-.8,-.6,'W'),(2,-1,'Y')):s.r([(a+42+dx*.6,3+dy*.6,z+1.2,.4),(a+42+dx*1.5,3+dy*1.5,z+15,.4)],CV[m],8)
    s.l([(2.2,0),(2.4,.5),(2.3,3.4),(1.6,4.2),(2.3,5.2),(2.5,6.8),(1.7,8.4),(.01,8.9)],'M_B_WarmWood',a+31,4,z,36);row(s,a+48.4,z,'K22/2 R23/2.2 C23/2 W24/2.4 U24/2 K23.5/2.2 W25/2 N24.5/2 E24/2 T23/1.8',0,11)
    z=Z[2];row(s,a+1,z,'S22/2 R21.5/2.2 W22/2 P21.5/1.8 R22/2.2 W22.5/2 K22/2 R21/1.6 E21.5/2.2 K22/2 W21/1.8 E21/2',0,12);magfile(s,a+50.6,z);magfile(s,a+59.6,z)
    z=Z[1];row(s,a+1,z,'R22/2.6 N22/2.4 T22.5/2.2 E21/2 W22/2.2 U21.5/2.2 K21/2.4 K22/2 K23/3 E22/2 K22.5/2.4 K23/3 W23/2 K22/2 W23/2.6 K24/3 E23/2 K24/2.4 R23/1.8 W25/3 K24.5/2 W25/2.8 W24/2 T24/1.8 K23/2 W24.5/3',0,13)
    z=Z[0];s.b(-15,15,-13,13,0,6.8,CV['Y'],.2,2,(a+34,-3,z));s.b(-14,12,12.98,13.04,1.6,5.2,CV['N'],0,2,(a+34,-3,z));s.b(-15,15,-13,13,0,8,CV['G'],.2,-3,(a+34,-3,z+6.8));s.b(-13,11,12.98,13.04,2.4,5.6,CV['S'],0,-3,(a+34,-3,z+6.8));s.finish()
# ------------------------------------------------------------------ pieces rebuilt without the removed items
def cut(txt,a,b_):
    i=txt.index(a);j=txt.index(b_,i);return txt[:i]+txt[j:]
def run(src,name):g=dict(globals());exec(src,g);g[name]()
def slim(s,x0,y0):                                          # Room & Board Slim, 24 x 10 x 24 in, white steel; PC case 376 x 185 x 292 mm on the bottom shelf
    m='M_B_DeskWhite';w,d,h,q=61,25.4,61,1.9;x1,y1=x0+w,y0+d
    for x in(x0,x1-q):
        for y in(y0,y1-q):s.b(x,x+q,y,y+q,.3,h,m,.12);s.l([(.7,0),(.8,.1),(.8,.35)],'M_B_CoverGrey',x+q/2,y+q/2,0,16)
    for z in(12.4,45.8,h):
        s.b(x0+q-.05,x1-q+.05,y0+.02,y0+q-.02,z-q,z-.02,m,.12);s.b(x0+q-.05,x1-q+.05,y1-q+.02,y1-.02,z-q,z-.02,m,.12)
        for x in(x0,x1-q):s.b(x+.02,x+q-.02,y0+q-.05,y1-q+.05,z-q,z-.02,m,.12)
        s.b(x0+.5,x1-.5,y0+.5,y1-.5,z-.25,z,m,.08) if z<h else s.b(x0,x1,y0,y1,z-.3,z,m,.12)
    k='M_B_CoverInk';g='M_B_BlackSteel';L,W,H=37.6,18.5,29.2;cx,cy_=x0+w/2,y0+d/2;a,b_,c,e=cx-L/2,cx+L/2,cy_-W/2,cy_+W/2;z=12.4
    for x in(a+2,b_-5):
        for y in(c+1.2,e-3.2):s.b(x,x+3,y,y+2,z,z+.9,g,.2)
    s.b(a+.15,b_-.15,c+.15,e-.15,z+.8,z+H-.15,k,.5)
    for y0_,y1_ in((e-.3,e),(c,c+.3)):                      # side panels with a slotted vent field
        s.b(a,b_,y0_,y1_,z+.8,z+4.2,g,.1);s.b(a,b_,y0_,y1_,z+H-3.4,z+H,g,.1);s.b(a,a+2.4,y0_,y1_,z+4.1,z+H-3.3,g,.1);s.b(b_-2.4,b_,y0_,y1_,z+4.1,z+H-3.3,g,.1);n=26;p=(L-4.8)/n
        for i in range(1,n):s.b(a+2.4+i*p-.28,a+2.4+i*p+.28,y0_,y1_,z+4.1,z+H-3.3,g,.08)
    s.b(b_-.3,b_,c+.3,e-.3,z+.8,z+H,g,.12);s.b(a,a+.3,c+.3,e-.3,z+.8,z+H,g,.12);s.cy((b_,cy_+5.4,z+H-4),(1,0,0),[(.75,-.05),(.75,.08),(.6,.14),(.01,.14)],'M_B_CoverGrey',24);s.b(b_-.02,b_+.05,cy_+3.2,cy_+4.1,z+H-4.2,z+H-3.85,k,0)
    s.b(a+.3,b_-.3,c+.3,e-.3,z+H-.3,z+H,g,.12)
def desk2():                                                # no microphone or boom arm; Slim table stands clear of the desk legs
    t=open(D+'/g_furn.py',encoding='utf-8').read();t='def dk():'+t.split('def desk():')[1].split('def taskchair():')[0];t=t.replace("F('SM_B_Desk')","C_('SM_B_Desk2')");i=t.index("    s.r([(20,-34,76,1.5)");run(t[:i]+"    slim(s,-46,-35.6)\n    s.finish()\n",'dk')
# ------------------------------------------------------------------ kitchen: left end clears the window ledge (edge at x 22.3); shelf pieces stay inside the open cabinet (25.2 to 52)
def kitcab3():
    t=open(D+'/j_models.py',encoding='utf-8').read().split('def kitcab2():')[1].split('def faucet2():')[0].replace('SM_B_KitCab2','SM_B_KitCab3');k="g=dict(globals());exec('def kc():'+src,g)";assert k in t
    t=t.replace(k,"src=kleft(src);"+k);run('def kk():'+t,'kk')
def kleft(q):
    for a,c in(("slabhole(s,20.4,","slabhole(s,21.2,"),("s.b(20.4,24,KB,F2","s.b(22.4,25.2,KB,F2"),("s.b(24,52,KB,F2,z","s.b(25.1,52,KB,F2,z"),("pull(s,47,z1","pull(s,48.2,z1")):assert a in q,a;q=q.replace(a,c)
    assert q.count('20.4')>=6;q=q.replace('20.4','22.4');i=q.index("    s.finish()");return q[:i]+"    s.b(20.4,22.5,KB,F1-1.95,10,49.9,CB,0);s.b(20.4,22.5,KB,F1-6,0,10,DK,0)\n"+q[i:]
def kitdecor4():                                            # same pieces as before, spaced to stand clear of the cabinet sides
    s=C_('SM_B_KitDecor4');z=157.8;bkm='M_B_ToasterBlack';mug(s,31,-565.8,z,20);mug(s,31,-577.5,z,42)
    x,y=44.4,-573;g=[(6.0,.3),(6.4,1.2),(6.3,3),(4.6,8),(2.4,12),(2.2,13),(2.6,14.4),(4.6,18.5),(6.6,22.6),(6.45,22.7),(4.4,18.5),(2.4,14.4),(2.0,13),(2.2,12),(4.4,8),(6.1,3),(6.1,1.4),(.01,.6)];s.l(g,'S_U02_ShowerGlass',x,y,z,56);s.l([(3.6,9.8),(4.1,10),(3.0,12.4),(3.0,13.4),(4.0,15.8),(3.6,16)],'M_B_WarmWood',x,y,z,48);uncap(s);s.r([(x+3.3*cos(a),y+3.3*math.sin(a),z+12.9,.18) for a in[2*pi*k/24 for k in range(25)]],'M_B_StoolSeat',6);s.cy((x+.6,y+3.9,z+12.6),(0,1,0),[(.01,0),(.7,.2),(.8,.8),(.01,1.3)],'M_B_StoolSeat',14)
    z=209.3;x,y,k=38.6,-569.6,.86;s.l([(a*k,b_*k) for a,b_ in((7.2,0),(7.5,.3),(7.4,1.4),(5.6,12.6),(5.2,13.2),(4.6,13.4),(4.5,13.9),(.9,14.3),(.8,15.0),(1.2,15.4),(1.2,16.3),(.01,16.5))],bkm,x,y,z,56)
    P=lambda *q:[(x+a*k,y+b_*k,z+c*k) for a,b_,c in q];s.tube(P((-6.2,1,3.2),(-10,1.6,3.8),(-9.4,1.5,10),(-12.4,2,14.4),(-14.2,2.2,13.8)),.42,bkm,1.6,12,7);s.tube(P((5.2,-.6,12.2),(10.6,-1,13.0),(9.4,-1,3.4)),.72,bkm,1.9,12,7)
    x,y,k=43.6,-586.6,.9;s.l([(a*k,b_*k) for a,b_ in((6.6,0),(6.9,.3),(6.9,1.6),(6.5,1.9),(6.4,17.2),(6.0,18.4),(4.6,18.9),(.01,19))],bkm,x,y,z,56);s.tube(P((-5.2,1,16.4),(-8.6,1.6,16.2),(-8.6,1.6,4.2),(-5.2,1,4.0)),.66,bkm,1.4,12,7);s.finish()
# ------------------------------------------------------------------ Hue Go on the bedside table: 15 cm bowl, flat frosted cover
GOA=(.66,.16,.73);GOC=(8.5,-4.5,55.4)
def nightstand3():
    t=open(D+'/j_models.py',encoding='utf-8').read().split('def nightstand2():')[1].split('def ribvase(')[0].replace('SM_B_Nightstand2','SM_B_Nightstand3');i=t.index("    tl=Vector((.45,.55,.70))");j=t.index("\n",i);run(('def ns():'+t[:i]+'    huego(s)'+t[j:]).replace("'M_B_AshPale'","'M_B_OakTop'"),'ns')
def huego(s):
    a=Vector(GOA).normalized();c=Vector(GOC);R=7.5            # white shell that lets a little light through, clear rim, soft domed face
    s.cy(c,a,[(.01,-R)]+[(R*math.sin(t),-R*cos(t)) for t in[pi/2*k/20 for k in range(1,20)]]+[(R,0),(R-.1,.1),(R-.3,.12)],'M_B_HueShell',96);uncap(s)
    s.cy(c,a,[(R,.02),(R+.02,.3),(R-.1,.5),(R-.35,.52),(R-.42,.2)],'S_U02_ShowerGlass',96);uncap(s)
    s.cy(c,a,[(R-.4,.12),(R-.9,.34),(R-2.5,.62),(3,.82),(.01,.88)],'M_B_HueGlow',80);s.l([(1.5,0),(1.6,.12),(1.5,.5)],'M_B_CoverWhite',GOC[0],GOC[1],47.88,24)
# ------------------------------------------------------------------ Floyd bed, full/queen with headboard: 67 x 86 x 31.5 in, 6 in clearance (product page); ply edges and clips from 8675, 8678, 8745
BY0,BY1,BZ0,BZ1,BHW=-104.5,108.5,15.2,19.4,85.;HB0=(-91.6,30.);HBT=math.radians(15.6);HBL=51.6
def hbxf():return Matrix.Translation((0,-HB0[0]*K,HB0[1]*K))@Matrix.Rotation(-HBT,4,'X')
def bedcols4():
    xf=hbxf();v=[xf@Vector((x*K,y*K,z*K)) for z in(0,HBL) for x,y in((-85,0),(85,0),(85,4.2),(-85,4.2))];hb=collider(mesh_ob('hb',[q*IN for q in v],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]))
    return [boxcol(-73,73,-91,104,20,42,6),boxcol(-85,85,BY0,BY1,10,BZ1,.3),hb]
def duvet4(n='duvet4',w=None,l=None,rc=.05):
    w=w or BW;l=l or BL_;clear();cols=bedcols4();v,f,ix=cushion_net(w,l,BN,rc=rc);M_=Matrix.Translation((0,.42-l/2,.48))@Matrix.Rotation(-pi/2,4,'X');st=[M_@q for q in plump(ix,BN,w,l,.10,e=.30,pull=.02,seed=4)]
    keep(n,lambda:(simulate([M_@q for q in v],f,cols,60,start=st,press=1.0,mass=.12,ten=110,bend=3,shear=40,damp=14,air=2.5,dist=.004,fr=6.,quality=6,cq=3,grav=.5),f,(ix,BN)))
def strap(s,P,y,w,m,th=.45):                                # bent flat steel in the XZ plane, w wide along Y
    Q=[Vector((p[0],0,p[1])) for p in bend([(a,0,c) for a,c in P],1.1,5)] if 0 else [Vector((p[0],0,p[2])) for p in bend([(a,0,c) for a,c in P],1.1,5)];n=len(Q);v=[]
    for i,p in enumerate(Q):
        t=(Q[min(i+1,n-1)]-Q[max(i-1,0)]).normalized();u_=Vector((-t.z,0,t.x))*th/2
        for sg,yy in((-1,y-w/2),(1,y-w/2),(1,y+w/2),(-1,y+w/2)):r=p+u_*sg;v.append((r.x*K,-yy*K,r.z*K))
    f=[(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)]+[(4*i+k,4*i+4+k,4*i+4+(k+1)%4,4*i+(k+1)%4) for i in range(n-1) for k in range(4)];return s.raw(v,f,m,False,[('BEVEL',dict(width=.0008,segments=2,limit_method='ANGLE'))])
def plyboard(s,x0,x1,y0,y1,z0,z1,xf=None,n=7):              # birch faces, plywood layers on every edge (Blender axes, cm)
    t=(z1-z0)/n
    for i in range(n):o=0 if i in(0,n-1) else .015;s.box((x0+o)*K,(y0+o)*K,(z0+i*t)*K,(x1-o)*K,(y1-o)*K,(z0+(i+1)*t)*K,'M_B_BirchPly' if i in(0,n-1) else('M_B_PlyDark2' if i%2 else 'M_B_PlyLight2'),0,xf)
DUV='duvet5b'
def twin(v,ix,N):                                           # the +x foot corner fell cleanly; the other corner takes the same fold, blended out over 45 grid steps
    o=[q.copy() for q in v]
    for (sg,i,j),k in ix.items():
        w=max(0,min(1,(45-math.hypot(i,j))/18));w=w*w*(3-2*w)
        if w:q=v[ix[(sg,N-i,j)]];o[k]=v[k].lerp(Vector((-q.x,q.y,q.z)),w)
    for j in range(N-7,N+1):                                # the seam at the head end bulged where it bends over the mattress edge: even it out, a little proud
        g=(j-(N-8))/8
        for sg in((0,) if j==N else(-1,1)):
            I_=[ix[(sg if 0<i<N else 0,i,j)] for i in range(N+1)];r=[o[k].copy() for k in I_]
            for _ in range(40):r=[r[0]]+[r[i].lerp((r[i-1]+r[i+1])/2,.6) for i in range(1,N)]+[r[N]]
            for i,k in enumerate(I_):e=min(1,min(i,N-i)/8);p=r[i]+Vector((math.copysign(.003,r[i].x)*(abs(r[i].x)>.6),0,.004));o[k]=o[k].lerp(p,g*e)
    return under(o,ix,N)
def under(o,ix,N,th=.006):                                  # the hidden underside stays below the top layer everywhere, thinning to the seam
    import numpy as np
    g=lambda sg:np.array([[tuple(o[ix[(0 if i in(0,N) or j in(0,N) else sg,i,j)]]) for j in range(N+1)] for i in range(N+1)]);T=g(-1);B=g(1)
    for _ in range(3):
        n=np.cross(np.gradient(T,axis=0),np.gradient(T,axis=1));n/=np.linalg.norm(n,axis=2)[...,None]+1e-12;s=((T-B)*n).sum(2)
        if np.median(s)<0:n=-n;s=-s
        I_,J_=np.meshgrid(range(N+1),range(N+1),indexing='ij');e=np.minimum(np.minimum(I_,N-I_),np.minimum(J_,N-J_));m=th*np.clip(e/4,0,1);d=np.where(s<m,m-s,0);B=B-n*d[...,None]
    print('UNDER moved',int((d>1e-6).sum()),'left crossing',int((((T-B)*n).sum(2)[1:-1,1:-1]<-1e-5).sum()))
    for i in range(1,N):
        for j in range(1,N):o[ix[(1,i,j)]]=Vector(B[i,j])
    return o
def bed4(nm='SM_B_Bed4'):
    s=C_(nm);wm='M_B_ShelfWhite';W3=2*BHW/3;g=.4;seams=(-W3/2,W3/2)
    for k in range(3):a=-BHW+k*W3;plyboard(s,a+(g if k else 0),a+W3-(g if k<2 else 0),-BY1,-BY0,BZ0,BZ1)
    plyboard(s,-BHW,BHW,0,4.2,0,HBL,hbxf()) if 0 else hboard(s)
    for y in(BY0+44,BY1-32):
        for sg in(-1,1):
            strap(s,[(sg*(BHW-5.5),BZ1+.22),(sg*(BHW+.26),BZ1+.22),(sg*(BHW+.26),BZ0-.24),(sg*(BHW-9),BZ0-.24),(sg*(BHW-22),.24),(sg*(BHW-27.5),.24),(sg*(BHW-27.5),BZ0-.05)],y,6,wm)
            x=seams[0 if sg<0 else 1];strap(s,[(x-5,BZ0-.05),(x-5,.24),(x+5,.24),(x+5,BZ0-.05)],y,6,wm)
            s.b(x-4.6,x+4.6,y-1.5,y+1.5,BZ1,BZ1+.42,wm,.12);s.b(x-g+.05,x+g-.05,y-1.5,y+1.5,BZ0-.4,BZ1+.1,wm,0)
    xf=hbxf()
    for x in seams:                                         # tapered headboard posts, bolted, with a clip under the board
        yb=HB0[0]-3.2;s.b(x-5.2,x+5.2,yb-5,yb+4.4,BZ1,BZ1+.5,wm,.15);s.prism((x*K,-(yb-.6)*K,(BZ1+.3)*K),(x*K,-(yb-.8)*K,30.5*K),7.*K,6.4*K,wm,.06);s.box((x-2.6)*K,-.32*K,-.3*K,(x+2.6)*K,-.02*K,4.*K,wm,.05*K,xf);s.box((x-2.6)*K,-.32*K,-.34*K,(x+2.6)*K,4.5*K,-.02*K,wm,.05*K,xf);s.box((x-2.6)*K,4.22*K,-.3*K,(x+2.6)*K,4.55*K,12*K,wm,.05*K,xf);s.cy((x,yb+2.5,27.6),(0,1,0),[(.8,0),(.8,.35),(.6,.5),(.01,.5)],'M_B_Nickel3',20)
    s.cu(146,195,21.6,'M_B_Sheet',0,6.5,30.6,n=9,seg=40);v,f,(ix,N)=keep(DUV);v=twin(v,ix,N);s.cl(v,f,'M_B_Duvet')
    a=mesh_ob('n',v,f);n_=[q.normal.copy() for q in a.data.vertices];b.data.objects.remove(a);j0=int(N*.835);R=[]
    for j in range(j0,N+1):                                 # top sheet turned back over the duvet, as before
        r=[]
        for i in range(N+1):
            k=ix[(0 if i in(0,N) or j in(0,N) else -1,i,j)];q=Vector(v[k]);h=(j-j0)/(N-j0);c=.004*_n.noise(Vector((q.x*5,q.y*16,3)))+.0022*_n.noise(Vector((q.x*22,q.y*13,8)));r.append(q+n_[k]*(.0075+c+.004*math.sin(pi*min(1,h*5))*(h<.2))+Vector((0,(.006*_n.noise(Vector((q.x*3,1,1)))) if j==j0 else 0,0)))
        R.append(r)
    for d,e in((.008,.013),(.03,.017),(.06,.014)):R.append([q-n_[ix[(0 if i in(0,N) else -1,i,N-1)]]*d+Vector((0,e,0)) for i,q in enumerate(R[N-j0])])     # hem turned down onto the mattress, so no gap shows
    m=N+1;s.cl([q for r in R for q in r],[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(len(R)-1) for i in range(N)],'M_B_Sheet',[('SOLIDIFY',dict(thickness=.006,offset=0)),('SUBSURF',dict(levels=1,render_levels=1))])
    for i in(0,1):v,f,x=keep('bedpillow%d'%i);s.cl([q+Vector((0,-7.6*K*IN,-1.2*K*IN)) for q in v],f,'M_B_Sheet')     # the settled pillows the owner liked, moved to the new board
    s.finish()
def hboard(s):                                              # layers run through the thickness; the small corner radius of the real board
    xf=hbxf();n=7;t=4.2/n;r=1.2;P=[(sx*(BHW-r)+r*cos(a),(HBL-r if sz>0 else r)+r*math.sin(a)) for sx,sz,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for a in[a0+pi/2*k/5 for k in range(6)]];N=len(P)
    for i in range(n):
        o=0 if i in(0,n-1) else .015;v=[tuple(xf@Vector((x*(1-o/BHW)*K,(i+e)*t*K,z*K))) for e in(0,1) for x,z in P];s.raw(v,[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(k,N+k,N+(k+1)%N,(k+1)%N) for k in range(N)],'M_B_BirchPly' if i in(0,n-1) else('M_B_PlyDark2' if i%2 else 'M_B_PlyLight2'),False)
def counter3():                                             # island keeps the fruit tray; mat, carafe, mill and red jar are gone
    t=open(D+'/j_models.py',encoding='utf-8').read().split('def counter2():')[1].split('\ndef ')[0].replace('SM_B_Counter2','SM_B_Counter3');h=open(D+'/h_models.py',encoding='utf-8').read()
    i=h.index("    x=265;s.b(x-22,x+22,y-15,y+15,z,z+.35,'M_B_Mat',.1)");j=h.index('s.finish()',i);new=h[:i]+'    '+h[j:];real=open
    import io
    g=dict(globals());g['open']=lambda p,*a,**k:io.StringIO(new) if str(p).endswith('h_models.py') else real(p,*a,**k);exec('def ct():'+t,g);g['ct']()
def bench3():                                               # no shoes
    t='def bn():'+open(D+'/j_models.py',encoding='utf-8').read().split('def bench2():')[1].split('def bathdecor2():')[0].replace('SM_B_Bench2','SM_B_Bench3');i=t.index("    src=open(D+'/g_furn.py'");run(t[:i]+'    s.finish()\n','bn')
def bathdecor3():                                           # no folded towel stack in the main bathroom
    t=open(D+'/j_models.py',encoding='utf-8').read().split('def mainbath(s,towel,bt):')[1].split('def reading2():')[0];i=t.index("    for k in range(3):s.b(-15,15,-9.5,9.5");g=globals();exec('def mainbath(s,towel,bt):'+t[:i],g)
    t='def bd():'+open(D+'/j_models.py',encoding='utf-8').read().split('def bathdecor2():')[1].split('def mainbath(')[0].replace('SM_B_BathDecor2','SM_B_BathDecor3');run(t,'bd')
ALLK=dict(kitcab3=kitcab3,kitdecor4=kitdecor4,nightstand3=nightstand3,bed4=bed4,duvet5b=lambda:duvet4('duvet5b',1.82,1.68,.18),bedshelf2=bedshelf2,desk2=desk2,counter3=counter3,bench3=bench3,bathdecor3=bathdecor3)
if __name__=='__main__':
    for k in(_v[_v.index('--')+1:] if '--' in _v else ALLK):ALLK[k]()
