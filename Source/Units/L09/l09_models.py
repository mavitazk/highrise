"""L09 (stack 09 on floors 41 to 46, shown as 08 on 47 to 52, north-east corner): what goes where. Sizes from the floor plan; no photos or video, so the style is that of U02, U05 and U06 and every choice the plan does not show is a GUESS.
blender -b --factory-startup -P l09_models.py -- NAME ...   -> fbx/SM_B_L09_*.fbx. Unreal room centimetres, floor at z=0. North is -y, east is +x."""
import os;UN='L09';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WX,WY,EDGE=3836.,-3831.,20.35;LX,LY=WX-EDGE+.35,WY+EDGE-.35    # window origins east and north (glass 8 cm outside), painted faces under the ledge
B0,B1,B2,BS=3053.,3397.,3410.,-3459.5                       # bedroom west, east, living side of that wall, bedroom south
C0,C1,CN,CS=3005.5,3280.,-3446.5,-3280.5                    # closet and bath west, east; closet north, south
BN,BB,SX,SN,SS=-3267.5,-2993.5,3161.,-3154.,-3141.          # bath north, south; shower partition: end, bath side, shower side
P0,PE,PN,PS=3106.5,3357.1,-2980.5,-2856.5                   # powder; its east wall 6 cm thicker than in the old model, so the shared mirror strip ends up in the mirror, as on the plan
HS,KX=-2843.5,3293.                                         # hall north wall, kitchen wall
D0,D1,DN,DS=3513.5,3620.5,-3036.,-2796.5                    # closet block between hall and side room
OP=dict(bed=(-3808.2,-3716.8),barn=(3086.6,3178.),bath=(3084.2,3175.6),powder=(3198.2,3289.6),wd=(3007.4,3083.6),side=(-3005.7,-2914.3),entry=(-2826.,-2734.6))
HALL=((2913.,3375.,HS,-2686.),(2913.,2992.5,-2885.5,HS));STEP=(3375.,3376.5,HS,-2686.)   # hallway with the 257 ceiling; step at its open end
# ------------------------------------------------------------------ 1. shell
WBED=dict(L=344.,W=dict(jamb=[(16.5,23),(125,131.5),(200.9,207.4),(337.5,344)],pane=[(23,125),(207.4,283)],mull=[(283,291)],sash=[(291,337.5)],panel=[(0,16.5),(131.5,200.9)]))
WLIV=dict(L=435.,W=dict(jamb=[(0,6.5),(135.3,141.8),(211.2,217.7),(422,435)],pane=[(6.5,79),(217.7,292),(358,422)],mull=[(79,87),(292,300),(350,358)],sash=[(87,135.3),(300,350)],panel=[(141.8,211.2)]))
WEA=dict(L=803.2,W=dict(jamb=[(0,13),(217.6,224.1),(293.5,300),(585.7,592.2),(661.5,668),(770.1,776.6)],pane=[(13,71),(79,160),(300,437),(505,585.7),(668,770.1)],mull=[(71,79),(160,168),(437,445),(497,505)],sash=[(168,217.6),(445,497)],panel=[(224.1,293.5),(592.2,661.5),(776.6,803.2)]))
WDEN=dict(L=337.,W=dict(jamb=[(28.1,34.6),(322,328.5)],pane=[(34.6,174.5),(182.5,265)],mull=[(174.5,182.5),(265,273)],sash=[(273,322)],panel=[(0,28.1),(328.5,337)]))
@part
def Windows():
    s=new('Windows');s.put(B0,WY,0,window,WBED['W'],WBED['L']);s.put(B2,WY,0,window,WLIV['W'],WLIV['L']);s.put(WX,-3840.,90,window,WEA['W'],WEA['L']);s.put(WX,-3023.,90,window,WDEN['W'],WDEN['L']);s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(B0,WY,0,ledge2,WBED['L'],EDGE,(128.,),sd=EDGE-55);s.put(WX,-3840.,90,ledge2,WEA['L'],EDGE,(220.,589.),sd=.5);s.put(WX,-3023.,90,ledge2,WDEN['L'],EDGE,(31.,),sd=.5)
    s.put(B2,WY,0,ledge2,WX-EDGE-B2+.1,EDGE,(138.,),sd=.5);s.finish()
@part
def Drops2():                                                # ceilings: bedroom 274, closets and baths 257 as in the other units (GUESS)
    s=new('Drops2')
    for q,z in(((B0,B1,-3796.,BS),274),((C0,C1,CN,CS),257),((C0,C1,BN,SN),257),((C0,SX,SN,BB),257),((SX,C1,SS,BB),257),((P0,PE,PN,PS),257),((C0,3093.5,-2945.5,PS),257),((3526.5,3607.5,-3023.,-2904.5),257)):s.b(*q,z,305.2,CP,0)
    s.b(PE,3363.7,PN,PS,0,305,PT,0)
    for q in HALL:s.b(*q,257,305.2,CP,0)                      # lower entry hallway (the owner, 2026-12-23), height of U02's
    s.b(*STEP,256.98,305.1,PT,0)                             # wall-coloured face of the step up to the rooms
    s.finish()
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'y',*OP['bed'],B1,B2,T);door(s,'x',*OP['bath'],CS,BN,T);door(s,'x',*OP['powder'],PS,HS,T);door(s,'x',*OP['wd'],PS,HS,T,sides=(0,1,1,1));door(s,'y',*OP['side'],3607.5,D1,T)
    entryframe(s,'y',2913.,2891.,*OP['entry'],8.,8.);s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(3081.,3274.,BS-8.4,BS,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen: order and sizes from the plan
@part
def KitCab():
    s=new('KitCab');s.put(KX,BB,-90,linekitchen,[('F',0,92.8),('l',92.8,134.3),('R',134.3,210.5),('W',210.5,271.1),('S',271.1,361.9),('D',361.9,407.3),('P',407.3,453.,412.)],[('r',92.8,134.3),('p',210.5,308.9),('p',308.9,407.3)]);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX,BB-46.4,-90,fridge,85.,ox=332.9+42.5,oy=KB,mir=True);s.finish()
@part
def Island():s=new('Island');s.put(3557.5,-3141.6,90,island6,212.7,91.5,28.,[(0,62,'r'),(62,124,'l'),(124,200.8,'bay')],mir=True);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
V0=-3080.3
@part
def BathVanity():s=new('BathVanity');s.put(C0,V0,-90,vanity,0,177.4,(36.7,140.7),-1,d=53.5,stone=QB);s.finish()
@part
def PowderVanity():s=new('PowderVanity');s.put(PE,-2958.6,90,vanitycols,0,91.5,45.7,[(1,90.5,'p')],d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(C0,V0,-90,lambda s:fn(s,2.,175.4,98,208,'frame',y=2.9));s.put(PE,-2958.6,90,lambda s:fn(s,2.,89.5,98,208,'bars',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(C1,SS-9.8),(-1,0),(0,1),BB-SS+9.8,C1-SX,H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(C0,C1,BN,SN,0,t,TF,0);s.b(C0,SX,SN-.1,BB,0,t,TF,0);s.b(P0,PE,PN,PS,0,t,TF,0)
    a,c=OP['bath'];s.b(a,c,CS,BN,0,1.1,QB,.25);a,c=OP['powder'];s.b(a,c,PS,HS,0,1.1,QB,.25);trim_=lambda P:strip(s,P,TF)
    trim_([(3076.7,BN),(C0,BN),(C0,BB),(SX,BB)]);trim_([(SX,SS),(SX,SN),(C1,SN),(C1,BN),(3183.1,BN)]);trim_([(3297.1,PS),(PE,PS),(PE,PN),(P0,PN),(P0,PS),(3190.7,PS)]);s.finish()
@part
def BathSmall():                                            # towel hook, bar and paper holders where the plan shows them, the rest GUESS
    s=new('BathSmall');p=s.put
    p(3042,BN,0,towelring,0,150,1);p(3112,BB,180,towelbar,-31,31,118);p(3060,BN,0,wallplate,0,111,'ss');p(SX,(SN+SS)/2,90,roundhook,0,150);p(3240,SN,180,wallplate,0,104,'o')
    p(3155,PS,180,paperloop,0,72);p(3322,PS,180,towelring,0,140,1);p(3302,PS,180,wallplate,0,111,'s');p(PE-60,PN,0,wallplate,0,106,'o');s.finish()
@part
def Laundry():s=new('Laundry');s.put(3011.,-2945.,0,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim():
    s=new('Trim')
    trim(s,[[(B2,-3709.3),(B2,CN),(3357.6,CN)],[(3357.6,BB),(3376.5,BB),(3376.5,HS),(3297.1,HS)],[(3190.7,HS),(3091.1,HS)],[(2999.9,HS),(2992.5,HS),(2992.5,-2885.5),(2913,-2885.5),(2913,-2834)],
     [(2913,-2726.6),(2913,-2686),(LX,-2686),(LX,-3023),(D1,-3023),(D1,-3013.2)],[(D1,-2906.8),(D1,DS),(D0,DS),(D0,DN),(LX,DN),(LX,-3393),(3769,-3393),(3769,-3462),(LX,-3462),(LX,LY),(B2,LY)],
     [(B1,LY),(B0,LY),(B0,BS),(3086.6,BS),(3086.6,CN),(C0,CN),(C0,CS),(3076.7,CS)],[(3183.1,CS),(C1,CS),(C1,CN),(3178,CN),(3178,BS),(B1,BS),(B1,-3709.3)],
     [(3091.1,PS),(3093.5,PS),(3093.5,-2945.5),(C0,-2945.5),(C0,PS)],[(3607.5,-3013.2),(3607.5,-3023),(3526.5,-3023),(3526.5,-2904.5),(3607.5,-2904.5)]]);s.finish()
@part
def Closet():                                               # the system of the U06 video on both walls (GUESS); side closet: shelf and rod of the U05 video, wiring cover, service panel
    s=new('Closet');W=CS-CN;s.put(C0,CS,-90,closetwall2,W,52.,104.);s.put(C1,CS,90,closetwall2,W,52.,104.,mir=True)
    s.put(3526.5,-2904.5,-90,rodshelf,118.5,182.);s.put(3526.5,-3023.,0,wirepanel,40,74,26,135);s.put(3607.5,-2904.5,180,accesspanel,10,60,60,190);s.finish()
# ------------------------------------------------------------------ 5. small details, all GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(3480,3660):W(x,LY,0,44,'o')
    for y in(-3700,-3540,-3300,-3120,-2940,-2760):W(LX,y,90,44,'o')
    W(B2,-3640,-90,44,'o');W(B2,-3628,-90,44,'o');W(B2,-3690,-90,109,'sss');p(B2,-3672,-90,thermostat,0,113);W(3660,DN,180,44,'o')
    W(3700,-3023,0,44,'o');W(3700,-2686,180,44,'o');W(3300,-2686,180,44,'o');W(D1,-2850,-90,109,'ss');W(2913,-2718,-90,109,'ss')
    W(3120,LY,0,44,'o');W(B0,-3700,-90,44,'o');W(B0,-3560,-90,44,'o');W(3330,BS,180,44,'o');W(B1,-3695,90,109,'ss');W(3200,CN,0,109,'s')
    for u,g in((113,'o'),(240,'so'),(385,'o')):p(KX,BB-u,-90,wallplate,0,109,g,False,.9)
    p(3230,BS,180,grille,-23,23,251,270);p(B2,-3580,-90,grille,-30,30,280,300);p(3563,DN,180,grille,-25,25,280,300);p(3376.5,-2920,-90,grille,-25,25,280,300)
    spots(s,[(3700,-3700,305),(3700,-3200,305),(3700,-2850,305),(3200,-2765,257),(3225,-3650,274),(3080,-3200,257),(3230,-2920,257)],[(3560,-3560,305),(3180,-3520,274),(3000,-2765,257)]);fan(s,3080,-3110,257);fan(s,3170,-2915,257);fan(s,3046,-2900,257,12.);s.finish()
#MORE
if __name__=='__main__':run()
