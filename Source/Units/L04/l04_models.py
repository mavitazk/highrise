"""L04 (stack 04, floors 41 to 46): what goes where. Sizes from the floor plan, the living window from gallery photo 15; guesses are marked GUESS. Shared parts come from U03/kit.py.
blender -b --factory-startup -P l04_models.py -- NAME ...   -> fbx/SM_B_L04_*.fbx. Unreal room centimetres, floor at z=0."""
import os,sys
_l=__file__;_k=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fbx')
PT='S_U02_Putty';CP='M_Ceiling_Paint';A_={}
def part(fn):A_[fn.__name__]=fn;return fn
def new(n):return U('SM_B_L04_'+n)
# walls (room faces)
N0,S0_,E0,KE=-2318.,-1630.,923.,894.                         # north, south, corridor wall, kitchen chase
MN,MS=-1983.,-1970.                                         # middle wall: bedroom side, living side
BE,HW=410.5,423.5                                           # bedroom east wall: bedroom side, closet side
BW0,BW1=642.2,655.2                                         # bath west wall: closet side, bath side
BSN,BSS=-2058.5,-2045.5                                     # bath south wall: bath side, hall side
WN,WS=-2161.,-2148.                                         # laundry wall: closet side, laundry side
CN_,CS=-2020.6,-2007.6                                      # coat closet wall: inside, hall side
EDGE=20.35;LX=20.
# ------------------------------------------------------------------ 1. shell
LIV=dict(L=340.,W=dict(jamb=[(0,2.5),(133,139),(197,204),(315,340)],pane=[(2.5,72.5),(204,315)],mull=[(72.5,80.5)],sash=[(80.5,133)],panel=[(139,197)]))      # from the south wall. One wide pane, no post (the owner, from photo 15)
BED=dict(L=320.,W=dict(panel=[(0,24)],jamb=[(24,30)],pane=[(30,167),(175,320)],mull=[(167,175)]))
@part
def Windows():
    s=new('Windows')
    for r,y in((LIV,S0_),(BED,MN)):s.put(0,y,-90,window,r['W'],r['L'])
    s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(0,S0_,-90,ledge2,LIV['L'],EDGE,(76.5,200.),sd=.5);s.put(0,MN,-90,ledge2,BED['L'],EDGE,(171.,),sd=EDGE-55)
    s.b(-9.,4.05,MN,MS,0,304.9,PT,0);s.finish()                 # end of the middle wall, up to the glass
@part
def Drops():                                                # lowered ceilings as in L10 (GUESS)
    s=new('Drops')
    for q,z in(((35,BE,N0,MN),274),((HW,BW0,N0,WN),257),((531.5,BW0,WN,-2093.),257),((HW,518.5,WS,-2062.),257),((BW1,E0,N0,BSN),257),((531.5,BW0,-2080.,CN_),257)):s.b(*q,z,305.2,CP,0)
    s.finish()
EY=(-2035.3,-1943.9);OP=dict(bed=(294.1,385.5),coat=(539.5,630.9),bath=(667.4,758.9),wd=(431.2,507.4),walk=(-2253.,-2161.6),barn=(-2252.4,-2161.))
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'x',*OP['bed'],MN,MS,T);door(s,'x',*OP['coat'],CN_,CS,T,sides=(0,0,1,1));door(s,'x',*OP['bath'],BSN,BSS,T);door(s,'x',*OP['wd'],WN,WS,T,sides=(1,1,0,0));door(s,'y',*OP['walk'],BW0,BW1,T)
    m='S_U02_EntryFrame';a,c=EY;t=243.8;x=E0
    for q in((a-8,a,0,t-2),(c,c+8,0,t-2),(a-8,c+8,t-2,t+6)):s.b(x-1.8,x,q[0],q[1],q[2],q[3],m,.15)
    for q in((a,a+2,0,t),(c-2,c,0,t),(a+1.9,c-1.9,t-2,t)):s.b(x-1.8,941.1,q[0],q[1],q[2],q[3],m,.05)
    s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(BE-8.4,BE,-2258,-2065,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen
SK=129.;E=258.6;P=234.5                                     # from the corner: sink centre, end of the run, start of the pantry
FR0=211.                                                    # range wall, from the corner: start of the fridge cabinet
def srange(s):                                              # range wall, left to right: corner, range, drawers, fridge
    r,a,c=89.4,165.6,FR0
    base(s,0,r);fronts(s,[(F1,r,10,87.6)],F1);pulls(s,[(r-4.5,73,True)],F1);counter(s,0,r);counter(s,a,c)
    base(s,a,c);fronts(s,[(a,c,10,42),(a,c,42,70.5),(a,c,70.5,87.6)],F1);pulls(s,[((a+c)/2,z,False) for z in(35.5,64,81.1)],F1)
    m=(F2+r)/2;wallcab(s,0,r,[(F2,m),(m,r)],[m-4.1,m+4.1]);wallcab(s,a,c,[(a,c)],[a+4.6])
    splash(s,0,c);splash(s,r,a,SF0,88);f=c
    s.b(f,f+1.9,0,FT,0,SF0-.2,CB,.1);s.b(f+90.9,f+92.8,0,FT,0,SF0-.2,CB,.1)
    s.b(f+1.9,f+90.9,0,FT-1.95,183.5,SF0,CB,0);fronts(s,[(f+1.9,f+46.4,183.5,259.8),(f+46.4,f+90.9,183.5,259.8)],FT);pulls(s,[(f+42.3,198.5,True),(f+50.5,198.5,True)],FT)
    soffit(s,f-1.4,f+93.2,69.9);soffit(s,0,f-1.4,37.9)
def seast(s):                                               # sink wall, left to right: pantry, dishwasher, sink, corner
    X=lambda a,c:(E-c,E-a);k=(P-F2)/6;D=[F2+i*k for i in range(7)];q=F1-1.95;a,c=SK-31,SK+31;base(s,*X(F1-2,P),top=62)
    for x0,x1,y0,y1 in((F1-2,a,0,q),(c,P,0,q),(a,c,0,10.5),(a,c,55,q)):s.b(*X(x0,x1),y0,y1,62,88,CB,0)                          # open around the basin
    f=P-60.6;e=2*SK-f;fronts(s,[(*X(F1,e),10,87.6),(*X(e,SK),10,87.6),(*X(SK,f),10,87.6),(*X(f,P),10,87.6)],F1)
    pulls(s,[(E-e+4.5,73,True),(E-SK-4.1,73,True),(E-SK+4.1,73,True),(E-(f+P)/2,80.5,False)],F1)
    counter(s,*X(FC,P),E-SK);splash(s,*X(.9,P));wallcab(s,*X(F2,P),[X(D[i],D[i+1]) for i in range(6)],[E-D[i]+g for i in(1,3,5) for g in(-4.1,4.1)])
    tallcab(s,1.9,E-P,E-P-4.7,split=153.,low=105,up=16);s.b(0,1.9,0,FT,0,SF0-.2,CB,.1);soffit(s,*X(37.8,P-1.3),37.9);soffit(s,*X(P-1.3,E+.3),69.9)
@part
def KitCab():s=new('KitCab');s.put(KE,S0_,180,srange);s.put(KE,S0_-E,90,seast);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KE-FR0-46.4,S0_,180,fridge,85.,ox=332.9+42.5,oy=KB);s.finish()
IX0,IX1,IY0,IY1=586.,728.,-1887.2,-1807.9
@part
def Island():
    s=new('Island');a,c,e,f=IX0,IX1,IY0,IY1;s.b(a,c,e,f,88,92,QW,.22);s.b(c-4,c,e,f,0,88,QW,.22)                                   # top, stone end on the kitchen side only
    X0=a+6;D=f-1.-(e+15);L=c-4-X0;m=L-78.                    # seen from the range: end panel, drawer over door, bay next to the stone end
    def run(s):
        baybase(s,m,L,D);microwave(s,m+14.,m+71.,42.,73.5,D-13.);base(s,1.9,m,D);fronts(s,[(1.9,m,10,71.8),(1.9,m,71.8,87.6)],D);pulls(s,[((m+1.9)/2,80.5,False),(m-4.5,57,True)],D)
        s.b(0,1.9,0,D,0,88,CB,.1);s.b(1.9,L,0,2,0,88,CB,0)
    s.put(X0,e+15,0,run);s.finish()
# ------------------------------------------------------------------ 3. bathroom, laundry
QB='S_U02_Quartz';VX=BW1+.1;VL=182.8;MC=107.8               # one centre line for basin, faucet, doors and mirror
@part
def BathVanity():
    s=new('BathVanity')
    def v(s):vanitycols(s,0,VL,MC,[(1,37,'d'),(37,MC-38.5,'d'),(MC-38.5,MC+38.5,'p'),(MC+38.5,VL-1,'d')],d=53.5,stone=QB);oncounter(s,.4,36.8,87.,256.9,28.5,32.)
    s.put(VX,N0,0,v);s.finish()
def mirrors(s,fn):s.put(VX,N0,0,lambda s:fn(s,MC-70.4,MC+70.4,99,205,'frame',y=4.1))      # wide enough to cover the shared strips of the old mirror, x 663.5 to 830.1
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(774.9,BSN),(0,-1),(1,0),148.1,114.4,H=257,door=72,top=236,hinges=(101,),furr=False,ribs=False);s.finish()      # shower head on the corridor side, as on the plan
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(BW1,E0,N0,-2172.9,0,t,TF,0);s.b(BW1,784.7,-2173.,BSN,0,t,TF,0);a,c=OP['bath'];s.b(a,c,BSN,BSS,0,1.1,QB,.25);a,c=OP['walk'];s.b(BW0,BW1,a,c,0,1.1,QB,.25)
    strip(s,[(766.4,BSN),(771.7,BSN),(771.7,-2173.9),(784.7,-2173.9)],TF);strip(s,[(E0,-2173.9),(E0,N0),(BW1,N0),(BW1,-2260.5)],TF);strip(s,[(BW1,-2154.1),(BW1,BSN),(659.9,BSN)],TF);s.finish()
@part
def BathSmall():
    s=new('BathSmall');p=s.put
    p(BW1,-2275.5,-90,towelring,0,150,1);p(BW1,-2275.5,-90,wallplate,0,110,'s');p(844.8,N0,0,wallplate,0,106,'o')
    s.b(BW0+4,BW0+7,N0,-2254,1,252,'S_U02_White',0)                      # hidden inside the wall: keeps the closet lamp off the counter, as in L10
    p(E0,-2249,90,towelbar,0,67,118);p(E0,-2222.5,90,paperloop,0,72,-1);p(778.2,-2173.9,180,roundhook,0,132);s.finish()
@part
def Laundry():s=new('Laundry');s.put(503.,-2062.3,180,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
RUNS_=[[(286.6,MS),(LX,MS),(LX,S0_),(590,S0_)],[(531.5,CS),(531.5,MS),(393,MS)],[(659.9,BSS),(BW1,BSS),(BW1,CS),(638.4,CS)],[(E0,-2043.3),(E0,BSS),(766.4,BSS)],
 [(KE,-1888.6),(KE,-1898),(E0,-1898),(E0,-1935.9)],
 [(BW0,-2260.5),(BW0,N0),(HW,N0),(HW,-2252.4),(BE,-2252.4),(BE,N0),(77,N0),(77,-2303),(LX,-2303),(LX,MN),(286.6,MN)],
 [(393,MN),(BE,MN),(BE,WN),(HW,WN)],[(514.9,WN),(531.5,WN),(531.5,-2093),(BW0,-2093),(BW0,-2154.1)],
 [(630.9,CN_),(BW0,CN_),(BW0,-2080),(531.5,-2080),(531.5,CN_),(539.5,CN_)]]
@part
def Trim():
    s=new('Trim')
    for r in RUNS_:strip(s,r)
    s.finish()
@part
def Closet():                                               # systems as in L10, to L04's walls (GUESS)
    s=new('Closet');s.put(HW,N0,0,closetwall,BW0-HW,a=94.,b=152.,Z=(10,41,69,97,125,154,182));s.put(BW0,-2093.,180,hangbay,BW0-531.5)
    s.put(531.5,-2080.,0,coatwall,BW0-531.5,68.);s.put(531.5,-2080.,0,wirepanel,16.5,54.5,26,135);s.finish()
# ------------------------------------------------------------------ 5. small details: where L10 has them, mirrored (GUESS)
@part
def Fittings():
    s=new('Fittings');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    W(LX,-1841,-90,44,'o');W(353,S0_,180,44,'o');W(65,S0_,180,44,'o');W(546,S0_,180,44,'o');W(202,MS,0,44,'o');W(408,MS,0,111,'s');p(470,MS,0,thermostat,0,113)
    W(LX,-2141,-90,44,'o');W(100,N0,0,44,'o');W(371,N0,0,44,'o');W(162,MN,180,44,'oo')
    W(E0,-1921,90,109,'s');W(BW0,-2273,90,109,'s');W(523.5,WN,180,107,'s');W(BW1,-2026.5,-90,109,'ss')
    for u in(60,169):p(KE,S0_-u,90,wallplate,0,109,'o',False,.9)
    for x in(706,850):p(x,S0_,180,wallplate,0,109,'o',False,.9)
    p(239,MS,0,grille,-23,23,284,302);p(BE,-2206,90,grille,-23,23,251,270);p(BE,-2308,90,accesspanel,0,35,72,133,-1)
    spots(s,[(255,-1900,305),(276,-2140,274),(790,-2190,257),(520,-2255,257)],[(255,-1806,305)]);fan(s,795,-2262,257);s.finish()
#MORE
if __name__=='__main__':
    for n in _arg[_arg.index('--')+1:]:A_[n]()
