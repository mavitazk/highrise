"""U06 (stack 06, floors 47 to 52, looks north): what goes where. Sizes from the floor plan, style from the owner's walkthrough video of this unit; guesses are marked GUESS.
blender -b --factory-startup -P u06_models.py -- NAME ...   -> fbx/SM_B_U06_*.fbx. Unreal room centimetres, floor at z=0. North is -y."""
import os;UN='U06';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
# walls (room faces)
W0,E0,DL,DB=1173.,1873.,1543.7,1558.7                       # west, east; divider: living side, bedroom side
CN,CS=-3424.1,-3408.6                                       # closet north wall: bedroom side, closet side
BN,BS=-3147.9,-3132.4                                       # closet/bath wall: closet side, bath side
KX,KY,KN=1591.3,-3408.6,-3106.3                             # range wall, its north end, sink wall
CX=1613.3;SN,SS,SX,BB=-2986.7,-2967.7,1723.2,-2818.6        # closet and bath west wall; shower partition: bath side, shower side, end; bath south wall
PN,PS,PW,HP=-3085.3,-2811.8,1503.2,1482.2                   # powder: north, south, west wall inside, hall side
LN,LI,LW=-3012.7,-3027.7,1326.2                             # coat closet front: hall side, inside; its west wall
WY,EDGE=-3831.,20.35;LY=WY+EDGE-.35                         # window origin (glass 8 cm outside), ledge depth, painted face under the ledge
CHX,CHN,CHS=1222.6,-3457.,-3393.5                           # chase on the west wall (floor plan)
# ------------------------------------------------------------------ 1. shell
LIV=dict(L=343.2,W=dict(panel=[(0,14),(143,198),(331,343.2)],jamb=[(14,20.5),(136.5,143),(198,204.5),(321,331)],pane=[(20.5,136.5),(204.5,321)]))
BED=dict(L=314.3,W=dict(jamb=[(0,3),(111.5,118),(175.5,182),(295.5,302)],pane=[(3,53),(182,235)],mull=[(53,61),(235,243)],sash=[(61,111.5),(243,295.5)],panel=[(118,175.5),(302,314.3)]))
@part
def Windows():
    s=new('Windows')
    for r,x in((LIV,W0),(BED,DB)):s.put(x,WY,0,window,r['W'],r['L'])
    s.finish()
@part
def Ledge():s=new('Ledge');s.put(W0,WY,0,ledge2,LIV['L'],EDGE,(139.7,),sd=.5);s.put(DB,WY,0,ledge2,BED['L'],EDGE,(57.,),sd=EDGE-55);s.finish()
WF,WI=-2908.6,-2896.6;OP=dict(bed=(-3536.3,-3444.9),walk=(1702.4,1793.8),bath=(1699.7,1791.1),coat=(1357.,1448.4),powder=(-3009.4,-2918.),wd=(1398.8,1475.));EY=(-2887.8,-2796.4)
HALL=((W0,1311.2,KN+1.5,-2786.3),(1311.2,HP,LN,WF));STEP=(W0,1311.2,KN,KN+1.5)   # hallway with the 257 ceiling; step at its open end
@part
def Drops2():                                                # ceilings: bedroom 274, closets and baths 257 as in the other units (GUESS); lowered strip along the west wall from the video
    s=new('Drops2')
    for q,z in(((DB,E0,-3796.,CN),274),((CX,E0,CS,BN),257),((CX,E0,BS,BB),257),((PW,KX,PN,PS),257),((LW,HP,PN,LI),257),((1394.5,HP,WI,PS),257)):s.b(*q,z,305.2,CP,0)
    s.b(W0-.2,1229,LY-.5,CHN+.5,294,305.2,PT,1.2);s.b(W0-.2,CHX,CHN,CHS,0,305,PT,0)                                       # strip, chase
    e,f=OP['wd'];z=233.7                                       # front wall of the service closet (utility panel in Closet) and the laundry
    for x0,x1,z0 in((1304.25,e,0),(f,HP+.1,0),(e,f,z)):s.b(x0,x1,WF,WI,z0,304.95,PT,0)
    for q in HALL:s.b(*q,257,305.2,CP,0)                      # lower entry hallway (the owner, 2026-12-23), height of U02's
    s.b(*STEP,256.98,305.1,PT,0)                             # wall-coloured face of the step up to the rooms
    s.finish()
@part
def DoorFrames2():
    s=new('DoorFrames2');T=233.7
    door(s,'y',*OP['bed'],DL,DB,T);door(s,'x',*OP['bath'],BN,BS,T);door(s,'x',*OP['coat'],LI,LN,T);door(s,'y',*OP['powder'],HP,PW,T)
    door(s,'x',*OP['wd'],WF,WI,T,sides=(1,1,0,0))
    entryframe(s,'y',W0,1159.,*EY,7.2,8.);s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(1606.4,1799.4,CN-8.4,CN,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen
SK,P,E=131.6,235.6,274.6                                    # from the corner: sink centre, pantry, end of the run
@part
def KitCab():s=new('KitCab');s.put(KX,KY,90,fridgerun,KN-KY,92.8,134.2,210.4);s.put(KX,KN,180,sinkrun,SK,P,E);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX,KY+46.4,90,fridge,85.,ox=332.9+42.5,oy=KB,mir=True);s.finish()
@part
def Island():s=new('Island');s.put(1332.8,-3274.2,-90,island,142.4,80.6);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
VY=-3124.3
@part
def BathVanity():s=new('BathVanity');s.put(E0,VY,90,vanity,0,212.3,(41.6,170.7),1,d=53.5,stone=QB);s.finish()
@part
def PowderVanity():
    s=new('PowderVanity');W=KX-PW-.2;s.put(PW+.1,PN,0,vanitycols,0,W,W/2,[(1,W-1,'p')],d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(E0,VY,90,lambda s:fn(s,2.,212.3,98,208,'frame',y=2.9));s.put(PW,PN,0,lambda s:fn(s,3.,85.1,98,208,'bars',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(CX,SS-9.8),(1,0),(0,1),BB-SS+9.8,SX-CX,H=257,door=75,top=236,hinges=(101,),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(CX,E0,BS,SN,0,t,TF,0);s.b(SX,E0,SN-.1,BB,0,t,TF,0);s.b(PW,KX,PN,PS,0,t,TF,0)
    a,c=OP['bath'];s.b(a,c,BN,BS,0,1.1,QB,.25);a,c=OP['powder'];s.b(HP,PW,a,c,0,1.1,QB,.25)
    trim_=lambda P:strip(s,P,TF);trim_([(SX,BB),(E0,BB),(E0,BS),(1798.6,BS)]);trim_([(1692.2,BS),(CX,BS),(CX,SN),(SX,SN),(SX,SS)]);trim_([(PW,-2910.5),(PW,PS),(KX,PS),(KX,PN),(PW,PN),(PW,-3016.9)]);s.finish()
@part
def BathSmall():
    s=new('BathSmall');p=s.put
    p(1846,BS,0,towelring,0,150,1);p(1840,BS,0,wallplate,0,111,'o');p(1816.5,BS,0,wallplate,0,111,'sss');p(E0,-2903,90,wallplate,0,104,'o')
    p(1791,BB,180,towelbar,0,65,118);p(SX,(SN+SS)/2,-90,roundhook,0,150)
    p(PW,-3055,-90,towelring,0,140,1);p(PW,-3025.5,-90,wallplate,0,110,'ss');p(KX,-3047,90,wallplate,0,106,'o');p(KX,-2866,90,paperloop,0,72)
    s.b(1795,E0,BN+5,BS-5,1,252,'S_U02_White',0);s.finish()   # hidden inside the wall: keeps the closet lamp off the counter, as in L10
@part
def Laundry():s=new('Laundry');s.put(1472.9,PS-.5,180,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim2():
    s=new('Trim2')
    trim(s,[[(DL,-3543.8),(DL,LY),(W0,LY),(W0,CHN),(CHX,CHN),(CHX,CHS),(W0,CHS),(W0,-2895.)],[(W0,-2788.4),(W0,-2786.3),(1304.3,-2786.3),(1304.3,WF),(1391.3,WF)],
     [(1480.4,LN),(1455.9,LN)],[(1349.5,LN),(1311.2,LN),(1311.2,KN),(1316.5,KN)],[(1527.,KY),(1527.,CN),(DL,CN),(DL,-3437.4)],
     [(DB,-3437.4),(DB,CN),(1702.4,CN),(1702.4,CS),(CX,CS),(CX,BN),(1692.2,BN)],[(1798.6,BN),(E0,BN),(E0,CS),(1793.8,CS),(1793.8,CN),(E0,CN),(E0,LY),(DB,LY),(DB,-3543.8)],
     [(1455.9,LI),(HP,LI),(HP,PN),(LW,PN),(LW,LI),(1349.5,LI)]]);s.finish()
@part
def Closet2():                                               # east wall as in the video; west wall its mirror image (GUESS). Coat closet: shelf and rod of the U05 video (GUESS)
    s=new('Closet2');W=BN-CS;s.put(E0,CS,90,closetwall2,W,95.,152.);s.put(CX,CS,-90,closetwall2,W,95.,152.,mir=True)
    s.put(LW,PN,0,rodshelf,HP-LW);s.put(LW,-3040.,-90,wirepanel,0,34,26,135);s.put(1379.2,WF,180,accesspanel,0,59.2,20,215);s.finish()
# ------------------------------------------------------------------ 5. small details: windows, kitchen, bath and closet from the video, the rest GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    W(1344,LY,0,44,'o');W(W0,-3765,-90,44,'o');W(W0,-3560,-90,44,'o');W(DL,-3700,90,44,'o');W(DL,-3688.5,90,44,'o');W(DL,-3557,90,111,'s');p(DL,-3576,90,thermostat,0,113)
    W(DB+147,LY,0,44,'o');W(DB,-3700,-90,44,'o');W(DB,-3711.5,-90,44,'o');W(E0,-3780,90,46,'o');W(E0,-3640,90,44,'o');W(1835,CN,180,44,'o');W(1580,CN,180,109,'s')
    W(1835,CS,0,109,'s');W(W0,-2908,-90,109,'sss')
    for u,g in((114,'o'),(225,'o')):p(KX,KY+u,90,wallplate,0,109,g,False,.9)
    for u,g in((31,'o'),(93,'so'),(196,'oo')):p(KX-u,KN,180,wallplate,0,109,g,False,.9)
    p(DL,-3625,90,grille,-30,30,280,300);p(1748,CN,180,grille,-23,23,251,270)
    spots(s,[(1400,-3560,305),(1716,-3600,274),(1790,-2960,257),(1743,-3225,257),(1240,-3050,257)],[(1480,-3545,305),(1650,-3600,274)]);fan(s,1800,-2880,257);fan(s,1547,-2880,257);s.finish()
#MORE
if __name__=='__main__':run()
