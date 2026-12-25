"""L13 (stack 13 on floors 41 to 46, south side between 12 and 01): what goes where. Sizes from the floor plan; no photos or video, so the style is that of U02, U05 and U06 and every choice the plan does not show is a GUESS.
blender -b --factory-startup -P l13_models.py -- NAME ...   -> fbx/SM_B_L13_*.fbx. Unreal room centimetres, floor at z=0. North is -y, east is +x."""
import os;UN='L13';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WY,EDGE=-9.,20.35;LY=WY-EDGE+.35                            # window origin (glass 8 cm outside), painted face under the ledge
W0,B1,B2,BN=2323.5,2635.5,2648.5,-397.                      # west wall; bedroom east, living side of that wall, bedroom north
K0,K1,KT=2605.5,2673.5,-77.                                 # column box between the bedroom and living windows
EE1,KN,KE=3017.5,-608.5,-300.6                               # living and kitchen east wall, sink wall, south end of the fridge cabinet
CN,CS,CEE,CXX,CJ,CHH=-674.,-410.,2570.,2609.5,-555.,-602.      # closet north, south, east; recess by the mechanical box: east end, south, north
TN,TS,TEE,SX,SN,SS=-999.,-687.,2609.5,2497.5,-855.,-842.     # bath north, south, east; shower partition: end, shower side, room side
HWW,HN,HEE,KWW,KB_=2622.5,-799.,2798.5,2739.5,-621.5           # hall west, north, laundry wall, west end and north side of the kitchen wall
L0=2811.5                                                   # laundry west
OP=dict(bed=(-381.1,-289.7),barn=(2394.1,2485.5),bath=(2394.9,2486.3),bath2=(-791.1,-699.7),wd=(-727.1,-635.7),entry=(2651.,2742.4))
# ------------------------------------------------------------------ 1. shell
WBED=dict(L=282.,W=dict(jamb=[(0,6.5),(82,88.5),(146.5,153),(275.5,282)],pane=[(6.5,82),(153,275.5)],panel=[(88.5,146.5)]))
WLIV=dict(L=311.,W=dict(jamb=[(14.5,21),(304.5,311)],pane=[(21,165.5),(230.5,304.5)],mull=[(165.5,173.5),(222.5,230.5)],sash=[(173.5,222.5)],panel=[(0,14.5)]))
@part
def Windows():s=new('Windows');s.put(K0,WY,180,window,WBED['W'],WBED['L']);s.put(EE1,WY,180,window,WLIV['W'],WLIV['L']);s.finish()
@part
def Ledge():s=new('Ledge');s.put(K0,WY,180,ledge2,WBED['L'],EDGE,(150.,),sd=EDGE-55);s.put(EE1,WY,180,ledge2,EE1-K1,EDGE,(169.,),sd=.5);s.finish()
@part
def Drops():                                                # ceilings: bedroom 274, closet, bath and laundry 257 as in the other units (GUESS)
    s=new('Drops')
    for q,z in(((W0,B1,BN,-44.),274),((W0,2492.,CN,CHH),257),((W0,CEE,CHH,CS),257),((CEE,CXX,CHH,CJ),257),((W0,TEE,TN,TS),257),((L0,EE1,HN,KB_),257)):s.b(*q,z,305.2,CP,0)
    s.finish()
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'y',*OP['bed'],B1,B2,T);door(s,'x',*OP['bath'],TS,CN,T,sides=(1,1,1,0));door(s,'y',*OP['bath2'],TEE,HWW,T);door(s,'y',*OP['wd'],HEE,L0,T);entryframe(s,'x',HN,-826.,*OP['entry'],8.,8.);s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(2388.5,2581.5,BN,BN+8.4,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen: the U06 kitchen mirrored, sizes from the plan
SK,P,E=130.5,234.3,272.2                                    # from the corner: sink centre, pantry, end of the run
@part
def KitCab():s=new('KitCab');s.put(EE1,KE,90,fridgerun,KE-KN,92.8,138.6,214.8,mir=True);s.put(EE1,KN,0,sinkrun,SK,P,E,mir=True);s.finish()
@part
def Fridge():s=new('Fridge');s.put(EE1,KE-46.4,90,fridge,85.,ox=332.9+42.5,oy=KB);s.finish()
@part
def Island():s=new('Island');s.put(2761.2,-439.5,-90,island,140.4,79.,mir=True);s.finish()
# ------------------------------------------------------------------ 3. bathroom, laundry
V0=-697.4
@part
def BathVanity():s=new('BathVanity');s.put(W0,V0,-90,vanity,0,210.3,(41.1,169.1),1,d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(W0,V0,-90,lambda s:fn(s,2.,208.3,98,208,'frame',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(TEE,TN-9.8),(-1,0),(0,1),SN-TN+9.8,TEE-SX,H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(W0,SX,TN,TS,0,t,TF,0);s.b(SX,TEE,SS,TS,0,t,TF,0)
    a,c=OP['bath'];s.b(a,c,TS,CN,0,1.1,QB,.25);a,c=OP['bath2'];s.b(TEE,HWW,a,c,0,1.1,QB,.25);t_=lambda P:strip(s,P,TF)
    t_([(2496,TN),(W0,TN),(W0,TS),(2387.4,TS)]);t_([(2493.8,TS),(TEE,TS),(TEE,-692.2)]);t_([(TEE,-798.6),(TEE,SS),(SX,SS),(SX,SN)]);s.finish()
@part
def BathSmall():                                            # towel bar, ring and hook where the plan shows them, the rest GUESS
    s=new('BathSmall');p=s.put
    p(2455,TN,0,towelbar,-31,31,118);p(2357,TS,180,towelring,0,150,1);p(SX,(SN+SS)/2,90,roundhook,0,150);p(2560,SS,0,wallplate,0,111,'ss');p(W0,-920,-90,wallplate,0,106,'o');s.finish()
@part
def Laundry():s=new('Laundry');s.put(EE1,-790.,90,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim():
    s=new('Trim');xb,xc=OP['barn']
    trim(s,[[(B2,-282.2),(B2,KT),(K1,KT),(K1,LY),(EE1,LY),(EE1,KE)],[(EE1-E,KN),(KWW,KN),(KWW,KB_),(HEE,KB_),(HEE,-628.2)],[(HEE,-734.6),(HEE,HN),(2750.4,HN)],[(2643,HN),(HWW,HN)],[(HWW,-692.2),(HWW,-542),(2583,-542),(2583,CS),(B2,CS),(B2,-388.6)],
     [(B1,-388.6),(B1,BN),(xc,BN),(xc,CS),(CEE,CS),(CEE,CJ),(CXX,CJ),(CXX,CHH),(2492,CHH),(2492,CN)],[(2387.4,CN),(W0,CN),(W0,CS),(xb,CS),(xb,BN),(W0,BN),(W0,LY),(K0,LY),(K0,KT),(B1,KT),(B1,-282.2)],
     [(L0,-628.2),(L0,KB_),(EE1,KB_),(EE1,HN),(L0,HN),(L0,-734.6)]]);s.finish()
@part
def Closet():                                               # the system of the U06 video on both walls (GUESS), shelf and rod in the laundry, door of the mechanical box as on the plan
    s=new('Closet');s.put(W0,CS,-90,closetwall2,CS-CN,95.,165.);s.put(CEE,CS,90,closetwall2,CS+542.,41.,86.,mir=True);s.put(EE1,-712.,90,rodshelf,90.,182.);s.put(2528,CHH,0,accesspanel,0,59,20,215);s.finish()
# ------------------------------------------------------------------ 5. small details, all GUESS
@part
def Fittings():
    s=new('Fittings');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(2760,2930):W(x,LY,180,44,'o')
    W(EE1,-150,90,44,'o');W(EE1,-250,90,44,'o');W(B2,-150,-90,44,'o');W(B2,-138,-90,44,'o');W(B2,-262,-90,109,'sss');p(B2,-240,-90,thermostat,0,113)
    W(HWW,-640,-90,44,'o');W(2583,-476,-90,44,'o');W(HEE,-770,90,109,'ss');W(L0+60,KB_,180,109,'s')
    W(2400,LY,180,44,'o');W(W0,-300,-90,44,'o');W(W0,-70,-90,44,'o');W(B1,-268,90,109,'ss');W(2560,BN,0,44,'o');W(CXX,-578,90,109,'s')
    for u,g in((60,'o'),(205,'so')):p(EE1-u,KN,0,wallplate,0,109,g,False,.9)
    p(EE1,KE-116,90,wallplate,0,109,'o',False,.9)
    p(2545,BN,0,grille,-23,23,251,270);p(B2,-200,-90,grille,-30,30,280,300);p(HWW,-600,-90,grille,-25,25,280,300)
    spots(s,[(2720,-100,305),(2940,-130,305),(2400,-200,274),(2690,-560,305),(2420,-800,257)],[(2830,-230,305),(2480,-330,274),(2700,-670,305)]);fan(s,2560,-770,257);fan(s,2900,-770,257,12.);s.finish()
#MORE
if __name__=='__main__':run()
