"""L06 (stack 06 on floors 41 to 46, north-west corner, under U05): what goes where. Sizes from the floor plan; no photos or video, so the style is that of U02, L09, U05 and U06 and every choice the plan does not show is a GUESS.
blender -b --factory-startup -P l06_models.py -- NAME ...   -> fbx/SM_B_L06_*.fbx. Unreal room centimetres, floor at z=0. North is -y, east is +x."""
import os;UN='L06';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WX,WY,EDGE=9.,-3831.,20.35;LX,LY=WX+EDGE-.35,WY+EDGE-.35    # window origins west and north (glass 8 cm outside), painted faces under the ledge
V1,B0,B1,BS=617.,630.,984.,-3465.5                          # living east wall, bedroom west, east, south
KY,XE=-3233.,427.                                           # kitchen wall, end of the fridge cabinet
K0,K1,KN,KS=8.,77.,-3464.,-3397.                            # column box
PW,PWI,P0,PE,PN,PS=507.,520.,528.9,758.5,-3452.5,-3359.      # powder; west wall 9 cm thicker than in the old model, so the shared mirror strip ends up in the mirror, as on the plan
HN,BE,BSS=-3346.,771.5,-3359.                               # hall north wall, bedroom side of the powder wall, inside of the hall wall
D0,D1,DN,DS=897.5,910.5,-3697.,-3684.                       # bedroom closet front (outside, inside), its north wall
A0,A1,AS=997.,1153.,-3409.                                  # bath west, east, south
Q1,QN,QI,QS,VS,VW=1156.,-3396.,-3334.5,-3321.5,-3128.,958.  # coat closet east, north, inside and outside of its front; entry south wall and west wall
L0,L1,LE,LN=1098.,1111.,1205.,-3321.5                       # laundry front (outside, inside), east, north
OP=dict(powder=(589.5,680.9),bed=(794.8,886.2),closet=(-3668.9,-3486.),bath=(-3808.9,-3717.5),coat=(1002.1,1093.5),wd=(-3315.9,-3133.),entry=(1001.1,1092.5))
HALL=((PW+1.5,B1,HN,KY),(VW,B1,KY,VS),(B1,L0,QS,VS));STEP=(PW,PW+1.5,HN,KY)   # hallway with the 257 ceiling; step at its open end
# ------------------------------------------------------------------ 1. shell
WLIV=dict(L=617.,W=dict(jamb=[(0,13),(221.5,228),(294,300.5),(579.5,586)],pane=[(13,78),(86,164),(300.5,437),(502,579.5)],mull=[(78,86),(164,172),(437,445),(494,502)],sash=[(172,221.5),(445,494)],panel=[(228,294),(586,617)]))
WBED=dict(L=354.,W=dict(jamb=[(29,35.5),(132.5,139),(212,218.5),(347.5,354)],pane=[(35.5,132.5),(218.5,347.5)],panel=[(0,29),(139,212)]))
WBA=dict(L=156.,W=dict(jamb=[(0,6.5),(139,145.5)],pane=[(6.5,82)],mull=[(82,90)],sash=[(90,139)],panel=[(145.5,156)]))
WWE=dict(L=607.,W=dict(jamb=[(21,27.5),(306.5,313),(379,385.5),(594,607)],pane=[(27.5,87),(151,306.5),(442,512),(520,594)],mull=[(87,95),(143,151),(434,442),(512,520)],sash=[(95,143),(385.5,434)],panel=[(0,21),(313,379)]))
@part
def Windows():
    s=new('Windows');s.put(0,WY,0,window,WLIV['W'],WLIV['L']);s.put(B0,WY,0,window,WBED['W'],WBED['L']);s.put(A0,WY,0,window,WBA['W'],WBA['L']);s.put(WX,KY,-90,window,WWE['W'],WWE['L']);s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(WX,KY,-90,ledge2,WWE['L'],EDGE,(310.,),sd=.5);s.put(WX+EDGE-.1,WY,0,ledge2,V1-(WX+EDGE-.1),EDGE,(270.,),sd=.5);s.put(B0,WY,0,ledge2,WBED['L'],EDGE,(136.,),sd=EDGE-55);s.put(A0,WY,0,ledge2,WBA['L'],EDGE,(),sd=.5);s.finish()
@part
def Drops2():                                                # ceilings: bedroom 274, closets and baths 257 as in the other units (GUESS)
    s=new('Drops2')
    for q,z in(((B0,D0,-3796.,BS),274),((BE,D0,BS,BSS),274),((D0,B1,-3796.,DN),274),((D1,B1,DS,-3465.),257),((A0,A1,LY-.2,AS),257),((PWI,PE,PN,PS),257),((A0,Q1,QN,QI),257),((L1,LE,LN,VS),257)):s.b(*q,z,305.2,CP,0)
    s.b(PWI-.3,P0,PN,PS,0,305,PT,0)
    for q in HALL:s.b(*q,257,305.2,CP,0)                      # lower entry hallway (the owner, 2026-12-23), height of U02's
    s.b(*STEP,256.98,305.1,PT,0)                             # wall-coloured face of the step up to the rooms
    s.finish()
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'x',*OP['powder'],PS,HN,T);door(s,'x',*OP['bed'],PS,HN,T);door(s,'y',*OP['closet'],D0,D1,T);door(s,'y',*OP['bath'],B1,A0,T);door(s,'x',*OP['coat'],QI,QS,T,sides=(0,1,1,0));door(s,'y',*OP['wd'],L0,L1,T,sides=(0,0,0,0))
    entryframe(s,'x',VS,-3097.,*OP['entry'],8.,5.4);s.finish()
# ------------------------------------------------------------------ 2. kitchen: order and sizes from the plan, left (east) to right (window)
@part
def KitCab():
    s=new('KitCab');s.put(XE,KY,180,linekitchen,[('F',0,92.8),('l',92.8,134.3),('R',134.3,210.5),('W',210.5,271.1),('S',271.1,361.9),('D',361.9,398.)],[('r',92.8,134.3),('p',210.5,304.2),('p',304.2,398.)]);s.finish()
@part
def Fridge():s=new('Fridge');s.put(XE-46.4,KY,180,fridge,85.,ox=332.9+42.5,oy=KB,mir=True);s.finish()
@part
def Island2():
    s=new('Island2');s.put(288.3,-3492.1,0,island6,210.2,91.5,28.,[(0,62,'r'),(62,124,'l'),(124,198.3,'bay')],mir=True)                             # stone end at the hall side
    y0=-3492.1;s.b(K1-.1,78.3,y0,y0+91.5,88,92,QW,0);s.b(K1-.1,84.2,y0+28,y0+90.5,0,88,CB,0);s.finish()                                        # closed up to the pillar (the owner, 2026-12-23)
# ------------------------------------------------------------------ 3. bathrooms, laundry
V0=-3810.6
@part
def BathVanity():s=new('BathVanity');s.put(A1,V0,90,vanitycols,0,150.,75.,[(1,37,'d'),(37,113,'p'),(113,149,'d')],d=53.5,stone=QB);s.finish()      # plan: one basin
@part
def PowderVanity():s=new('PowderVanity');s.put(P0,PS,-90,vanitycols,0,93.5,46.7,[(1,92.5,'p')],d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(A1,V0,90,lambda s:fn(s,2.,148.,98,208,'frame',y=2.9));s.put(P0,PS,-90,lambda s:fn(s,2.,91.5,98,208,'bars',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(A1+9.8,AS),(0,-1),(-1,0),A1-A0+9.8,94.5,H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(A0,A1,WY-1,AS,0,t,TF,0);s.b(P0,PE,PN,PS,0,t,TF,0)
    a,c=OP['bath'];s.b(B1,A0,a,c,0,1.1,QB,.25);a,c=OP['powder'];s.b(a,c,PS,HN,0,1.1,QB,.25);trim_=lambda P:strip(s,P,TF)
    trim_([(A0,-3710),(A0,-3503.5)]);trim_([(A1,-3503.5),(A1,LY),(A0,LY)]);trim_([(688.4,PS),(PE,PS),(PE,PN),(P0,PN),(P0,PS),(582,PS)]);s.finish()
@part
def BathSmall():                                            # towel bar, hooks and paper holders where the plan shows them, the rest GUESS
    s=new('BathSmall');p=s.put
    p(A0,-3560,-90,towelbar,-31,31,118);p(A0,-3695,-90,wallplate,0,111,'ss');p(A1,-3530,90,roundhook,0,150);p(A1,-3650,90,paperloop,0,72,-1);p(A1,-3580,90,wallplate,0,104,'o')
    p(700,PS,180,paperloop,0,72);p(566,PN,0,towelring,0,140,1);p(700,PS,180,wallplate,0,111,'s');p(P0+60,PN,0,wallplate,0,106,'o');s.finish()
@part
def Laundry():s=new('Laundry');s.put(LE,-3308.,90,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim2():
    s=new('Trim2')
    trim(s,[[(XE,KY),(VW,KY),(VW,VS),(993.1,VS)],[(994.6,QS),(B1,QS),(B1,HN),(893.7,HN)],[(787.3,HN),(688.4,HN)],[(582,HN),(PW,HN),(PW,BS),(V1,BS),(V1,LY),(LX,LY),(LX,KN),(K1,KN)],[(K1-.1,KS),(LX,KS),(LX,KY-61.)],
     [(893.7,BSS),(D0,BSS),(D0,-3478.5)],[(D0,-3676.4),(D0,DN),(B1,DN),(B1,-3710)],[(B1,LY),(B0,LY),(B0,BS),(BE,BS),(BE,BSS),(787.3,BSS)],[(D1,-3478.5),(D1,-3465),(B1,-3465),(B1,DS),(D1,DS),(D1,-3676.4)],
     [(1101,QI),(Q1,QI),(Q1,QN),(A0,QN),(A0,QI)],[(L1,-3133),(L1,VS),(LE,VS),(LE,LN),(L1,LN)]]);s.finish()
@part
def Closet():                                               # bedroom closet: the system of the U06 video along the back (GUESS); coat closet and laundry: shelf and rod of the U05 video
    s=new('Closet');s.put(B1,DS,90,closetwall2,219.,74.,140.);s.put(A0,QN,0,rodshelf,159.,182.);s.put(LE,-3222.,90,rodshelf,94.,182.);s.put(Q1,-3385,90,wirepanel,5,39,26,135);s.put(D0,-3440,90,accesspanel,0,62,20,215);s.finish()
# ------------------------------------------------------------------ 5. small details, all GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(130,340,540):W(x,LY,0,44,'o')
    for y in(-3720,-3540):W(LX,y,-90,44,'o')
    W(V1,-3640,90,44,'o');W(V1,-3628,90,44,'o');W(PW,-3372,90,109,'sss');p(PW,-3396,90,thermostat,0,113);W(740,KY,180,44,'o')
    W(940,KY,180,109,'ss');W(VW,-3150,-90,109,'ss');W(B0,-3700,-90,44,'o');W(B0,-3540,-90,44,'o');W(790,LY,0,44,'o');W(D0,-3372,90,109,'ss');W(B1,-3334,90,109,'s')
    for u,g in((113,'o'),(240,'so'),(380,'o')):p(XE-u,KY,180,wallplate,0,109,g,False,.9)
    p(V1,-3550,90,grille,-30,30,280,300);p(700,BS,180,grille,-23,23,251,270);p(PW,-3289.5,90,grille,-25,25,280,300);p(PW,-3410,90,grille,-25,25,280,300)
    spots(s,[(470,-3700,305),(90,-3700,305),(700,-3700,274),(1070,-3540,257),(640,-3300,257),(640,-3390,257)],[(470,-3560,305),(850,-3560,274),(760,-3290,257)]);fan(s,1100,-3560,257);fan(s,700,-3405,257);fan(s,1150,-3170,257,12.);s.finish()
#MORE
if __name__=='__main__':run()
