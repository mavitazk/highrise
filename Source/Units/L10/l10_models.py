"""L10 (stack 10, floors 41 to 46): what goes where. Sizes from the floor plan and the walkthrough video; guesses are marked GUESS. Shared parts come from U03/kit.py.
blender -b --factory-startup -P l10_models.py -- NAME ...   -> fbx/SM_B_L10_*.fbx. Unreal room centimetres, floor at z=0."""
import os,sys
_l=__file__;_k=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fbx')
PT='S_U02_Putty';CP='M_Ceiling_Paint';A_={}
def part(fn):A_[fn.__name__]=fn;return fn
def new(n):return U('SM_B_L10_'+n)
# walls (room faces)
W0,N0,S0_,MN,MS=2909.,-2663.5,-1966.6,-2320.8,-2306.8        # west, north, south; middle wall: bedroom side, living side
HW,HE,BSN,BSS=3187.6,3213.6,-2396.9,-2381.9                 # hall wall: bath side, closet side; bath/hall wall: bath side, hall side
BW,BE,WN,WS=3405.5,3420.5,-2499.6,-2482.6                   # bedroom west wall: closet side, bedroom side; laundry wall: closet side, laundry side
CX,CY=3759.2,-2244.2                                        # column
# ------------------------------------------------------------------ 1. shell
WX,EDGE=3835.,20.35;LX=WX-EDGE+.35                          # window origin (glass 8 cm outside), ledge depth, painted face under the ledge
LIV=dict(L=277.6,W=dict(jamb=[(0,2.5),(85.2,91.9),(147.5,154.2),(267.2,277.6)],pane=[(2.5,85.2),(214.2,267.2)],panel=[(91.9,147.5)],sash=[(154.2,206.2)],mull=[(206.2,214.2)]))
BED=dict(L=342.7,W=dict(panel=[(0,22),(148.5,201.5)],jamb=[(22,28.5),(141.5,148.5),(201.5,208.5)],sash=[(28.5,79.5)],mull=[(79.5,87.5)],pane=[(87.5,141.5),(208.5,342.7)]))
@part
def Windows():
    s=new('Windows')
    for r,y in((LIV,CY),(BED,N0)):s.put(WX,y,90,window,r['W'],r['L'])
    for a,c in((-2322.8,-2242.),(-2516,-2461)):s.b(3844.6,3878.5,a,c,-30,335,'Concrete',0)     # facade piers: beside the middle wall (narrower than the old one) and behind the bedroom panel
    s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(WX,CY,90,ledge2,LIV['L'],EDGE,(210.,),sd=.5);s.put(WX,N0,90,ledge2,BED['L'],EDGE,(83.5,),sd=EDGE-55)   # the bedroom's lowered strip reaches 35 cm past the ledge
    s.b(3811.,3844.4,MN,-2300,0,304.9,PT,0);s.b(3822.,3844.4,-2300.1,CY,0,304.9,PT,0);s.finish()                              # end of the middle wall and the column, up to the glass
@part
def Drops():                                                # lowered ceilings: 274 and 257 from the video; the entry and hall stay at 305 (GUESS)
    s=new('Drops')
    for q,z in(((BE,3800,N0,MN),274),((W0,HW,N0,BSN),257),((HE,BW,N0,WN),257),((3331.8,BW,WN,-2424.5),257),((HE,3309.8,WS,-2394.4),257),((HE,3331.4,-2379.4,MN),257)):s.b(*q,z,305.2,CP,0)
    s.finish()
EY=(-2374.4,-2283.);OP=dict(bed=(3433.,3524.4),coat=(3223.5,3314.9),bath=(3085.,3176.4),wd=(3223.,3299.2),walk=(-2601.4,-2510.),barn=(-2595.4,-2504.))                      # no mechanical closet door: the owner had the guessed one removed (v26)
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'x',*OP['bed'],MN,MS,T);door(s,'x',*OP['coat'],MN,MS,T,sides=(0,0,1,1));door(s,'x',*OP['bath'],BSN,BSS,T);door(s,'x',*OP['wd'],WN,WS,T,sides=(1,1,0,0));door(s,'y',*OP['walk'],HW,HE,T)
    m='S_U02_EntryFrame';a,c=EY;t=243.8;x=W0
    for q in((a-7.2,a,0,t-2),(c,c+8,0,t-2),(a-7.2,c+8,t-2,t+6)):s.b(x,x+1.8,q[0],q[1],q[2],q[3],m,.15)
    for q in((a,a+2,0,t),(c-2,c,0,t),(a+1.9,c-1.9,t-2,t)):s.b(2890.9,x+1.8,q[0],q[1],q[2],q[3],m,.05)
    s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(BE,BE+8.4,-2601,-2408,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen
KX,KW=3242.,2936.;CN=KX-KW;SK=138.4                          # left end of the range wall, sink wall; sink centre measured from the corner
def erun(s):                                                # range wall, left to right: fridge, drawers, range, corner
    s.b(0,1.9,0,FT,0,SF0-.2,CB,.1);s.b(90.9,92.8,0,FT,0,SF0-.2,CB,.1)
    s.b(1.9,90.9,0,FT-1.95,183.5,SF0,CB,0);fronts(s,[(1.9,46.4,183.5,259.8),(46.4,90.9,183.5,259.8)],FT);pulls(s,[(42.3,198.5,True),(50.5,198.5,True)],FT)
    a,c=92.8,135.8;base(s,a,c);fronts(s,[(a,c,10,42),(a,c,42,70.5),(a,c,70.5,87.6)],F1);pulls(s,[((a+c)/2,z,False) for z in(35.5,64,81.1)],F1)
    r=212.;base(s,r,CN);fronts(s,[(r,CN-F1,10,87.6)],F1);pulls(s,[(r+4.5,73,True)],F1);counter(s,a,c);counter(s,r,CN)
    wallcab(s,a,c,[(a,c)],[c-4.6]);b=CN-F2;m=(r+b)/2;wallcab(s,r,CN,[(r,m),(m,b)],[m-4.1,m+4.1])
    splash(s,a,CN);splash(s,c,r,SF0,88);soffit(s,-.4,94.2,69.9);soffit(s,94.2,CN,37.9)
def srun(s):                                                # sink wall, from the corner to the pantry
    P=236.4;E=265.;k=(P-F2)/6;D=[F2+i*k for i in range(7)];q=F1-1.95;a,c=SK-31,SK+31;base(s,F1-2,P,top=62)
    for b in((F1-2,a,0,q),(c,P,0,q),(a,c,0,10.5),(a,c,55,q)):s.b(*b,62,88,CB,0)                                                 # open around the basin
    e,f=SK-34,SK+34;fronts(s,[(F1,e,10,87.6),(e,SK,10,87.6),(SK,f,10,87.6),(f,P,10,87.6)],F1);pulls(s,[(SK-4.1,73,True),(SK+4.1,73,True),((f+P)/2,80.5,False)],F1)
    counter(s,FC,P,SK);splash(s,.9,P);wallcab(s,F2,P,[(D[i],D[i+1]) for i in range(6)],[D[i]+g for i in(1,3,5) for g in(-4.1,4.1)])
    tallcab(s,P,E-1.9,P+4.7,split=153.,low=105,up=16);s.b(E-1.9,E,0,FT,0,SF0-.2,CB,.1);soffit(s,37.8,P-1.3,37.9);soffit(s,P-1.3,E+.3,69.9)
@part
def KitCab():s=new('KitCab');s.put(KX,S0_,180,erun);s.put(KW,S0_,-90,srun);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX-46.4,S0_,180,fridge,85.,ox=332.9+42.5,oy=KB,mir=True);s.finish()
IX0,IX1,IY0,IY1=3104.,3246.,-2222.,-2142.7
@part
def Island():
    s=new('Island');a,c,e,f=IX0,IX1,IY0,IY1;s.b(a,c,e,f,88,92,QW,.22);s.b(a,a+4,e,f,0,88,QW,.22)                                   # top, stone end on the kitchen side only
    X1=c-6;D=f-1.-(e+15);L=X1-a-4;m=78.                      # seen from the range: bay next to the stone end, then drawer over door, end panel
    def run(s):
        baybase(s,0,m,D);microwave(s,7.,64.,42.,73.5,D-13.);base(s,m,L-1.9,D);fronts(s,[(m,L-1.9,10,71.8),(m,L-1.9,71.8,87.6)],D);pulls(s,[((m+L-1.9)/2,80.5,False),(m+4.5,57,True)],D)
        s.b(L-1.9,L,0,D,0,88,CB,.1);s.b(0,L-1.9,0,2,0,88,CB,0)
    s.put(a+4,e+15,0,run);s.finish()
# ------------------------------------------------------------------ 3. bathroom, laundry
QB='S_U02_Quartz';VX=2999.;MC=3065.3-VX                     # one centre line for basin, faucet, doors and mirror
@part
def BathVanity():
    s=new('BathVanity')
    def v(s):vanitycols(s,0,HW-VX-.1,MC,[(1,27.8,'d'),(27.8,2*MC-27.8,'p'),(2*MC-27.8,135,'d'),(135,HW-VX-1.2,'d')],d=53.5,stone=QB);oncounter(s,131.2,HW-VX-.4,87.,256.9,28.5,136.2)
    s.put(VX,N0,0,v);s.finish()
def mirrors(s,fn):s.put(VX,N0,0,lambda s:fn(s,1.8,130.8,99,205,'frame',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(3063.6,BSN),(0,-1),(-1,0),154.6,109.3,H=257,door=79,top=236,hinges=(101,),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(W0,HW,N0,-2506.3,0,t,TF,0);s.b(3053.8,HW,-2506.4,BSN,0,t,TF,0);a,c=OP['bath'];s.b(a,c,BSN,BSS,0,1.1,QB,.25);a,c=OP['walk'];s.b(HW,HE,a,c,0,1.1,QB,.25)
    strip(s,[(3183.9,BSN),(HW,BSN),(HW,-2502.5)],TF);strip(s,[(HW,-2608.9),(HW,N0),(W0,N0),(W0,-2506.5)],TF);strip(s,[(3053.8,-2507.2),(3073.8,-2507.2),(3073.8,BSN),(3077.5,BSN)],TF);s.finish()
@part
def BathSmall():
    s=new('BathSmall');p=s.put
    p(HW,-2621.,90,towelring,0,150,-1);p(HW,-2621.,90,wallplate,0,110,'s');p(2992.5,N0,0,wallplate,0,106,'o')
    s.b(HW+7,HE-7,N0,-2602.6,1,252,'S_U02_White',0)                      # hidden inside the wall: Unreal's shadows skip the shell here, and the closet lamp lit the counter
    p(W0,-2514.5,-90,towelbar,0,67,118);p(W0,-2568,-90,paperloop,0,72);p(3063.8,-2507.2,180,roundhook,0,132);s.finish()
@part
def Laundry():s=new('Laundry');s.put(3296,-2394.6,180,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
RUNS10=[[(3242.4,S0_),(LX,S0_),(LX,CY),(CX,CY),(CX,MS),(3531.9,MS)],[(3425.5,MS),(3322.4,MS)],[(3216.,MS),(HW,MS),(HW,BSS),(3183.9,BSS)],[(3077.5,BSS),(W0,BSS)],
 [(W0,-2275.),(W0,-2231.6),(KW,-2231.6)],[(3531.9,MN),(LX,MN),(LX,N0),(BE,N0),(BE,-2595.4),(BW,-2595.4),(BW,N0),(HE,N0),(HE,-2608.9)],
 [(3306.7,WN),(3331.8,WN),(3331.8,-2424.5),(BW,-2424.5),(BW,-2504),(BE,-2504),(BE,MN),(3425.5,MN)],
 [(3314.9,MN),(3331.4,MN),(3331.4,-2379.4),(HE,-2379.4),(HE,MN),(3223.5,MN)]]
@part
def Trim():
    s=new('Trim')
    for P in RUNS10:strip(s,P)
    s.finish()
@part
def Closet():                                               # walk-in: north wall and side alcove (its back wall is a GUESS); coat closet with the wiring box cover
    s=new('Closet');s.put(HE,N0,0,closetwall,BW-HE,a=83.,b=136.,Z=(10,41,69,97,125,154,182));s.put(BW,-2424.5,180,hangbay,BW-3331.8)
    s.put(HE,-2379.4,0,coatwall,117.8,73.);s.put(HE,-2379.4,0,wirepanel,20.5,58.5,26,135);s.finish()
# ------------------------------------------------------------------ 5. small details
@part
def Fittings():
    s=new('Fittings');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    W(LX,-2178,90,44,'o');W(3483,S0_,180,44,'o');W(3771,S0_,180,44,'o');W(3290,S0_,180,44,'o');W(3634,MS,0,44,'o');W(3357,MS,0,111,'s');p(3199,MS,0,thermostat,0,113)
    W(LX,-2478,90,44,'o');W(3764,N0,0,44,'o');W(3465,N0,0,44,'o');W(3674,MN,180,44,'oo')
    W(W0,-2262,-90,109,'s');W(HE,-2622,-90,109,'s');W(3319,WN,180,107,'s');W(HW,-2345,90,109,'ss')          # the last pair, in the hall, is a GUESS
    for u in(19,91):p(KW,S0_-u,-90,wallplate,0,109,'o',False,.9)
    for x in(3120,3020):p(x,S0_,180,wallplate,0,109,'o',False,.9)
    p(3597,MS,0,grille,-23,23,284,302);p(BE,-2543,-90,grille,-23,23,251,270);p(BE,-2616,-90,accesspanel,0,35,72,133,1)
    spots(s,[(3585,-2130,305),(3560,-2440,274),(3120,-2560,257),(3300,-2580,257)],[(3497,-2125,305)]);fan(s,3012,-2607,257);s.finish()
#MORE
if __name__=='__main__':
    for n in _arg[_arg.index('--')+1:]:A_[n]()
