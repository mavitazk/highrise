"""L01 (stack 01 on floors 41 to 46, south side): what goes where. Sizes from the floor plan, windows from the owner's photos (References); otherwise the style is that of U02, U05 and U06 and every choice the plan does not show is a GUESS.
blender -b --factory-startup -P l01_models.py -- NAME ...   -> fbx/SM_B_L01_*.fbx. Unreal room centimetres, floor at z=0. North is -y, east is +x."""
import os;UN='L01';exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shared','kitx.py'),encoding='utf-8').read())
WY,EDGE=-9.,20.35;LY=WY-EDGE+.35                            # window origin (glass 8 cm outside), painted face under the ledge
W0,V1,B0,B1,BN=1447.8,1939.3,1955.3,2304.,-488.8            # living west, east; bedroom west, east, north
U0,WN,U1=1554.6,-514.1,1539.6                               # upper west wall (room side), its south end, powder side
KX,KN,KE=2020.8,-816.8,-504.8                               # range wall, sink wall, south end of the fridge cabinet
G0,G1,DS,DE,DN=1733.3,1746.3,-838.8,2006.9,-1143.           # hall side and den side of the wall between them; den south, east, north
N0,N1,NN,NW=1526.1,1733.3,-1345.9,-1092.                    # entry west, east, north; north side of the powder wall
A0,A1,AN,AS=2033.8,2304.,-1047.6,-713.5                     # bath
SX,SN,SS=2137.8,-892.5,-873.5                               # shower partition: end, shower side, room side
C0,C1,CN,CS=2050.,2304.,-698.5,-504.8                       # closet
P0,P1,PN,PS=1448.1,1539.6,-1070.,-815.1                     # powder
Q1,QN,QS=1802.7,-1238.2,-1159.                              # coat closet east, north, south
L0,L1,LN,LS=1825.3,2006.9,-1327.6,-1159.                    # laundry; its south-west corner is 1818.7
OP=dict(bed=(-473.3,-381.9),barn=(2136.1,2227.5),bath=(2134.3,2225.7),powder=(-994.4,-903.),coat=(-1236.,-1159.8),den=(-930.1,-838.8),wd=(1835.9,1927.3),entry=(-1271.9,-1180.5))
# ------------------------------------------------------------------ 1. shell
# both windows measured in the owner's photos IMG_7793 and IMG_7720 (checks/fit2.py, fit3.py); the plan was wrong. x from the east wall of the room
WBED=dict(L=348.7,W=dict(jamb=[(15,22),(319,326)],pane=[(22,165),(233.5,319)],mull=[(165,172.5),(226.5,233.5)],sash=[(172.5,226.5)],panel=[(0,15),(326,348.7)]))
WLIV=dict(L=491.5,W=dict(jamb=[(20,26.5),(146,152.5),(206,213.5),(485,491.5)],pane=[(89,146),(213.5,358),(366,485)],mull=[(80.5,89),(358,366)],sash=[(26.5,80.5)],panel=[(0,20),(152.5,206)]))
SOF=259.                                                    # underside of the strips above the windows, from the same photos (255 elsewhere)
@part
def Windows2():
    s=new('Windows2');s.put(B1,WY,180,window,WBED['W'],WBED['L']);s.put(V1,WY,180,window,WLIV['W'],WLIV['L'])
    for x0,x1 in((B1-WBED['L'],B1),(V1-WLIV['L'],V1)):s.b(x0,x1,WY-S0,WY+9.5,255.3,SOF+.3,FR,0)
    s.finish()
@part
def Ledge2():s=new('Ledge2');s.put(B1,WY,180,ledge2,WBED['L'],EDGE,(340.,),sd=EDGE-29);s.put(V1,WY,180,ledge2,WLIV['L'],EDGE,(84.7,362.),sd=EDGE-46);s.finish()
@part
def Drops2():                                                # ceilings: bedroom 274, closets, laundry and baths 257 as in the other units; the den stays 305 (GUESS)
    s=new('Drops2')
    for q,z in(((B0,B1,BN,-37.8),274),((C0,C1,CN,CS),257),((A0,A1,AN,AS),257),((P0,P1,PN,PS),257),((L0-6.6,L1,LN,LS),257),((G1,Q1,QN,QS),257)):s.b(*q,z,305.2,CP,0)
    s.finish()
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'y',*OP['bed'],V1,B0,T);door(s,'x',*OP['bath'],AS,CN,T);door(s,'y',*OP['powder'],U1,U0,T);door(s,'y',*OP['coat'],G0,G1,T,sides=(1,1,0,0));door(s,'x',*OP['wd'],LS,DN,T);entryframe(s,'y',N0,1507.1,*OP['entry'],8.,8.);s.finish()
@part
def BarnTrack():s=new('BarnTrack');s.b(2039.,2233.,BN,BN+8.4,236.5,245,'Metal_Black',.15);s.b(G0-8.4,G0,-1026.5,-833.5,236.5,245,'Metal_Black',.15);s.finish()
# ------------------------------------------------------------------ 2. kitchen: the U06 kitchen mirrored, sizes from the plan
SK,P,E=133.5,241.4,281.4                                    # from the corner: sink centre, pantry, end of the run
@part
def KitCab():s=new('KitCab');s.put(KX,KE,90,fridgerun,KE-KN,92.8,139.9,216.1,mir=True);s.put(KX,KN,0,sinkrun,SK,P,E,mir=True);s.finish()
@part
def Fridge():s=new('Fridge');s.put(KX,KE-46.4,90,fridge,85.,ox=332.9+42.5,oy=KB);s.finish()
@part
def Island2():s=new('Island2');s.put(1756.,-643.8,-90,lambda s:(island(s,146.2,81.7),s.put(140.2,23,-90,wallplate,0,80.5,'o')),mir=True);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
V0=-942.2
@part
def BathVanity():s=new('BathVanity');s.put(A1,V0,90,vanity,0,219.2,(43.5,176.6),-1,d=53.5,stone=QB);s.finish()
@part
def PowderVanity():s=new('PowderVanity');s.put(P0,PN,0,vanitycols,0,91.5,45.7,[(1,90.5,'p')],d=53.5,stone=QB);s.finish()
def mirrors(s,fn):s.put(A1,V0,90,lambda s:fn(s,2.,217.2,98,208,'frame',y=2.9));s.put(P0,PN,0,lambda s:fn(s,2.,89.5,98,208,'bars',y=2.9))
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def Shower():s=new('Shower');shower(s,(A0,AN-9.8),(1,0),(0,1),SN-AN+9.8,SX-A0,H=257,door=74,top=236,hinges=(28,118,206),furr=False,ribs=False);s.finish()
@part
def BathFloors():
    s=new('BathFloors');t=.55;s.b(SX,A1,AN,SS,0,t,TF,0);s.b(A0,A1,SS,AS,0,t,TF,0);s.b(P0,P1,PN,PS,0,t,TF,0)
    a,c=OP['bath'];s.b(a,c,AS,CN,0,1.1,QB,.25);a,c=OP['powder'];s.b(U1,U0,a,c,0,1.1,QB,.25);t_=lambda P:strip(s,P,TF)
    t_([(2233.2,AS),(A1,AS),(A1,AN),(2139,AN)]);t_([(SX,SN),(SX,SS),(A0,SS),(A0,AS),(2126.8,AS)]);t_([(P1,-1001.9),(P1,PN),(P0,PN),(P0,PS),(P1,PS),(P1,-895.5)]);s.finish()
@part
def BathSmall():                                            # towel bar, rings, hook and paper holder where the plan shows them, the rest GUESS
    s=new('BathSmall');p=s.put
    p(2187.4,AN,0,towelbar,-31,31,118);p(2282,AS,180,towelring,0,150,1);p(SX,(SN+SS)/2,-90,roundhook,0,150);p(2115,AS,180,wallplate,0,111,'ss');p(A1,-956,90,wallplate,0,106,'o')
    p(P0,-1040,-90,towelring,0,140,1);p(P0,-892,-90,paperloop,0,72);p(P1,-888,90,wallplate,0,111,'s');p(P1,-1040,90,wallplate,0,106,'o');s.finish()
@part
def Laundry():s=new('Laundry');s.put(1936.,LN,0,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
# ------------------------------------------------------------------ 4. trim, closets
@part
def Trim():
    s=new('Trim');xb,xc=OP['barn'];ya,yb=OP['den']
    trim(s,[[(KX-E,KN),(G0,KN),(G0,DS),(DE,DS),(DE,DN),(1934.8,DN)],[(1828.4,DN),(G1,DN),(G1,ya),(G0,ya),(G0,-1152.3)],[(G0,-1243.5),(G0,NN),(N0,NN),(N0,-1279.9)],[(N0,-1172.5),(N0,NW),(U0,NW),(U0,-1001.9)],[(U0,-895.5),(U0,WN),(W0,WN),(W0,LY),(V1,LY),(V1,-374.4)],
     [(V1,-480.8),(V1,KE)],[(B0,-374.4),(B0,LY),(B1,LY),(B1,BN),(xc,BN),(xc,CS),(C1,CS),(C1,CN),(2233.2,CN)],[(2126.8,CN),(C0,CN),(C0,CS),(xb,CS),(xb,BN),(B0,BN),(B0,-480.8)],
     [(G1,QS),(Q1,QS),(Q1,QN),(G1,QN)],[(1934.8,LS),(L1,LS),(L1,LN),(L0,LN),(L0,-1237.1),(1818.7,-1237.1),(1818.7,LS),(1828.4,LS)]]);s.finish()
def shelf1(s,W,z=182.,d=31.):                               # laundry shelf of photo IMG_7785: one rod, one bracket near the free end
    t=1.9;s.b(0,W,0,d,z,z+t,M2,.08);s.b(0,W,0,1.6,z-9,z,M2,0);[s.b(x,x+t,0,d,z-9,z,M2,.08) for x in(0,W-t)];closetrod(s,t,W-t,d*.7,z-6.);x=W*.8
    s.b(x-1,x+1,1.55,2.1,z-27,z-.1,S3,.05);s.b(x-1,x+1,1.6,d*.7+2.5,z-.9,z-.1,S3,.05);s.b(x-1,x+1,d*.7+1.8,d*.7+2.5,z-8.,z-.1,S3,.05)
@part
def Closet2():                                               # the system of the U06 video on both walls (GUESS); coat closet and laundry: shelf and rod; door of the mechanical box as on the plan
    s=new('Closet2');W=CS-CN;s.put(C0,CS,-90,closetwall2,W,64.,126.);s.put(C1,CS,90,closetwall2,W,64.,126.,mir=True);s.put(Q1,QN,90,rodshelf,QS-QN,182.);s.put(L0,LN,0,shelf1,70.);s.put(L0,-1262.,-90,accesspanel,0,62,20,168);s.finish()
# ------------------------------------------------------------------ 5. small details, all GUESS
@part
def Fittings2():
    s=new('Fittings2');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    for x in(1579.3,1792.3):W(x,LY,180,46,'o')
    for y in(-120,-400):W(W0,y,-90,44,'o')
    W(V1,-250,90,44,'o');W(V1,-238,90,44,'o');W(V1,-352,90,109,'sss');p(V1,-330,90,thermostat,0,113);W(U0,-700,-90,44,'o');W(N0,-1125,-90,109,'ss');W(1640,NN,0,44,'o');W(G0,-1060,90,44,'o')
    W(DE,-1000,90,44,'o');W(DE,-900,90,44,'o');W(1850,DS,180,44,'o');W(G1,-960,-90,109,'ss');W(1950,DN,0,109,'s')
    W(2107,LY,180,46,'o');W(B1,-48,90,46,'o');W(B1,-380,90,44,'o');W(B0,-200,-90,44,'o');W(B0,-356,-90,109,'ss');W(2110,CN,0,109,'s')
    for u,g in((60,'o'),(210,'so')):p(KX-u,KN,0,wallplate,0,109,g,False,.9)
    p(KX,KE-116.5,90,wallplate,0,109,'o',False,.9)
    p(2265,BN,0,grille,-23,23,251,270);p(V1,-150,90,grille,-30,30,280,300);p(U0,-780,-90,grille,-25,25,280,300);p(1950,DS,180,grille,-25,25,280,300)
    spots(s,[(1480,-60,305),(1900,-190,305),(1610,-690,305),(1640,-1000,305),(1960,-870,305),(2280,-250,274),(2090,-800,257)],[(1611,-350,305),(2130,-250,274),(1640,-1160,305),(1880,-990,305)]);fan(s,2230,-1010,257);fan(s,1500,-920,257);fan(s,1880,-1200,257,12.);s.finish()
#MORE
if __name__=='__main__':run()
