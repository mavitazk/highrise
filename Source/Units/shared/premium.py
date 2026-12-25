"""Kitchen parts of floors 53 to 57, on top of kitx.py. Read from the website's walkthrough videos of 5303, 5407 and 5502 (2026-12-24). Same local frame: x left to right facing the front, y out into the room."""
GR='S_U02_BlackPlastic'
def bar(s,x0,x1,y,z,r=1.25,m=None):                         # thick round handle across, on two feet
    s.r([(x0,y+4.6,z,r),(x1,y+4.6,z,r)],m or S3,24);[s.r([(x,y-.3,z,.9),(x,y+4.6,z,.9)],m or S3,16) for x in(x0+5,x1-5)]
def rangetop(s,x0,x1,F,D=56.):                              # six burners, the knobs on a steel front below the counter edge
    m=(x0+x1)/2;W=x1-x0;f=F+3.4;s.b(x0,x1,F-D,f,76.6,93.2,S3,.35);s.b(x0+1.6,x1-1.6,F-D+1.6,F-4.6,93.15,93.7,S3,.1);s.b(x0+2.2,x1-2.2,F-D+2.2,F-5.2,93.65,93.9,GR,0)
    for i in range(3):
        c0=x0+3+i*(W-6)/3;c1=c0+(W-6)/3-.6;cx=(c0+c1)/2
        for y in(F-D+15.5,F-19.):s.cy((cx,y,93.8),(0,0,1),[(5.2,0),(5.2,1.1),(4.4,1.3),(4.4,2.3),(3.9,2.5),(.05,2.5)],GR,28);s.cy((cx,y,93.8),(0,0,1),[(7.4,0),(7.2,.5),(5.3,.55)],S3,28)
        y0,y1=F-D+3,F-6
        for x in(c0,c1-1.3):s.b(x,x+1.3,y0,y1,95.6,97.3,GR,.15)
        for y in(y0,(y0+y1)/2-.65,y1-1.3):s.b(c0,c1,y,y+1.3,95.6,97.3,GR,.15)
        s.b(cx-.65,cx+.65,y0,y1,95.7,97.3,GR,.15)
        for y in(F-D+15.5,F-19.):s.b(c0,c1,y-.6,y+.6,95.7,97.3,GR,.15)
        for x in(c0,c1-1.3):[s.b(x,x+1.3,y,y+1.3,93.8,95.7,GR,0) for y in(y0,y1-1.3)]
    for i in range(3):
        for g in(-1,1):x=m+(i-1)*W*.3+g*4.3;s.cy((x,f-.1,85.2),(0,1,0),[(2.9,0),(2.9,.5),(2.2,.7),(2.0,3.2),(1.7,3.5),(.05,3.5)],S3,24);s.b(x-.35,x+.35,f+3.2,f+3.9,83.4,87.,S3,.1)
def islandhood(s,W=91.4,D=66.,z=170.6,top=304.8):            # the hood of U02 (hood3) over an island: finished all round, chimney to the ceiling. Placed point: its middle. Size and slope from the video of 5502
    a,d,cw,cd=W/2,D/2,14.,14.
    rc=lambda x,y,q:[(-x*K,y*K,q*K),(x*K,y*K,q*K),(x*K,-y*K,q*K),(-x*K,-y*K,q*K)]
    s.rings([rc(a-1.4,d-1.4,z+2.4),rc(a-1.4,d-1.4,z+.1),rc(a,d,z),rc(a,d,z+3.1),rc(a-.5,d-.5,z+3.5),rc(cw+1.2,cd+1.2,z+12.6),rc(cw+.45,cd+.45,z+13.),rc(cw+.45,cd+.45,z+13.9)],S3,smooth=False,mods=[('BEVEL',dict(width=.0014,segments=2))])
    s.b(-cw,cw,-cd,cd,z+13.8,top,S3,.3);MS='S_U02_HoodMesh'
    for e,g in((-a+2.,-a/3-.25),(-a/3+.25,a/3-.25),(a/3+.25,a-2.)):   # flush mesh filters
        s.b(e,g,-d+4,d-9.5,z+.5,z+1.6,S3,.12);s.b(e+1.3,g-1.3,-d+5.3,d-10.8,z+.38,z+.7,MS,0);m=(e+g)/2;s.b(m-2.6,m+2.6,d-13.6,d-11.6,z+.2,z+.6,S3,.1);s.b(m-1.2,m+1.2,d-13.1,d-12.1,z+.1,z+.3,BK,.05)
    s.b(-a+1.6,a-1.6,d-9.4,d-1.5,z+.55,z+1.4,S3,.1)
    for x in(-a/2,a/2):s.b(x-13,x+13,d-6.4,d-4.6,z+.42,z+.7,'S_U02_White',.05)
    for k in range(5):s.cy((-5+k*2.5,d-.02,z+1.6),(0,1,0),[(.34,0),(.34,.06),(.01,.06)],BK,14)
def utildoor(s,x0,x1,top=233.7,m0=7.5,m1=7.5,lever=1):      # door of a small mechanical closet, always shut: looks like the other inside doors. x0..x1: the opening; m0, m1: room for the casing left and right
    T='S_U02_Trim';C=1.8;j=2.
    for a,b_ in((x0-m0,x0+j),(x1-j,x1+m1)):s.b(a,b_,-.02,C,0,top-j,T,.18)
    s.b(x0-m0,x1+m1,-.02,C,top-j,top+7.5,T,.18);s.b(x0+j-.1,x1-j+.1,-.02,.5,0,top-j+.1,BK,0)      # black behind the gaps
    a,b_=x0+j+.3,x1-j-.3;s.b(a,b_,.3,C,1.,top-j-.3,'S_U02_Door',.12);x,g=(b_-4.,-1) if lever>0 else (a+4.,1);z=104.
    B=lambda u0,u1,o0,o1,z0,z1,bv=.12:s.b(*sorted((u0,u1)),C+o0,C+o1,z0,z1,ST,bv)
    B(x-2.6,x+2.6,-.02,.8,z-2.6,z+2.6);B(x-1,x+1,.6,5.2,z-1,z+1,.3);B(x-g,x+g*12.6,3.9,5.2,z-1,z+1,.4);B(x-2.6,x+2.6,-.02,.7,z-9.2,z-4.);s.cy((x,C+.6,z-6.6),(0,1,0),[(.75,0),(.75,.25),(.01,.25)],HM_,20)
HM_='S_U02_SteelDark'
def utilpanel(s,x0,x1,top=215,g=1):accesspanel(s,x0,x1,20,top,g)      # the same in a closet or laundry: a flush panel, as filmed in 5601 and 4603
def sillend(s,o=1.5):s.b(-.05,o,0,FC,88,92,QW,0)              # the counter's edge over the window ledge
def doubleoven(s,a,b):                                      # tall cabinet: drawer, two ovens above each other, two doors
    m=(a+b)/2;F=FT;s.b(a,a+1.9,0,F,0,SF0-.2,CB,.1);s.b(b-1.9,b,0,F,0,SF0-.2,CB,.1);s.b(a+1.9,b-1.9,0,F-6,0,10,DK,0);s.b(a+1.9,b-1.9,0,F-4,10,SF0,CB,0)
    fronts(s,[(a,b,10,47),(a,m,184,259.8),(m,b,184,259.8)],F);pulls(s,[(m,40.5,False),(m-4.1,199,True),(m+4.1,199,True)],F);x0,x1=a+.8,b-.8
    s.b(x0,x1,F-4.2,F-.4,47.4,183.6,S3,.2)
    for z0,z1 in((49,104.5),(107,163)):
        plate(s,x0+.3,x1-.3,z0,z1,F-.6,F+2.4,S3,hole=(x0+9,x1-9,z0+12,z1-14),r=.5,hr=1.2,bv=.3,hd=.7);s.b(x0+8.6,x1-8.6,F-.5,F+1.9,z0+11.6,z1-13.6,BG,0);bar(s,x0+5,x1-5,F+2.4,z1-5.6)
    s.b(x0+.3,x1-.3,F-.6,F+2.2,164.5,183.2,S3,.3);s.b(m-9,m+9,F+2.1,F+2.4,169.5,178.5,BG,.05)
    for g in(-1,1):[s.cy((m+g*x,F+2.1,174),(0,1,0),[(2.5,0),(2.5,.5),(1.9,.7),(1.7,2.6),(.05,2.8)],S3,20) for x in(15.5,24.5)]
def widefridge(s,a,b):                                      # fridge with two doors above two drawers, in a cabinet
    m=(a+b)/2;F=FT;s.b(a,a+1.9,0,F,0,SF0-.2,CB,.1);s.b(b-1.9,b,0,F,0,SF0-.2,CB,.1);s.b(a+1.9,b-1.9,0,F-1.95,183.5,SF0,CB,0)
    fronts(s,[(a+1.9,m,183.5,259.8),(m,b-1.9,183.5,259.8)],F);pulls(s,[(m-4.1,198.5,True),(m+4.1,198.5,True)],F);x0,x1=a+2.6,b-2.6;f=F+3.
    s.b(x0,x1,1,f-6,1.5,180,SD,.2);s.b(x0+2,x1-2,2,f-8,0,4,GR,0)
    for q in((x0,m-.25,66,179.5),(m+.25,x1,66,179.5),(x0,x1,36.2,65.3),(x0,x1,6,35.5)):s.b(q[0],q[1],f-6,f,q[2],q[3],S3,.55)
    for x in(m-4.6,m+4.6):s.r([(x,f+5,88,1.35),(x,f+5,160,1.35)],S3,24);[s.r([(x,f-.4,z,.95),(x,f+5,z,.95)],S3,16) for z in(93,155)]
    for z in(59.,29.):bar(s,x0+6,x1-6,f,z,1.35)
def _shelfbay(s,a,b,d,z1=88.):                              # open cabinet: two shelves
    s.b(a,b,0,1.9,0,z1,CB,0);s.b(a,a+1.9,0,d,0,z1,CB,.08);s.b(b-1.9,b,0,d,0,z1,CB,.08)
    for z in(8.,34.,60.):s.b(a+1.9,b-1.9,1.5,d-.4,z,z+1.9,CB,.08)
    s.b(a+1.9,b-1.9,1.5,d-.4,0,8.,CB,0);s.b(a+1.9,b-1.9,1.5,d-.4,z1-1.9,z1,CB,0)
def isle(s,L,D,cells,lo='stone',hi='stone',ov=30.,wine=60.,shelf=True):
    """Island: x left to right for the cook, y from the seats side to the cook. cells along the cook's side: (a,b,kind) kind T range top over two doors | M drawer microwave over a drawer | D three drawers | p drawer over two doors | l r drawer over a door.
    lo, hi: that end is a stone slab down to the floor, or 'wine': a wine fridge and open shelves that face outwards, or 'wood'."""
    d=D-1.;E=61.;x0,x1={'stone':4.,'wine':E,'wood':1.9}[lo],L-{'stone':4.,'wine':E,'wood':1.9}[hi];s.b(0,L,0,D,88,92,QW,.22)
    for k,a,b in((lo,0,4),(hi,L-4,L)):
        if k=='stone':s.b(a,b,0,D,0,88,QW,.22)
        if k=='wood':s.b(*((0,1.9) if a==0 else (L-1.9,L)),ov,d,0,88,CB,.1)
    c0=cells[0][0];c1=cells[-1][1]
    if c0-x0>.3:s.b(x0,c0,ov,d,0,88,CB,.1)
    if x1-c1>.3:s.b(c1,x1,ov,d,0,88,CB,.1)
    def run_(s):
        F=d-ov;q=F-1.95
        for a,b,k in cells:
            m=(a+b)/2
            if k=='T':base(s,a,b,F,top=76);fronts(s,[(a,m,10,75.6),(m,b,10,75.6)],F);pulls(s,[(m-4.5,62,True),(m+4.5,62,True)],F);continue
            if k=='M':
                base(s,a,b,F,top=46);s.b(a,a+1.6,0,q,46,88,CB,0);s.b(b-1.6,b,0,q,46,88,CB,0);s.b(a+1.6,b-1.6,0,F-46,46,88,CB,0);fronts(s,[(a,b,10,46)],F);pulls(s,[(m,39.5,False)],F);microdrawer(s,a+1.2,b-1.2,46.6,87.4,F);continue
            base(s,a,b,F)
            if k=='D':fronts(s,[(a,b,10,42),(a,b,42,70.5),(a,b,70.5,87.6)],F);pulls(s,[(m,z,False) for z in(35.5,64,81.1)],F)
            elif k=='p':fronts(s,[(a,m,10,71.8),(m,b,10,71.8),(a,b,71.8,87.6)],F);pulls(s,[(m,80.5,False),(m-4.5,57,True),(m+4.5,57,True)],F)
            else:fronts(s,[(a,b,10,71.8),(a,b,71.8,87.6)],F);pulls(s,[(m,80.5,False),(a+4.5 if k=='l' else b-4.5,57,True)],F)
        s.b(c0,c1,-.2,2,0,88,CB,0)
    s.put(0,ov,0,run_)
    for a,b,k in cells:
        if k=='T':rangetop(s,a,b,d)
    def end_(s,W,first):                                     # wine fridge on the seats side, shelves on the cook's side. shelf=False: wine fridge on the cook's side, a closed panel beside it
        first=first==shelf;w=min(wine,W-26.);g=(W-w-1,W-1) if first else (1,w+1);h=(1,W-w-1) if first else (w+1,W-1);s.b(*g,0,2,0,88,CB,0);s.b(g[0]-.0,g[0]+.9,0,E-1.6,0,88,CB,0);s.b(g[1]-.9,g[1],0,E-1.6,0,88,CB,0);winefridge(s,g[0]+1.,g[1]-1.,E-.4);_shelfbay(s,*h,E-.05) if shelf else s.b(*h,0,E-.05,0,88,CB,.1)
    if hi=='wine':s.put(L-E,D,-90,end_,D,True)
    if lo=='wine':s.put(E,0,90,end_,D,False)
