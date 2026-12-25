"""Shared parts for the units after L04, on top of U03/kit.py. A unit's models file starts with:  UN='U06';exec(open(<this file>).read())
Same local frame as the kit: x left to right facing the wall, y out of the wall into the room."""
import os,sys
_l=__file__;_R=os.path.dirname(os.path.dirname(os.path.abspath(_l)));_k=os.path.join(_R,'U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l;OUT=os.path.join(_R,UN,'fbx')
PT='S_U02_Putty';CP='M_Ceiling_Paint';QB='S_U02_Quartz';A_={}
def part(fn):A_[fn.__name__]=fn;return fn
def new(n):return U('SM_B_%s_%s'%(UN,n))
def run():
    for n in _arg[_arg.index('--')+1:]:A_[n]()
def entryframe(s,ax,face,outer,a,c,l=8.,r=8.,t=243.8):      # dark frame of the entry door. face: room side of the wall, outer: corridor side; a..c: opening
    g=1 if face>outer else -1;m='S_U02_EntryFrame'
    def B(o0,o1,u0,u1,z0,z1,bv):o=sorted((o0,o1));s.b(*((*o,u0,u1) if ax=='y' else (u0,u1,*o)),z0,z1,m,bv)
    for q in((a-l,a,0,t-2),(c,c+r,0,t-2),(a-l,c+r,t-2,t+6)):B(face,face+g*1.8,*q,.15)
    for q in((a,a+2,0,t),(c-2,c,0,t),(a+1.9,c-1.9,t-2,t)):B(outer-g*.1,face+g*1.8,*q,.05)
def fridgerun(s,CN,a,c,r,x0=0.):                            # range wall, left to right: fridge cabinet, drawers a..c, range c..r, corner at CN. The corner on the left: put(...,mir=True)
    w=a-x0-3.8;m=x0+1.9+w/2
    s.b(x0,x0+1.9,0,FT,0,SF0-.2,CB,.1);s.b(a-1.9,a,0,FT,0,SF0-.2,CB,.1);s.b(x0+1.9,a-1.9,0,FT-1.95,183.5,SF0,CB,0);fronts(s,[(x0+1.9,m,183.5,259.8),(m,a-1.9,183.5,259.8)],FT);pulls(s,[(m-4.1,198.5,True),(m+4.1,198.5,True)],FT)
    base(s,a,c);fronts(s,[(a,c,10,42),(a,c,42,70.5),(a,c,70.5,87.6)],F1);pulls(s,[((a+c)/2,z,False) for z in(35.5,64,81.1)],F1)
    base(s,r,CN);fronts(s,[(r,CN-F1,10,87.6)],F1);pulls(s,[(r+4.5,73,True)],F1);counter(s,a,c);counter(s,r,CN)
    wallcab(s,a,c,[(a,c)],[c-4.6]);b=CN-F2;m=(r+b)/2;wallcab(s,r,CN,[(r,m),(m,b)],[m-4.1,m+4.1])
    splash(s,a,CN);splash(s,c,r,SF0,88);soffit(s,x0-.4,a+1.4,69.9);soffit(s,a+1.4,CN,37.9)
def sinkrun(s,SK,P,E,n=6,false=True,dw=60.6):               # sink wall, from the corner: blank front, sink cabinet (false front above two doors, as in the U06 video), dishwasher, pantry P..E
    k=(P-F2)/n;D=[F2+i*k for i in range(n+1)];q=F1-1.95;a,c=SK-31,SK+31;base(s,F1-2,P,top=62)
    for b in((F1-2,a,0,q),(c,P,0,q),(a,c,0,10.5),(a,c,55,q)):s.b(*b,62,88,CB,0)                                                 # open around the basin
    f=P-dw;e=2*SK-f;t=72.5 if false else 87.6
    fronts(s,[(F1,e,10,87.6),(e,SK,10,t),(SK,f,10,t),(f,P,10,87.6)]+([(e,f,t,87.6)] if false else []),F1);z=60 if false else 73;pulls(s,[(SK-4.1,z,True),(SK+4.1,z,True),((f+P)/2,80.5,False)],F1)
    counter(s,FC,P,SK);splash(s,.9,P);h=[D[i]+g for i in range(1,n,2) for g in(-4.1,4.1)]+([P-4.6] if n%2 else []);wallcab(s,F2,P,[(D[i],D[i+1]) for i in range(n)],h)
    tallcab(s,P,E-1.9,P+4.7,split=153.,low=105,up=16);s.b(E-1.9,E,0,FT,0,SF0-.2,CB,.1);soffit(s,37.8,P-1.3,37.9);soffit(s,P-1.3,E+.3,69.9)
def island(s,L,D,ov=15.,end=6.,m=78.):                      # x from the stone end, y from the seats side. As L10: bay with microwave next to the stone end, then drawer over door, end panel
    s.b(0,L,0,D,88,92,QW,.22);s.b(0,4,0,D,0,88,QW,.22);W=L-end-4;d=D-1.-ov
    def run_(s):
        baybase(s,0,m,d);microwave(s,7.,64.,42.,73.5,d-13.);base(s,m,W-1.9,d);fronts(s,[(m,W-1.9,10,71.8),(m,W-1.9,71.8,87.6)],d);pulls(s,[((m+W-1.9)/2,80.5,False),(m+4.5,57,True)],d)
        s.b(W-1.9,W,0,d,0,88,CB,.1);s.b(0,W-1.9,-.2,2,0,88,CB,0)
    s.put(4,ov,0,run_)
M2='S_U02_Cabinet2'
def _pins(s,a,b,d,z0=20.,z1=200.):
    for x in(a,b-.06):
        for y in(5,d-5):
            for i in range(int((z1-z0)/7)):s.b(x,x+.06,y-.25,y+.25,z0+i*7.,z0+.5+i*7.,'S_U02_LedgeEdge',0)
def closetwall2(s,W,a,b,split=None,d=35.,top=213.,foot=12.,low=104.,Z=(41,69,97,125,154,182)):   # from the U06 video, left to right: double hanging, hung shelf tower a..b, single hanging under two open boxes
    t=1.9;P=lambda x,z0,z1=top:s.b(x,x+t,0,d,z0,z1,M2,.08);H=lambda x0,x1,z,q=0.:s.b(x0,x1,0,d-q,z,z+t,M2,.08);R=lambda x0,x1,z0,z1:s.b(x0,x1,0,1.6,z0,z1,M2,0);c=split or b+(W-b)*.55
    P(0,low-20);P(a,foot);P(b,foot);P(W-t,168);P(c,177+t,top-t)
    for x0,x1 in((t,a),(a+t,b),(b+t,W-t)):H(x0,x1,top-t);R(x0,x1,top-16,top-t)
    H(t,a,low,.4);R(t,a,low-14,low);closetrod(s,t,a,d*.62,top-9.5);closetrod(s,t,a,d*.62,low-6.5)
    for z in(foot,)+tuple(Z):H(a+t,b,z,.4)
    H(b+t,W-t,177,.4);R(b+t,W-t,168,177);closetrod(s,b+t,W-t,d*.62,171.);_pins(s,a+t,b,d)
def pantryshelves(s,W,d=35.,top=213.,Z=(10,41,69,97,125,154,182)):      # walk-in pantry of the 5604 and 5608 videos: dark shelves from floor to top between uprights
    t=1.9;n=max(1,round(W/75));X=[i*(W-t)/n for i in range(n+1)]
    for x in X:s.b(x,x+t,0,d,0,top,M2,.08)
    for x0,x1 in zip(X,X[1:]):
        for z in(*Z,top-t):s.b(x0+t,x1,0,d-.4,z,z+t,M2,.08)
        s.b(x0+t,x1,0,1.6,top-16,top-t,M2,0);s.b(x0+t,x1,d-3,d-1.1,0,10,M2,0)
def rodshelf(s,W,z=182.,d=31.):                             # coat closet and laundry of the U05 video: dark shelf on cleats, chrome rod, two brackets
    t=1.9;s.b(0,W,0,d,z,z+t,M2,.08);s.b(0,W,0,1.6,z-9,z,M2,0);[s.b(x,x+t,0,d,z-9,z,M2,.08) for x in(0,W-t)];s.b(W/2-1,W/2+1,0,d,z-9,z,M2,.08);[closetrod(s,p,q,d*.7,z-6.) for p,q in((t,W/2-1),(W/2+1,W-t))]
    for x in(W*.36,W*.64):s.b(x-1,x+1,1.55,2.1,z-27,z-.1,S3,.05);s.b(x-1,x+1,1.6,d*.7+2.5,z-.9,z-.1,S3,.05);s.b(x-1,x+1,d*.7+1.8,d*.7+2.5,z-8.,z-.1,S3,.05)
def closet3(s,W,a,d=35.,top=213.,low=104.):                 # second wall of the U05 video's closet, left to right: double hanging, then single hanging under one long open box into the corner
    t=1.9;P=lambda x,z0,z1=top:s.b(x,x+t,0,d,z0,z1,M2,.08);H=lambda x0,x1,z,q=0.:s.b(x0,x1,0,d-q,z,z+t,M2,.08);R=lambda x0,x1,z0,z1:s.b(x0,x1,0,1.6,z0,z1,M2,0)
    P(0,low-20);P(a,low-20);P(W-t,168)
    for x0,x1 in((t,a),(a+t,W-t)):H(x0,x1,top-t);R(x0,x1,top-16,top-t)
    H(t,a,low,.4);R(t,a,low-14,low);closetrod(s,t,a,d*.62,top-9.5);closetrod(s,t,a,d*.62,low-6.5);H(a+t,W-t,177,.4);R(a+t,W-t,168,177);closetrod(s,a+t,W-t,d*.62,171.)
def vanitymix(s,x0,x1,XS,cols,d=53.5,stone=None,z0=33.):    # vanitycols for any number of basins. cols: (left,right,'d' two drawers | 'p' pair of doors | 'l'/'r' one door, pull on that side)
    q_=stone or QZ;T0,T1=79.,87.;c0,c1=x0+1,x1-1;F=d-2.2;sw,sd,cy=24.5,16.,30.;P=lambda a,c,e,f:s.b(a+.15,c-.15,F,F+1.9,e+.15,f-.15,W5,.12)
    s.b(c0,c1,0,F,z0,69,W5,.1);[s.b(*q,68.9,T0,W5,0) for q in((c0,c0+2,0,F),(c1-2,c1,0,F),(c0+2,c1-2,0,2),(c0+2,c1-2,F-2,F))]
    for a,c,k in cols:
        if k=='p':m=(a+c)/2;P(a,m,z0,T0);P(m,c,z0,T0);pulls(s,[(m-4.5,62,True),(m+4.5,62,True)],F+1.9)
        elif k in'lr':P(a,c,z0,T0);pulls(s,[(a+4.5 if k=='l' else c-4.5,62,True)],F+1.9)
        else:P(a,c,z0,56);P(a,c,56,T0);L=min(18,(c-a)*.62);pulls(s,[((a+c)/2,49,False,L),((a+c)/2,72,False,L)],F+1.9)
    thin(True);slabhole(s,x0,x1,0,d,T0,T1,[(x-sw,x+sw,cy-sd,cy+sd,1.6) for x in XS],q_);s.b(x0,x1,0,2,T1,T1+10,q_,.1)
    src=open(U2+'/j_models.py',encoding='utf-8').read().split('src=src[:a]+"""    for xs in XS:\n')[1].split('"""+src[e:]')[0];g=dict(globals());exec('def bf(s,XS,yw,cy,sw,sd,T0,T1):\n    for xs in XS:\n'+src,g);g['bf'](s,tuple(XS),0,cy,sw,sd,T0,T1);thin(False)
def openbox(s,x0,x1,Z,d=F2,z0=WB0,z1=SF0):                  # open shelves between wall cabinets
    t=1.9;[s.b(x,x+t,0,d,z0,z1,CB,.08) for x in(x0,x1-t)];s.b(x0+t,x1-t,0,1.6,z0,z1,CB,0);[s.b(x0+t,x1-t,1.5,d-.2,z,z+t,CB,.08) for z in(z0,*Z,z1-t)]
def linekitchen(s,low,up,lo=False,hi=False):                                  # kitchen on one wall, left to right. low: ('F' fridge cabinet 92.8 | 'P' pantry, pull x | 'D' three drawers | 'S' sink, two doors | 'W' dishwasher | 'R' range | 'l'/'r' drawer over a door, pull on that side, a, b). up: ('p' pair | 'l' | 'r' | 'o' open shelves, a, b)
    # floors 53 to 57 add: 'G' wide fridge | 'O' double oven | 'C' blind corner | 'c' plain filler front; up 'b' blind. lo, hi: that end runs into the counter of another wall, a..b then ends at its cabinet fronts
    q=F1-1.95;run=[];SK=None;Z=max(x[2] for x in low)
    for k,a,b,*o in low:
        m=(a+b)/2
        if k in'GO':(widefridge if k=='G' else doubleoven)(s,a,b);soffit(s,a,b+.3,69.9);continue
        if k=='F':
            s.b(a,a+1.9,0,FT,0,SF0-.2,CB,.1);s.b(b-1.9,b,0,FT,0,SF0-.2,CB,.1);s.b(a+1.9,b-1.9,0,FT-1.95,183.5,SF0,CB,0);fronts(s,[(a+1.9,m,183.5,259.8),(m,b-1.9,183.5,259.8)],FT);pulls(s,[(m-4.1,198.5,True),(m+4.1,198.5,True)],FT)
        elif k=='P':
            g=(a,b-1.9) if o[0]<m else (a+1.9,b);tallcab(s,*g,o[0]);s.b(*((b-1.9,b) if o[0]<m else (a,a+1.9)),0,FT,0,SF0-.2,CB,.1)
        if k in'FP':soffit(s,a,b+.3,69.9);continue
        if k=='R':splash(s,a,b,SF0,88);continue
        run.append([a,b])
        if k!='S':base(s,a,b)
        if k=='D':fronts(s,[(a,b,10,42),(a,b,42,70.5),(a,b,70.5,87.6)],F1);pulls(s,[(m,z,False) for z in(35.5,64,81.1)],F1)
        elif k=='W':fronts(s,[(a,b,10,87.6)],F1);pulls(s,[(m,80.5,False)],F1)
        elif k=='c':fronts(s,[(a,b,10,87.6)],F1)
        elif k in'lr':fronts(s,[(a,b,10,71.8),(a,b,71.8,87.6)],F1);pulls(s,[(m,80.5,False),(a+4.5 if k=='l' else b-4.5,57,True)],F1)
        elif k=='S':
            SK=m;base(s,a,b,top=62);[s.b(*g,62,88,CB,0) for g in((a,m-31,0,q),(m+31,b,0,q),(m-31,m+31,0,10.5),(m-31,m+31,55,q))]
            fronts(s,[(a,m,10,72.5),(m,b,10,72.5),(a,b,72.5,87.6)],F1);pulls(s,[(m-4.1,60,True),(m+4.1,60,True)],F1)
    J_=[]
    for a,b in sorted(run):
        if J_ and abs(J_[-1][1]-a)<.1:J_[-1][1]=b
        else:J_.append([a,b])
    for a,b in J_:
        c=a+(FC-F1 if lo and a<.1 else 0);e=b-(FC-F1 if hi and b>Z-.1 else 0);counter(s,c,e,SK if SK and a<SK<b else None);splash(s,a-(F1-.9 if lo and a<.1 else 0),b+(F1-.9 if hi and b>Z-.1 else 0))
    for k,a,b in up:
        m=(a+b)/2
        if k=='o':openbox(s,a,b,(188.,223.))
        elif k=='b':wallcab(s,a,b,[],[])
        else:wallcab(s,a,b,[(a,m),(m,b)] if k=='p' else [(a,b)],[m-4.1,m+4.1] if k=='p' else [a+4.6 if k=='l' else b-4.6])
    if up:soffit(s,min(x[1] for x in up),max(x[2] for x in up),37.9)
def island6(s,L,D,ov,cells):                                # x from the stone end, y from the seats side. cells from 4 cm: (a,b,'bay' with microwave | 'l' | 'r' drawer over a door | 'D' three drawers)
    s.b(0,L,0,D,88,92,QW,.22);s.b(0,4,0,D,0,88,QW,.22);W=L-10;d=D-1.-ov
    def r(s):
        for a,b,k in cells:
            m=(a+b)/2
            if k=='bay':baybase(s,a,b,d);microwave(s,m-28.5,m+28.5,42,73.5,d-8.);continue
            base(s,a,b,d)
            if k=='D':fronts(s,[(a,b,10,42),(a,b,42,70.5),(a,b,70.5,87.6)],d);pulls(s,[(m,z,False) for z in(35.5,64,81.1)],d)
            else:fronts(s,[(a,b,10,71.8),(a,b,71.8,87.6)],d);pulls(s,[(m,80.5,False),(a+4.5 if k=='l' else b-4.5,57,True)],d)
        s.b(W-1.9,W,0,d,0,88,CB,.1);s.b(0,W-1.9,-.2,2,0,88,CB,0)
    s.put(4,ov,0,r)
def trim(s,runs):[strip(s,r) for r in runs]
