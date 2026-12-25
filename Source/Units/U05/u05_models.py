"""U05 (stack 05, floors 47 to 52, north-west corner): what goes where. Sizes from the floor plan, style from the owner's walkthrough video of this unit; guesses are marked GUESS.
blender -b --factory-startup -P u05_models.py -- NAME ...   -> fbx/SM_B_U05_*.fbx. Unreal room centimetres, floor at z=0. North is -y, west is -x."""
import os;UN='U05';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WX,WY,EDGE=11.,-3831.,20.35;LX,LY=WX+EDGE-.35,WY+EDGE-.35     # window origins west and north (glass 8 cm outside), painted faces under the ledge
BN,BS,MN=-3228.9,-3046.,-3025.                              # main bath north, south; main bedroom north
SX,SB,SS=481.4,596.3,-3192.9                                # main bath shower: end of the block, back wall, its north side
ME,MA,MS,AE=389.3,-2876.4,-2691.8,603.1                     # main bedroom east, alcove south, south, alcove east
CW0,CE,CN=415.3,669.4,-2861.4                               # main closet west, east, north
HX=688.4                                                    # hall west wall
KX=797.                                                     # kitchen wall
B0,B1,BZ=818.4,1155.3,-3448.                                # second bedroom west, east, south
C0,C1,C2=981.6,-3433.,-3243.                                # second closet west, north, south
P0,PN,PS,PX,PE,PC=828.7,-3197.3,-2965.6,1009.3,-3123.7,-3227.   # second bath west, north, south; shower partition inside, its end, shower back wall
OP=dict(mbath=(252.5,343.9),mclo=(426.5,517.9),mbed=(-3016.4,-2925.),coat=(-3212.,-3063.),bed2=(829.6,921.),clo2=(990.2,1081.6),bath2=(840.7,932.1),lau=(688.4,856.2),entry=(-2897.1,-2805.7))
# ------------------------------------------------------------------ 1. shell. Windows: sashes and posts from the plan, checked against the video
WN=dict(L=795.,W=dict(jamb=[(0,12.9),(224,230.5),(292.6,299),(589,595.5),(656,662.5),(770,776.7)],pane=[(12.9,76),(84.5,170.5),(299,440),(508,589),(662.5,770)],mull=[(76,84.5),(170.5,178.5),(440,448),(500,508)],sash=[(178.5,224),(448,500)],panel=[(230.5,292.6),(595.5,656),(776.7,795)]))
W2_=dict(L=336.8,W=dict(jamb=[(20.6,27),(315.5,321.9)],pane=[(27,168.5),(176.5,260)],mull=[(168.5,176.5),(260,268)],sash=[(268,315.5)],panel=[(0,20.6),(321.9,336.8)]))
WL=dict(L=590.,W=dict(jamb=[(0,6.5),(289.5,296),(359.6,366),(577,590)],pane=[(6.5,82),(149,289.5),(422,505.8),(513.8,577)],mull=[(82,90),(141,149),(414,422),(505.8,513.8)],sash=[(90,141),(366,414)],panel=[(296,359.6)]))
WB=dict(L=182.,W=dict(jamb=[(16.7,23.2),(131,137.5)],pane=[(23.2,131)],panel=[(0,16.7),(137.5,182)]))
WM=dict(L=334.7,W=dict(jamb=[(8,14.5),(304.5,311)],pane=[(73,156.5),(164.5,304.5)],mull=[(65,73),(156.5,164.5)],sash=[(14.5,65)],panel=[(0,8),(311,334.7)]))
WEST=((WL,-3249.9),(WB,-3046.6),(WM,-2690.4))
@part
def Windows():
    s=new('Windows');s.put(2,WY,0,window,WN['W'],WN['L']);s.put(818.5,WY,0,window,W2_['W'],W2_['L'])
    for r,y in WEST:s.put(WX,y,-90,window,r['W'],r['L'])
    s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(2,WY,0,ledge2,WN['L'],EDGE,(296.,592.),x0=29.3,sd=.5);s.put(818.5,WY,0,ledge2,W2_['L'],EDGE,(318.,),sd=EDGE-55)
    for (r,y),c,sd in zip(WEST,((293.,),(),(307.,)),(.5,.5,EDGE-55)):s.put(WX,y,-90,ledge2,r['L'],EDGE,c,sd=sd)
    s.finish()
@part
def Drops2():                                                # ceilings: bedrooms 274, closets and baths 257 as in the other units (GUESS); lowered strip along the west windows from the video
    s=new('Drops2')
    for q,z in(((46,ME,MN,MS),274),((ME,AE,MN,MA),274),((B0,B1,-3796.,-3375.7),274),((968.6,B1,-3375.7,BZ),274),((CW0,CE,CN,MS),257),((26,SX,BN,BS),257),((SX,SB,SS,BS),257),((611.3,CE,BN,BS),257),((OP['lau'][0],856.2,-2781.5,MS),257),
        ((P0,C0,PN,PS),257),((C0,B1,PE,PS),257),((PX,B1,PC,PE),257),((C0,B1,C1,C2),257)):s.b(q[0],q[1],*sorted(q[2:]),z,305.2,CP,0)
    s.b(LX-1,82.9,LY-.5,-3249.8,288,305.2,PT,1.2)
    a,c=OP['coat']                                           # wall around the widened coat closet doors; the old wall is cut out of the shell
    for y0,y1,z0 in((BN,a,0),(c,BS,0),(a,c,233.7)):s.b(CE,HX,y0,y1,z0,304.95,PT,0)
    s.finish()
@part
def DoorFrames2():
    s=new('DoorFrames2');T=233.7
    door(s,'x',*OP['mbath'],BS,MN,T);door(s,'x',*OP['mclo'],MA,CN,T);door(s,'y',*OP['mbed'],AE,618.1,T);door(s,'y',*OP['coat'],CE,HX,T)
    door(s,'x',*OP['bed2'],-3375.7,-3360.7,T);door(s,'x',*OP['clo2'],BZ,C1,T);door(s,'x',*OP['bath2'],-3212.3,PN,T);door(s,'x',*OP['lau'],-2794.5,-2781.5,T,sides=(0,1,0,0))
    entryframe(s,'y',933.,952.,*OP['entry'],8.,8.);s.finish()
# ------------------------------------------------------------------ 2. kitchen, from the window: open shelves, sink, dishwasher, range, narrow cabinet, fridge, tall cabinet
RA,RB,FA,FB,KE,SK=193.6,269.8,315.,407.8,441.,92.5
def kitchen(s):
    a,c=SK-31,SK+31;q=F1-1.95
    base(s,0,52);base(s,52,133,top=62);base(s,133,RA);base(s,RB,FA)
    for b in((52,a,0,q),(c,133,0,q),(a,c,0,10.5),(a,c,55,q)):s.b(*b,62,88,CB,0)
    fronts(s,[(0,52,10,42),(0,52,42,70.5),(0,52,70.5,87.6),(52,SK,10,72.5),(SK,133,10,72.5),(52,133,72.5,87.6),(133,RA,10,87.6),(RB,FA,10,71.8),(RB,FA,71.8,87.6)],F1)
    pulls(s,[(26,z,False) for z in(35.5,64,81.1)]+[(SK-4.1,60,True),(SK+4.1,60,True),((133+RA)/2,80.5,False),((RB+FA)/2,80.5,False),(RB+4.5,57,True)],F1)
    counter(s,0,RA,SK);counter(s,RB,FA);splash(s,0,FA);splash(s,RA,RB,SF0,88)
    openbox(s,0,40,(188.,223.));wallcab(s,40,132,[(40,86),(86,132)],[81.9,90.1]);wallcab(s,132,RA,[(132,RA)],[RA-4.6]);wallcab(s,RB,FA,[(RB,FA)],[RB+4.6])
    s.b(FA,FA+1.9,0,FT,0,SF0-.2,CB,.1);s.b(FB-1.9,FB,0,FT,0,SF0-.2,CB,.1);s.b(FA+1.9,FB-1.9,0,FT-1.95,183.5,SF0,CB,0);m=(FA+FB)/2;fronts(s,[(FA+1.9,m,183.5,259.8),(m,FB-1.9,183.5,259.8)],FT);pulls(s,[(m-4.1,198.5,True),(m+4.1,198.5,True)],FT)
    tallcab(s,FB,KE-1.9,FB+4.7);s.b(KE-1.9,KE,0,FT,0,SF0-.2,CB,.1);soffit(s,0,FA+.6,37.9);soffit(s,FA+.6,KE+.3,69.9)
@part
def KitCab():s=new('KitCab');s.put(KX,LY,90,kitchen);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX,LY+(FA+FB)/2,90,fridge,85.,ox=332.9+42.5,oy=KB);s.finish()
def island5(s,L=181.6,D=91.,ov=28.):                        # plan: seats on the living side, microwave bay about a third from the hall end. Side towards the range is not in the video (GUESS)
    s.b(0,L,0,D,88,92,QW,.22);s.b(0,4,0,D,0,88,QW,.22);W=L-6-4;d=D-1.-ov
    def r(s):
        e=W-1.9;base(s,0,50,d);baybase(s,50,128,d);microwave(s,57,114,42,73.5,d-8.);base(s,128,e,d)
        fronts(s,[(0,50,10,71.8),(0,50,71.8,87.6),(128,e,10,71.8),(128,e,71.8,87.6)],d);pulls(s,[(25,80.5,False),(45.5,57,True),((128+e)/2,80.5,False),(132.5,57,True)],d)
        s.b(W-1.9,W,0,d,0,88,CB,.1);s.b(0,W-1.9,-.2,2,0,88,CB,0)
    s.put(4,ov,0,r)
@part
def Island():s=new('Island');s.put(513.5,-3523.3,-90,island5);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
V0,V2=137.6,1054.6
@part
def BathVanity():s=new('BathVanity');s.put(V0,BN,0,vanitymix,0,197.8,(45.,152.8),[(1,34,'d'),(34,76,'r'),(76,121.8,'d'),(121.8,163.8,'l'),(163.8,196.8,'d')],stone=QB);s.finish()
@part
def Bath2Vanity():s=new('Bath2Vanity');s.put(V2,PS,180,lambda s:(vanitymix(s,0,217.1,(81.,),[(1,161,'p'),(161,216.1,'d')],stone=QB),oncounter(s,161,215.5,87,216,33,166.5)));s.finish()
def mirrors(s,fn):s.put(V0,BN,0,lambda s:fn(s,1.,196.8,98,208,'frame',y=2.9));s.put(V2,PS,180,lambda s:fn(s,2.,160.,98,212,'frame',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():
    s=new('Shower');k=dict(H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False)
    shower(s,(SB,SS-9.8),(-1,0),(0,1),BS-SS+9.8,SB-SX,**k);shower(s,(B1+9.8,PC),(0,1),(-1,0),B1+9.8-PX,PE-PC,**k);s.finish()
@part
def Tub():s=new('Tub');s.put(85.5,-3141.5,90,tub,152.,80.);s.put(84.,-3054.5,180,tubfiller);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(LX-2,SX,BN,BS,0,t,TF,0);s.b(P0,B1,PE-.1,PS,0,t,TF,0);s.b(P0,C0,PN,PE,0,t,TF,0)
    a,c=OP['mbath'];s.b(a,c,BS,MN,0,1.1,QB,.25);a,c=OP['bath2'];s.b(a,c,-3212.3,PN,0,1.1,QB,.25);trim_=lambda P:strip(s,P,TF)
    trim_([(SX,SS),(SX,BN),(LX,BN),(LX,BS),(245.,BS)]);trim_([(351.4,BS),(SX,BS)]);trim_([(PX,PE),(C0,PE),(C0,PN),(939.6,PN)]);trim_([(833.2,PN),(P0,PN),(P0,PS),(B1,PS),(B1,PE)]);s.finish()
@part
def BathSmall():                                            # bar, hook, switches from the video, the rest GUESS
    s=new('BathSmall');p=s.put
    p(471,BS,180,towelbar,0,62,118);p(236,BS,180,wallplate,0,111,'ss');p(118,BN,0,towelring,0,150,1);p(SX,-3210,90,paperloop,0,72)
    p(B1,-3045,90,roundhook,0,160);p(1070,PS,180,wallplate,0,111,'o');p(B1,-3000,90,paperloop,0,72)
    p(C0,PN+4,90,towelbar,0,62,118);p(P0,-3150,-90,wallplate,0,111,'ss');p(P0,-3020,-90,towelring,0,150,1);s.finish()
@part
def Laundry():s=new('Laundry');s.put(842.6,MS-.5,180,lambda s:(washer(s,69,0,97.6)));s.put(771.6,MS-.5,180,washer,69,0,97.6,True);s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim2():
    s=new('Trim2')
    trim(s,[[(736,LY),(LX,LY),(LX,-3458.4),(83.1,-3458.4),(83.1,-3394.8),(LX,-3394.8),(LX,-3249.9),(HX,-3249.9),(HX,-3219.5)],[(HX,-3055.5),(HX,MN),(618.1,MN),(618.1,-3023.9)],[(618.1,-2917.5),(618.1,MA),(HX,MA),(HX,-2794.6)],
     [(933,-2905.1),(933,-2945.6),(813.7,-2945.6),(813.7,-3212.3),(833.2,-3212.3)],[(939.6,-3212.3),(968.6,-3212.3),(968.6,-3360.7),(928.5,-3360.7)],[(822.1,-3360.7),(KX,-3360.7),(KX,-3369.8)],
     [(AE,MN),(351.4,MN)],[(245.,MN),(LX,MN),(LX,MS),(ME,MS),(ME,MA),(419.,MA)],[(525.4,MA),(AE,MA),(AE,-2917.5)],
     [(419.,CN),(CW0,CN),(CW0,MS),(CE,MS),(CE,CN),(525.4,CN)],[(1089.1,BZ),(B1,BZ),(B1,LY),(B0,LY),(B0,-3375.7),(822.1,-3375.7)],[(928.5,-3375.7),(968.6,-3375.7),(968.6,BZ),(982.7,BZ)],
     [(C0,C1),(C0,C2),(B1,C2),(B1,C1),(1089.1,C1)],[(CE,-3219.5),(CE,BN),(611.3,BN),(611.3,BS),(CE,BS),(CE,-3055.5)],[(863.7,-2794.7),(932.8,-2794.7)],[(HX,-2781.5),(HX,MS),(856.2,MS),(856.2,-2781.5)]]);s.finish()
@part
def Closet2():                                               # main closet as in the video; the second closet is empty but for the owner's two shelf units (the owner, 2026-12-23); utility panel beside the entry instead of a door
    s=new('Closet2');s.put(CE,CN,90,closet3,MS-CN,95.);s.put(CE-36,MS,180,closetwall2,CE-36-CW0,60.,133.,216.2)
    s.put(925.4,-2794.7,180,accesspanel,0,51.4,20,215)
    s.put(611.3,BS,-90,rodshelf,BS-BN,182.);s.put(611.3,BN,0,wirepanel,14,48,26,135);s.put(856.2,MS,180,rodshelf,167.8,170.);s.finish()
# ------------------------------------------------------------------ 5. small details: outlets, grilles from the video, the rest GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(70,232,420):W(x,LY,0,44,'o')
    for y in(-3300,-3560,-3720):W(LX,y,-90,44,'o')
    W(200,-3249.9,180,44,'o');W(480,-3249.9,180,44,'o');W(660,-3249.9,180,109,'ss');p(640,-3249.9,180,thermostat,0,113)
    W(LX,-2850,-90,44,'o');W(ME,-2790,90,44,'o');W(330,MS,180,44,'o');W(100,MS,180,44,'o');W(150,MN,0,44,'o');W(AE,-2900,90,109,'ss')
    W(960,LY,0,44,'o');W(B1,-3780,90,44,'o');W(B1,-3560,90,44,'o');W(B0,-3600,-90,44,'o');W(B0,-3588.5,-90,44,'o');W(B0,-3400,-90,109,'ss')
    W(933,-2925,90,109,'sss');W(HX,-3235,-90,44,'o')
    for u,g in((30,'o'),(150,'so'),(292,'o')):p(KX,LY+u,90,wallplate,0,109,g,False,.9)
    p(772,-2794.5,180,grille,-40,40,262,284);p(ME,-2784,90,grille,-20,20,250,270);p(KX-37.9,LY+150,90,grille,-20,20,272,292);p(1036,BZ,180,grille,-20,20,250,270)
    spots(s,[(330,-3480,305),(650,-3500,305),(200,-2850,274),(985,-3600,274),(300,-3130,257),(1060,-3050,257),(747,-3150,305)],[(260,-2790,274),(985,-3520,274),(747,-3000,305)]);fan(s,430,-3140,257);fan(s,1000,-3040,257);fan(s,772,-2735,257);s.finish()
#MORE
if __name__=='__main__':run()
