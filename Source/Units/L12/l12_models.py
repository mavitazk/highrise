"""L12 (stack 12 on floors 41 to 46, south-east corner): what goes where. Sizes from the floor plan; no photos or video, so the style is that of U02, L09, U05 and U06 and every choice the plan does not show is a GUESS.
blender -b --factory-startup -P l12_models.py -- NAME ...   -> fbx/SM_B_L12_*.fbx. Unreal room centimetres, floor at z=0. North is -y, east is +x."""
import os;UN='L12';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WX,WY,EDGE=3836.,-9.,20.35;LX,LY=WX-EDGE+.35,WY-EDGE+.35    # window origins east and south (glass 8 cm outside), painted faces under the ledge
B0,B1,B2,BN=3054.,3417.,3435.,-348.                         # bedroom west, east, living side of that wall, bedroom north
K0,K1,KT=3394.,3468.,-80.                                   # column box between the bedroom and living windows
C0,C1,CN,CS=3054.,3346.5,-492.5,-361.                       # closet and bath west, east; closet north, south
TN,TS,SX,SN,SS=-762.,-505.5,3233.5,-622.5,-609.5            # bath north, south; shower partition: end, shower side, laundry side
LW=3246.5                                                   # laundry side of the wall with the folding door
P0,PE,PN,PS=3088.,3346.5,-865.,-775.                        # powder
HN,HS,HX,HI=-987.,-885.,3441.,3428.                         # hall north wall, powder front, service closet front and inside
KW,KX,KN,KS=3359.5,3371.2,-762.,-361.                       # kitchen wall as built, as on the plan (thicker), north and south end
E0,EN,ES=3569.,-788.,-770.                                  # short wall between side room and dining
OP=dict(bed=(-334.8,-243.4),barn=(3121.6,3213.),bath=(3122.2,3213.6),powder=(3182.2,3273.6),wd=(-604.4,-513.),service=(-859.4,-783.2),entry=(-979.2,-887.8))
HALL=((2912.,HX-1.5,HN,HS),(2912.,3075.,HS,-846.5));STEP=(HX-1.5,HX,HN,HS)   # hallway with the 257 ceiling; step at its open end
# ------------------------------------------------------------------ 1. shell
WBED=dict(L=340.,W=dict(jamb=[(0,6.5),(133.5,140),(207,213.5),(317,323.5)],sash=[(6.5,54)],mull=[(54,62)],pane=[(62,133.5),(213.5,317)],panel=[(140,207),(323.5,340)]))
WLIV=dict(L=377.,W=dict(jamb=[(0,13),(220.5,227),(295,301.5),(370.5,377)],pane=[(13,86),(94,164.5),(301.5,370.5)],mull=[(86,94),(164.5,172.5)],sash=[(172.5,220.5)],panel=[(227,295)]))
WEA=dict(L=770.,W=dict(jamb=[(0,6.5),(101.5,108),(181,187.5),(468.5,475),(541,547.5),(757,770)],pane=[(6.5,101.5),(187.5,262),(326,468.5),(600,678),(686,757)],mull=[(262,270),(318,326),(592,600),(678,686)],sash=[(270,318),(547.5,592)],panel=[(108,181),(475,541)]))
WSD=dict(L=199.,W=dict(jamb=[(0,6.5),(134.5,141)],sash=[(6.5,48)],mull=[(48,56)],pane=[(56,134.5)],panel=[(141,199)]))
@part
def Windows():
    s=new('Windows');s.put(K0,WY,180,window,WBED['W'],WBED['L']);s.put(3845.,WY,180,window,WLIV['W'],WLIV['L']);s.put(WX,ES,90,window,WEA['W'],WEA['L']);s.put(WX,HN,90,window,WSD['W'],WSD['L']);s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(K0,WY,180,ledge2,WBED['L'],EDGE,(210.,),sd=EDGE-55);s.put(WX,ES,90,ledge2,WEA['L'],EDGE,(184.,544.),sd=.5);s.put(WX,HN,90,ledge2,WSD['L'],EDGE,(137.,),sd=.5)
    s.put(WX-EDGE+.1,WY,180,ledge2,WX-EDGE+.1-K1,EDGE,(195.,),sd=.5);s.finish()
@part
def Drops2():                                                # ceilings: bedroom 274, closets and baths 257 as in the other units (GUESS)
    s=new('Drops2')
    for q,z in(((B0,B1,BN,-44.),274),((C0,C1,CN,CS),257),((C0,C1,TN,SN),257),((C0,SX,SN,TS),257),((LW,C1,SS,TS),257),((P0,PE,PN,PS),257)):s.b(*q,z,305.2,CP,0)
    s.b(KW-.3,KX,KN,KS,0,305,PT,0)
    for q in HALL:s.b(*q,257,305.2,CP,0)                      # lower entry hallway (the owner, 2026-12-23), height of U02's
    s.b(*STEP,256.98,305.1,PT,0)                             # wall-coloured face of the step up to the rooms
    s.finish()
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'y',*OP['bed'],B1,B2,T);door(s,'x',*OP['bath'],TS,CN,T);door(s,'x',*OP['powder'],HS,PN,T);door(s,'y',*OP['service'],HI,HX,T,sides=(0,1,1,1));door(s,'y',*OP['wd'],SX,LW,T,sides=(1,1,0,0))
    entryframe(s,'y',2912.,2900.,*OP['entry'],7.7,8.);s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(3116.,3309.,BN,BN+8.4,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen: order and sizes from the plan, left (south) to right
@part
def KitCab():
    s=new('KitCab');s.put(KX,KS,-90,linekitchen,[('D',0,42.6),('S',42.6,133.4),('W',133.4,194.),('R',194.,270.2),('r',270.2,308.2),('F',308.2,401.)],[('p',0,97.),('p',97.,194.),('l',270.2,308.2)]);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX,KS-354.6,-90,fridge,85.,ox=332.9+42.5,oy=KB);s.finish()
@part
def Island():s=new('Island');s.put(3639.5,-663.6,90,island6,211.6,91.5,28.,[(0,62,'r'),(62,124,'l'),(124,199.7,'bay')]);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
@part
def BathVanity():s=new('BathVanity');s.put(C0,TS,-90,lambda s:(vanitycols(s,0,152.,99.,[(1,45,'d'),(45,151,'p')],d=53.5,stone=QB),oncounter(s,.3,45,87,208,28.,40.5)));s.finish()   # plan: one basin, cabinet on the counter
@part
def PowderVanity():s=new('PowderVanity');s.put(PE,PN,90,vanitycols,0,90.,45.,[(1,89,'p')],d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(C0,TS,-90,lambda s:fn(s,45.3,150.,98,208,'frame',y=2.9));s.put(PE,PN,90,lambda s:fn(s,2.,88.,98,208,'bars',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(C1,SN+9.8),(-1,0),(0,-1),SN+9.8-TN,C1-SX,H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(C0,C1,TN,SN,0,t,TF,0);s.b(C0,SX,SN-.1,TS,0,t,TF,0);s.b(LW,C1,SS,TS,0,t,TF,0);s.b(P0,PE,PN,PS,0,t,TF,0)
    a,c=OP['bath'];s.b(a,c,TS,CN,0,1.1,QB,.25);a,c=OP['powder'];s.b(a,c,HS,PN,0,1.1,QB,.25);a,c=OP['wd'];s.b(SX,LW,a,c,0,.8,TF,0);trim_=lambda P:strip(s,P,TF)
    trim_([(SX,TN),(C0,TN),(C0,TS),(3114.7,TS)]);trim_([(3221.1,TS),(SX,TS)]);trim_([(SX,-611.9),(SX,SN)]);trim_([(3174.7,PN),(P0,PN),(P0,PS),(PE,PS),(PE,PN),(3281.1,PN)]);s.finish()
@part
def BathSmall():                                            # towel hooks, bar and paper holders where the plan shows them, the rest GUESS
    s=new('BathSmall');p=s.put
    p(3084,TS,180,towelring,0,150,1);p(3192,TN,0,towelbar,-31,31,118);p(3227.5,TS,180,wallplate,0,111,'s');p(SX,(SN+SS)/2,90,roundhook,0,150)
    p(3150,PN,0,paperloop,0,72);p(3318,PS,180,towelring,0,140,1);p(3289,PN,0,wallplate,0,111,'s');p(PE-60,PS,180,wallplate,0,106,'o');s.finish()
@part
def Laundry():s=new('Laundry');s.put(C1,-592.,90,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim():
    s=new('Trim')
    trim(s,[[(B2,-235.9),(B2,KT),(K1,KT),(K1,LY),(LX,LY),(LX,ES),(E0,ES),(E0,EN),(LX,EN),(LX,HN),(2912,HN)],[(2912,-879.8),(2912,-846.5),(3075,-846.5),(3075,HS),(3174.7,HS)],[(3281.1,HS),(HX,HS),(HX,-866.9)],[(HX,-775.7),(HX,KN)],
     [(B2,KS),(B2,-342.3)],[(B1,-342.3),(B1,BN),(3213,BN),(3213,CS),(C1,CS),(C1,CN),(3221.1,CN)],[(3114.7,CN),(C0,CN),(C0,CS),(3121.6,CS),(3121.6,BN),(B0,BN),(B0,LY),(K0,LY),(K0,KT),(B1,KT),(B1,-235.9)]]);s.finish()
@part
def Closet():                                               # the system of the U06 video on both walls (GUESS)
    s=new('Closet');W=CS-CN;s.put(C0,CS,-90,closetwall2,W,41.,86.);s.put(C1,CS,90,closetwall2,W,41.,86.,mir=True);s.finish()
# ------------------------------------------------------------------ 5. small details, all GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(3520,3700):W(x,LY,180,44,'o')
    for y in(-130,-330,-500,-700,-900):W(LX,y,90,44,'o')
    W(B2,-150,-90,44,'o');W(B2,-138,-90,44,'o');W(B2,-222,-90,109,'sss');p(B2,-204,-90,thermostat,0,113);W(3700,ES,0,44,'o')
    W(3700,EN,180,44,'o');W(3600,HN,0,44,'o');W(3300,HN,0,44,'o');W(3462+130,EN,180,109,'ss');W(2912,-872,-90,109,'ss')
    W(3120,LY,180,44,'o');W(B0,-250,-90,44,'o');W(B0,-70,-90,44,'o');W(3330,BN,0,44,'o');W(B1,-228,90,109,'ss');W(3230,CN,0,109,'s')
    for u,g in((21,'o'),(150,'so'),(289,'o')):p(KX,KS-u,-90,wallplate,0,109,g,False,.9)
    p(3260,BN,0,grille,-23,23,251,270);p(B2,-160,-90,grille,-30,30,280,300);p(3650,EN,180,grille,-25,25,280,300);p(HX,-820,-90,grille,-25,25,280,300)
    spots(s,[(3650,-130,305),(3700,-560,305),(3720,-890,305),(3130,-935,257),(3225,-150,274),(3110,-600,257),(3230,-835,257)],[(3570,-250,305),(3180,-290,274),(3000,-920,257)]);fan(s,3130,-655,257);fan(s,3180,-820,257);fan(s,3296,-557,257,12.);s.finish()
#MORE
if __name__=='__main__':run()
