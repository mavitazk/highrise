"""The empty homes as recipes, read from the website's drawings on 2026-12-24. python Source/Units/layouts/recipes.py [4709 ...] writes the plan files and checks them; look.py draws them."""
import sys
from home import Home,Frame
SITE='(address left out)'
def side(k,wall,at,shift,**q):return dict(side=k,wall=wall,at=at,shift=shift,**q)
def F(wall,x,y,mir=False):return Frame(x,y,dict(north=0,east=90,south=180,west=-90)[wall],mir)
# ------------------------------------------------------------------ batch 1: one layout, five times. Written the way round of 4704: windows to the west, bedroom to the north
def one(name,drawing,px,at,level,sd,floors,flip=None,Y=701.5,entry='high',stack=True,LS=None,step=True):
    h=Home(name,[930,Y],at,level,[side(sd[0],'west',0,sd[1])],floors,flip,'The layout of 4704.',px,SITE%drawing);LS=LS or Y
    h.walls([0,944,-28,0],[0,944,Y,Y+(28 if Y<700 else 19)],[930,944,-28,Y],[399,414,0,339.5],[6.5 if step else 0,414,324.5,339.5],[414,566.5,238,265],[566.5,580,177,300],[580,641.5,177,191],[580,641.5,286.5,300],[641.5,655.5,0,300],[655.5,944,285,300],[769.5,782.5,168,285],[691,713,418,Y],[713,944,452,474])
    if step:h.walls([6.5,24,339.5,365],[0,6.5,353,365])
    if LS!=Y:h.walls([713,930,LS,Y])
    if stack:h.pillar([835.5,930,556,570])
    h.opening('entry','y',*((309.5,399.5) if entry=='low' else (352.2,443.2)),930,944,hinge='lo' if entry=='low' else 'hi',swings='west',top=243.8,frame='entry')
    h.opening('closet','y',75.3,163.3,399,414,slides='south',face='west')
    h.opening('bedroom','x',299.2,387.2,324.5,339.5,hinge='hi',swings='north')
    h.opening('walk','y',78.5,166.5,641.5,655.5,hinge='hi',swings='west')
    h.opening('bath','x',665.7,753.7,285,300,hinge='lo',swings='north')
    h.opening('laundry','x',723,811,452,474,hinge='lo',swings='south')
    h.room('Bedroom','bed',[0,399,0,324.5]);h.room('Living and kitchen','living',[24 if step else 0,691,339.5,365],[0,691,365,Y],[414,691,300,339.5],[414,566.5,294,300]);h.room('Entry hall','hall',[691,930,300,418],[713,930,418,452]);h.room('Closet','closet',[414,641.5,0,177],[414,566.5,177,238])
    h.room('Bath','bath',[655.5,930,0,168],[655.5,769.5,168,285]);h.room('Shower','shower',[782.5,930,168,285]);h.room('Laundry','closet',[713,930,474,LS]);h.room('Niche','closet',[414,566.5,265,294],small=True)
    h.light('kitchen',[385,691,300,Y]);h.corner_kitchen(F('south',385,Y,True));h.island(F('north',522.5,439.5,True),142.5,80.5)
    h.part('Niche','niche',F('north',414.1,265),[152.3,29.5]);h.box('Niche',F('north',414,265),[0,152.5,0,29.5])
    h.vanity(F('north',655.6,0),184.4,[44.4,147.4]);h.toilet(F('north',887.5,0),0);h.shower([782.5,930,172,285],'south','west')
    h.part('BathSmall','towelbar',F('east',930,76),[4,66,118]);h.part('BathSmall','roundhook',F('south',776,168),[0,150]);h.plate('north',850,0,'o',106)
    h.closet('closetwall',F('north',641.5,0,True),[227.5],a=99,b=160,Z=[10,41,69,97,125,154,182]);h.closet('hangbay',F('south',566.5,238),[152.5])
    if stack:h.stack(F('east',930,477));h.closet('rodshelf',F('east',930,570),[LS-570])
    else:h.pairwash(F('east',930,478.5));h.closet('rodshelf',F('east',930,474),[152.5]);h.raw('Closet',[858,930,626.6,628.5,0,182],'S_U02_Cabinet2',.08);h.closet('rodshelf',F('south',930,LS),[217])
    h.thermostat('north',612,300);h.grille('north',200,339.5,284,302);h.grille('east',399,119,251,270)
    h.cans(305,(440,400),(575,400),(440,580),(575,580),(230,440),(230,620),(870,376),(735,376));h.cans(274,(335,165));h.cans(257,(470,90),(720,110),(856,226),(780,640 if stack else 560))
    return h
UP,LOW=[47,48,49,50,51,52],[41,42,43,44,45,46]
def h4709():return one('4709-5209','1_bedroom_4709-5209',dict(cm_per_px=.5105,x0=43,y0=68),(2905,-2457),'upper',('university',-3),UP,'x',698.4,'low',False)
def h4105():
    h=one('4105-4605','1_bedroom_4105-4605',dict(cm_per_px=.4944,x0=100,y0=77),(0,-3057),'lower',('union',126),LOW,None,697,'low',True,680.5);h.pillar([0,80,677,697]);return h
def h4110():
    h=one('4110-4610','1_bedroom_4110-4610',dict(cm_per_px=.4802,x0=46,y0=71),(2905,-2457),'lower',('university',-3),LOW,'x',699.2,'low');h.pillar([0,74.5,139,209]);return h
def h4303():
    h=one('4303-4603','1_bedroom_4303-4603',dict(cm_per_px=.4794,x0=106,y0=83),(0,-1599),'lower',('union',126),[43,44,45,46],'y',695,'high',True,step=False);h.pillar([19,84,467.5,530.5],[0,31,494,563.5]);return h
def T704():
    h=one('T704','1_bedroom_4704-5204',dict(cm_per_px=.5,x0=127,y0=90.5),(0,-2518),'upper',('union',126),UP,None,701.5,'high',False);h.pillar([0,74.5,139,209]);return h
_a=h4709
def h4709():h=_a();h.pillar([0,74.5,139,209]);return h
# ------------------------------------------------------------------ floors 53 to 55, 5th Avenue: one layout, three times. Written the way round of 5304: windows to the north, bedroom to the west
def den(name,drawing,px,at,level,shift,floors,flip=None,old=False):
    """old: 5304. The other two have a longer entry; 5305 (floor 53 only) also another shower, laundry and fridge."""
    v=name[:4]=='5305';E1,D1,e0=(1048,1040,950.5) if old else (1107.5,1032,965)
    h=Home(name,[968,E1],at,level,[side('5th','north',0,shift)],floors,flip,'The layout of 5304.',px,SITE%drawing)
    h.walls([-16,0,0,900],[968,990,0,D1+16],[340.5,356,0,418],[275,408.5,376.5,440],[0,275,376.5,391.5],[0,275,566.5,581],[247,277,376.5,581],[259.5,277,581,737.5],[171,300,724.5,737.5],[282,300,737.5,900],[-16,408.5,888,900],
        [392,408.5,440,900],[259.5,408.5,687,707],[283.5,408.5,877,900],[565,990,738,759.5],[565,580.5,759.5,831],[664,682,759.5,831],[565,682,815,831],[565,647.5,937,D1],[341,368.5,900,E1+16],[565,990,D1,D1+16],[341,580.5,E1,E1+16])
    if E1>D1:h.walls([565,580.5,D1,E1+16])
    h.walls(*([[282,300,707,877],[171,185,737.5,804]] if v else [[282,334.5,707,795],[282,303.5,795,877]]))
    h.opening('entry','y',e0,e0+88,341,368.5,hinge='hi',swings='east',top=243.8,frame='entry')
    h.opening('bedroom','y',253,341,340.5,356,hinge='hi',swings='west')
    h.opening('closet','x',84.5,172.5,376.5,391.5,slides='west' if v else 'east',face='north')
    h.opening('bath','x',84.5,172.5,566.5,581,hinge='hi',swings='south')
    h.opening('powder','y',506,594,392,408.5,hinge='lo',swings='west')
    h.opening('laundry','y',718,867,392,408.5,swings='east',pair=True)
    h.opening('den closet','x',586.5,660,815,831,hinge='hi',swings='south')
    h.room('Bedroom','bed',[0,340.5,0,376.5]);h.room('Living and kitchen','living',[356,968,0,376.5],[408.5,968,376.5,738]);h.room('Entry hall','hall',[408.5,565,738,900],[368.5,565,900,E1]);h.den('Den',[682,968,759.5,D1],[565,682,831,937],[647.5,682,937,D1])
    h.room('Closet','closet',[0,247,391.5,566.5]);h.room('Den closet','closet',[580.5,664,759.5,815],shallow=True);h.room('Laundry','closet',*([[300,392,707,877]] if v else [[334.5,392,707,795],[303.5,392,795,877]]),shallow=True)
    x=185 if v else 172.5
    h.room('Bath','bath',[0,259.5,581,724.5],[0,171,724.5,804],[0,x,804,888]) if v else h.room('Bath','bath',[0,259.5,581,724.5],[0,171,724.5,737.5],[0,x,737.5,888])
    h.room('Shower','shower',[x,282,737.5,888]);h.room('Powder','bath',[277,392,440,687])
    h.light('kitchen',[560,968,440,738])
    e=F('east',968,440)
    if v:h.line_kitchen(e,[('F',0,92.8),('P',92.8,150.8,146.3),('D',150.8,237.5)],[('p',150.8,262.1)],hi=True,plates=(190,))
    else:h.line_kitchen(e,[('P',0,58,53.5),('F',58,150.8),('D',150.8,237.5)],[('p',150.8,262.1)],hi=True,plates=(190,))
    h.line_kitchen(F('south',968,738),[('C',0,60.5),('D',60.5,103),('R',103,179.2),('D',179.2,250),('S',250,342.4),('W',342.4,403)],[('b',0,35.9),('p',35.9,103),('p',179.2,291),('p',291,403)],plates=(80,215,372))
    h.isle(F('north',578,459),212,96,[(4,75,'D'),(75,151,'M')],hi='wine')
    if v:h.vanity(F('west',0,767),174,[44,131])
    else:h.vanity(F('west',0,800),212,[44,168])
    h.toilet(F('west',0,840),0);h.shower([x+4,282,737.5,888],'east','south' if v else 'north');h.part('BathSmall','towelbar',F('south',172,888),[4,66,118]);h.part('BathSmall','roundhook',F('north',215,581),[0,150]);h.plate('west',0,814 if not v else 783,'o',106)
    h.vanity(F('north',287,440),89,[44.5],n='PowderVanity',band='bars');h.toilet(F('south',317,687),0);h.part('BathSmall','towelring',F('east',392,480),[0,140])
    h.closet('closetwall',F('east',247,391.5),[175],a=62,b=117,Z=[10,41,69,97,125,154,182]);h.closet('hangbay',F('west',0,566.5),[175]);h.closet('rodshelf',F('north',580.5,759.5),[83.5])
    if v:h.pairwash(F('west',300,877).at(13,0));h.closet('rodshelf',F('west',300,877),[170])
    else:h.stack(F('west',303.5,867.5));h.closet('rodshelf',F('west',334.5,795),[88])
    h.util(F('west',647.5,1025),57.5)
    h.view('bath',150,600,40,860);h.view('bath2',60,875,240,600);h.view('den',950,1010 if old else 1000,600,800);h.view('kitchen',470,470,900,700)
    h.thermostat('west',408.5,628);h.grille('west',356,160,270,289);h.grille('north',45,391.5,238,253);h.grille('south',780,1032 if not old else 1040,270,289)
    h.cans(305,(470,150),(660,150),(850,150),(470,330),(660,330),(850,330),(610,600),(740,600),(850,560),(487,790),(487,960));h.cans(274,(170,200));h.cans(257,(124,480),(110,650),(90,820),(232,812),(334,560),(364,840));h.cans(305,(820,900))
    return h
P53,P56=[53,54,55],[56,57]
def h5304():return den('5304-5504','premium_1_bedroom___den',dict(cm_per_px=.7195,x0=54,y0=95),(839,-3840),'fifth',198,P53,old=True)      # 6 cm east of the best fit: on 54 an opening window reaches the party wall
def h5305():return den('5305','premium_1_br___den_5305',dict(cm_per_px=.7425,x0=56,y0=95),(1830,-3840),'sixth',198,[53],'x')
def h5405():return den('5405-5505','premium_1_br___den_5405-5505',dict(cm_per_px=.788,x0=86,y0=95),(1833,-3840),'fifth',197,[54,55],'x')
# ------------------------------------------------------------------ 5607, 5703, 5707: the kitchen, powder room and entry of 5603, with other bedrooms. Written the way round of 5703: windows to the west, kitchen to the south
def seven(name,drawing,px,at,level,sd,floors,kind,flip=None):
    """kind: 'one' the bedroom of 5603 (5607), 'below' the same with a second bedroom south of the kitchen (5703), 'above' two other bedrooms in place of the first (5707)."""
    W3=flip is None;D=379.5 if kind=='above' else 0;H=dict(one=885,below=1243.5,above=1264.5)[kind]
    E,EN,K,KY,CA,LA,CY,LV=(929,916,637.5,885,(720.5,737),(839,857),519.5,357.5) if W3 else (942.5,929,629,871.5,(714.5,734),(845,863.5),506.5,349.5 if D else 357.5)      # east wall, entry wall, kitchen wall, south wall of the kitchen, coat closet, laundry
    h=Home(name,[E,H],at,level,[side(sd[0],'west',0,sd[1])],floors,flip,'The kitchen side of 5603.',px,'(address left out)'%drawing);Y=lambda b:[b[0],b[1],b[2]+D,b[3]+D]
    P=K+24.5
    h.walls(*map(Y,([K,P,CY,900],[P,CA[1],CY,CY+15.5],[*CA,CY,765.5],[K,E+27,743.5,765.5],[-11,E+27,885,900],[LA[0],E+27,CY,648.5 if W3 else 642],[*LA,CY,765.5],[E,E+27,374,900],[EN,E+27,327.5 if D else 324,CY])))
    if KY<885:h.walls(Y([K-285,K,KY,885]))
    y0,y1=(549,730) if W3 else (543.5,725.5)
    h.opening('entry','y',*((408+D,495.5+D) if W3 else (403+D,492.5+D)),EN,E+27,hinge='hi',swings='west',top=243.8,frame='entry')
    h.opening('coats','y',y0+D,y1+D,*CA,swings='east',pair=True)
    h.opening('laundry','y',*((657,734.5) if W3 else (654+D,732+D)),*LA,hinge='hi',swings='west')
    h.opening('powder','x',744.5,833.5,743.5+D,765.5+D,hinge='lo',swings='south')
    h.room('Coat closet','closet',Y([P,CA[0],CY+15.5,743.5]),shallow=True);h.room('Laundry','closet',Y([LA[1],E,648.5 if W3 else 642,743.5]),shallow=True);h.room('Powder','bath',Y([P,E,765.5,885]))
    f=F('east',K,KY+D-306);h.corner_kitchen(f);h.line_kitchen(F('east',K,KY+D-351.5),[('P',0,45.5,40.9)],[]);h.light('kitchen',Y([K-290,K,500,885]))
    ix,iy=(368,718) if W3 else (356,706);h.isle(F('west',ix,iy+D),187,91,[(61,107,'D'),(107,183,'M')],lo='wine',shelf=False,wine=62)
    h.vanity(F('west',P,878+D),108,[54],n='PowderVanity',band='bars');h.toilet(F('east',E,840+D),0);h.part('BathSmall','towelring',F('north',P+42,765.5+D),[0,140])
    h.stack(F('east',E,661+D),1 if W3 else 5);h.closet('rodshelf',F('west',P,743.5+D),[743.5-CY-15.5]);h.util(F('east',LA[0],(537 if W3 else 535)+D),58);h.thermostat('north',P+30,CY+D)
    h.cans(305,*[(x,y+D) for x,y in((180,470),(180,680),(400,430),(560,470),(545,650),(540,800),(310,800),(790,610),(780,440))]);h.cans(257,(800,825+D),(690,640+D),(895,700+D))
    h.view('kitchen',150,470+D,600,850+D);h.view('powder',905,875+D,690,800+D);h.view('entry',880,440+D,300,600+D)
    if kind=='above':
        h.walls([-4,480.5,714,729],[586.5,E+20,707,729],[586.5,603.5,211.5,729],[463,480.5,348.5,729],[480.5,586.5,453,472.5],[480.5,586.5,211.5,228.5],[390.5,480.5,211.5,228.5],[390.5,408,0,211.5],[579,603,0,228.5],[390.5,480.5,577.5,593.5],[390.5,407,364.5,593.5],[-4,480.5,348.5,364.5],
            [586.5,795.5,485.5,501.5],[774,795.5,370.5,501.5],[586.5,627.5,370.5,501.5],[774,E+20,370.5,390.5],[E,E+20,0,900],[-11,E+20,-20,0]);h.pillar([820.5,E,0,90.5],[0,75,287,348.5],[0,75,1247,1264.5])
        h.opening('bedroom 2','y',613.5,704,463,480.5,hinge='hi',swings='west');h.opening('bedroom 2 closet','y',379.5,562,390.5,407,swings='west',pair=True);h.opening('bath 2','y',522.5,612.5,586.5,603.5,hinge='lo',swings='east')
        h.opening('bedroom','x',487,577,453,472.5,hinge='hi',swings='north');h.opening('bath','y',254.5,344.5,586.5,603.5,hinge='hi',swings='east');h.opening('closet','x',480,570,211.5,228.5,hinge='hi',swings='north')
        h.room('Living and kitchen','living',Y([0,K,LV,KY]),Y([0,K-285,KY,885]));h.room('Entry hall','hall',Y([K,EN,LV,CY]),Y([CA[1],LA[0],CY,743.5]),[480.5,586.5,472.5,729])
        h.room('Bedroom','bed',[0,390.5,0,348.5],[390.5,480.5,228.5,348.5],[480.5,586.5,228.5,453]);h.room('Bedroom 2','bed',[0,390.5,364.5,714],[390.5,463,593.5,714]);h.room('Closet','closet',[408,579,0,211.5]);h.room('Bedroom 2 closet','closet',[407,463,364.5,577.5],shallow=True)
        h.room('Bath','bath',[603.5,820.5,0,370.5],[820.5,E,90.5,370.5]);h.room('Shower','shower',[627.5,774,370.5,485.5]);h.room('Bath 2','bath',[603.5,E,501.5,707]);h.room('Bath 2 shower','shower',[795.5,E,390.5,501.5])
        h.vanity(F('west',603,227),218,[44,176]);h.tub(888.5,274,90);h.filler(888.5,360,180);h.toilet(F('east',E,137),0);h.shower([627.5,774,376,485.5],'south','west');h.part('BathSmall','towelbar',F('north',707,0),[4,66,118]);h.part('BathSmall','roundhook',F('south',800,370.5),[0,150])
        h.vanity(F('south',827,707),218,[127],n='Bath2Vanity',cols=[(0,38,'d'),(38,88,'d'),(88,166,'p'),(166,218,'d')],x1=170);h.toilet(F('south',E-42,707),0);h.shower([795.5,E,390.5,497],'north','east');h.part('BathSmall','towelbar',F('east',E,568),[4,66,118])
        h.closet('closetwall',F('north',408,0),[171],a=60,b=113,Z=[10,41,69,97,125,154,182]);h.closet('hangbay',F('west',408,205),[140]);h.closet('rodshelf',F('east',463,364.5),[213])
        h.grille('south',250,714,270,289);h.grille('south',620,714,270,289);h.cans(274,(200,175),(200,530),(533,340));h.cans(305,(533,600));h.cans(257,(500,100),(700,110),(720,300),(880,200),(700,430),(700,600),(870,440),(860,590))
        h.view('bath',800,180,640,20);h.view('bath2',790,60,870,340);h.view('bath_2',640,640,880,450);h.view('bedroom',40,40,480,300);h.view('bedroom_2',40,680,440,400);return h
    BW,SW,CX=((571.5,588),(770.5,785.5),(386,403.5)) if W3 else ((587,602),(780,793),(389.5,405))
    h.walls([-16,E+27,-16,0],[BW[0],E+27,0,17.5],[*CX,0,357.5],[CX[0],BW[1],280,295],[BW[0],BW[1],0,357.5],[SW[0],SW[1],198,336],[SW[0],E+27,308.5,323.5],[BW[0],SW[1]+14,336,357.5],[E,E+27,0,374],[-4,CX[1],342.5,357.5]);h.pillar([0,77,0,20])
    if kind=='one':h.pillar([0,77,865,885])
    h.opening('closet','y',109.5,197,*CX,slides='south',face='west');h.opening('bath','y',109.5,197,*BW,hinge='hi',swings='east');h.opening('bedroom','x',281.5,369.5,342.5,357.5,hinge='hi',swings='north')
    h.room('Bedroom','bed',[0,CX[0],0,342.5]);h.room('Living and kitchen','living',[0,K,357.5,KY],[CX[1],BW[0],338,357.5],*([] if W3 else [[0,K-285,KY,885]]));h.room('Entry hall','hall',[K,EN,357.5,CY],[SW[1]+14,EN,323.5,357.5],[CA[1],LA[0],CY,743.5]);h.room('Closet','closet',[CX[1],BW[0],0,280]);h.room('Niche','closet',[CX[1],BW[0],295,338],small=True)
    h.room('Bath','bath',[BW[1],E,17.5,198],[BW[1],SW[0],198,336]);h.room('Shower','shower',[SW[1],E,198,308.5]);h.niche(F('north',CX[1]+.1,295),BW[0]-CX[1]-.2)
    x=596 if W3 else 614;h.vanity(F('north',x,17.5),211,[41,170]);h.toilet(F('north',E-45,17.5),0);h.tub((BW[1]+SW[0])/2-8,283,0,min(160,SW[0]-BW[1]-28));h.filler(SW[0]-16,283,90);h.shower([SW[1],E,202,308.5],'south','west');h.part('BathSmall','towelbar',F('east',E,118),[4,66,118]);h.part('BathSmall','roundhook',F('west',BW[1],250),[0,150])
    c=BW[0]-CX[1];h.closet('closetwall',F('north',CX[1],0),[c],a=c/2-26,b=c/2+26,Z=[10,41,69,97,125,154,182]);h.closet('hangbay',F('south',BW[0],280),[c])
    h.grille('north',200,357.5,270,289);h.cans(274,(200,170));h.cans(257,(487,140),(680,110),(850,110),(680,270),(860,255));h.view('bath',910,180,610,60);h.view('bath2',620,60,760,320)
    if kind=='below':
        h.opening('bedroom 2','x',85,174,885,900,hinge='lo',swings='south');h.walls([450.5,468,900,1243.5],[621.5,645.5,900,1243.5],[804,EN,1088,1111.5],[EN,E+27,900,1268.5],[-11,E+27,1243.5,1268.5]);h.pillar([0,77,900,961])
        h.opening('closet 2','y',1009.5,1098,450.5,468,slides='south',face='west');h.opening('bath 2','y',1010,1099,621.5,645.5,hinge='hi',swings='east')
        h.room('Bedroom 2','bed',[0,450.5,900,1243.5]);h.room('Closet 2','closet',[468,621.5,900,1243.5]);h.room('Bath 2','bath',[645.5,EN,900,1088],[645.5,804,1088,1243.5]);h.room('Bath 2 shower','shower',[804,EN,1111.5,1243.5])
        h.vanity(F('east',EN,907),181,[70],n='Bath2Vanity',cols=[(0,38,'d'),(38,102,'p'),(102,141,'d'),(141,181,'d')],x1=138);h.toilet(F('west',645.5,1200),0);h.shower([808,EN,1111.5,1243.5],'east','south');h.part('BathSmall','towelbar',F('south',800,1243.5),[4,62,118])
        h.closet('closetwall',F('north',468,900),[153.5],a=51,b=103,Z=[10,41,69,97,125,154,182]);h.closet('hangbay',F('south',621.5,1243.5),[153.5]);h.grille('north',300,900,240,259);h.cans(274,(240,1075));h.cans(257,(545,1055),(760,1000),(725,1170),(860,1180));h.view('bath_2',670,930,900,1180);h.view('bath_22',760,1215,880,960);h.view('bedroom_2',420,1215,60,930)
    return h
def h5607():return seven('5607','premium_1_bedroom__5607-5707_single1',dict(cm_per_px=.589,x0=69,y0=64.6),(2892.5,-2486),'top',('university',214),[56],'one','xy')
def h5703():h=seven('5703','5703',dict(cm_per_px=.8356,x0=70,y0=55),(0,-2488),'sixth',('union',-33),[57],'below');h.R['Living and kitchen']['ev']=8.;return h      # a north room with a dark floor: a little brighter
def h5707():return seven('5707','5707',dict(cm_per_px=.8356,x0=52,y0=46),(2892.5,-2486),'sixth',('university',209),[57],'above','xy')
# ------------------------------------------------------------------ floors 53 to 55, the four corners. South corners written the way round of 5302, north corners of 5303: windows to the west
SHELF=[10,41,69,97,125,154,182]
def south(name,drawing,px,at,level,s1,s2,floors,flip=None):
    HH=1895.4;h=Home(name,[933,HH],at,level,[side(s1[0],'west',0,s1[1],corner={'high':13}),side('4th','south',HH,s2,span=[0,793.5],corner={'low':13},trim={'low':19.9})],floors,flip,'The layout of 5302.',px,'(address left out)'%drawing)
    h.walls([-16,954.5,-19,0],[933,954.5,-19,642.5],[607.5,623.5,0,197.5],[607.5,954.5,197.5,212.5],[607.5,737,197.5,288],[460,737,273,288],[460,475.5,273,865],[451.5,475.5,335.5,729],[-4,475.5,335.5,357],[633.5,650,273,418.5],[607.5,954.5,398.5,418.5],[607.5,623.5,398.5,642.5],[837.5,954.5,398.5,441.5],[607.5,954.5,621,642.5],
        [280.5,290.5,357,530.5],[280.5,475.5,509,530.5],[-11,475.5,710.5,729],[920.5,945.5,621,814.5],[718,954.5,798.5,814.5],[718,733,798.5,1161],[718,818.5,1042.5,1161],[793.5,818.5,798.5,HH+16],[312,602,850,865],[312,327.5,850,1097.5],[382,415,850,1097.5],[-11,602,1076,1097.5])
    h.pillar([0,20,504,565],[10,73,532,598.5],[381,445,1820.5,HH-4],[737,793.6,1341.5,1356.5])
    h.opening('entry','y',655,744.5,920.5,945.5,hinge='lo',swings='west',top=243.8,frame='entry')
    h.opening('bedroom','x',499,588.5,273,288,hinge='hi',swings='north');h.opening('closet','y',100.5,188.5,607.5,623.5,hinge='hi',swings='east')
    h.opening('laundry','y',300.5,390,633.5,650,hinge='hi',swings='east');h.opening('bath 2','y',522,611,607.5,623.5,hinge='hi',swings='east')
    h.opening('bath','x',131,220,335.5,357,hinge='lo',swings='south');h.opening('toilet room','y',402,491,280.5,290.5,hinge='lo',swings='west')
    h.opening('bedroom 2','y',740.5,830,460,475.5,hinge='lo',swings='west');h.opening('bedroom 2 closet','y',897.5,1047.5,312,327.5,swings='west',pair=True);h.opening('coats','y',841,1022,718,733,swings='west',pair=True)
    h.room('Bedroom','bed',[0,460,0,335.5],[460,607.5,0,273]);h.room('Bedroom 2','bed',[0,460,729,850],[0,312,850,1076]);h.room('Living and kitchen','living',[0,718,1097.5,1161],[0,793.5,1161,HH])
    h.room('Entry hall','hall',[475.5,920.5,642.5,798.5],[475.5,607.5,288,642.5],[607.5,633.5,288,398.5],[475.5,718,798.5,850],[602,718,850,1097.5]);h.den('Den',[415,602,865,1076])
    h.room('Closet','closet',[623.5,933,0,197.5]);h.room('Laundry','closet',[650,933,288,398.5],[737,933,212.5,288]);h.room('Bedroom 2 closet','closet',[327.5,382,865,1076],shallow=True);h.room('Coat closet','closet',[733,793.5,814.5,1042.5],shallow=True)
    h.room('Bath','bath',[0,280.5,357,530.5],[0,299,530.5,710.5]);h.room('Shower','shower',[299,451.5,530.5,710.5]);h.room('Toilet room','bath',[290.5,451.5,357,509]);h.room('Bath 2','bath',[623.5,837.5,418.5,621]);h.room('Bath 2 shower','shower',[837.5,933,441.5,621])
    h.light('kitchen',[0,718,1097.5,1420])
    h.line_kitchen(F('north',6.5,1097.5),[('l',13.5,68),('W',68,129.5),('S',129.5,217.5),('D',217.5,281),('D',281,345),('O',345,424.5),('G',424.5,527),('P',527,588,531.5)],[('o',13.5,46),('p',46,145.5),('p',145.5,245),('p',245,345)],plates=(100,250));h.sillend(F('north',6.5,1097.5).at(13.5,0,0,True))
    h.isle(F('south',423,1388.5),306,111,[(6,87,'M'),(87,178,'T'),(178,244.5,'D')],hood=132.5,hi='wine',wine=62)
    h.niche(F('east',793.5,1161.2),180.1,56)
    h.vanity(F('south',284.7,710.5),222.5,[62,161.4]);h.toilet(F('east',451.5,466),0);h.shower([303,451.5,530.5,710.5],'east','south');h.tub(65,441,90,148);h.filler(65,521,180);h.part('BathSmall','towelbar',F('north',28,357),[4,68,118]);h.part('BathSmall','roundhook',F('south',44,710.5),[0,150]);h.part('BathSmall','towelring',F('south',400,509),[0,75])
    h.vanity(F('north',624,418.5),126.5,[66.7],n='Bath2Vanity',band='bars');h.toilet(F('north',797,418.5),0);h.shower([841.5,933,441.5,621],'east','north');h.part('BathSmall','towelbar',F('south',832,621),[4,66,118])
    h.closet('hangbay',F('north',623.6,0),[137]);h.closet('hangbay',F('north',760.6,0),[137]);h.closet('closetwall',F('east',933,0),[197.5],a=72,b=125,Z=SHELF)
    h.pairwash(F('east',933,255));h.closet('rodshelf',F('east',933,212.5),[186]);h.closet('rodshelf',F('east',793.5,814.5),[228]);h.closet('rodshelf',F('east',382,865),[211])
    h.util(F('west',737,271.5),57);h.util(F('east',718,1035),58)
    h.thermostat('west',475.5,695);h.grille('south',400,335.5,240,259);h.grille('south',250,1076,240,259);h.grille('south',690,798.5,270,289);h.grille('east',793.5,1480,270,289)
    h.grid(305,[0,793.5,1420,HH],3,2,130,120);h.cans(305,(70,1215),(200,1215),(385,1215),(530,1215),(660,1290),(540,400),(540,560),(540,730),(700,720),(850,720),(660,870),(660,1010),(508,970));h.cans(274,(150,120),(330,120),(530,130),(230,800),(160,960))
    h.cans(257,(700,110),(850,110),(800,340),(720,560),(790,480),(885,540),(370,440),(330,440),(170,620),(150,430),(375,620))
    h.view('bath',250,420,60,690);h.view('bath2',250,690,40,380);h.view('toilet_room',200,560,420,430);h.view('bath_2',640,600,880,440);h.view('laundry',670,310,900,340);h.view('kitchen',650,1560,150,1130);h.view('kitchen2',40,1520,640,1130);h.view('corner',720,1220,60,1860);h.view('den',700,1000,430,930)
    return h
def h5302():return south('5302-5502','2BR_5302-5502',dict(cm_per_px=1.2573,x0=55,y0=40),(0,-1895.4),'seventh',('union',196),-13,P53)
def h5307():return south('5307-5507','premium_2_br___den_5307-5507_single1',dict(cm_per_px=1.2573,x0=17,y0=37),(2902,-1895.4),'seventh',('university',-13),190,P53,'x')
def north(name,drawing,px,at,level,s1,s2,floors,flip=None):
    HH=1736;h=Home(name,[940,HH],at,level,[side(s1[0],'west',0,s1[1],corner={'low':13}),side('5th','north',0,s2,span=[0,801],corner={'low':13},trim={'low':19.9})],floors,flip,'The layout of 5303.',px,'(address left out)'%drawing)
    h.walls([801,829.5,-16,937],[437,452.5,-4,156.5],[437,486.5,141.5,156.5],[471,486.5,141.5,686],[608,625.5,367,456],[608,829.5,367,382.5],[471,829.5,440.5,456],[705.5,829.5,605,686],[471,829.5,664,686],[525,542.5,664,883],[471,542.5,868,883],[716.5,829.5,819.5,937],[716.5,965.5,925,937],[927,952.5,925,1107],
        [716.5,965.5,1092.5,1107],[716.5,741,1092.5,1222],[716.5,965.5,1196.5,1222],[831.5,965.5,1166,1222],[940,965.5,1092.5,HH+16],[860,965.5,1196.5,1359],[20,591.5,1092.5,1113.5],[-11,20,1092.5,1101],[572,591.5,1092.5,1359],[459,591.5,1092.5,1161.5],[64.5,965.5,1346.5,1359],[714.5,732,1346.5,1563.5],[510.5,732,1494.5,1510],[510.5,526,1494.5,HH+16],[716.5,965.5,1542,1563.5],[-16,965.5,HH,HH+20])
    h.pillar([13,79,393.5,458],[-11,79,1343.5,1414.5])
    h.opening('entry','y',947,1036.5,927,952.5,hinge='lo',swings='west',top=243.8,frame='entry')
    h.opening('bedroom 2','y',44,133.5,437,452.5,hinge='lo',swings='east');h.opening('bedroom 2 closet','x',636.5,788,367,382.5,swings='north',pair=True);h.opening('bath 2','x',504,593,440.5,456,hinge='lo',swings='south')
    h.opening('laundry','x',750.5,916,1092.5,1107,swings='north',pair=True);h.opening('bath','x',136,225.5,1346.5,1359,hinge='lo',swings='north');h.opening('bedroom','x',608,698,1346.5,1359,hinge='hi',swings='south')
    h.opening('powder','x',747.5,837,1346.5,1359,hinge='lo',swings='south');h.opening('closet','y',1571.5,1661,510.5,526,hinge='lo',swings='east')
    h.room('Bedroom','bed',[0,510.5,1359,HH],[510.5,714.5,1359,1494.5]);h.room('Bedroom 2','bed',[452.5,801,0,141.5],[486.5,801,141.5,367],[486.5,608,367,440.5]);h.room('Living and kitchen','living',[0,437,0,156.5],[0,471,156.5,883],[471,525,686,868],[0,591.5,883,1092.5])
    h.room('Entry hall','hall',[591.5,716.5,883,1346.5],[542.5,801,686,819.5],[542.5,716.5,819.5,883],[716.5,927,937,1092.5],[716.5,860,1222,1346.5]);h.room('Closet','closet',[526,940,1563.5,HH],[526,714.5,1510,1563.5]);h.room('Bedroom 2 closet','closet',[625.5,801,382.5,440.5],shallow=True);h.room('Laundry','closet',[741,940,1107,1166],[741,831.5,1166,1196.5],shallow=True)
    h.room('Bath','bath',[0,459,1113.5,1346.5],[0,20,1101,1113.5]);h.room('Shower','shower',[459,572,1161.5,1346.5]);h.room('Powder','bath',[732,940,1359,1542]);h.room('Bath 2','bath',[486.5,705.5,456,664]);h.room('Bath 2 shower','shower',[705.5,801,456,605])
    h.light('kitchen',[0,591.5,780,1092.5])
    h.line_kitchen(F('south',584,1092.5),[('P',0,47.5,43),('G',47.5,150),('O',150,229.5),('D',229.5,293),('D',293,357),('S',357,446),('W',446,507.5),('r',507.5,564)],[('p',229.5,330),('p',330,431),('p',431,531.5),('o',531.5,564)],plates=(325,475));h.sillend(F('south',584,1092.5).at(564,0))
    h.isle(F('north',113,808),252,113,[(72,164,'T'),(164,246,'M')],hood=118,lo='wine',wine=62)
    h.niche(F('east',525,686.2),181.6,50)
    h.vanity(F('north',139,1113.5),224.5,[61.5,161.5]);h.toilet(F('north',411,1113.5),0);h.shower([463,572,1161.5,1346.5],'east','north');h.tub(72,1231,90,149);h.filler(72,1150,0);h.part('BathSmall','towelbar',F('south',443,1346.5),[4,68,118]);h.part('BathSmall','roundhook',F('north',120,1113.5),[0,150])
    h.vanity(F('south',611,664),124,[61.5],n='Bath2Vanity',band='bars');h.toilet(F('south',658,664),0);h.shower([709.5,801,456,605],'east','south');h.part('BathSmall','towelbar',F('west',486.5,625).at(38,0),[4,62,118])
    h.vanity(F('south',857,1542),124.5,[61],n='PowderVanity',band='bars');h.toilet(F('south',899,1542),0);h.part('BathSmall','towelring',F('east',940,1465),[0,140])
    h.closet('closetwall',F('south',940,HH),[414],a=150,b=203,Z=SHELF);h.closet('hangbay',F('north',526.1,1510),[190]);h.closet('hangbay',F('east',940,1563.5),[137])
    h.stack(F('south',821,1196.5));h.closet('rodshelf',F('south',940,1166),[108.5]);h.closet('rodshelf',F('south',801,440.5),[175.5])
    h.util(F('south',795,819.5),58);h.util(F('east',860,1237),71)
    h.thermostat('west',591.5,1150);h.grille('north',400,1359,240,259);h.grille('east',471,300,270,289);h.grille('east',801,250,240,259);h.grille('north',840,937,270,289)
    h.grid(305,[0,471,0,780],2,3,120,120);h.cans(305,(70,975),(200,975),(385,975),(520,975),(420,830),(650,760),(650,920),(650,1080),(650,1250),(790,1015),(780,1285));h.cans(274,(160,1470),(380,1470),(610,1430),(300,1650),(620,100),(690,270))
    h.cans(257,(230,1230),(400,1230),(110,1230),(515,1255),(600,560),(655,560),(755,530),(800,1450),(895,1450),(630,1640),(830,1640))
    h.view('bath',430,1320,60,1130);h.view('bath2',240,1330,560,1180);h.view('bath_2',510,480,780,640);h.view('powder',910,1385,760,1540);h.view('kitchen',430,620,200,1090);h.view('kitchen2',560,900,60,1060);h.view('corner',440,640,40,40);h.view('laundry',830,1000,830,1190)
    return h
def h5303():return north('5303-5503','2BR_5303-5503',dict(cm_per_px=1.0958,x0=55,y0=62),(0,-3840),'seventh',('union',6),196,P53)
def h5306():return north('5306-5506','2BR_5306-5506',dict(cm_per_px=1.1113,x0=58,y0=44),(2895,-3840),'seventh',('university',191),-5,P53,'x')
# ------------------------------------------------------------------ floors 53 to 57, the homes between the corners. Each its own layout, not mirrored
IMGS='(address left out)'
def h5301():
    HH=1296.75;W=1061;h=Home('5301-5501',[W,HH],(828,-HH),'fifth',[side('4th','south',HH,-11)],P53,None,'Own layout.',dict(cm_per_px=.91,x0=39,y0=55),IMGS%'premium_2_bedroom_5301-5501_single1')
    h.walls([440.5,975.5,-19,0],[440.5,471.5,-19,233],[456,471.5,215,315],[960,975.5,-19,311],[456,1079,300.5,315],[749,1079,300.5,319.5],[874.5,890,0,300.5],[-16,471.5,215,233],[-16,0,215,HH+16],[260.5,275.5,215,406],[-16,275.5,385,406],[W,W+18,300.5,HH+16],
        [676,691.5,315,467.5],[749,771,300.5,682.5],[456,771,452.5,467.5],[456,547,452.5,569],[524,547,558,815.5],[456,721.5,800,815.5],[695,784.5,705.5,766],[695,721.5,705.5,815.5],[749,784.5,667,766],[749,880,469.5,482.5],[749,W+18,667,682.5],[705.5,721.5,751,HH+11],[706,W+18,883.5,899])
    h.pillar([347.5,411.5,1223,1287.5],[314,380,1276,HH])
    h.opening('entry','x',291,379.5,215,233,hinge='lo',swings='south',top=243.8,frame='entry');h.opening('laundry','y',243,331,260.5,275.5,hinge='lo',swings='west');h.opening('coats','y',336.5,425,676,691.5,hinge='lo',swings='west')
    h.opening('bedroom 2','x',498.5,587,300.5,315,hinge='lo',swings='north');h.opening('bedroom 2 closet','y',60,239.5,874.5,890,swings='west',pair=True);h.opening('bath 2','x',558,646,452.5,467.5,hinge='lo',swings='south')
    h.opening('bath','x',872,960,667,682.5,hinge='lo',swings='north');h.opening('closet','x',872,960,883.5,899,slides='west',face='south');h.opening('bedroom','y',921,1009,705.5,721.5,hinge='lo',swings='east')
    h.room('Bedroom','bed',[721.5,W,899,HH]);h.room('Bedroom 2','bed',[471.5,874.5,0,300.5]);h.room('Living and kitchen','living',[0,456,406,815.5],[456,524,569,800],[0,705.5,815.5,HH]);h.room('Entry hall','hall',[275.5,456,233,406],[456,676,315,452.5])
    h.room('Closet','closet',[784.5,W,682.5,766],[721.5,W,766,883.5]);h.room('Bedroom 2 closet','closet',[890,960,0,300.5],shallow=True);h.room('Coat closet','closet',[691.5,749,315,452.5],shallow=True);h.room('Laundry','closet',[0,260.5,233,385])
    h.room('Bath','bath',[880,W,319.5,667],[771,880,482.5,667]);h.room('Shower','shower',[771,880,319.5,469.5]);h.room('Bath 2','bath',[547,749,467.5,705.5]);h.room('Bath 2 shower','shower',[547,695,705.5,800])
    h.light('kitchen',[0,456,406,860])
    h.line_kitchen(F('west',0,822),[('O',0,79),('D',79,128),('W',128,189),('S',189,277),('D',277,355.5)],[('p',79,179.5),('p',179.5,280),('p',280,380.1)],hi=True,plates=(110,310))
    h.line_kitchen(F('north',0,406),[('C',0,60.5),('D',60.5,129),('G',129,231.5),('P',231.5,270,236)],[('b',0,35.9),('p',35.9,129)],plates=(95,))
    h.isle(F('east',280,585.5),246.5,112,[(6,85.5,'M'),(85.5,174.5,'T')],hood=130,hi='wine',wine=62);h.niche(F('east',524,569.2),230.6,47)
    h.vanity(F('east',W,415.5),243.5,[61,183]);h.toilet(F('east',W,365),0);h.shower([771,876,319.5,469.5],'west','south');h.tub(820.5,575,90,148);h.filler(820.5,497,0);h.part('BathSmall','towelbar',F('north',893,319.5),[4,66,118]);h.part('BathSmall','roundhook',F('south',832,667),[0,150])
    h.vanity(F('east',749,477),134.5,[66],n='Bath2Vanity',band='bars');h.toilet(F('east',749,661),0);h.shower([547,695,711,800],'south','east');h.part('BathSmall','towelbar',F('west',547,690),[4,66,118])
    h.closet('closetwall',F('east',W,682.5),[201],a=74,b=127,Z=SHELF);h.closet('hangbay',F('west',721.5,883.5),[117]);h.closet('hangbay',F('west',784.5,765.5),[82])
    h.pairwash(F('west',0,383));h.closet('rodshelf',F('west',0,385),[152]);h.closet('rodshelf',F('east',749,315),[137.5]);h.closet('rodshelf',F('east',960,0),[300.5])
    h.util(F('west',547,540),58)
    h.thermostat('south',505,452.5);h.grille('north',600,815.5,270,289);h.grille('west',471.5,120,240,259);h.grille('north',780,899,240,259)
    h.grid(305,[0,705.5,860,HH],3,2,110,120);h.cans(305,(120,490),(110,620),(110,760),(360,520),(390,680),(390,800),(365,320),(560,385));h.cans(274,(570,150),(760,150),(890,1000),(890,1190));h.cans(257,(825,395),(970,400),(970,570),(820,600),(650,520),(650,640),(620,755),(860,790),(980,790),(150,310),(720,385))
    h.view('bath',900,640,1040,340);h.view('bath2',1000,340,790,640);h.view('bath_2',600,690,740,480);h.view('kitchen',430,850,40,480);h.view('kitchen2',400,440,60,800);h.view('laundry',240,370,30,300);h.view('niche',330,1000,500,640)
    return h
def h5308():
    HH=1063.5;W=883.5;h=Home('5308-5508',[W,HH],(2120,-HH),'fifth',[side('4th','south',HH,186)],P53,None,'Own layout.',dict(cm_per_px=.75,x0=54,y0=87),IMGS%'premium_1_br___den_5308-5508_single1')
    h.walls([-16,553,14.5,39],[-16,297,14.5,55],[527.5,553,-22.5,39],[527.5,W+17,-22.5,2.5],[-16,0,14.5,HH+16],[W,W+17,-22.5,HH+16],[463,480,14.5,264],[463,553,127.5,142.5],[535.5,553,14.5,142.5],[705,727,-22.5,211.5],[814.5,W+10,-10,108],[646,W+17,196.5,211.5],[275.5,297,14.5,664],[275.5,516,250,264],[438,453,250,337.5],[275.5,516,322.5,337.5],
        [165,297,204,217],[-16,297,404.5,420],[-16,516,649,664],[502,516,595,664],[342,360,649,HH+11])
    h.pillar([472,535.5,989.5,1054.5],[510,569.5,1042,HH])
    h.opening('entry','x',607.5,696,-22.5,2.5,hinge='hi',swings='south',top=243.8,frame='entry');h.opening('coats','y',47.5,119.5,535.5,553,hinge='lo',swings='east');h.opening('laundry','y',99,187.5,705,727,hinge='hi',swings='west')
    h.opening('powder','y',151,239.5,463,480,hinge='hi',swings='west');h.opening('storage','x',319,407.5,322.5,337.5,hinge='lo',swings='south');h.opening('bath','x',84,172.5,404.5,420,hinge='hi',swings='north')
    h.opening('closet','x',78,166.5,649,664,slides='east',face='south');h.opening('bedroom','y',676,764.5,342,360,hinge='lo',swings='west')
    h.room('Bedroom','bed',[0,342,664,HH]);h.room('Living and kitchen','living',[646,W,211.5,337.5],[516,W,337.5,664],[360,W,664,HH]);h.room('Entry hall','hall',[553,705,2.5,142.5],[480,705,142.5,196.5],[480,646,196.5,250],[516,646,250,337.5],[453,516,264,322.5]);h.den('Den',[297,502,337.5,649],[502,516,337.5,595])
    h.room('Coat closet','closet',[480,535.5,39,127.5],shallow=True);h.room('Storage','closet',[297,438,264,322.5],shallow=True);h.room('Laundry','closet',[727,814.5,2.5,108],[727,W,108,196.5]);h.room('Closet','closet',[0,275.5,420,649])
    h.room('Bath','bath',[0,165,55,404.5],[165,170,55,204],[165,275.5,217,404.5]);h.room('Shower','shower',[170,275.5,55,204]);h.room('Powder','bath',[297,463,39,250])
    h.light('kitchen',[570,W,211.5,640])
    h.line_kitchen(F('north',646,211.5),[('F',0,92.8),('D',92.8,177)],[('p',92.8,201.6)],hi=True,plates=(135,))
    h.line_kitchen(F('east',W,211.5),[('C',0,60.5),('D',60.5,102),('R',102,178.2),('D',178.2,249),('S',249,341),('W',341,402)],[('b',0,35.9),('p',35.9,102),('p',178.2,290),('p',290,402)],plates=(80,215,372))
    h.isle(F('west',626,576),183,92,[(61,104,'D'),(104,179,'M')],lo='wine',shelf=False,wine=62);h.niche(F('west',453.1,322.4),58.3,40)
    h.vanity(F('west',0,396),244,[60,182]);h.toilet(F('west',0,101),0);h.shower([172,275.5,55,204],'east','south');h.tub(222.5,315,90,148);h.filler(222.5,236,0);h.part('BathSmall','towelbar',F('north',86,55),[4,66,118]);h.part('BathSmall','roundhook',F('south',215,404.5),[0,150])
    h.vanity(F('west',297,243),92,[46],n='PowderVanity',band='bars');h.toilet(F('west',297,101),0);h.part('BathSmall','towelring',F('south',340,250),[0,140])
    h.closet('closetwall',F('east',275.5,420),[229],a=88,b=141,Z=SHELF);h.closet('hangbay',F('west',0,649),[114.5]);h.closet('hangbay',F('west',0,534.5),[114.5])
    h.stack(F('north',738,2.5));h.closet('rodshelf',F('south',W,196.5),[150]);h.closet('rodshelf',F('west',480,127.5),[88.5]);h.closet('rodshelf',F('north',297,264),[141])
    h.util(F('north',824,108),57)
    h.thermostat('west',516,625);h.grille('north',430,664,270,289);h.grille('north',230,664,240,259)
    h.grid(305,[360,W,700,HH],3,2,95,110);h.cans(305,(560,300),(575,430),(560,560),(770,300),(780,430),(780,560),(630,70),(590,170));h.cans(305,(400,480));h.cans(274,(110,790),(110,950),(270,870));h.cans(257,(110,120),(110,320),(222,130),(222,330),(400,100),(400,200),(130,535),(800,150))
    h.view('bath',150,390,30,90);h.view('bath2',60,80,240,390);h.view('kitchen',540,620,860,240);h.view('kitchen2',560,250,870,560);h.view('powder',445,60,320,235);h.view('den',560,480,310,560)
    return h
def h5601():
    HH=1288.5;W=841.5;h=Home('5601-5701',[W,HH],(1225,-HH),'sixth',[side('4th','south',HH,-13)],P56,None,'Own layout.',dict(cm_per_px=.855,x0=63,y0=62),IMGS%'premium_1_br___den_5601-5701_single1')
    h.walls([-24,585,-29,0],[374.5,585,-29,16],[-24,0,-29,HH+16],[-24,129,160,175.5],[113,129,160,520.5],[-24,129,231.5,253],[-24,129,502.5,520.5],[255.5,273.5,-10,219],[255.5,389,-10,78],[255.5,585,203.5,219],[429,585,192.5,219],[567.5,585,-29,294],[556.5,585,203.5,294],
        [556.5,W+17,277,294],[556.5,575.5,277,461],[257,579.5,443.5,459],[556.5,688.5,443.5,461],[556.5,579.5,443.5,865.5],[W,W+17,277,HH+16],[556.5,W+17,613,627.5],[489,W+17,850.5,865.5],[489,503.5,850.5,HH+11])
    h.pillar([0,15.5,1215,1280])
    h.opening('entry','y',14.5,101.5,-24,0,hinge='lo',swings='east',top=243.8,frame='entry');h.opening('coats','x',14.5,101.5,160,175.5,hinge='hi',swings='north');h.opening('powder','y',342,429,113,129,hinge='lo',swings='east');h.opening('laundry','x',282,369.5,203.5,219,hinge='lo',swings='north')
    h.opening('bath','x',668,756,613,627.5,hinge='lo',swings='north');h.opening('closet','x',668,756,850.5,865.5,slides='west',face='south');h.opening('bedroom','y',875.5,962.5,489,503.5,hinge='lo',swings='east')
    h.room('Bedroom','bed',[503.5,W,865.5,HH]);h.room('Living and kitchen','living',[129,257,443.5,520.5],[257,556.5,459,850.5],[0,257,520.5,850.5],[0,489,850.5,HH]);h.room('Entry hall','hall',[0,255.5,0,160],[129,255.5,160,219],[129,257,219,443.5]);h.den('Den',[257,556.5,219,443.5])
    h.room('Coat closet','closet',[0,113,175.5,231.5],shallow=True);h.room('Laundry','closet',[389,567.5,16,192.5],[273.5,429,78,203.5]);h.room('Closet','closet',[579.5,W,627.5,850.5])
    h.room('Bath','bath',[688.5,W,294,613],[684,688.5,294,443.5],[579.5,688.5,461,613]);h.room('Shower','shower',[575.5,684,294,443.5]);h.room('Powder','bath',[0,113,253,502.5])
    h.light('kitchen',[240,556.5,459,850.5])
    h.line_kitchen(F('north',265,459),[('P',0,58,53.5),('F',58,150.8),('D',150.8,231)],[('p',150.8,255.6)],hi=True,plates=(190,))
    h.line_kitchen(F('east',556.5,459),[('C',0,60.5),('D',60.5,100),('R',100,176.2),('D',176.2,241),('S',241,330),('W',330,391.5)],[('b',0,35.9),('p',35.9,100),('p',176.2,284),('p',284,391.5)],plates=(80,212,362))
    h.isle(F('west',300,808),181,91,[(61,102,'D'),(102,177,'M')],lo='wine',shelf=False,wine=62)
    h.vanity(F('east',W,409),197,[43,154]);h.toilet(F('east',W,341),0);h.shower([575.5,682,294,443.5],'west','north');h.part('BathSmall','towelbar',F('north',692,294),[4,66,118]);h.part('BathSmall','roundhook',F('south',650,613),[0,150])
    h.vanity(F('south',103,502.5),92,[46],n='PowderVanity',band='bars');h.toilet(F('north',56.6,253),0);h.part('BathSmall','towelring',F('west',0,440),[0,140])
    h.closet('closetwall',F('east',W,627.5),[223],a=85,b=138,Z=SHELF);h.closet('hangbay',F('west',579.5,850.5),[111.5]);h.closet('hangbay',F('west',579.5,739),[111.5])
    h.pairwash(F('north',405,16));h.closet('rodshelf',F('north',389,16),[178.5]);h.closet('rodshelf',F('south',113,231.5),[113])
    h.util(F('north',287,78),58)
    h.thermostat('east',255.5,190);h.grille('west',0,900,270,289);h.grille('north',780,865.5,240,259)
    h.grid(305,[0,489,900,HH],2,2,130,110);h.cans(305,(120,620),(120,760),(345,560),(450,580),(450,700),(345,870),(60,80),(190,90),(190,300),(190,480));h.cans(305,(400,330));h.cans(274,(670,980),(670,1170));h.cans(257,(760,350),(760,540),(630,370),(630,540),(55,300),(55,450),(710,740),(480,130),(350,140))
    h.view('bath',700,595,820,310);h.view('bath2',780,320,600,600);h.view('kitchen',180,840,540,490);h.view('kitchen2',200,560,540,800);h.view('powder',95,270,20,490);h.view('den',170,410,540,240);h.view('laundry',300,185,520,40)
    return h
def h5605():
    HH=1142.5;W=907.5;h=Home('5605-5705',[W,HH],(1547,-3840),'top',[side('5th','north',0,200)],P56,None,'Own layout.',dict(cm_per_px=.8905,x0=63,y0=91),IMGS%'one_bedroom___den_5605-5705_single1')
    h.walls([-16,0,-16,1087],[W,W+17,-16,871],[346.5,361.5,-11,428.5],[-16,361.5,413,428.5],[266.5,297.5,413,710.5],[271.5,297.5,695.5,1087],[-16,297.5,695.5,710.5],[161,297.5,899.5,913],[-16,683,1064,1087],[273.5,582.5,832.5,848],[500.5,582.5,955.5,1087],[571,896.5,1037.5,1053.5],[582.5,683,1037.5,1087],[644.5,683,1037.5,1162],[644.5,935,HH,1162],
        [896.5,925,856,1053.5],[W,935,782,871],[W,935,1037.5,1162],[687.5,709.5,701.5,871],[687.5,935,748,763],[799.5,935,748,797],[687.5,W,856,871])
    h.pillar([854,W,386.5,451.5])
    h.opening('entry','y',928,1018,896.5,925,hinge='hi',swings='west',top=243.8,frame='entry');h.opening('laundry','x',718.5,888,856,871,swings='south',pair=True);h.opening('powder','x',756,846,1037.5,1053.5,hinge='hi',swings='north')
    h.opening('bedroom','y',310,400,346.5,361.5,hinge='hi',swings='west');h.opening('closet','x',81,171,413,428.5,slides='east',face='north');h.opening('bath','x',72,162,695.5,710.5,hinge='hi',swings='south')
    h.room('Bedroom','bed',[0,346.5,0,413]);h.room('Living and kitchen','living',[361.5,W,0,428.5],[297.5,W,428.5,701.5],[709.5,W,701.5,748],[297.5,687.5,701.5,832.5],[582.5,687.5,832.5,848]);h.room('Entry hall','hall',[500.5,687.5,848,955.5],[582.5,687.5,955.5,1037.5],[687.5,896.5,871,1037.5]);h.den('Den',[297.5,500.5,848,1064])
    h.room('Closet','closet',[0,266.5,428.5,695.5]);h.room('Laundry','closet',[709.5,799.5,763,856],[799.5,W,797,856],shallow=True);h.room('Bath','bath',[0,161,710.5,1064],[161,167,913,1064],[161,271.5,710.5,899.5]);h.room('Shower','shower',[167,271.5,913,1064]);h.room('Powder','bath',[683,W,1053.5,HH])
    h.light('kitchen',[297.5,620,428.5,832.5])
    h.line_kitchen(F('south',577,832.5),[('P',0,39,34.5),('F',39,131.8),('D',131.8,219)],[('p',131.8,243.6)],hi=True,plates=(172,))
    h.line_kitchen(F('west',297.5,832.5),[('C',0,60.5),('D',60.5,103),('R',103,179.2),('D',179.2,250),('S',250,342.4),('W',342.4,403)],[('b',0,35.9),('p',35.9,103),('p',179.2,291),('p',291,403)],plates=(80,215,372))
    h.isle(F('east',565,480),186.5,93.5,[(61,107,'D'),(107,182.5,'M')],lo='wine',shelf=False,wine=62);h.niche(F('south',W,748),197.8,44)
    h.vanity(F('west',0,975),248,[64,188]);h.toilet(F('west',0,1018),0);h.shower([169,271.5,913,1064],'east','north');h.tub(229.5,804,90,148);h.filler(229.5,884,180);h.part('BathSmall','towelbar',F('south',151,1064),[4,66,118]);h.part('BathSmall','roundhook',F('north',215,710.5),[0,150])
    h.vanity(F('east',W,1060),81,[40.5],n='PowderVanity',band='bars');h.toilet(F('west',683,1096),0);h.part('BathSmall','towelring',F('south',830,HH),[0,140])
    h.closet('closetwall',F('east',266.5,428.5),[267],a=107,b=160,Z=SHELF);h.closet('hangbay',F('west',0,695.5),[133.5]);h.closet('hangbay',F('west',0,562),[133.5])
    h.stack(F('north',719,763));h.closet('rodshelf',F('north',799.5,797),[108]);h.util(F('east',500.5,980),60)
    h.thermostat('south',650,1037.5);h.grille('west',361.5,150,270,289);h.grille('south',250,413,240,259)
    h.grid(305,[361.5,W,0,420],3,2,110,110);h.cans(305,(410,480),(400,600),(400,730),(650,480),(650,620),(640,760),(800,560),(640,900),(790,960));h.cans(305,(400,950));h.cans(274,(170,130),(170,290));h.cans(257,(130,560),(110,790),(110,960),(220,990),(222,800),(760,1095))
    h.view('bath',150,730,30,1000);h.view('bath2',60,1040,250,740);h.view('kitchen',670,450,310,800);h.view('kitchen2',640,800,310,480);h.view('powder',745,1070,890,1120);h.view('den',560,870,310,1040);h.view('niche',600,500,850,740)
    return h
# ------------------------------------------------------------------ floors 56 and 57, the large corners. Each its own layout
def h5602():
    W,HH=1186,1325.5;h=Home('5602',[W,HH],(0,-HH),'eighth',[side('union','west',0,201,corner={'high':13}),side('4th','south',HH,-22,corner={'low':13},trim={'low':19.9})],[56],None,'Own layout.',dict(cm_per_px=.862,x0=85,y0=65),IMGS%'premium_2_br___den_5602-5702_single1')
    h.walls([-11,955,-24,0],[929,955,-24,70],[910,941,45.5,100],[910,941,189,253.5],[910,W+24,224,253.5],[W,W+24,224,HH+16],[726,941,74,88],[393,411,-24,220.5],[622.5,743,-24,72.5],[393,743,205,220.5],[726,743,64,357],[-11,743,330,352.5],[460.5,743,330,357],[726,743,330,674],[460.5,484.5,330,723],[300,310,330,523],[300,484.5,504.5,523],[460.5,743,523,539],[651,742,646.5,789.5],[-11,742,704.5,723],
        [861,877.5,527.5,973],[861,W+24,527.5,548],[1138.5,W+24,527.5,612],[1090.5,W+24,586,612],[861,W+24,757.5,773.5],[994.5,1012,757.5,971.5],[994.5,W+24,956,971.5],[825,877.5,958.5,973],[825,842,958.5,1316.5],[797.5,842,1301,1316.5],[797.5,813.5,1301,HH+11])
    h.pillar([0,76.5,0,45],[377.5,441.5,1260,HH],[404,475,1313,HH],[1169,W,1260,HH],[1134.5,W,1313,HH])
    h.opening('entry','y',100,189,910,941,hinge='lo',swings='west',top=243.8,frame='entry');h.opening('coats','x',751,901,74,88,swings='south',pair=True)
    h.opening('closet','x',526,614.5,205,220.5,hinge='hi',swings='north');h.opening('bedroom','y',230,319,726,743,hinge='lo',swings='west');h.opening('laundry','y',365.5,454.5,726,743,hinge='lo',swings='west');h.opening('powder','y',549,637,726,743,hinge='lo',swings='west')
    h.opening('bath','x',129.5,217,330,352.5,hinge='lo',swings='south');h.opening('toilet room','y',402,491,300,310,hinge='hi',swings='west')
    h.opening('bath 2','x',885.5,974,757.5,773.5,hinge='lo',swings='north');h.opening('bedroom 2','y',785.5,873,861,877.5,hinge='hi',swings='east');h.opening('bedroom 2 closet','x',1019.5,1108.5,956,971.5,hinge='lo',swings='north')
    h.room('Bedroom','bed',[0,393,0,330],[393,726,220.5,330]);h.room('Bedroom 2','bed',[877.5,994.5,773.5,973],[842,W,973,HH],[813.5,842,1316.5,HH]);h.room('Living and kitchen','living',[0,651,723,789.5],[0,825,789.5,1301],[0,797.5,1301,HH],[825,861,789.5,958.5])
    h.room('Entry hall','hall',[743,910,88,253.5],[743,941,253.5,527.5],[743,861,527.5,789.5]);h.den('Den',[941,W,253.5,527.5]);h.room('Coat closet','closet',[743,910,0,74],[910,929,0,45.5],shallow=True)
    h.room('Closet','closet',[411,622.5,0,205],[622.5,726,72.5,205]);h.room('Laundry','closet',[484.5,726,357,523]);h.room('Bedroom 2 closet','closet',[1012,W,773.5,956])
    h.room('Bath','bath',[0,300,352.5,704.5]);h.room('Shower','shower',[300,460.5,523,704.5]);h.room('Toilet room','bath',[310,460.5,352.5,504.5]);h.room('Powder','bath',[484.5,726,539,646.5],[484.5,651,646.5,704.5])
    h.room('Bath 2','bath',[877.5,1090.5,548,757.5],[1090.5,1138.5,548,586]);h.room('Bath 2 shower','shower',[1090.5,W,612,757.5])
    h.light('kitchen',[0,651,723,1040])
    h.line_kitchen(F('north',6.5,723),[('l',13.5,57),('D',57,115),('W',115,176.5),('S',176.5,264.5),('D',264.5,334),('D',334,405),('O',405,484.5),('G',484.5,587),('P',587,644.5,591.5)],[('o',13.5,46),('p',46,135.7),('p',135.7,225.5),('p',225.5,315.2),('p',315.2,405)],plates=(90,315));h.sillend(F('north',6.5,723).at(13.5,0,0,True))
    h.isle(F('south',442,1005),303.5,111.5,[(6,87,'M'),(87,178,'T'),(178,241.5,'D')],hood=132.5,hi='wine',wine=62)
    h.vanity(F('south',254.8,704.5),221,[61,160]);h.toilet(F('east',460.5,398),0);h.shower([304,460.5,523,704.5],'east','south');h.tub(75,463,90,148);h.filler(75,383,0);h.part('BathSmall','towelbar',F('north',41,352.5),[4,66,118]);h.part('BathSmall','roundhook',F('south',280,704.5),[0,150]);h.part('BathSmall','towelring',F('south',400,504.5),[0,75])
    h.vanity(F('south',641,704.5),76,[38],n='PowderVanity',band='bars');h.toilet(F('south',527,704.5),0);h.part('BathSmall','towelring',F('west',484.5,600),[0,140])
    h.vanity(F('north',886,548),117,[58],n='Bath2Vanity',band='bars');h.toilet(F('north',1048,548),0);h.shower([1096,W,612,757.5],'east','north');h.part('BathSmall','towelbar',F('south',1079,757.5),[4,66,118])
    h.closet('closetwall',F('west',411,205),[205],a=76,b=129,Z=SHELF);h.closet('hangbay',F('north',447,0),[175]);h.closet('hangbay',F('east',726,72.5),[132])
    h.closet('hangbay',F('north',1012,773.5),[138]);h.closet('hangbay',F('east',W,773.5),[182]);h.pairwash(F('south',632,523));h.closet('rodshelf',F('south',726,523),[241]);h.closet('rodshelf',F('north',743,0),[186])
    h.util(F('west',743,63),58);h.util(F('west',742,732),58)
    h.thermostat('west',743,500);h.grille('south',400,330,240,259);h.grille('north',1060,971.5,240,259);h.grille('east',825,1100,270,289);h.grille('north',1040,253.5,270,289)
    h.grid(305,[0,825,1030,HH],3,2,130,90);h.cans(305,(70,845),(230,845),(390,845),(560,845),(760,850),(830,170),(830,330),(830,480),(800,620),(800,740),(1060,330),(1060,460));h.cans(274,(130,170),(290,170),(560,275),(935,870),(930,1120),(1090,1120))
    h.cans(257,(500,120),(590,150),(690,160),(600,400),(560,590),(150,440),(170,600),(385,430),(380,615),(940,660),(1050,660),(1140,690),(1100,870),(830,38))
    h.view('bath',255,560,30,690);h.view('bath2',250,690,40,360);h.view('toilet_room',200,560,440,430);h.view('bath_2',890,745,1150,560);h.view('powder',710,560,500,690);h.view('laundry',710,370,540,510);h.view('kitchen',620,1230,100,760);h.view('kitchen2',30,1130,640,740);h.view('corner',780,860,40,1300);h.view('den',760,300,1150,500);h.view('bedroom_2',900,985,1100,1300)
    return h
def h5604():
    W,HH=1523,1340;h=Home('5604-5704',[W,HH],(0,-3840),'eighth',[side('union','west',0,-23,corner={'low':13}),side('5th','north',0,209,corner={'low':13},trim={'low':19.9})],P56,None,'Own layout.',dict(cm_per_px=.892,x0=70,y0=68),IMGS%'premium_3_br___den_5604-5704_single1')
    h.walls([W,W+16,-11,1083],[1167.5,1189,-4,450.5],[1167.5,1241.5,381,450.5],[-4,463,455,470],[551.5,937.5,455,470],[562,577,407.5,470],[758,773.5,407.5,470],[652,682.5,455,642.5],[652,937.5,627,642.5],[920.5,937.5,455,865],[415,652,604,618],[415,433.5,604,821.5],[487,506.5,604,873.5],[462,506.5,800,873.5],[-4,506.5,800,821.5],[844.5,864.5,627,873.5],[745.5,864.5,828.5,873.5],[844.5,938.5,753,873.5],[462,938.5,854.5,873.5],
        [630,644,854.5,1023],[698.5,718,854.5,1023],[-4,948,1008,1023],[859,948,1008,1147],[859,1177.5,1122,1147],[859,878.5,1122,1168.5],[557.5,878.5,1153.5,1168.5],[557.5,573.5,1153.5,HH+16],[937.5,963.5,1122,HH+16],[-11,963.5,HH,HH+16],[1154,1177.5,1052.5,1147],[1154,W+16,1052.5,1083],
        [1073,1090,597.5,831.5],[1073,1196,597.5,620],[1179,1196,597.5,831.5],[1073,W+16,809,831.5],[1179,1379,597.5,613.5],[1355,1379,435.5,640.5],[1355,W+16,508.5,536],[1167.5,W+16,435.5,450.5])
    h.pillar([0,76,381,455],[0,76,1330,HH])
    h.opening('entry','x',988.5,1077.5,1122,1147,hinge='lo',swings='north',top=243.8,frame='entry');h.opening('bedroom','x',731.5,820.5,1008,1023,hinge='hi',swings='south');h.opening('closet','x',582.5,671.5,1153.5,1168.5,hinge='lo',swings='south');h.opening('bath','x',124,212.5,1008,1023,hinge='lo',swings='north')
    h.opening('coats','y',894.5,984,698.5,718,hinge='lo',swings='east');h.opening('linen','y',663.5,737,920.5,937.5,hinge='lo',swings='east');h.opening('storage','y',481,570,920.5,937.5,hinge='lo',swings='west');h.opening('laundry','y',640.5,790.5,1073,1090,swings='west',pair=True)
    h.opening('bedroom 2','x',463,551.5,455,470,hinge='hi',swings='south');h.opening('bedroom 2 closet','y',668,756.5,415,433.5,hinge='hi',swings='west');h.opening('bath 2','x',516.5,605,604,618,hinge='lo',swings='south')
    h.opening('bath 3','x',1204,1293.5,597.5,613.5,hinge='lo',swings='south');h.opening('bedroom 3','x',1249.5,1339,435.5,450.5,hinge='lo',swings='north');h.opening('bedroom 3 closet','x',1405,1493,435.5,450.5,hinge='hi',swings='north')
    h.room('Bedroom','bed',[0,557.5,1023,HH],[557.5,859,1023,1153.5]);h.room('Bedroom 2','bed',[0,415,470,800],[415,652,470,604]);h.room('Bedroom 3','bed',[1189,W,0,381],[1241.5,W,381,435.5]);h.room('Living and kitchen','living',[0,1167.5,0,407.5],[0,562,407.5,455],[577,758,407.5,455],[773.5,1167.5,407.5,455])
    h.room('Entry hall','hall',[937.5,1167.5,455,597.5],[1167.5,1355,450.5,597.5],[938.5,1073,597.5,831.5],[938.5,W,831.5,1008],[948,W,1008,1052.5],[948,1154,1052.5,1122],[718,938.5,873.5,1008],kelvin=3600.)
    h.room('Closet','closet',[573.5,937.5,1168.5,HH],[878.5,937.5,1147,1168.5]);h.room('Storage','closet',[682.5,920.5,470,627]);h.room('Bedroom 2 closet','closet',[433.5,487,618,800],shallow=True);h.room('Bedroom 3 closet','closet',[1379,W,450.5,508.5],shallow=True)
    h.room('Coat closet','closet',[644,698.5,873.5,1008],shallow=True);h.room('Linen closet','closet',[864.5,920.5,642.5,753],shallow=True);h.room('Laundry','closet',[1090,1179,620,809],shallow=True)
    h.room('Bath','bath',[0,462,821.5,1008],[462,520,873.5,1008]);h.room('Shower','shower',[520,630,873.5,1008]);h.room('Bath 2','bath',[506.5,652,618,854.5],[652,745.5,642.5,854.5],[745.5,755,642.5,828.5]);h.room('Bath 2 shower','shower',[755,844.5,642.5,828.5])
    h.room('Bath 3','bath',[1196,1355,613.5,809],[1355,1379,640.5,809],[1379,W,628,809]);h.room('Bath 3 shower','shower',[1379,W,536,628])
    h.light('kitchen',[860,1167.5,0,455])
    h.line_kitchen(F('east',1167.5,6.5),[('c',13.5,25),('W',25,86.5),('S',86.5,174.5),('D',174.5,258.5),('O',258.5,338),('G',338,440.5)],[('o',13.5,46),('p',46,152.2),('p',152.2,258.5)],plates=(60,215));h.sillend(F('east',1167.5,6.5).at(13.5,0,0,True))
    h.isle(F('west',876,361),247,112,[(6,88,'M'),(88,179,'T')],hood=133.5,hi='wine',wine=62);h.niche(F('south',758,455),181,47)
    h.vanity(F('north',126,821.5),245,[62,184]);h.toilet(F('north',418,821.5),0);h.shower([524,630,873.5,1008],'east','north');h.tub(71,915,90,148);h.filler(71,835,0);h.part('BathSmall','towelbar',F('south',502,1008),[4,66,118]);h.part('BathSmall','roundhook',F('north',90,821.5),[0,150])
    h.vanity(F('south',648,854.5),135,[67],n='Bath2Vanity',band='bars');h.toilet(F('south',700,854.5),0);h.shower([758,844.5,642.5,828.5],'east','south');h.part('BathSmall','towelbar',F('north',668,642.5),[4,66,118])
    h.vanity(F('south',1422,809),219,[82],n='Bath3Vanity',cols=[(0,38,'d'),(38,126,'p'),(126,173,'d'),(173,219,'d')],x1=164);h.toilet(F('south',1486,809),0);h.shower([1379,W,536,624],'north','east');h.part('BathSmall','towelbar',F('east',W,643),[4,66,118])
    h.closet('closetwall',F('south',937.5,HH),[364],a=155,b=208,Z=SHELF);h.closet('hangbay',F('east',937.5,1147),[157])
    h.closet('pantryshelves',F('west',682.5,627),[157]);h.closet('pantryshelves',F('south',920.5,627),[202.8]);h.closet('rodshelf',F('east',487,618),[182]);h.closet('rodshelf',F('south',W,508.5),[144]);h.closet('rodshelf',F('west',644,1008),[134.5]);h.closet('rodshelf',F('west',864.5,753),[110.5]);h.pairwash(F('east',1179,643))
    h.util(F('west',938.5,833),58);h.util(F('east',859,1042),58)
    h.thermostat('north',1140,831.5);h.grille('north',300,470,240,259);h.grille('north',400,1023,240,259);h.grille('south',250,455,270,289);h.grille('south',1370,435.5,240,259);h.grille('north',1300,831.5,270,289)
    h.grid(305,[0,860,0,455],4,2,110,115);h.cans(305,(935,60),(1045,60),(1045,190),(1045,320),(935,400),(1010,530),(1200,525),(1010,700),(1010,870),(1010,1030),(830,940),(1200,940),(1400,940));h.cans(274,(140,560),(300,560),(540,540),(220,700),(150,1120),(400,1120),(700,1085),(300,1260),(1300,130),(1430,130),(1360,320))
    h.cans(257,(110,920),(250,940),(420,930),(577,940),(560,700),(690,730),(800,730),(1270,700),(1440,700),(1450,585),(680,1250),(830,1250),(800,550),(1130,715),(672,940),(892,700),(1450,480))
    h.view('bath',500,990,60,840);h.view('bath2',330,985,20,860);h.view('bath_2',525,640,780,830);h.view('bath_3',1215,630,1480,790);h.view('laundry',960,715,1150,715);h.view('kitchen',650,400,1140,120);h.view('kitchen2',1090,440,900,60);h.view('corner',820,390,40,40);h.view('niche',820,120,660,450);h.view('storage',1010,520,700,590);h.view('bedroom_2',395,490,40,780)
    return h
def h5606():
    W,HH=1144,1340;h=Home('5606-5706',[W,HH],(2691,-3840),'eighth',[side('university','east',W,207,corner={'low':13}),side('5th','north',0,-7,corner={'high':13},trim={'high':19.9})],P56,None,'Own layout.',dict(cm_per_px=.9005,x0=52,y0=84),IMGS%'premium_2_bedroom_5606-5706_single1')
    h.walls([-20,0,-11,756.5],[-20,233,734,756.5],[206,233,734,926.5],[192.5,219,890.5,HH+16],[192.5,W+11,HH,HH+16],[339.5,361,-4,670],[-4,361,367.5,382.5],[-20,20,636.5,756.5],[166.5,191,367.5,756.5],[166.5,432,643,670],[283,297,643,743],[166.5,297,643,756.5],[283,432,727.5,743],[415,432,643,743],
        [564.5,W+4,771.5,792.5],[564.5,581.5,771.5,1017.5],[564.5,693.5,771.5,817.5],[490,581.5,900.5,1017.5],[490,W+4,998.5,1017.5],[490,506,998.5,1156],[490,744,1141,1156],[727.5,744,1141,HH+16],[490,504.5,1141,HH+16],[192.5,504.5,1167,1188.5],[335,351,905,1188.5],[192.5,351,905,926.5])
    h.pillar([1075,W,378,442],[1125.5,W,405,476.5],[1075,W,1320,HH])
    h.opening('entry','y',802.5,890.5,206,233,hinge='hi',swings='east',top=243.8,frame='entry');h.opening('coats','x',318,406,727.5,743,hinge='hi',swings='south');h.opening('powder','y',994,1082.5,335,351,hinge='lo',swings='west');h.opening('laundry','x',391,479,1167,1188.5,hinge='hi',swings='south')
    h.opening('bedroom','y',1030,1118.5,490,506,hinge='lo',swings='east');h.opening('closet','x',626.5,715,1141,1156,hinge='hi',swings='south');h.opening('bath','x',808.5,897,998.5,1017.5,hinge='lo',swings='north')
    h.opening('bedroom 2','y',32.5,120.5,339.5,361,hinge='lo',swings='west');h.opening('bath 2','x',69.5,157.5,367.5,382.5,hinge='hi',swings='south');h.opening('bedroom 2 closet','x',241.5,330.5,367.5,382.5,hinge='hi',swings='south')
    h.room('Bedroom','bed',[506,W,1017.5,1141],[744,W,1141,HH]);h.room('Bedroom 2','bed',[0,339.5,0,367.5]);h.room('Living and kitchen','living',[361,W,0,643],[432,W,643,771.5])
    h.room('Entry hall','hall',[233,297,756.5,905],[297,432,743,905],[432,564.5,771.5,900.5],[432,490,900.5,905],[351,490,905,1167]);h.room('Closet','closet',[504.5,727.5,1156,HH]);h.room('Bedroom 2 closet','closet',[191,339.5,382.5,643]);h.room('Coat closet','closet',[297,415,670,727.5],shallow=True);h.room('Laundry','closet',[219,490,1188.5,HH])
    h.room('Bath','bath',[693.5,W,792.5,998.5],[686,693.5,817.5,998.5]);h.room('Shower','shower',[581.5,686,817.5,998.5]);h.room('Bath 2','bath',[0,166.5,382.5,636.5]);h.room('Bath 2 shower','shower',[20,166.5,636.5,734]);h.room('Powder','bath',[219,335,926.5,1167])
    h.light('kitchen',[361,660,130,643])
    h.line_kitchen(F('west',361,643),[('P',0,45,40.5),('G',45,147.5),('D',147.5,187),('W',187,248.5),('S',248.5,336.5),('D',336.5,423),('O',423,502.5)],[('p',147.5,239.3),('p',239.3,331.2),('p',331.2,423)],plates=(168,380))
    h.isle(F('east',642,237),248,112,[(70.5,162,'T'),(162,242,'M')],hood=116.3,lo='wine',wine=62)
    h.vanity(F('north',797,792.5),221,[61,160]);h.toilet(F('north',735,792.5),0);h.shower([581.5,683,817.5,998.5],'west','north');h.tub(1079,884,90,148);h.filler(1079,803,0);h.part('BathSmall','towelbar',F('south',774,998.5),[4,66,118]);h.part('BathSmall','roundhook',F('north',1034,792.5),[0,150])
    h.vanity(F('west',0,500),108,[54],n='Bath2Vanity',band='bars');h.toilet(F('west',0,541),0);h.shower([20,166.5,640,734],'south','west');h.part('BathSmall','towelbar',F('east',166.5,559),[4,66,118])
    h.vanity(F('north',224,926.5),106,[53],n='PowderVanity',band='bars');h.toilet(F('south',262,1167),0);h.part('BathSmall','towelring',F('west',219,1010),[0,140])
    h.closet('closetwall',F('south',727.5,HH),[223],a=85,b=138,Z=SHELF);h.closet('hangbay',F('west',504.5,1304),[148]);h.closet('closetwall',F('west',191,643),[260],a=103,b=156,Z=SHELF)
    h.pairwash(F('west',219,1337));h.closet('rodshelf',F('west',219,HH),[151]);h.closet('rodshelf',F('north',297,670),[118])
    h.util(F('east',490,926),58)
    h.thermostat('south',371,1167);h.grille('north',900,1017.5,240,259);h.grille('south',120,367.5,240,259);h.grille('south',800,771.5,270,289);h.grille('west',351,1120,270,289)
    h.grid(305,[660,W,0,771.5],3,3,100,125);h.cans(305,(450,60),(560,60),(475,200),(475,350),(475,500),(560,600),(330,830),(480,830),(420,980),(420,1110));h.cans(274,(110,120),(240,120),(170,280),(640,1080),(860,1130),(1010,1130),(860,1260),(1010,1260))
    h.cans(257,(740,900),(880,900),(1010,900),(632,910),(80,470),(80,590),(95,690),(265,480),(265,590),(277,1010),(277,1110),(350,1265),(610,1250),(356,697))
    h.view('bath',930,985,1115,810);h.view('bath2',1010,980,600,850);h.view('bath_2',140,400,40,690);h.view('powder',328,985,228,935);h.view('laundry',440,1205,240,1320);h.view('kitchen',860,620,390,260);h.view('kitchen2',470,60,420,640);h.view('corner',560,740,1110,40);h.view('living',1100,60,480,720);h.view('bedroom_2',320,350,60,30)
    return h
def h5608():
    W,HH=1513,1331;h=Home('5608',[W,HH],(2322,-HH),'eighth',[side('university','east',W,-16,corner={'high':13}),side('4th','south',HH,197,corner={'high':13},trim={'high':19.9})],[56],None,'Own layout.',dict(cm_per_px=.9,x0=61,y0=55),IMGS%'premium_3_br___den_5608-5708_single1')
    h.walls([564.5,W+11,-24,0],[564.5,591.5,-24,248.5],[557,686,236.5,327.5],[668.5,686,167.5,327.5],[668.5,968.5,167.5,182.5],[949.5,968.5,-24,182.5],[557,W+4,312.5,327.5],[353,591.5,211.5,236.5],[353,370,211.5,315],[-17,370,300,315],[-17,2,300,HH+16],[803.5,821.5,312.5,487],[877.5,903.5,312.5,487],[560,1054,476,487],[1017,1054,476,542.5],[1017,W+4,522,542.5],[632.5,658,476,728],[632.5,758.5,476,526.5],[560,1034,476,497.5],
        [560,576,476,882],[560,893,707.5,728],[877.5,1118.5,728,743.5],[1017,1047.5,522,743.5],[1103.5,1118.5,522,743.5],[877.5,894.5,707.5,882],[560,W+4,867.5,882],[-17,410.5,569,590.5],[292.5,311.5,569,778.5],[292.5,410.5,569,657],[393.5,410.5,569,778.5],[-17,14.5,763,778.5],[164.5,410.5,763,778.5],[-17,14.5,763,875],[164.5,183.5,763,947.5],[-17,183.5,861.5,875],[-17,357.5,932.5,947.5],[341,357.5,932.5,1066.5],[287,357.5,1051,1066.5],[287,304,1051,1262.5],[287,356.5,1246.5,HH-2.5],[341,356.5,1246.5,HH+11])
    h.evs={'Entry hall':1.3};h.pillar([1443.5,W,0,47],[1078,1142,1262.5,HH],[1045,1142,1315,HH])
    h.opening('entry','x',447.5,535.5,211.5,236.5,hinge='hi',swings='south',top=243.8,frame='entry');h.opening('bedroom','x',694,782,312.5,327.5,hinge='lo',swings='north');h.opening('closet','x',853,941.5,167.5,182.5,hinge='hi',swings='north');h.opening('bath','x',1298,1386,312.5,327.5,hinge='hi',swings='south')
    h.opening('coats','y',354.5,443,803.5,821.5,hinge='hi',swings='west');h.opening('hall closet','y',512,691,560,576,swings='west',pair=True);h.opening('storage','y',762.5,850.5,560,576,hinge='hi',swings='east');h.opening('laundry','y',670.5,749,393.5,410.5,hinge='hi',swings='east')
    h.opening('bedroom 2','x',1399.5,1487.5,867.5,882,hinge='hi',swings='north');h.opening('bedroom 2 closet','y',561.5,710,1103.5,1118.5,swings='east',pair=True);h.opening('bath 2','x',919,1007,728,743.5,hinge='hi',swings='north')
    h.opening('bedroom 3','x',245,333,932.5,947.5,hinge='hi',swings='south');h.opening('bedroom 3 closet','x',11.5,161,932.5,947.5,swings='south',pair=True);h.opening('bath 3','x',195.5,283.5,763,778.5,hinge='hi',swings='north')
    h.room('Bedroom','bed',[968.5,W,0,312.5],[686,968.5,182.5,312.5]);h.room('Bedroom 2','bed',[1118.5,W,542.5,743.5],[894.5,W,743.5,867.5]);h.room('Bedroom 3','bed',[2,287,947.5,HH],[287,341,947.5,1051]);h.room('Living and kitchen','living',[357.5,W,882,HH],[304,357.5,1066.5,1246.5])
    h.room('Entry hall','hall',[370,557,236.5,327.5],[353,803.5,327.5,476],[353,560,476,569],[410.5,560,569,778.5],[183.5,560,778.5,882],[183.5,357.5,882,932.5]);h.den('Den',[2,353,315,569])
    h.room('Closet','closet',[591.5,949.5,0,167.5],[591.5,668.5,167.5,236.5]);h.room('Storage','closet',[576,877.5,728,867.5]);h.room('Hall closet','closet',[576,632.5,497.5,707.5],shallow=True);h.room('Coat closet','closet',[821.5,877.5,327.5,476],shallow=True);h.room('Laundry','closet',[311.5,393.5,657,763],shallow=True)
    h.room('Bedroom 2 closet','closet',[1047.5,1103.5,542.5,728],shallow=True);h.room('Bedroom 3 closet','closet',[2,164.5,875,932.5],shallow=True)
    h.room('Bath','bath',[1009,1054,327.5,476],[1054,W,327.5,522]);h.room('Shower','shower',[903.5,1009,327.5,476]);h.room('Bath 2','bath',[758.5,894.5,497.5,707.5],[751,758.5,526.5,707.5],[894.5,1017,497.5,728]);h.room('Bath 2 shower','shower',[658,751,526.5,707.5]);h.room('Bath 3','bath',[2,292.5,590.5,763]);h.room('Bath 3 shower','shower',[14.5,164.5,763,861.5])
    h.light('kitchen',[560,1080,882,1180])
    h.line_kitchen(F('north',567,882),[('P',0,47.5,43),('G',47.5,150),('D',150,184.5),('W',184.5,246),('S',246,334),('D',334,380),('D',380,426),('O',426,505.5)],[('p',150,242),('p',242,334),('p',334,426)],plates=(166,390))
    h.isle(F('south',965,1162),249,112,[(70.5,163,'T'),(163,243,'M')],hood=117,lo='wine',wine=62);h.niche(F('west',304.1,1246.5),180,50)
    h.vanity(F('south',1390,522),244,[62,183]);h.toilet(F('south',1098,522),0);h.shower([903.5,1006,327.5,476],'west','south');h.tub(1448,430,90,148);h.filler(1448,511,180);h.part('BathSmall','towelbar',F('north',1025,327.5),[4,66,118]);h.part('BathSmall','roundhook',F('south',1410,522),[0,150])
    h.vanity(F('north',858,497.5),153,[76],n='Bath2Vanity',band='bars');h.toilet(F('north',801,497.5),0);h.shower([658,748,526.5,707.5],'west','north');h.part('BathSmall','towelbar',F('south',835,707.5),[4,66,118])
    h.vanity(F('north',90,590.5),199,[76],n='Bath3Vanity',cols=[(0,32,'d'),(32,120,'p'),(120,160,'d'),(160,199,'d')],x1=138);h.toilet(F('north',44,590.5),0);h.shower([14.5,164.5,767,861.5],'south','east');h.part('BathSmall','towelbar',F('west',2,752),[4,66,118])
    h.closet('closetwall',F('north',591.5,0),[358],a=152,b=205,Z=SHELF);h.closet('hangbay',F('west',591.5,208),[170]);h.closet('pantryshelves',F('north',576,728),[266.3]);h.closet('pantryshelves',F('east',877.5,728),[139.5])
    h.closet('rodshelf',F('east',632.5,497.5),[210]);h.closet('rodshelf',F('east',877.5,327.5),[148.5]);h.closet('rodshelf',F('west',1047.5,728),[185.5]);h.closet('rodshelf',F('north',2,875),[162.5]);h.stack(F('west',311.5,744))
    h.util(F('west',410.5,643),58)
    h.thermostat('west',410.5,658);h.grille('south',850,312.5,240,259);h.grille('north',1250,542.5,240,259);h.grille('north',230,947.5,240,259);h.grille('north',1250,882,270,289);h.grille('south',700,476,270,289)
    h.grid(305,[357.5,W,1060,HH],4,2,130,95);h.cans(305,(610,985),(760,985),(900,985),(1050,985),(1230,970),(1390,970),(430,960),(460,280),(460,400),(620,400),(740,400),(485,560),(485,720),(300,850),(460,850),(90,380),(250,380),(90,500),(250,500));h.cans(274,(1080,90),(1250,90),(1400,90),(1080,230),(1400,230),(800,245),(1000,805),(1200,805),(1200,640),(1390,640),(90,1010),(220,1010),(90,1200),(220,1200))
    h.cans(257,(956,400),(1100,420),(1250,400),(1390,420),(830,600),(950,620),(705,620),(80,680),(200,680),(90,815),(700,90),(860,90),(650,800),(790,800),(604,600),(850,400),(352,700),(1075,640),(85,900))
    h.view('bath',1080,350,1460,480);h.view('bath2',1300,500,1500,350);h.view('bath_2',990,715,700,560);h.view('bath_3',270,750,40,640);h.view('den',470,350,60,540);h.view('laundry',500,610,340,720);h.view('kitchen',520,1280,1000,900);h.view('kitchen2',1180,1240,620,900);h.view('corner',1130,1000,1490,1290);h.view('niche',760,1010,330,1170);h.view('storage',500,815,870,770);h.view('bedroom_2',920,850,1490,600);h.view('bedroom_3',320,965,40,1300)
    return h
# ------------------------------------------------------------------ floors 41 to 52, batch 2: 4703 is L10 mirrored, 4107 nearly the same as U06, 4905 the same as U05 with other rooms on the east side
def h4703():                                                 # video of 5203
    Y=704;h=Home('4703-5203',[930,Y],(0,-1786),'upper',[side('union','west',0,126)],UP,None,'The layout of L10, mirrored.',dict(cm_per_px=.4905,x0=96,y0=66),SITE%'1_bedroom_4703-5203')
    h.walls([-14,943,-9.5,0],[-3,652.5,0,4],[930,943,-9.5,291.8],[403,420,4,76.5],[404,420,164.3,342.5],[404,425.8,164.5,181.5],[503.8,529.5,164.5,181.5],[508.5,529.5,181.5,232.5],[508.5,652.5,232.5,247.5],[508.5,524,232.5,344],[637,652.5,0,76.5],[637,652.5,164.3,320],[404,524,265.5,276],[404,416,276,344],
        [404,524,344,357.5],[392.5,404,342.5,357.5],[524,536.1,305,320],[623.9,652.5,305,320],[637,667.1,266.5,281.5],[754.9,943,269,281.5],[764.5,783.5,155.5,281.5],[-3,304.6,342.5,357.5],[902,943,430.5,443.5],[902,916.5,430.5,Y],[930,943,379.2,711.5],[587.5,943,697.5,711.5],[-14,943,Y,711.5])
    h.pillar([0,30,323,357.5],[0,83,357.5,420])
    h.opening('entry','y',291.8,379.2,930,943,hinge='lo',swings='west',top=243.8,frame='entry');h.opening('closet','y',76.5,164.3,403,420,slides='south',face='west');h.opening('bedroom','x',304.6,392.5,342.5,357.5,hinge='hi',swings='north')
    h.opening('laundry','x',425.8,503.8,164.5,181.5,hinge='hi',swings='north');h.opening('walk','y',76.5,164.3,637,652.5,hinge='hi',swings='west');h.opening('coats','x',536.1,623.9,305,320,hinge='lo',swings='south');h.opening('bath','x',667.1,754.9,266.5,281.5,hinge='hi',swings='north')
    h.room('Bedroom','bed',[0,403,4,342.5]);h.room('Living and kitchen','living',[0,587.5,357.5,Y],[587.5,652.5,357.5,697.5],[652.5,902,430.5,697.5],ev=8.);h.room('Entry hall','hall',[652.5,930,281.5,430.5],[524,652.5,320,357.5]);h.room('Closet','closet',[420,637,4,164.5],[529.5,637,164.5,232.5]);h.room('Laundry','closet',[420,508.5,181.5,265.5],shallow=True)
    h.room('Coat closet','closet',[524,637,247.5,305],shallow=True);h.room('Bath','bath',[652.5,930,0,155.5],[652.5,764.5,155.5,266.5]);h.room('Shower','shower',[783.5,930,155.5,269])
    h.light('kitchen',[560,902,357.5,697.5]);h.corner_kitchen(F('south',596,697.5,True),SK=131.5,P=236,E=261);h.island(F('north',734.5,439,True),142.5,80.5)
    h.vanity(F('north',842.5,0,True),182,[68.8],cols=[(0,27,'d'),(27,110.6,'p'),(110.6,136,'d'),(136,182,'d')],x1=133,tall=256.9);h.toilet(F('north',887,0),0);h.shower([783.5,930,159.5,269],'south','west');h.part('BathSmall','towelbar',F('east',930,76),[4,66,118]);h.part('BathSmall','roundhook',F('south',774,155.5),[0,150]);h.part('BathSmall','towelring',F('west',652.5,40),[0,150])
    h.stack(F('south',499,265.5));h.closet('closetwall',F('north',637,4,True),[217],a=88,b=146,Z=SHELF);h.closet('hangbay',F('south',637,232.5),[107]);h.closet('rodshelf',F('north',524.1,247.5),[112.8]);h.util(F('east',404,282),57)
    h.thermostat('north',455,357.5);h.grille('north',180,357.5,284,302);h.grille('east',403,215,251,270)
    h.cans(305,(170,470),(170,620),(390,470),(390,620),(600,410),(690,580),(840,460),(840,600),(600,600),(720,340),(870,340));h.cans(274,(140,172),(290,172));h.cans(257,(475,90),(590,120),(585,205),(710,110),(750,90),(870,110),(857,215),(708,225),(464,225))
    h.view('bath',900,140,670,20);h.view('bath2',672,30,860,250);h.view('kitchen',480,400,860,690);return h
def h4107():
    h=Home('4107-4607',[707,1026],(1268,-3840),'lower',[side('5th','north',0,129)],LOW,None,'The layout of U06, with another west side.',dict(cm_per_px=.685,x0=35.8,y0=95),SITE%'1_bedroom_4107-4607')
    h.walls([-14,9,-28,389],[-14,55,377.5,389],[43,55,377.5,746],[-14,55,729.5,746],[-14,0,729.5,938.5],[-14,736,1026,1046.5],[316,736,1020,1046.5],[707,736,-28,1046.5],[351,365.5,-28,22],[351,392.5,7,22],[376,392.5,7,301.5],[376,392.5,390.5,426],[360,538,411,426],[626,736,411,426],[424,447.5,411,1040],[424,534.5,688.5,703.5],[623,736,688.5,703.5],
        [424,558.5,851,870],[144,447.5,730,751.5],[144,161,730,824.5],[314.5,339,730,831],[144,190.5,809.5,824.5],[279,339,809.5,824.5],[314.5,338,919.5,1040],[138,229,929,1040],[216.5,232.5,929,942],[311,330,929,942])
    h.opening('entry','y',938.5,1026,-14,0,hinge='hi',swings='east',top=243.8,frame='entry');h.opening('bedroom','y',301.5,390.5,376,392.5,hinge='hi',swings='east');h.opening('closet','x',538,626,411,426,slides='west',face='north');h.opening('bath','x',534.5,623,688.5,703.5,hinge='lo',swings='south')
    h.opening('coats','x',190.5,279,809.5,824.5,hinge='hi',swings='south');h.opening('powder','y',831,919.5,314.5,339,hinge='hi',swings='west');h.opening('laundry','x',232.5,311,929,942,hinge='hi',swings='north')
    h.room('Living and kitchen','living',[9,351,0,22],[9,376,22,377.5],[55,376,377.5,411],[55,360,411,426],[55,424,426,730]);h.room('Bedroom','bed',[392.5,707,0,411],[365.5,392.5,0,7]);h.room('Entry hall','hall',[0,144,746,929],[55,144,730,746],[144,314.5,824.5,929],[0,138,929,1026]);h.room('Closet','closet',[447.5,707,426,688.5]);h.room('Coat closet','closet',[161,314.5,751.5,809.5],shallow=True)
    h.room('Laundry','closet',[229,314.5,942,1026],shallow=True);h.room('Powder','bath',[339,424,751.5,1020]);h.room('Bath','bath',[447.5,707,703.5,851],[558.5,707,851,1020]);h.room('Shower','shower',[447.5,558.5,870,1020])
    h.light('kitchen',[110,424,426,730]);h.corner_kitchen(F('east',424,426),CN=304,c=134.2,r=210.4,SK=131.6,P=235.6,E=274.6);h.island(F('west',167,566),142.4,80.6)
    h.vanity(F('east',707,718),214,[42,172]);h.toilet(F('east',707,984),0);h.shower([447.5,554.5,870,1020],'west','north');h.part('BathSmall','towelbar',F('south',636,1020),[4,66,118]);h.part('BathSmall','roundhook',F('west',558.5,860.5),[0,150]);h.vanity(F('north',338.1,751.5),85.8,[42.9],n='PowderVanity',band='bars');h.toilet(F('south',384,1020),0);h.part('BathSmall','towelring',F('west',339,800),[0,140])
    h.closet('closetwall2',F('east',707,426),[262.5,95,152]);h.closet('closetwall2',F('west',447.5,426,True),[262.5,95,152]);h.closet('rodshelf',F('north',161,751.5),[153.5]);h.stack(F('south',306.5,1026));h.util(F('south',212,929),58)
    h.thermostat('east',376,268);h.grille('east',376,212,280,300);h.grille('south',585,411,251,270)
    h.cans(305,(110,130),(270,130),(110,330),(270,330),(110,490),(290,490),(110,650),(290,650),(70,830),(70,975),(230,875));h.cans(274,(470,170),(620,170),(550,320));h.cans(257,(577,500),(577,620),(600,760),(630,900),(480,770),(500,945),(381,880),(272,985))
    h.view('kitchen',90,440,420,720);h.view('bath',470,735,700,960);h.view('bath2',640,1000,500,740);h.view('powder',400,1000,360,760);return h
def h4905():
    k=1.0127;K=lambda b:[round(v*k,1) for v in b];W,HH=K([1142,1136])      # the drawing is a little smaller than the row of windows
    h=Home('4905-5205',[W,HH],(0,-3840),'fourth',[side('union','west',0,-15,corner={'low':13}),side('5th','north',0,203,corner={'low':13},trim={'low':19.9})],[49,50,51,52],None,'The layout of U05, with other rooms on the east side.',dict(cm_per_px=.8,x0=78.5,y0=66),SITE%'2_bedroom_4905-5205')
    h.walls(*map(K,([783.5,808,-28,470],[785,817.5,454.5,470],[1142,1155,-28,881],[920.5,951,383,398],[1128.5,1155,383,398],[920.5,938,383,470],[905,1155,455,470],[1030,1048,455,481],[1030,1048,629,654],[788,815,639,654],[902,1155,639,653.5],[788,804,639,881],[788,1155,862.5,881],[1048,1155,799.5,881],[-14,655.5,580.5,602],[522.5,655.5,580.5,635],[636.5,655.5,580.5,803.5],
        [-14,285,782,803.5],[372.5,655.5,782,803.5],[586.5,604.5,782,816],[586.5,604.5,903,965.5],[375.5,413.5,951,965.5],[500.5,655.5,951,965.5],[375.5,403.5,951,1150],[639.5,657.5,951,1150],[639.5,664,1035,1050],[831.5,935,1035,1150],[917,935,862.5,934.5],[917,935,1021.5,1150],[-14,935,1136,1150])))
    h.pillar(K([9,74,373.5,436]))
    O=lambda n,run,a,c,w0,w1,**q:h.opening(n,run,*K([a,c,w0,w1]),**q)
    O('entry','y',934.5,1021.5,917,935,hinge='hi',swings='west',top=243.8,frame='entry');O('bedroom','y',816,903,586.5,604.5,hinge='lo',swings='west');O('bath','x',285,372.5,782,803.5,hinge='hi',swings='north');O('closet','x',413.5,500.5,951,965.5,hinge='lo',swings='south');O('coats','x',664,831.5,1035,1050,swings='north',pair=True)
    O('bedroom 2','x',817.5,905,455,470,hinge='lo',swings='north');O('bedroom 2 closet','x',951,1128.5,383,398,swings='north',pair=True);O('laundry','y',481,629,1030,1048,swings='west',pair=True);O('bath 2','x',815,902,639,654,hinge='lo',swings='south')
    R=lambda n,kind,*B,**q:h.room(n,kind,*map(K,B),**q)
    R('Living and kitchen','living',[0,783.5,0,580.5]);R('Entry hall','hall',[655.5,788,580.5,881],[783.5,1030,470,639],[604.5,788,803.5,881],[604.5,917,881,951],[657.5,917,951,1035]);R('Bedroom','bed',[0,586.5,803.5,951],[0,375.5,951,1136]);R('Bedroom 2','bed',[808,1142,0,383],[808,920.5,383,455])
    R('Closet','closet',[403.5,639.5,965.5,1136]);R('Coat closet','closet',[657.5,831.5,1050,1136],shallow=True);R('Bedroom 2 closet','closet',[938,1142,398,455],shallow=True);R('Laundry','closet',[1048,1142,470,639],shallow=True)
    R('Bath','bath',[0,522.5,602,782]);R('Shower','shower',[522.5,636.5,635,782]);R('Bath 2','bath',[804,1048,654,862.5]);R('Bath 2 shower','shower',[1048,1142,653.5,799.5])
    P=lambda w,x,y,mir=False:F(w,x*k,y*k,mir);h.light('kitchen',K([480,783.5,0,470]))
    h.line_kitchen(F('east',783.5*k,20),[('D',0,52),('S',52,133),('W',133,193.6),('R',193.6,269.8),('r',269.8,315),('F',315,407.8),('P',407.8,441,412.5)],[('o',0,40),('p',40,132),('r',132,193.6),('l',269.8,315)],plates=(20,165,295))
    h.part('Island','island6',P('west',517,327),[209,91,28,[(0,65,'r'),(65,130,'l'),(130,197,'bay')]]);h.box('Island',P('west',517,327),[0,209,0,91])
    h.vanity(P('north',156,602),218,[59.5,157]);h.toilet(P('north',427,602),0);h.shower(K([526.5,636.5,635,782]),'east','north');h.tub(76,690*k,90,150);h.filler(76,772*k,180);h.part('BathSmall','towelbar',P('south',512,782),[4,66,118]);h.part('BathSmall','towelring',P('north',140,602),[0,150])
    h.vanity(P('south',960,862.5),157,[54],n='Bath2Vanity',cols=[(0,106,'p'),(106,157,'d')],x1=106);h.toilet(P('south',990,862.5),0);h.shower(K([1052,1142,653.5,799.5]),'east','south');h.part('BathSmall','towelbar',P('north',942,653.5),[4,66,118])
    h.closet('closetwall',P('south',639.5,1136),[238.5],a=92,b=147,Z=SHELF);h.closet('hangbay',P('east',639.5,965.5),[136]);h.closet('rodshelf',P('south',831.5,1136),[176]);h.closet('rodshelf',P('south',1142,455),[206]);h.pairwash(P('east',1142,483));h.closet('rodshelf',P('east',1142,470),[171]);h.util(P('south',913,1035),57)
    h.thermostat('west',655.5*k,720*k);h.grille('south',250*k,580.5*k,270,289);h.grille('south',1040*k,383*k,240,259);h.grille('north',180*k,803.5*k,240,259)
    c=lambda z,*Q:h.cans(z,*[(x*k,y*k) for x,y in Q]);c(305,(170,130),(170,300),(170,470),(400,130),(400,470),(660,130),(660,300),(660,430),(560,520),(860,555),(980,555),(720,640),(720,800),(700,980),(860,980));c(274,(130,900),(330,900),(130,1050),(490,880),(900,120),(1050,120),(900,290),(1050,290));c(257,(110,690),(270,690),(440,700),(580,710),(520,1050),(880,760),(960,760),(1097,726))
    h.view('bath',500,760,60,630);h.view('bath2',60,630,580,740);h.view('bath_2',1030,680,820,860);h.view('kitchen',300,520,790,120);h.view('corner',620,480,40,40);h.view('entry',880,930,700,560);return h
# ------------------------------------------------------------------ batch 3: 4707, 4308 and 4108, one bedroom and a den behind the kitchen
def eight(name,drawing,px,at,level,shift,floors,b=False):
    """b: 4108, with another kitchen, bath and laundry, and the bedroom door beside the window. The passage to the den is 114 cm in the drawing and 88 here: the sliding door is the one of the other homes."""
    h=Home(name,[883,1114],at,level,[side('5th','north',0,shift)],floors,None,'Own layout, shared by 4707, 4308 and nearly by 4108.',px,SITE%drawing)
    h.walls([-9,0,-28,1055],[524,542.5,-28,21],[524,557.5,6.5,21],[541,557.5,21,34 if b else 278.5],[883,903,-28,392.5],[471,535,377,441],[506,535,441,575],[407.5,595,553.5,575.5],[580,595,553.5,765.5],[834.5,855.5,377,945],[541,855.5,930,945],[-9,286,1037,1055],[201,286,932,945.5],[271.5,286,908,1133],[201,216,945.5,954],[201,216,1027,1055],[201,286,945.5,1055],[-9,286,800.5 if b else 796,820],[271.5,542,1114,1133],[526.5,542,945,1010],[526.5,542,1098,1133])
    if b:h.walls([541,557.5,122.5,383],[407.5,722.5-88,377,391],[722.5,903,377,392.5],[407.5,426,377,425],[407.5,426,513.5,646],[407.5,426,734,765],[407.5,595,739,757.5],[580,645.5,634.5,650],[734,855.5,634.5,650],[580,595,634.5,765.5],[517,538.5,739,945],[517,642.5,757.5,774.5],[626,642.5,757.5,836],[407.5,426,914,945],[407.5,542,930,945],[595,596,634,650])
    else:h.walls([541,557.5,367,377],[471,671.5,377,390],[760,903,377,392.5],[407.5,424.5,553.5,646.5],[407.5,424.5,735,766.5],[407.5,595,743.5,758],[580,671.5,618,632.5],[760,855.5,618,632.5],[543.5,564,758,881.5],[543.5,675,765.5,779],[407.5,564,866.5,881.5],[407.5,424.5,854.5,955.5],[407.5,443.5,939,955.5],[517.5,564,939,955.5],[541,564,866.5,945])
    h.opening('entry','y',1010,1098,526.5,542,hinge='hi',swings='west',top=243.8,frame='entry');h.opening('den','y',820,908,271.5,286,slides='south',face='east')
    h.opening('bedroom','y',*((34,122.5) if b else (278.5,367)),541,557.5,hinge='lo' if b else 'hi',swings='east');h.opening('closet','x',*((634.5,722.5,377,391) if b else (671.5,760,377,390)),slides='east',face='north')
    if b:h.opening('bath','x',645.5,734,634.5,650,hinge='lo',swings='south');h.opening('powder','y',646,734,407.5,426,hinge='hi',swings='east');h.opening('laundry','y',765,914,407.5,426,swings='west',pair=True);h.opening('coats','y',425,513.5,407.5,426,hinge='lo',swings='west')
    else:h.opening('bath','x',671.5,760,618,632.5,hinge='lo',swings='south');h.opening('powder','y',646.5,735,407.5,424.5,hinge='hi',swings='east');h.opening('laundry','y',766.5,854.5,407.5,424.5,hinge='hi',swings='west');h.opening('coats','x',443.5,517.5,939,955.5,hinge='hi',swings='south')
    L=407.5;KY=800.5 if b else 796
    h.room('Living and kitchen','living',[0,524,0,21],[0,541,21,377],*([[0,407.5,377,KY]] if b else [[0,471,377,441],[0,506,441,553.5],[0,407.5,553.5,KY]]));h.room('Bedroom','bed',[557.5,883,0,377],[542.5,557.5,0,6.5])
    h.room('Entry hall','hall',[286,L,KY,1114],[L,526.5,945 if b else 955.5,1114]);h.den('Den',[0,271.5,820,932],[0,201,932,1037])
    h.room('Closet','closet',[535,834.5,392.5,553.5],[595,834.5,553.5,634.5 if b else 618]);h.room('Powder','bath',[426 if b else 424.5,580,575.5,739 if b else 743.5])
    if b:h.room('Coat closet','closet',[426,471,391,553.5],[471,506,441,553.5],shallow=True);h.room('Laundry','closet',[426,517,757.5,927.5],shallow=True);h.room('Bath','bath',[595,834.5,650,757.5],[642.5,834.5,757.5,930]);h.room('Shower','shower',[538.5,626,774.5,836],[538.5,642.5,836,930])
    else:h.room('Laundry','closet',[424.5,543.5,758,866.5],shallow=True);h.room('Coat closet','closet',[424.5,541,881.5,939],shallow=True);h.room('Bath','bath',[595,834.5,632.5,765.5],[675,834.5,765.5,930]);h.room('Shower','shower',[564,675,779,930])
    h.light('kitchen',[0,L,420,KY])
    if b:
        h.line_kitchen(F('south',298,KY),[('F',0,92.8),('P',92.8,150.8,146.3),('D',150.8,237.5)],[('p',150.8,262.1)],hi=True,plates=(190,))
        h.line_kitchen(F('west',0,KY),[('C',0,60.5),('D',60.5,90),('R',90,166.2),('D',166.2,246),('S',246,338),('W',338,398.5)],[('b',0,35.9),('p',35.9,90),('p',166.2,246),('p',246,338),('r',338,398.5)],plates=(75,206,368))
        h.part('Island','island6',F('east',264,631,True),[181.6,91,28,[(0,50,'r'),(50,128,'bay'),(128,169.7,'l')]]);h.box('Island',F('east',264,631,True),[0,181.6,0,91])
        h.vanity(F('east',834.5,657),175,[44,131]);h.toilet(F('east',834.5,880),0);h.shower([538.5,638,774.5,930],'west','south');h.F['Shower']['box'][1]=626;h.part('BathSmall','towelbar',F('south',736,930),[4,66,118])
        h.closet('rodshelf',F('east',506,441),[112]);h.pairwash(F('east',517,771));h.closet('rodshelf',F('east',517,757.5),[170])
    else:
        h.corner_kitchen(F('west',0,KY-300.5,True),CN=300.5,c=138,r=214.2,SK=132.6,P=239.5,E=277.5);h.island(F('east',261.3,632,True),142.5,80.5);h.niche(F('east',506,441.1),112.3,28)
        h.vanity(F('east',834.5,646),200,[44,156]);h.toilet(F('east',834.5,890),0);h.shower([564,671,779,930],'west','north');h.part('BathSmall','towelbar',F('south',766,930),[4,66,118]);h.part('BathSmall','roundhook',F('west',675,772),[0,150])
        h.stack(F('east',543.5,784));h.closet('rodshelf',F('north',424.5,881.5),[116.5])
    h.vanity(F('north',430,575.5),66,[33],n='PowderVanity',cols=[(0,66,'p')],band='bars');h.toilet(F('north',541,575.5),0);h.part('BathSmall','towelring',F('north',509,575.5),[0,140]);h.util(F('east',201,961),58)
    h.closet('closetwall',F('west',535,553.5),[161],a=50,b=103,Z=SHELF);h.closet('closetwall2',F('east',834.5,392.5),[240 if b else 225,84,141])
    h.thermostat('east',407.5,597);h.grille('east',541,190,284,302);h.grille('south',820 if b else 610,377,251,270)
    h.cans(305,(130,130),(390,130),(130,330),(390,330),(100,520),(330,470),(100,680),(330,680),(345,870),(345,1040),(465,1040),(90,880),(200,870),(90,985));h.cans(274,(650,120),(800,120),(720,285));h.cans(257,(640,470),(740,470),(720,570),(720,700),(745,860),(590 if b else 618,850),(500,660),*([(470,840)] if b else [(480,810),(480,905)]))
    h.view('kitchen',400,440,40,790);h.view('bath',620,665 if not b else 680,820,900);h.view('bath2',800,915,620,740);h.view('powder',560,725,440,600);h.view('den',25,1015,260,830);h.view('entry',480,1080,300,850)
    if not b:h.view('niche',330,400,500,520)
    return h
def h4707():return eight('4707-5207','1_bedroom___den_4707-5207',dict(cm_per_px=.782,x0=41,y0=77),(2020,-3840),'upper',104,UP)
def h4308():return eight('4308-4608','1_bedroom___den_4308-4608',dict(cm_per_px=.744,x0=50,y0=88),(2020,-3840),'fourth',102,[43,44,45,46])
def h4108():return eight('4108-4208','1_bedroom___den_4108-4208',dict(cm_per_px=.742,x0=33,y0=90),(1960,-3840),'seventh',164,[41,42],True)
# ------------------------------------------------------------------ batch 4: 4103, 4102, 4711 and 4111. Y turns the heights of the drawing, counted from the south glass, into ours
RECESS=(95,130,165,200)                                      # the four dark shelves between toilet and shower in the video of 4602
def h4103():                                                 # video of the 03 homes on 41 to 46
    H1=701;h=Home('4103-4203',[925,H1],(0,-1560),'fourth',[side('union','west',0,162)],[41,42],None,'Own layout.',dict(cm_per_px=.488,x0=142,y0=86.6),SITE%'1_bedroom_4103-4203');Y=lambda b:[b[0],b[1],b[2]-11.5,b[3]-11.5]
    h.walls(*map(Y,([-14,679,1.5,11.5],[643.5,657,1.5,281.5],[661,679,1.5,281.5],[643.5,945.5,263,281.5],[925,945.5,263,291.5],[925,945.5,379.5,722],[-14,280,354,369],[368.5,395.5,354,369],[380,395.5,354,543.5],[380,405,394.5,408],[554,651.5,394.5,408],[479.5,575.5,470.5,481.5],[479.5,492,470.5,519.5],[380,651.5,506.5,533.5],[560.5,575.5,394.5,533.5],[575.5,651.5,394.5,533.5],[635,651.5,394.5,543.5],
        [635,658,427.5,443],[746.5,945.5,427.5,443],[756.5,776,427.5,554.5],[380.5,395.5,631.5,722],[635,651.5,632,722],[-14,945.5,712.5,722])))
    h.pillar(*map(Y,([0,19.5,144.5,241],[0,72,177,241])))
    O=lambda n,run,a,c,w0,w1,**q:h.opening(n,run,*((a,c,w0-11.5,w1-11.5) if run=='x' else (a-11.5,c-11.5,w0,w1)),**q);R=lambda n,kind,*B,**q:h.room(n,kind,*map(Y,B),**q);G=lambda w,x,y,mir=False:F(w,x,y-11.5,mir)
    O('entry','y',291.5,379.5,925,945.5,hinge='lo',swings='west',top=243.8,frame='entry');O('bedroom','x',280,368.5,354,369,hinge='hi',swings='south');O('closet','y',543.5,631.5,380,395.5,slides='north',face='west');O('laundry','x',405,554,394.5,408,swings='north',pair=True);O('walk','y',543.5,632,635,651.5,hinge='lo',swings='west');O('bath','x',658,746.5,427.5,443,hinge='hi',swings='south')
    R('Bedroom','bed',[0,380,369,712.5]);R('Living and kitchen','living',[0,643.5,11.5,354]);R('Entry hall','hall',[643.5,925,281.5,394.5],[395.5,643.5,354,394.5],[651.5,925,394.5,427.5]);R('Closet','closet',[395.5,635,533.5,712.5]);R('Laundry','closet',[395.5,479.5,408,506.5],[479.5,560.5,408,470.5],shallow=True);R('Bath','bath',[651.5,756.5,443,554.5],[651.5,925,554.5,712.5]);R('Shower','shower',[776,925,443,554.5])
    h.light('kitchen',[300,643.5,0,270]);h.corner_kitchen(G('north',340.5,11.5),CN=303,c=136,r=212.2,SK=131.8,P=236.5,E=271);h.island(G('south',476.5,270),142.5,80.5)
    h.vanity(G('south',841.5,712.5),183,[69.5],cols=[(0,27,'d'),(27,112,'p'),(112,137,'d'),(137,183,'d')],x1=134,tall=256.9);h.toilet(G('south',882,712.5),0);h.shower(Y([776,925,443,550.5]),'north','west');h.part('BathSmall','towelbar',G('east',925,560),[4,66,118]);h.part('BathSmall','roundhook',G('north',766,554.5),[0,150]);h.part('BathSmall','towelring',G('west',651.5,672),[0,150])
    h.stack(G('south',474,506.5));h.closet('rodshelf',G('south',560.5,470.5),[81]);h.closet('closetwall2',G('south',635,712.5),[239,92,146]);h.util(G('north',577,533.5),57)
    h.thermostat('south',200,342.5);h.grille('north',200,357.5,251,270);h.grille('south',90,342.5,284,302)
    h.cans(305,*[(x,y-11.5) for x,y in((130,90),(130,290),(290,110),(290,290),(420,140),(560,110),(560,230),(520,330),(720,340),(850,340))]);h.cans(274,(120,440),(270,440),(190,610));h.cans(257,(460,600),(570,600),(437,428),(705,500),(730,610),(860,610),(850,487))
    h.view('bath',900,560,670,690);h.view('bath2',675,680,880,440);h.view('kitchen',330,310,640,20);h.view('laundry',470,340,490,460);return h
def h4102():                                                 # video of 4602
    H1,W=1103.5,1211;h=Home('4102-4602',[W,H1],(0,-H1),'fourth',[side('union','west',0,173,span=[285.5,H1],corner={'high':13}),side('4th','south',H1,-11,corner={'low':13},trim={'low':19.9})],LOW,None,'Own layout, the kitchen side is U05 mirrored.',dict(cm_per_px=.737,x0=98,y0=72),SITE%'2_bedroom_4102-4602');Y=lambda b:[b[0],b[1],b[2]+H1,b[3]+H1]
    h.walls(*map(Y,([944,1082,-1123,-1103.5],[1170.5,1236.5,-1123,-1103.5],[944,1070,-1123,-1014],[944,962,-1123,-818],[1052.5,1070,-1028,-1002.5],[1052.5,1070,-913,-873.5],[1219,1236.5,-1123,-771],[944,1099.5,-892.5,-873.5],[1085.5,1099.5,-892.5,-501],[951.5,965.5,-892.5,-779],[861,965.5,-847,-818],[1219,1309,-824.5,-801],[1285.5,1309,-824.5,-535],[1219,1236.5,-590.5,-535],[1219,1309,-552,-535],
        [-14,965.5,-840,-818],[398,417,-840,-745],[400,417,-656.5,-460],[565,583.5,-840,-743.5],[565,583.5,-654.5,-564.5],[861,886,-840,-501],[400,583.5,-592,-564.5],[583.5,713.5,-580,-564.5],[701,713.5,-633,-501],[579.5,604.5,-580,-501],[693.5,987,-518,-501],[1075.5,1099.5,-518,-501],[390,417,-476,-460],[-14,300.5,-475.5,-460],
        [822.5,1026,-399.5,-384],[1207,1236,-399.5,-384],[822.5,846,-399.5,20],[822.5,849,-326,-310.5],[998.5,1020,-326,-310.5],[1001.5,1020,-399.5,-310.5],[1219,1236,-552,-399.5],[1211,1236,-399.5,20])))
    h.pillar(*map(Y,([378,443,-100,-34],[1171,1211,-100,0],[1141,1211,-47,0])))
    O=lambda n,run,a,c,w0,w1,**q:h.opening(n,run,*((a,c,w0+H1,w1+H1) if run=='x' else (a+H1,c+H1,w0,w1)),**q);R=lambda n,kind,*B,**q:h.room(n,kind,*map(Y,B),**q);G=lambda w,x,y,mir=False:F(w,x,y+H1,mir)
    O('entry','x',1082,1170.5,-1123,-1103.5,hinge='lo',swings='south',top=243.8,frame='entry');O('laundry','y',-1002.5,-913,1052.5,1070,hinge='hi',swings='east');O('coats','y',-771,-590.5,1219,1236.5,swings='west',pair=True);O('bath 2','x',987,1075.5,-518,-501,hinge='hi',swings='north')
    O('closet','y',-745,-656.5,400,417,slides='south',face='west');O('bath','y',-743.5,-654.5,565,583.5,hinge='hi',swings='east');O('linen','x',604.5,693.5,-517,-501,hinge='lo',swings='south');O('bedroom','x',300.5,390,-475.5,-460,hinge='hi',swings='north');O('bedroom 2 closet','x',849,998.5,-326,-310.5,swings='south',pair=True);O('bedroom 2','x',1026,1207,-399.5,-384,swings='south',pair=True)
    R('Living and kitchen','living',[0,822.5,-460,0],[417,822.5,-501,-460],[417,579.5,-564.5,-501]);R('Entry hall','hall',[1070,1219,-1103.5,-1028],[1070,1219,-1028,-892.5],[1099.5,1219,-892.5,-552],[1099.5,1219,-552,-399.5],[822.5,1099.5,-501,-399.5],h=257);R('Bedroom','bed',[0,398,-818,-475.5]);R('Bedroom 2','bed',[846,1211,-310.5,0],[1020,1211,-384,-310.5])
    R('Closet','closet',[417,565,-818,-592]);R('Linen closet','closet',[604.5,701,-564.5,-518],shallow=True);R('Bedroom 2 closet','closet',[846,1001.5,-384,-326],shallow=True);R('Coat closet','closet',[1236.5,1285.5,-801,-552],shallow=True);R('Laundry','closet',[962,1052.5,-1014,-892.5],shallow=True)
    R('Bath','bath',[583.5,861,-818,-633],[583.5,701,-633,-580]);R('Shower','shower',[713.5,861,-633,-518]);R('Bath 2','bath',[886,1085.5,-779,-518],[886,951.5,-818,-779]);R('Bath 2 shower','shower',[965.5,1085.5,-873.5,-779])
    h.light('kitchen',Y([480,822.5,-420,0]))
    h.line_kitchen(G('east',822.5,-399.5),[('F',0,92.8),('l',92.8,121),('R',121,197.2),('S',197.2,284.2),('W',284.2,344.6),('r',344.6,379.5)],[('l',92.8,121),('l',197.2,247.5),('p',247.5,339.5),('o',339.5,379.5)],plates=(107,215,300))
    h.part('Island','island6',G('west',548,-145),[212,93,28,[(0,65,'r'),(65,130,'l'),(130,200,'bay')]]);h.box('Island',G('west',548,-145),[0,212,0,93]);h.niche(G('north',417.1,-564.4),162.3,43)
    h.vanity(G('north',590.5,-818),176,[35,139.5]);h.toilet(G('north',818,-818),0);h.shower(Y([713.5,861,-629,-518]),'south','east');h.part('BathSmall','towelbar',G('east',861,-714),[4,66,118]);h.part('BathSmall','roundhook',G('south',707,-633),[0,150])
    h.vanity(G('west',886,-524),108,[54],n='Bath2Vanity',band='bars');h.toilet(G('west',886,-682),0);h.shower(Y([965.5,1085.5,-873.5,-783]),'north','west');h.part('BathSmall','towelbar',G('east',1085.5,-764),[4,66,118]);h.part('Closet','shelves',G('north',886.1,-818),[0,65.3,RECESS,36,4,'S_U02_Cabinet2'])
    h.closet('closetwall',G('north',417,-818),[148],a=95,b=147,Z=SHELF);h.closet('hangbay',G('south',565,-592),[148]);h.closet('rodshelf',G('north',604.5,-564.5),[96.4]);h.closet('rodshelf',G('north',846,-384),[155.4]);h.closet('rodshelf',G('east',1285.5,-801),[249]);h.stack(G('west',962,-919));h.util(G('west',1070,-1034),57)
    h.thermostat('north',760,-501+H1);h.grille('north',150,-460+H1,284,302);h.grille('north',200,-818+H1,251,270);h.grille('south',930,-399.5+H1,234,252);h.kitlamps,h.livlamps=6,3      # as in the finished 02 unit
    c=lambda z,*Q:h.cans(z,*[(x,y+H1) for x,y in Q]);c(305,(150,-350),(150,-130),(360,-350),(360,-170),(500,-430),(500,-230),(500,-60),(700,-450),(720,-300),(720,-100),(950,-450),(1150,-450),(1160,-700),(1140,-950));c(274,(120,-720),(290,-720),(200,-570),(930,-230),(1100,-280),(1020,-90));c(257,(490,-705),(700,-720),(800,-700),(640,-620),(787,-573),(985,-560),(960,-700),(1025,-830),(1007,-955))
    v=lambda n,x,y,a,b:h.view(n,x,y+H1,a,b+H1);v('kitchen',470,-440,830,-120);v('corner',620,-420,40,-40);v('bath',840,-650,600,-810);v('bath2',610,-600,820,-560);v('bath_2',1060,-540,890,-800);v('entry',1150,-560,1150,-1100);v('niche',560,-330,500,-560);v('bedroom_2',1190,-370,860,-20);h.hole=[-60,940,-11.5,250];return h      # the empty corner north of the bedroom, where 4103 stands
def h4711():
    H1,W=1049.5,1525.5;h=Home('4711-5211',[W,H1],(2309.5,-H1),'upper',[side('university','east',W,10,span=[40.5,H1],corner={'high':13}),side('4th','south',H1,195,corner={'high':13},trim={'high':19.9})],UP,None,'Own layout.',dict(cm_per_px=.678,x0=56,y0=65),SITE%'2_bedroom___den_4711-5211');Y=lambda b:[b[0],b[1],b[2]+H1,b[3]+H1]
    h.walls(*map(Y,([-13.5,386.5,-1073.5,-1049.5],[474.5,586,-1073.5,-1049.5],[-13.5,2,-1073.5,20],[356.5,376.5,-1073.5,-879.5],[359.5,376.5,-879.5,-868.5],[569,586,-1073.5,-875.5],[569,1542,-1033.5,-1009],[686,708,-1033.5,-697.5],[928,946.5,-1033.5,-938.5],[1096.5,1114.5,-1033.5,-948.5],[243.5,376.5,-899,-879.5],[281.5,304.5,-899,-667],[1096.5,1112.5,-860.5,-760.5],[928,946.5,-850,-760.5],[855.5,868.5,-816.5,-697.5],[855.5,1112.5,-775.5,-760.5],[569,586,-786.5,-674],[569,868.5,-719.5,-697.5],
        [359.5,376.5,-698.5,-576.5],[569,666.5,-719.5,-574.5],[846,868.5,-719.5,-574.5],[-13.5,82,-682,-667],[171,376.5,-682,-667],[241.5,259.5,-682,-424],[241.5,376.5,-682,-586.5],[847.5,878.5,-655.5,-634],[967.5,1542,-655.5,-634],[569,676,-590,-574.5],[840.5,868.5,-590,-574.5],[-13.5,70,-439.5,-424],[158.5,259.5,-439.5,-424],[360,376.5,-487.5,-432.5],[360,377.5,-432.5,-45.5],[360,387,-432.5,-417],[475.5,727,-432.5,-417],[655,672.5,-432.5,-42],[655,727,-57.5,-42],[710.5,727,-57.5,20],[316.5,389,-45.5,20])))
    h.pillar(*map(Y,([291,360,-99,-33],[1084,1148,-99,-33])))
    O=lambda n,run,a,c,w0,w1,**q:h.opening(n,run,*((a,c,w0+H1,w1+H1) if run=='x' else (a+H1,c+H1,w0,w1)),**q);R=lambda n,kind,*B,**q:h.room(n,kind,*map(Y,B),**q);G=lambda w,x,y,mir=False:F(w,x,y+H1,mir)
    O('entry','x',386.5,474.5,-1073.5,-1049.5,hinge='lo',swings='south',top=243.8,frame='entry');O('coats','y',-868.5,-698.5,359.5,376.5,swings='east',pair=True);O('powder','y',-875.5,-786.5,569,586,hinge='hi',swings='east');O('laundry','x',676,840.5,-590,-574.5,swings='south',pair=True)
    O('bath','x',82,171,-682,-667,hinge='hi',swings='north');O('closet','x',70,158.5,-439.5,-424,slides='east',face='south');O('bedroom','y',-576.5,-487.5,360,376.5,hinge='lo',swings='west');O('den','x',387,475.5,-432.5,-417,hinge='lo',swings='south')
    O('bath 2','y',-938.5,-850,928,946.5,hinge='hi',swings='west');O('bedroom 2 closet','y',-948.5,-860.5,1096.5,1114.5,slides='south',face='east');O('bedroom 2','x',878.5,967.5,-655.5,-634,hinge='lo',swings='north')
    R('Living and kitchen','living',[868.5,W,-634,0],[672.5,868.5,-574.5,-432.5],[727,868.5,-432.5,0],[672.5,727,-417,-57.5]);R('Entry hall','hall',[376.5,569,-1049.5,-432.5],[569,672.5,-574.5,-432.5]);R('Bedroom','bed',[2,316.5,-424,0],[316.5,360,-424,-45.5],[259.5,360,-586.5,-424]);R('Den','bed',[377.5,655,-417,-45.5],[389,655,-45.5,0],[655,710.5,-42,0]);R('Bedroom 2','bed',[1114.5,W,-1009,-655.5],[868.5,1114.5,-760.5,-655.5])
    R('Closet','closet',[2,241.5,-667,-439.5]);R('Coat closet','closet',[304.5,359.5,-879.5,-682],shallow=True);R('Bedroom 2 closet','closet',[946.5,1096.5,-1009,-775.5]);R('Laundry','closet',[666.5,846,-697.5,-590],shallow=True)
    R('Bath','bath',[2,243.5,-1049.5,-879.5],[2,281.5,-879.5,-682]);R('Shower','shower',[243.5,356.5,-1049.5,-899]);R('Powder','bath',[586,686,-1009,-719.5]);R('Bath 2','bath',[708,928,-1009,-816.5],[868.5,928,-816.5,-775.5]);R('Bath 2 shower','shower',[708,855.5,-816.5,-719.5])
    h.light('kitchen',Y([1000,W,-634,-330]))
    h.line_kitchen(G('north',1046,-634),[('P',0,60,54),('F',60,152.8),('l',152.8,198),('R',198,274.2),('W',274.2,335),('S',335,425),('r',425,459.5)],[('l',152.8,198),('r',274.2,327.5),('p',327.5,419.5),('o',419.5,459.5)],plates=(175,300,435))
    h.part('Island','island6',G('south',1399,-362),[211,91.5,28,[(0,65,'r'),(65,130,'l'),(130,199,'bay')]]);h.box('Island',G('south',1399,-362),[0,211,0,91.5])
    h.vanity(G('west',2,-689),259,[69,192]);h.toilet(G('west',2,-1006),0);h.shower(Y([247.5,356.5,-1049.5,-899]),'east','north');h.tub(231,-790+H1,90,148);h.filler(231,-709+H1,180);h.part('BathSmall','towelbar',G('north',164,-1049.5),[4,66,118]);h.part('BathSmall','roundhook',G('north',262,-879.5),[0,150])
    h.vanity(G('south',684.5,-719.5),97,[49],n='PowderVanity',band='bars');h.toilet(G('north',641,-1009),0);h.part('BathSmall','towelring',G('east',686,-775),[0,140])
    h.vanity(G('north',805,-1009),117,[59],n='Bath2Vanity',band='bars');h.toilet(G('north',751,-1009),0);h.shower(Y([708,855.5,-812.5,-719.5]),'south','east');h.part('BathSmall','towelbar',G('west',708,-829),[4,66,118]);h.part('Closet','shelves',G('south',927.9,-775.5),[0,59.3,RECESS,36,4,'S_U02_Cabinet2'])
    h.closet('closetwall',G('west',2,-439.5),[227],a=84,b=138,Z=SHELF);h.closet('hangbay',G('east',241.5,-667),[227]);h.closet('closetwall',G('north',946.5,-1009),[150],a=97,b=149,Z=SHELF);h.closet('hangbay',G('south',1096.5,-775.5),[150])
    h.closet('rodshelf',G('west',304.5,-682),[197.5]);h.pairwash(G('north',685,-697.5));h.closet('rodshelf',G('north',666.5,-697.5),[179.5]);h.util(G('north',297,-586.5),57);h.util(G('east',569,-673),56)
    h.thermostat('south',620,-432.5+H1);h.grille('south',540,-432.5+H1,284,302);h.grille('south',1300,-655.5+H1,251,270);h.grille('north',600,-417+H1,251,270);h.grille('north',210,-424+H1,251,270)
    c=lambda z,*Q:h.cans(z,*[(x,y+H1) for x,y in Q]);c(305,(470,-960),(470,-780),(470,-600),(470,-490),(640,-505),(800,-505),(960,-560),(960,-380),(800,-300),(960,-180),(800,-110),(1150,-520),(1300,-520),(1440,-520),(1150,-250),(1300,-250),(1430,-250),(1300,-100));c(274,(130,-310),(270,-310),(190,-130),(520,-300),(520,-130),(1220,-900),(1400,-900),(1220,-740),(1400,-740),(980,-705))
    c(257,(120,-960),(110,-780),(302,-975),(120,-550),(332,-780),(636,-920),(636,-800),(815,-900),(780,-768),(1022,-890),(755,-640))
    v=lambda n,x,y,a,b:h.view(n,x,y+H1,a,b+H1);v('bath',200,-710,40,-1030);v('bath2',30,-1030,300,-760);v('bath_2',905,-835,730,-990);v('bath_22',730,-990,900,-790);v('powder',660,-900,610,-730);v('kitchen',930,-330,1500,-620);v('kitchen2',1480,-300,1040,-620);v('corner',900,-520,1500,-40);v('den',400,-60,640,-400);v('laundry',760,-450,760,-690);v('entry',470,-460,470,-1040);return h
def h4111():                                                 # video of 4111
    W=930;h=Home('4111-4411',[W,700],(2905,-1788),'fourth',[side('university','east',W,59)],[41,42,43,44],None,'Own layout.',dict(cm_per_px=.473,x0=45,y0=75),SITE%'1_bedroom_4111-4411')
    h.walls([-14,942.5,-28,0],[-14,0,-28,327],[-14,0,416,714],[-14,942.5,700,714],[531,548.5,-14,98.5],[531,548.5,187.5,362.5],[283,310.5,-14,212.5],[179,310.5,151.5,173],[268,310.5,151.5,212.5],[179,194,90,173],[268,472,197,212.5],[268,291,197,317],[456,472,197,362.5],[-14,103.5,228,243.5],[87.5,103.5,228,317],[-14,8,300.5,317],[81.5,169.5,301.5,317],[258,297,301.5,317],[447,472,301.5,317],[456,548.5,236,362.5],[456,557.5,347,362.5],[646,942.5,347,362.5])
    h.pillar([909.5,W,324.5,409.5],[856.5,922.5,362.5,422])
    h.opening('entry','y',327,416,-14,0,hinge='lo',swings='east',top=243.8,frame='entry');h.opening('coats','x',8,81.5,301.5,317,hinge='lo',swings='south');h.opening('bath','x',169.5,258,301.5,317,hinge='hi',swings='north');h.opening('laundry','x',297,447,301.5,317,swings='south',pair=True);h.opening('closet','y',98.5,187.5,531,548.5,hinge='hi',swings='west');h.opening('bedroom','x',557.5,646,347,362.5,hinge='lo',swings='north')
    h.room('Living and kitchen','living',[0,W,424,700],[456,W,362.5,424]);h.room('Entry hall','hall',[0,456,317,424]);h.room('Bedroom','bed',[548.5,W,0,347]);h.room('Closet','closet',[310.5,531,0,197],[472,531,197,236]);h.room('Laundry','closet',[291,456,212.5,301.5],shallow=True);h.room('Coat closet','closet',[0,87.5,243.5,300.5],shallow=True)
    h.room('Bath','bath',[0,179,0,228],[179,194,0,90],[103.5,268,173,301.5]);h.room('Shower','shower',[194,283,0,151.5])
    h.light('kitchen',[0,456,424,700])
    h.line_kitchen(F('south',399,700),[('W',0,60.5),('S',60.5,152.5),('D',152.5,232.5),('R',232.5,308.7),('D',308.7,338.5)],[('r',0,60.5),('p',60.5,152.5),('p',152.5,232.5),('p',308.7,363.1)],hi=True,plates=(30,190,325))
    h.line_kitchen(F('west',0,700),[('C',0,60.5),('D',60.5,142.3),('F',142.3,235.1)],[('b',0,35.9),('p',35.9,142.3)],plates=(100,))
    h.part('Island','island6',F('north',363,443,True),[182,91,28,[(0,50,'r'),(50,128,'bay'),(128,170.1,'l')]]);h.box('Island',F('north',363,443,True),[0,182,0,91])
    h.vanity(F('west',0,227),136,[92],cols=[(0,48,'d'),(48,136,'p')],band='bars');h.toilet(F('west',0,43),0);h.shower([190,283,0,151.5],'east','north');h.F['Shower']['box'][0]=194;h.part('BathSmall','towelbar',F('north',102,0),[4,66,118])
    h.closet('closetwall',F('west',310.5,197),[197],a=70,b=125,Z=SHELF);h.closet('hangbay',F('north',347,0),[183.5]);h.closet('rodshelf',F('north',0,243.5),[87]);h.pairwash(F('north',302,212.5));h.closet('rodshelf',F('north',291,212.5),[165]);h.util(F('west',548.5,337),57)
    h.thermostat('north',490,362.5);h.grille('north',760,362.5,284,302);h.grille('south',780,347,251,270)
    h.cans(305,(70,370),(250,370),(400,380),(560,430),(560,600),(740,470),(740,620),(120,500),(260,590),(420,600));h.cans(274,(650,120),(800,120),(730,260));h.cans(257,(430,100),(370,150),(100,60),(100,180),(200,240),(238,75),(373,262))
    h.view('kitchen',560,440,60,690);h.view('kitchen2',440,390,150,700);h.view('bath',165,280,30,30);h.view('bath2',30,30,280,120);h.view('laundry',370,430,370,220);return h
if __name__=='__main__':
    names=sys.argv[1:] or [k[1:] for k in globals() if k[0]=='h' and k[1:].isdigit()]
    for n in names:
        h=globals()['h'+n if n[0]!='T' else n]();b=h.write();print(n,'fine' if not b else '\n   '.join(['']+b),'| border',h.D['border'],'spot',h.D['spot'],'windows',h.Q.sets(),'missing doors',{k:list(v) for k,v in h.Q.missing().items()})
