"""U03 (stack 03, floors 47 to 52): what goes where. Sizes from the floor plan, style from the walkthrough grabs; guesses are marked GUESS.
blender -b --factory-startup -P u03_models.py -- NAME ...   -> fbx/SM_B_U03_*.fbx. Unreal room centimetres."""
import os,sys
_u=__file__;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py'),encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_u
PT='S_U02_Putty';CP='M_Ceiling_Paint';A_={}
def part(fn):A_[fn.__name__]=fn;return fn
def new(n):return U('SM_B_U03_'+n)
# ------------------------------------------------------------------ 1. shell
WX=-46.7;SY,BY=-1074.3,-1634.3;EDGE=28.5;LX=WX+EDGE         # window wall origin, south walls of living room and bedroom, ledge depth; LX = ledge face
LIV=dict(L=544.1,W=dict(panel=[(0,14.5),(147,204.5),(522.5,544.1)],jamb=[(14.5,21.2),(140.3,147),(204.5,211.2),(516,522.5)],pane=[(21.2,140.3),(211.2,297.5),(364,456.6)],mull=[(297.5,304.5),(357,364),(456.6,463.6)],sash=[(304.5,357),(463.6,516)]))
BED=dict(L=354.2,W=dict(panel=[(0,18.5),(151.7,209.8),(336.4,354.2)],jamb=[(18.5,25.2),(145,151.7),(209.8,216.5)],pane=[(25.2,145),(216.5,336.4)]))
@part
def Windows():
    s=new('Windows')
    for r,y in((LIV,SY),(BED,BY)):s.put(WX,y,-90,window,r['W'],r['L'])
    s.finish()
@part
def Ledge():
    s=new('Ledge');s.put(WX,SY,-90,ledge2,LIV['L'],EDGE,(204.,));s.put(WX,BY,-90,ledge2,336.4,EDGE,(152.4,))
    s.b(-52,-28,-1988.6,-1970.65,0,304.9,PT,0)              # the painted column runs back to the glass (grab 10)
    s.b(-28.6,-16.5,-1074.3,-1070,0,304.9,PT,0);s.finish()   # wall behind the small pier the old shell had here; the grabs show none
@part
def Drops():                                                # lowered ceilings. 257 in the main bath counted from shower tiles; the others follow U02 (GUESS)
    s=new('Drops')
    for q,z in(((WX+26,359.3,-1988.7,-1634.1),274),((374.1,550.6,-1988.7,-1699.),257),((566.1,755.1,-1970.8,-1640.7),257),((755.,923.3,-1970.8,-1667.2),257),((646.2,923.3,-1198.3,-1074.1),257),((646.2,706.2,-1436.6,-1219.7),257),((838.2,923.3,-1318.7,-1219.7),257),((838.2,923.3,-1440.5,-1329.6),257)):s.b(*q,z,305.2,CP,0)
    s.b(374.2,550.5,-1683.4,-1618.4,269,305.2,PT,0);s.finish()   # head of the built-in niche
EY=(-1567.5,-1476.1)
@part
def DoorFrames():
    s=new('DoorFrames');T=233.7
    door(s,'x',249.8,341.3,-1634.3,-1618.4,T);door(s,'y',-1875.3,-1783.9,550.4,566.3,T);door(s,'x',728.4,819.9,-1219.9,-1198.1,T)
    door(s,'y',-1440.4,-1364.2,827.1,838.4,T,sides=(1,1,0,0));door(s,'y',-1307.3,-1231.2,827.1,838.4,T,sides=(1,1,0,0));door(s,'y',-1419.8,-1237.1,706.,721.9,T,sides=(0,0,1,1))
    m='S_U02_EntryFrame';a,c=EY;t=243.8;x=905.9
    for q in((a-8,a,0,t-2),(c,c+8,0,t-2),(a-8,c+8,t-2,t+6)):s.b(x-1.8,x,q[0],q[1],q[2],q[3],m,.15)
    for q in((a,a+2,0,t),(c-2,c,0,t),(a+1.9,c-1.9,t-2,t)):s.b(x-1.8,947,q[0],q[1],q[2],q[3],m,.05)
    for q in((a-3.1,a+2,0,249.3),(c-2,c+5.5,0,249.3),(a+2,c-2,t-2,249.3)):s.b(946.9,948.5,q[0],q[1],q[2],q[3],'Door',0)   # corridor side keeps its look
    s.finish()
# ------------------------------------------------------------------ 2. kitchen and built-in shelf
KX,KY=618.6,-1437.1;CN=-1074.3-KY                           # range wall, left end of the run, distance to the corner
D2='S_U02_Cabinet2'
def erun(s):                                                # range wall, left to right
    s.b(0,1.9,0,FT,0,SF0-.2,CB,.1);s.b(139.7,141.6,0,FT,0,SF0-.2,CB,.1)
    tallcab(s,1.9,48,43.6,split=183.5,low=111,up=15);s.b(48,139.7,0,FT-1.95,183.5,SF0,CB,0);fronts(s,[(48,93.9,183.5,259.8),(93.9,139.7,183.5,259.8)],FT);pulls(s,[(89.8,198.5,True),(98.,198.5,True)],FT)
    s.b(47.9,49.,0,FT,0,183.4,CB,0)
    base(s,141.6,189.2);fronts(s,[(141.6,189.2,10,42),(141.6,189.2,42,70.5),(141.6,189.2,70.5,87.6)],F1);pulls(s,[(165.4,z,False) for z in(35.5,64,81.1)],F1)
    base(s,265.6,CN);fronts(s,[(265.6,CN-F1,10,87.6)],F1);pulls(s,[(270.1,73,True)],F1)
    counter(s,141.6,189.2);counter(s,265.6,CN)
    wallcab(s,141.6,189.2,[(141.6,189.2)],[184.6]);a=CN-F2;wallcab(s,265.6,CN,[(265.6,(265.6+a)/2),((265.6+a)/2,a)],[(265.6+a)/2-4.1,(265.6+a)/2+4.1])
    splash(s,141.6,CN);splash(s,189.2,265.6,SF0,88);s.b(189.2,265.6,0,.85,153,SF0,QW,0)
    soffit(s,-1.4,141.7,69.9);soffit(s,141.7,CN,37.9)
def srun(s,sink=0):                                                # sink wall, from the corner to the pantry
    P=244.3;k=(P-F2)/5;D=[F2+i*k for i in range(6)]
    if sink:                                                # cabinet body left open around the basin (x 106.3 to 164.9, y 11.6 to 53.7, down to z 66)
        q=F1-1.95;a,c=sink-31,sink+31;base(s,F1-2,P,top=62)
        for b in((F1-2,a,0,q),(c,P,0,q),(a,c,0,10.5),(a,c,55,q)):s.b(*b,62,88,CB,0)
    else:base(s,F1-2,P)
    fronts(s,[(F1,89.1,10,87.6),(89.1,135.6,10,87.6),(135.6,182.1,10,87.6),(182.1,P,10,87.6)],F1);pulls(s,[(131.5,73,True),(139.7,73,True),(213.2,80.5,False)],F1)
    counter(s,FC,P,135.6);splash(s,.9,P)
    wallcab(s,F2,P,[(D[i],D[i+1]) for i in range(5)],[D[1]-4.1,D[1]+4.1,D[3]-4.1,D[3]+4.1,P-4.6])
    tallcab(s,P,282.1,P+4.7,split=157,low=105,up=16);s.b(282.1,284,0,FT,0,SF0-.2,CB,.1);soffit(s,37.8,P-1.3,37.9);soffit(s,P-1.3,285.4,69.9)
@part
def KitCab():s=new('KitCab');s.put(KX,KY,90,erun);s.put(KX,-1074.3,180,srun);s.finish()
@part
def KitCab2():s=new('KitCab2');s.put(KX,KY,90,erun);s.put(KX,-1074.3,180,lambda s:srun(s,135.6));s.finish()        # v17: open under the sink
@part
def Fridge():s=new('Fridge');s.put(KX,KY+94.4,90,fridge,90.2,ox=332.9+45.1,oy=KB,mir=True);s.finish()
IX0,IX1,IY0,IY1=338.6,433.9,-1439.7,-1250.4
@part
def Island():
    s=new('Island');q=lambda *a:s.b(*a,.22);a,c,e,f=IX0,IX1,IY0,IY1
    q(a,c,e,f,88,92,QW);q(a,c,e,e+4,0,88,QW);q(a,a+4,f-32.4,f,0,88,QW)      # top, waterfall end, return beside the seats
    s.b(a+4,a+26.4,f-32.4,f-30.4,0,88,CB,0);s.b(a+26.4,a+28.3,e+4,f-30.4,0,88,CB,0);m=(e+f-28)/2
    for y0,y1 in((e+4,m),(m,f-32.4)):s.b(a+25.2,a+26.4,y0+.12,y1-.12,.2,88,CB,.08)                  # back panels, seats side
    x=c-1.;yw=f-61.6                                        # working side: x is the door face, yw the back of the wine fridge
    s.b(a+28.3,x-1.95,e+4,yw,10,88,CB,0);s.b(a+28.3,x-6,e+4,yw,0,10,DK,0)
    s.b(x-60,x,yw,f-2.,0,88,CB,.1) if 0 else s.b(x-1.9,x,yw,f-1.2,0,88,CB,.1)                       # end panel beside the wine fridge
    s.put(x-60,e+4.2,-90,lambda s:(microdrawer(s,-61.2,0,44.6,86.6,60),fronts(s,[(-61.2,0,10,44)],60),fronts(s,[(-(yw-e-4.2),-61.2,10,87.6)],60),pulls(s,[(-30.6,37.5,False),(-65.8,73,True)],60)))
    s.put(x-1.9-60.8,yw,0,winefridge,0,60.8,60.4)           # end of the island
    X=x-1.9-60.8;s.b(X-1.9,X,yw,f-3,0,88,CB,0);s.b(a+4,X-1.9,f-30.4,f-29.2,0,88,CB,0);s.b(a+4,X-1.9,f-29.2,f-3,0,7,CB,0)   # open cubby with shelves
    for z in(33,60):s.b(a+4,X-1.9,f-29.2,f-3.4,z,z+1.9,CB,.08)
    s.finish()
NX0,NX1,NB=374.3,550.4,-1683.3
def niche(s):
    W=NX1-NX0;F=45.;q=W/4;base(s,0,W,F,top=85.6);fronts(s,[(i*q,i*q+q,10,85.2) for i in range(4)],F);pulls(s,[(x,71,True) for x in(q-4.1,q+4.1,3*q-4.1,3*q+4.1)],F)
    s.b(0,W,0,F+.6,85.6,90,D2,.15);shelves(s,0,W,(135,173,209),30,5,D2)
@part
def BuiltIn():s=new('BuiltIn');s.put(NX0,NB,0,niche);s.finish()
# ------------------------------------------------------------------ 3. bathrooms, laundry
QB='S_U02_Quartz';NW,WW,EW,TS=-1970.6,566.3,923.1,-1640.9          # main bath: north, west, east walls, tub alcove
@part
def BathVanity():s=new('BathVanity');s.put(574.9,NW,0,vanity,0,219.8,(43.,176.7),d=55.7,stone=QB);s.put(684.8,NW,0,wallplate,0,92,'o',True,2.);s.finish()
@part
def PowderVanity():s=new('PowderVanity');s.put(646.4,-1080.9,-90,vanity,0,109.9,(55.,),d=53,stone=QB);s.finish()
@part
def Shower():s=new('Shower');shower(s,(758.4,-1667.4),(0,-1),(1,0),164.7,114.6,H=257,door=80.,top=236,hinges=(32,124,214),furr=False,ribs=False);s.finish()
@part
def Tub():s=new('Tub');s.put(659,-1692,0,tub);s.finish()
@part
def TubFiller():s=new('TubFiller');s.put(738.5,-1724,90,tubfiller);s.finish()
def mirrors(s,fn):s.put(578,NW,0,fn,0,215.7,98,208,'frame');s.put(646.4,-1087.6,-90,fn,0,96.5,98,208,'bars')
@part
def Mirrors():s=new('Mirrors');mirrors(s,mirror);s.finish()
@part
def MirrorStrips():s=new('MirrorStrips');mirrors(s,litband);s.finish()
@part
def BathFloors():                                           # tile floor, stone thresholds, tile base
    s=new('BathFloors');t=.55
    s.b(WW,EW,NW,-1782,0,t,TF,0);s.b(WW,755,-1782,TS,0,t,TF,0);s.b(550.4,WW,-1875.3,-1783.9,0,1.1,QB,.25)
    s.b(646.4,EW,-1198.1,-1074.3,0,t,TF,0);s.b(728.4,819.9,-1219.9,-1198.1,0,1.1,QB,.25)
    strip(s,[(WW,-1776.3),(WW,TS),(755,TS),(755,-1782),(768.,-1782)],TF);strip(s,[(EW,-1782.2),(EW,NW),(WW,NW),(WW,-1882.9)],TF)
    strip(s,[(720.8,-1198.1),(646.4,-1198.1),(646.4,-1074.3),(EW,-1074.3),(EW,-1198.1),(827.5,-1198.1)],TF);s.finish()
@part
def BathSmall():                                            # rings, hooks, bars, holders, switches where the grabs show them
    s=new('BathSmall');p=s.put
    p(WW,-1941.8,-90,towelring,0,138);p(WW,-1910.4,-90,wallplate,0,110,'ssso');p(WW,-1760.9,-90,hook,0,165);p(WW,-1729,-90,hook,0,165)
    p(EW,-1864.7,90,towelbar,0,66.8,116);p(EW,-1893,90,paperholder,0,66,-1,False)
    p(690,-1074.3,180,towelring,0,138);p(845,-1074.3,180,paperholder,0,66,-1,False);p(690,-1198.1,0,wallplate,0,110,'o');p(838.6,-1198.1,0,wallplate,0,112,'ss');s.finish()
@part
def Laundry():
    s=new('Laundry');s.put(EW,-1303.5,90,lambda s:(washer(s,69,0,97.6),washer(s,69,97.8,97.6,True)));s.finish()
@part
def Mech():                                                 # GUESS: closed door in every grab; a plain fan coil unit with a grille
    s=new('Mech')
    def unit(s):
        s.b(0,78,3,52,8,196,'S_U02_Steel',.4);s.b(4,74,3,48,0,8,DK,0);s.b(5,73,51.9,52.4,16,72,DK,0);[s.b(5.5,72.5,51.8,53.2,17.5+i*3.6,19.6+i*3.6,'S_U02_Steel',.1) for i in range(15)]
        s.b(4,74,51.8,52.5,80,190,'S_U02_Steel',.2);[s.cy((x,52.4,z),(0,1,0),[(.7,0),(.7,.3),(.01,.35)],ST,14) for x in(7,71) for z in(84,186)]
        for x in(18,30):s.r([(x,20,195.5,2.4),(x,20,256.8,2.4)],'S_U02_White',24)
    s.put(EW,-1424,90,unit);s.finish()
# ------------------------------------------------------------------ 4. trim, closets
RUNS3=[[(242.3,-1618.4),(-18.55,-1618.4),(-18.55,-1074.3),(334.4,-1074.3)],[(374.3,-1638.),(374.3,-1618.4),(348.8,-1618.4)],
 [(905.9,-1575.6),(905.9,-1654.2),(783.5,-1654.2),(783.5,-1618.4),(550.4,-1618.4),(550.4,-1638.)],[(618.6,-1437.2),(618.6,-1451.6),(721.9,-1451.6),(721.9,-1427.4)],
 [(827.1,-1314.9),(827.1,-1356.6)],[(827.1,-1451.6),(905.9,-1451.6),(905.9,-1468.)],
 [(348.8,-1634.3),(359.1,-1634.3),(359.1,-1783.9),(374.3,-1783.9),(374.3,-1699.2),(550.4,-1699.2),(550.4,-1776.3)],
 [(550.4,-1882.9),(550.4,-1988.5),(374.3,-1988.5),(374.3,-1876.),(359.1,-1876.),(359.1,-1988.5),(37.4,-1988.5),(37.4,-1970.6),(-18.55,-1970.6),(-18.55,-1634.3),(242.3,-1634.3)],
 [(706.,-1427.4),(706.,-1436.4),(646.4,-1436.4),(646.4,-1219.9),(706.,-1219.9),(706.,-1229.5)]]
@part
def Trim():
    s=new('Trim')
    for P in RUNS3:strip(s,P)
    s.finish()
@part
def Closet():                                               # walk-in: the grab shows one side; the other is its mirror image (GUESS). Coat closet: shelf and rod (GUESS)
    s=new('Closet');s.put(550.4,-1699.2,180,closetwall,176.1);s.put(550.4,-1988.5,0,closetwall,176.1,mir=True)
    s.put(646.4,-1219.9,-90,shelfrod,216.5,59.5);s.finish()
# ------------------------------------------------------------------ 5. small details. Plates where the grabs show them; ceiling items are GUESS
@part
def Fittings():
    s=new('Fittings');p=s.put;W=lambda x,y,yaw,z,g:p(x,y,yaw,wallplate,0,z,g)
    W(147,-1074.3,180,38,'o');W(-18.55,-1230,-90,33,'o');W(-18.55,-1487,-90,33,'o');W(118,-1618.4,0,38,'o');W(128,-1618.4,0,38,'o')
    W(-18.55,-1815,-90,33,'o');W(69,-1988.5,0,38,'o');W(279,-1988.5,0,38,'oo');W(233,-1634.3,180,112,'ss')
    W(640,-1618.4,0,40,'o');W(638,-1451.6,180,40,'o');p(660,-1451.6,180,thermostat,0,122);W(374.3,-1652,-90,112,'s')
    for x in(403,505):p(x,NB,0,wallplate,0,104,'o')
    for u in(166,277,345):p(KX,KY+u,90,wallplate,0,111,'o',False,.9)
    for x,g in((523,'o'),(417,'so')):p(x,-1074.3,180,wallplate,0,111,g,False,.9)
    W(905.9,-1610,90,112,'sss')
    spots(s,[(250,-1300,305),(700,-1535,305),(150,-1810,274),(700,-1870,257),(462,-1860,257)],[(560,-1535,305),(290,-1760,274)]);fan(s,846,-1718,257);fan(s,780,-1136,257);s.finish()
# ------------------------------------------------------------------ 6. the owner's review of v14
@part
def TubFiller2():s=new('TubFiller2');s.put(746.5,-1692,90,tubfiller);s.finish()          # on the tub's long centre line, just past its end
@part
def BarnTrack():s=new('BarnTrack');s.b(350.7,359.1,-1893,-1692.5,236.5,245,'Metal_Black',.15);s.finish()   # U02's closet track, as long as the slide
@part
def EntryHead():s=new('EntryHead');s.b(905.9,923.3,-1567.5,-1476.1,243.9,305,PT,0);s.finish()      # fills the recess above the entry door, flush with the wall
#MORE
if __name__=='__main__':
    for n in _arg[_arg.index('--')+1:]:A_[n]()
