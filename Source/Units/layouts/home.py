"""Turns a short recipe (recipes.py) into a plan file <home>.json for build.py, place.py and visit.py. Plain Python.
In a recipe: cm, x to the east, y to the south, boxes [x0, x1, y0, y1], as read from the website's drawing. A home can be written down once and mirrored: flip='x' (east and west change places), 'y', or 'xy' (turned half round, not mirrored).
Worked out here, not in the recipe: baseboards, tiled floors, thresholds, switches, outlets, test pictures, the walking test."""
import json,math,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import plan
FD=69.;F1=64.5                                               # depth of the fridge with its cabinet, and of the counters
MODEL=dict(Range=('B/SM_B_Range3',244.75,-596.4),Hood=('B/SM_B_Hood3',244.75,-596.4),Faucet=('B/SM_B_Faucet2',109.,-596.4),Toilet=('B/SM_B_Bath1_Toilet3',967.3,-966.7))      # the shared models carry their old place in the apartment; this is the middle of their back
DIRS=dict(west=180,east=0,north=-90,south=90);OPP=dict(west='east',east='west',north='south',south='north')
def rot(a,x,y):c,s=round(math.cos(math.radians(a)),9),round(math.sin(math.radians(a)),9);return x*c-y*s,x*s+y*c
def norm(a):a=(a+180)%360-180;return 180 if a==-180 else round(a,3)
def R1(v):return round(float(v),2)
class Frame:                                                 # a place on a wall: x to the right along the wall, y into the room. mir = the same thing mirrored
    def __init__(s,x,y,yaw,mir=False):s.x,s.y,s.yaw,s.mir=float(x),float(y),yaw,mir
    def at(s,x,y,yaw=0,mir=False):
        m=-1 if s.mir else 1;a,b=rot(s.yaw,m*x,y);return Frame(s.x+a,s.y+b,norm(s.yaw+m*yaw),s.mir!=mir)
WALL=dict(north=0,east=90,south=180,west=-90)               # the turn of something that stands against that wall
class Home:
    def __init__(s,name,size,at,level,sides,floors,flip=None,about='',px=None,drawing='',ledge=20):
        s.name,s.size,s.flip,s.level,s.at0,s.floors,s.ledge=name,size,flip,level,at,floors,ledge;s.W={};s.O={};s.R={};s.F={};s.P={};s.S={};s.placed=dict(models={},slide={},cans=[],undercab=[],mirror=[],shade=[]);s.rows=[];s.column=None;s.grilles=[];s.caps=[[],[]];s.sides=sides;s.n=0;s.V={};s.lights=[];s.hung=[];s.utils=[];s.trouble=[]
        s.meta=dict(about=['Made by recipes.py. Change the recipe, not this file.',about],drawing=drawing,drawing_px=px)
    # ------------------------------------------------------------ mirroring
    def gx(s,x):return s.size[0]-x if 'x' in (s.flip or '') else x      # flip 'xy' turns the home half round
    def gy(s,y):return s.size[1]-y if 'y' in (s.flip or '') else y
    def gb(s,b):x=sorted((s.gx(b[0]),s.gx(b[1])));y=sorted((s.gy(b[2]),s.gy(b[3])));return [R1(v) for v in(*x,*y)]
    def gd(s,d):return OPP[d] if ('x' in (s.flip or '') and d in('west','east')) or ('y' in (s.flip or '') and d in('north','south')) else d
    def g(s,f):                                              # a frame in the finished home
        if not s.flip:return f
        if s.flip=='xy':return Frame(s.gx(f.x),s.gy(f.y),norm(f.yaw+180),f.mir)
        return Frame(s.gx(f.x),s.gy(f.y),norm(-f.yaw if s.flip=='x' else 180-f.yaw),not f.mir)
    # ------------------------------------------------------------ walls, openings, rooms
    def walls(s,*B):
        for b in B:s.n+=1;s.W['w%d'%s.n]=dict(box=s.gb(b))
    def opening(s,n,run,a,c,w0,w1,hinge=None,swings=None,top=233.7,frame=None,pair=False,slides=None,face=None,grow=True):
        """run: 'x' or 'y', the way the wall runs. a..c along it, w0..w1 its thickness. hinge: 'lo' or 'hi'. slides + face: a barn door that opens towards `slides` on the side `face` of the wall."""
        if grow and 85<c-a<93:m=(a+c)/2;a,c=m-45.7,m+45.7
        b=s.gb([a,c,w0,w1] if run=='x' else [w0,w1,a,c]);q=dict(wall='o_'+n,**{'from':b[0] if run=='x' else b[2],'to':b[1] if run=='x' else b[3]},top=top);turn=run in (s.flip or '')
        if frame:q['frame']=frame
        if pair:q['pair']=True;hinge='lo'
        if swings:q['hinge']={'lo':'from','hi':'to'}[hinge] if not turn else {'lo':'to','hi':'from'}[hinge];q['swings']=s.gd(swings)
        s.W['o_'+n]=dict(box=b,openings=[n],run=run);s.O[n]=q
        if slides:
            q['frame']='none';d=s.gd(slides);f=s.gd(face);w={'west':b[0],'east':b[1],'north':b[2],'south':b[3]}[f];t=-1 if f in('west','north') else 1;e=q['from']-3 if d in('south','east') else q['to']+3;m=w+t*3.25;L=(q['from']-5.6,q['from']+187.4) if d in('south','east') else (q['to']-187.4,q['to']+5.6)
            s.placed['slide'][n]=[R1(m),R1(e),DIRS[d]] if run=='y' else [R1(e),R1(m),DIRS[d]];k=sorted((w,w+t*8.4));T=s.P.setdefault('BarnTrack',[]);T.append(['box',[R1(v) for v in((*k,*L) if run=='y' else (*L,*k))]+[236.5,245],'Metal_Black',.15]);q['track']=[R1(v) for v in L];q['face']=f
    def room(s,n,kind,*B,h=None,**k):s.R[n]=dict(boxes=[s.gb(b) for b in B],ceiling=h or dict(living=305,hall=305,bed=274).get(kind,257),kind=kind,**k)
    def den(s,n,*B,**k):s.room(n,'hall',*B,**{**dict(ev=5.6,kelvin=3600.),**k})      # a room without windows: lamps only, so the white of the baths
    def view(s,n,x,y,tx,ty,z=158,tz=112):s.V[n]=[R1(s.gx(x)),R1(s.gy(y)),z,R1(s.gx(tx)),R1(s.gy(ty)),tz,92]      # a test picture of our own choice
    def light(s,n,b):s.lights.append((n,s.gb(b)))             # a part of a room with its own brightness: the kitchen
    def col(s,b):s.column=s.gb(b)
    def pillar(s,*B):                                        # solid, and allowed to stand inside a room
        for b in B:s.n+=1;s.W['p%d'%s.n]=dict(box=s.gb(b),column=True)
    # ------------------------------------------------------------ parts
    def part(s,group,fn,f,args=(),x=0,y=0,yaw=0,mir=False,opt=None,**k):      # x, y: place from the frame; opt: settings of the part that have the same names
        q=s.g(f.at(x,y,yaw,mir));k={**k,**(opt or {})}
        if q.mir:
            if fn in('wallplate','thermostat','grille','washer'):      # these are never made mirrored: only their place changes
                if fn=='washer':d=rot(q.yaw,-args[0],0);q=Frame(q.x+d[0],q.y+d[1],q.yaw)
                q.mir=False
        if q.mir:k['mir']=True
        s.P.setdefault(group,[]).append([fn,R1(q.x),R1(q.y),q.yaw,list(args)]+([k] if k else []))
    def model(s,n,kind,f,x=0,y=0):
        q=s.g(f.at(x,y));p,cx,cy=MODEL[kind];a=rot(q.yaw,cx,cy);s.placed['models'][n]=[p,R1(q.x-a[0]),R1(q.y-a[1]),q.yaw]
    def box(s,n,f,b,base=True):                              # floor space of something, for the baseboards and the checks
        p=[f.at(x,y) for x in b[:2] for y in b[2:]];g=s.gb([min(q.x for q in p),max(q.x for q in p),min(q.y for q in p),max(q.y for q in p)]);m=n;i=2
        while m in s.F:m=f'{n} {i}';i+=1
        s.F[m]=dict(box=g,base=base)
    def raw(s,group,b,m,bev=0):s.P.setdefault(group,[]).append(['box',s.gb(b)+list(b[4:]),m,bev])
    def undercab(s,f,x0,x1):q=s.g(f.at((x0+x1)/2,30));s.placed['undercab'].append([R1(q.x),R1(q.y),0 if q.yaw in(0,180) else 90,R1(x1-x0)])
    def cans(s,z,*P):s.placed['cans']+=[[R1(s.gx(x)),R1(s.gy(y)),z] for x,y in P]
    def grid(s,z,b,nx,ny,mx=95,my=95):s.cans(z,*[(b[0]+mx+(b[1]-b[0]-2*mx)*(i/(nx-1) if nx>1 else .5),b[2]+my+(b[3]-b[2]-2*my)*(j/(ny-1) if ny>1 else .5)) for i in range(nx) for j in range(ny)])
    def plate(s,wall,x,y,g,z=109,yo=0.):s.part('Fittings','wallplate',Frame(x,y,WALL[wall]),[0,z,g],opt={'y':yo} if yo else {})
    def grille(s,wall,x,y,z0,z1,w=23):s.part('Fittings','grille',Frame(x,y,WALL[wall]),[-w,w,z0,z1])
    def thermostat(s,wall,x,y):s.hung.append((R1(s.gx(x)),R1(s.gy(y))));s.part('Fittings','thermostat',Frame(x,y,WALL[wall]),[0,113])
    # ------------------------------------------------------------ kitchens
    def corner_kitchen(s,f,CN=306.,a=92.8,c=137.5,r=213.7,SK=133.5,P=238.5,E=277.5):
        """Fridge, drawers, range, then round the corner sink, dishwasher and pantry. f: left end of the range wall; the corner is on the right."""
        g=f.at(CN,0,90);s.part('KitCab','fridgerun',f,[CN,a,c,r]);s.part('KitCab','sinkrun',g,[SK,P,E]);s.fridge(f,a/2);s.range(f,(c+r)/2);s.model('Faucet','Faucet',g,SK)
        s.box('Fridge',f,[0,a,0,FD]);s.box('Drawers',f,[a,c,0,F1]);s.box('Range',f,[c,r,0,F1]);s.box('Corner',f,[r,CN,0,F1]);s.box('Sink',g,[F1,P,0,F1]);s.box('Pantry',g,[P,E,0,F1]);s.undercab(f,a+1,c-1);s.undercab(f,r+3,CN-37);s.undercab(g,40,P-4)
        for q,x in((f,(a+c)/2),(f,CN-52),(g,SK-62),(g,SK+75)):h=q.at(x,0);s.part('Fittings','wallplate',h,[0,109,'o'],opt=dict(y=.9))
    def fridge(s,f,x):q=f.at(x,0);h=Frame(q.x,q.y,q.yaw);g=s.g(h);s.P.setdefault('Fridge',[]).append(['fridge',R1(g.x),R1(g.y),g.yaw,[85],dict(ox=375.4,oy=-596.4)])
    def range(s,f,x):s.model('Range','Range',f,x);s.model('Hood','Hood',f,x)
    def line_kitchen(s,f,low,up,lights=True,plates=(),lo=False,hi=False):      # lo, hi: that end runs into the counter of another wall
        s.part('KitCab','linekitchen',f,[low,up],opt={k:True for k,v in(('lo',lo),('hi',hi)) if v})
        if lo:low=[[k,a+4.1 if a<.1 else a,b,*o] for k,a,b,*o in low]
        if hi:Z=max(q[2] for q in low);low=[[k,a,b-4.1 if b>Z-.1 else b,*o] for k,a,b,*o in low]
        for k,a,b,*o in low:
            m=(a+b)/2;s.box({'F':'Fridge','P':'Pantry','R':'Range','S':'Sink','W':'Dishwasher','G':'Fridge','O':'Oven'}.get(k,'Cabinet'),f,[a,b,0,FD if k in'FG' else F1])
            if k=='F':s.fridge(f,m)
            if k=='R':s.range(f,m)
            if k=='S':s.model('Faucet','Faucet',f,m)
        J=[]
        for k,a,b in sorted(up,key=lambda q:q[1]):
            if J and abs(J[-1][1]-a)<.5:J[-1][1]=b
            else:J.append([a,b])
        for a,b in J:s.undercab(f,a+3,b-3)
        for x in plates:s.part('Fittings','wallplate',f,[0,109,'o'],x=x,opt=dict(y=.9))
    def sillend(s,f):s.part('KitCab','sillend',f)              # a kitchen on the wall beside a window: cabinets, wall cabinets and soffit stop at the front of the window ledge (20 from the glass) and the ledge runs on uncut to the kitchen wall; only the counter's edge hangs over it (the owner, with a penthouse photo, 2026-12-25). f: that end of the cabinets, x towards the glass
    def util(s,f,W,panel=None):s.utils.append((f,W,panel))    # the always shut door of a small mechanical closet, W wide, x from the left end; in closets and laundries a flush panel. derive() puts it on the wall and keeps strips, outlets and switches off it
    def island(s,f,L,D,**k):s.part('Island','island',f,[L,D],**k);s.box('Island',f,[0,L,0,D])
    def isle(s,f,L,D,cells,hood=None,**k):                   # premium.py; x left to right for the cook, y from the seats to the cook. hood: x of the hood from the ceiling
        s.part('Island','isle',f,[L,D,cells],**k);s.box('Island',f,[0,L,0,D])
        if hood:s.part('IslandHood','islandhood',f,x=hood,y=D-31)
    def niche(s,f,W,D=45):s.part('Niche','niche',f,[W,D]);s.box('Niche',f,[0,W,0,D])
    # ------------------------------------------------------------ baths, closets, laundry
    def vanity(s,f,W,XS,light=True,n='BathVanity',cols=None,band='frame',x1=None,tall=216,pull=5):      # band: 'bars' for a powder room; x1: where the mirror ends, when a cabinet stands on the counter; tall: top of that cabinet; pull: how far its handle is from x1
        if x1:s.part(n,'oncounter',f,[x1+.6,W-.6,87,tall,33,x1+pull])
        if cols:s.part(n,'vanitymix',f,[0,W,XS,cols],stone='S_U02_Quartz')
        else:s.part(n,'vanity',f,[0,W,XS,1],d=53.5,stone='S_U02_Quartz')
        s.box('Vanity',f,[0,W,0,53.5],False)
        if light:
            for g,k in(('Mirrors','mirror'),('MirrorStrips','litband')):s.part(g,k,f,[2,(x1 or W)-2,98,208,band],opt=dict(y=2.9))
            q=s.g(f.at((x1 or W)/2,4));s.placed['mirror'].append([R1(q.x),R1(q.y),norm(q.yaw+90),R1((x1 or W)-13)])
    def shower(s,b,back,hinge,door=75):
        """b: the floor of the shower. back: the wall opposite the glass; hinge: the side the glass door hangs on, where no shower head is."""
        b=s.gb(b);back,hinge=s.gd(back),s.gd(hinge);V=dict(west=(-1,0),east=(1,0),north=(0,-1),south=(0,1));e=dict(west=b[0],east=b[1],north=b[2],south=b[3]);o=[e[hinge],e[back]] if back in('north','south') else [e[back],e[hinge]];wd=(b[1]-b[0],b[3]-b[2])
        h=V[hinge];o=[o[0]+9.8*h[0],o[1]+9.8*h[1]];Wd,Dp=(wd if back in('north','south') else wd[::-1])
        s.P.setdefault('Shower',[]).append(['shower_',[R1(v) for v in o],[-v for v in V[back]],[-v for v in h],R1(Wd+9.8),R1(Dp),dict(door=door)]);s.box_('Shower',b)
    def box_(s,n,b,base=True):
        m=n;i=2
        while m in s.F:m=f'{n} {i}';i+=1
        s.F[m]=dict(box=b,base=base)
    def stack(s,f,gap=8):                                    # washer with the dryer on top. f: left front corner of the space, on the wall behind it; gap: how far from that wall
        s.part('Laundry','washer',f,[69,0,97.6],y=gap);s.part('Laundry','washer',f,[69,97.8,97.6,True],y=gap);s.box('Washer and dryer',f,[0,69,gap,gap+73 if gap>7 else gap+71])
    def pairwash(s,f,gap=5):s.part('Laundry','washer',f,[69,0,97.6],y=8);s.part('Laundry','washer',f,[69,0,97.6,True],x=69+gap,y=8);s.box('Washer',f,[0,69,8,81]);s.box('Dryer',f,[69+gap,138+gap,8,81])
    def closet(s,fn,f,args,**k):s.part('Closet',fn,f,args,**k)
    def tub(s,x,y,yaw,L=160.):
        q=s.g(Frame(x,y,yaw));s.P.setdefault('Tub',[]).append(['tub',R1(q.x),R1(q.y),q.yaw,[L]]);g=[x-L/2,x+L/2,y-40.5,y+40.5] if yaw in(0,180) else [x-40.5,x+40.5,y-L/2,y+L/2];s.box_('Tub',s.gb(g))
    def filler(s,x,y,yaw):q=s.g(Frame(x,y,yaw));s.P.setdefault('Tub',[]).append(['tubfiller',R1(q.x),R1(q.y),q.yaw,[]])
    # ------------------------------------------------------------ everything that follows from the walls
    def reach(s,Q):
        """A room read a centimetre or two short of its wall (the drawing is not finer than that) is made to touch it: otherwise that wall gets no baseboard and the lower ceiling leaves a slit."""
        for n,r in s.R.items():
            for b in r['boxes']:
                for i in range(4):
                    g=1 if i%2 else -1;up=i<2;a,c=(b[2],b[3]) if up else (b[0],b[1]);far=0
                    for k in range(int(c-a)//4+1):
                        t=min(a+2+4*k,c-.5);at=(lambda d:(b[i]+g*d,t)) if up else (lambda d:(t,b[i]+g*d))
                        if Q.solid(*at(.05),5) or s.kind(*at(.05)):continue
                        d=next((d/4 for d in range(1,18) if Q.solid(*at(d/4),5)),0);far=max(far,d)
                    if far:b[i]=R1(b[i]+g*far)
    def lamps(s):
        """The ceiling lamps as filmed (videos of 4103, 4105, 4111, 4703, 5407, 5502 to 5505, 5601, 5604, 5703; list in Docs/Guides/units.md): four around the island, only a few over the living room, none in a bedroom, one in a den, two in a bath of which one on the fan, one in a shower or powder room. In halls, closets and baths the places come from the recipe, thinned out here."""
        C=s.placed['cans'];inr=lambda r,x,y:any(b[0]<=x<=b[1] and b[2]<=y<=b[3] for b in r['boxes']);out=[];s.fanat={};area=lambda B:sum((b[1]-b[0])*(b[3]-b[2]) for b in B)/1e4;big=lambda r:max(r['boxes'],key=lambda b:(b[1]-b[0])*(b[3]-b[2]));ax={'west':0,'east':1,'north':2,'south':3}
        def few(L,n):                                        # the n lamps that lie furthest apart, starting with the one nearest the middle of them all
            if len(L)<=n:return L
            m=[sum(q[i] for q in L)/len(L) for i in(0,1)]
            if n==1:return [min(L,key=lambda q:math.dist(q[:2],m))]
            o=list(max(((a,b) for i,a in enumerate(L) for b in L[i+1:]),key=lambda p:math.dist(p[0][:2],p[1][:2])))
            while len(o)<n:o.append(max((q for q in L if q not in o),key=lambda q:min(math.dist(q[:2],a[:2]) for a in o)))
            return o
        for n,r in s.R.items():
            k=r['kind'];L=[[*q[:2],r['ceiling']] for q in C if inr(r,*q[:2])];A=area(r['boxes']);b=big(r);mid=[R1((b[0]+b[1])/2),R1((b[2]+b[3])/2),r['ceiling']]
            if k=='bed':
                if any(abs(c[ax[s.gd(q['wall'])]]-s.gat(q))<32 for q in s.sides for c in r['boxes']):continue
                out.append(mid)
            elif k=='hall' and n.startswith('Den'):out.append(mid)
            elif k=='hall':out+=few(L,max(1,math.ceil(A/2.8)))
            elif k=='closet':out+=few(L,2 if A>5.9 else 1)
            elif k=='shower':out+=few(L,1)
            elif k=='bath':
                one='owder' in n or A<3.4 and 'oilet' not in n;L=few(L,1 if one else 2)
                if not one and len(L)<2:c=max((q for q in[[R1(b[0]+(b[1]-b[0])*i),R1(b[2]+(b[3]-b[2])*j),r['ceiling']] for i in(.25,.5,.75) for j in(.25,.5,.75)]),key=lambda q:min([math.dist(q[:2],L[0][:2])] if L else [0]) if s.spotfree(*q[:2],0) else -1);L.append(c)
                if not r.get('nofan'):
                    wet=[q['box'] for m,q in s.F.items() if m.startswith('Toilet')];f=min(L,key=lambda q:min([math.dist(q[:2],((w[0]+w[1])/2,(w[2]+w[3])/2)) for w in wet if inr(r,(w[0]+w[1])/2,(w[2]+w[3])/2)] or [0]));f[2]=round(r['ceiling']-1.55,2);s.fanat[n]=f[:2]      # the lamp in the fan, over the toilet side
                out+=L
            elif k=='living':
                K=next((c for m,c in s.lights if m=='kitchen'),None);I=next((q['box'] for m,q in s.F.items() if m.startswith('Island')),None);P=[];z=r['ceiling'];tall=[q['box'] for m,q in s.F.items() if m.split()[0] in('Fridge','Pantry','Oven','Range','Sink','Cabinet','Corner','Drawers','Dishwasher')]
                far=getattr(s,'kitlamps',4)
                if I:
                    lx=I[1]-I[0]>I[3]-I[2];u0,u1,v0,v1=(I if lx else [*I[2:],*I[:2]]);um=(u0+u1)/2;hu=max(62,(u1-u0)*.36);U=[um-hu,um+hu] if far<6 else [um-hu*1.25,um,um+hu*1.25]
                    for v,g in((v0-50,-1),(v1+50,1)):
                        for uu in U:
                            for t in range(0,60,6):          # not in a cabinet or a wall
                                w=v-g*0+0;x,y=((uu+(um-uu)*t/60,w) if lx else (w,uu+(um-uu)*t/60))
                                if inr(r,x,y) and not any(c[0]-18<x<c[1]+18 and c[2]-18<y<c[3]+18 for c in tall):P.append([x,y]);break
                else:P=[q[:2] for q in few([q for q in L if K and K[0]<=q[0]<=K[1] and K[2]<=q[1]<=K[3]],4)]
                rest=[]                                      # the living part: the floor away from the kitchen lamps, the walls and the glass
                for c in r['boxes']:
                    for i in range(int((c[1]-c[0])//20)):
                        for j in range(int((c[3]-c[2])//20)):
                            x,y=c[0]+10+20*i,c[2]+10+20*j
                            if K and K[0]-30<x<K[1]+30 and K[2]-30<y<K[3]+30 or any(math.dist((x,y),p)<130 for p in P):continue
                            if all(inr(r,x+dx,y+dy) for dx,dy in((60,0),(-60,0),(0,60),(0,-60))):rest.append((x,y))
                a=len(rest)*.04;m=getattr(s,'livlamps',None) or (1 if a<5 else 2 if a<13 else 3 if a<17 else 4 if a<26 else 6);best=None
                import random;G=random.Random(5)
                for t in range(60 if rest else 0):
                    c=G.sample(rest,min(m,len(rest)))
                    for _ in range(25):
                        g=[[] for _ in c]
                        for q in rest:g[min(range(len(c)),key=lambda i:(q[0]-c[i][0])**2+(q[1]-c[i][1])**2)].append(q)
                        d=[(sum(q[0] for q in h)/len(h),sum(q[1] for q in h)/len(h)) if h else c[i] for i,h in enumerate(g)]
                        if d==c:break
                        c=d
                    e=sum(min((q[0]-x)**2+(q[1]-y)**2 for x,y in c) for q in rest)
                    if best is None or e<best[0]-1:best=(e,c)
                c=[list(q) for q in best[1]] if best else []
                for i in(0,1):                               # in line with each other
                    for q in sorted(c,key=lambda q:q[i]):
                        near=[p for p in c if abs(p[i]-q[i])<75];v=sum(p[i] for p in near)/len(near)
                        for p in near:p[i]=v
                near=[min(rest,key=lambda q:math.dist(q,p)) if not inr(r,*p) else p for p in c];out+=[[R1(x),R1(y),z] for x,y in P+near]
        C[:]=out
    def gat(s,q):                                            # where that side's glass is in the finished home
        w=s.gd(q['wall']);return s.size[0 if w in('west','east') else 1]-q['at'] if w!=q['wall'] else q['at']
    def solid5(s,Q,x,y):return Q.solid(x,y,5) or any(g[0]<x<g[1] and g[2]<y<g[3] for g in s.low)
    def kind(s,x,y):
        for n,r in s.R.items():
            if any(b[0]<=x<=b[1] and b[2]<=y<=b[3] for b in r['boxes']):return n
        return None
    def edges(s,Q):
        """All wall faces at floor level with a room in front: (room, x0, y0, x1, y1), the room on the left hand while walking along it."""
        B=s.solids=[b for b in Q.blocks]+s.low+[[h[0],h[1],h[2],h[3]] for h in Q.holes];rb=[b for r in s.R.values() for b in r['boxes']]
        def lines(i):
            o=[]
            for v in sorted(b[k] for b in B+rb for k in(i,i+1)):
                if not o or v-o[-1]>.05:o.append(v)
            return o
        X,Y=lines(0),lines(2);C={}
        for i in range(len(X)-1):
            for j in range(len(Y)-1):
                x,y=(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2;C[i,j]=None if s.solid5(Q,x,y) else (s.kind(x,y) or ('door' if any(h[0]<x<h[1] and h[2]<y<h[3] for h in Q.holes) else None))
        E=[]
        for (i,j),r in C.items():
            if not r:continue
            x0,x1,y0,y1=X[i],X[i+1],Y[j],Y[j+1]
            for d,e in(((0,-1),(x1,y0,x0,y0)),((0,1),(x0,y1,x1,y1)),((-1,0),(x0,y0,x0,y1)),((1,0),(x1,y1,x1,y0))):
                n=C.get((i+d[0],j+d[1]),'out')
                if n is not None:continue
                if s.solid5(Q,(x0+x1)/2+d[0]*((x1-x0)/2+.03),(y0+y1)/2+d[1]*((y1-y0)/2+.03)):E.append([r,*e])
                elif math.dist(e[:2],e[2:])>12 and not any(abs((e[0] if d[0] else e[1])-s.gat(q))<32 and (s.gd(q['wall']) in('west','east'))==bool(d[0]) for q in s.sides) and any(s.solid5(Q,(x0+x1)/2+d[0]*((x1-x0)/2+t),(y0+y1)/2+d[1]*((y1-y0)/2+t)) for t in(1,2,4)):s.trouble.append('gap between room and wall: %s %s'%(r,[round(v,1) for v in e]))
        return s.join(E)
    @staticmethod
    def join(E):
        E=[e[:] for e in E];go=True
        while go:
            go=False
            for a in E:
                for b in E:
                    if a is not b and a[0]==b[0] and abs(a[3]-b[1])<.02 and abs(a[4]-b[2])<.02 and ((abs(a[1]-a[3])<.02 and abs(b[1]-b[3])<.02) or (abs(a[2]-a[4])<.02 and abs(b[2]-b[4])<.02)):a[3:5]=b[3:5];E.remove(b);go=True;break
                if go:break
        return E
    def cut(s,e,L):                                          # takes stretches (a, c) along the edge away
        v=abs(e[1]-e[3])<.02;a,c=(e[2],e[4]) if v else (e[1],e[3]);g=1 if c>a else -1;o=[];t=min(a,c)
        for p,q in sorted(L)+[(max(a,c),max(a,c)+1)]:
            p=min(p,max(a,c))
            if p-t>.8:o.append((t,p))
            t=max(t,q)
            if t>=max(a,c):break
        return [[e[0],e[1],x if g>0 else y,e[3],y if g>0 else x] if v else [e[0],x if g>0 else y,e[2],y if g>0 else x,e[4]] for x,y in o if min(y,max(a,c))-x>.8]
    def utildoors(s,E):
        s.onwall=[]
        for f,W,panel in s.utils:
            q=s.g(f);c=[s.g(f.at(x,0)) for x in(0,W)];up=q.yaw in(90,-90);k=q.x if up else q.y;a,b=sorted((p.y if up else p.x) for p in c);m=(a+b)/2
            e=min((e for e in E if e[0]!='door' and (abs(e[1]-e[3])<.02)==up and s.yaw_of(e)==q.yaw and min(e[2:5:2] if up else e[1:4:2])<m<max(e[2:5:2] if up else e[1:4:2])),key=lambda e:abs((e[1] if up else e[2])-k),default=None)
            if e is None or abs((e[1] if up else e[2])-k)>9:s.trouble.append(f'utility door at {q.x:.0f} {q.y:.0f}: no wall behind it; '+str([[z[0]]+[round(v) for v in z[1:]] for z in E if (abs(z[1]-z[3])<.02)==up and abs((z[1] if up else z[2])-k)<20]));continue
            k=e[1] if up else e[2];lo,hi=sorted(e[2:5:2] if up else e[1:4:2]);flush=panel if panel is not None else s.R[e[0]]['kind']=='closet'
            for o in s.O.values():                           # the casing of a doorway beside it
                w=s.W[o['wall']];
                if (w['run']=='y')==up and min(abs(k-v) for v in(w['box'][:2] if up else w['box'][2:]))<1.5:
                    z=0 if o.get('frame')=='none' else 7.7
                    if o['to']<=a+1:lo=max(lo,o['to']+z)
                    elif o['from']>=b-1:hi=min(hi,o['from']-z)
            if a<lo-.5 or b>hi+.5:
                d=lo-a if a<lo else hi-b;a+=d;b+=d
                if a<lo-.5 or b>hi+.5 or abs(d)>12:s.trouble.append(f'utility door at {q.x:.0f} {q.y:.0f} does not fit: {a:.0f}..{b:.0f} in {lo:.0f}..{hi:.0f}')
            m0,m1=max(0,min(7.5,a-lo)),max(0,min(7.5,hi-b));first=(c[0].y if up else c[0].x)<(c[1].y if up else c[1].x);t=a if first else b
            s.P.setdefault('Fittings',[]).append(['utilpanel' if flush else 'utildoor',*(R1(v) for v in((k,t) if up else (t,k))),q.yaw,[0,R1(W)],{**({} if flush else dict(m0=R1(m0 if first else m1),m1=R1(m1 if first else m0))),**({'mir':True} if q.mir else {})}])
            s.onwall.append((up,k,a-(0 if flush else m0),b+(0 if flush else m1),flush,0,e[0]))
            for x,y in s.hung:
                if abs((x if up else y)-k)<3 and a-m0-6<(y if up else x)<b+m1+6:s.trouble.append(f'fitting at {x} {y} hangs on a utility door')
    def derive(s,Q):
        s.low=[]
        for a,c,r,q in Q.stretches():                        # the low wall under the ledge
            t=s.ledge-.35;g=sorted((q['at'],q['at']-q['sign']*t));s.low+=[[*g,*p] if q['up'] else [*p,*g] for p in Q.ledges(a,c,q)]
        E=s.edges(Q);T=[];CW=7.7;s.faces=[];s.utildoors(E)
        for e in E:
            up=abs(e[1]-e[3])<.02;k=e[1] if up else e[2];L=[]
            for n,o in s.O.items():
                b=s.W[o['wall']]['box'];along=s.W[o['wall']]['run']=='y'
                if along!=up:                                # the sides of a doorway: only an open passage without a frame gets a baseboard there
                    if e[0]=='door' and o.get('frame')!='none':
                        m=(e[1]+e[3])/2,(e[2]+e[4])/2
                        if b[0]-.5<=m[0]<=b[1]+.5 and b[2]-.5<=m[1]<=b[3]+.5:L.append((-9e3,9e3))
                    continue
                if min(abs(k-v) for v in(b[:2] if up else b[2:]))<1.5:w=0 if o.get('frame')=='none' else CW;L.append((o['from']-w,o['to']+w))
            U=[u for u in s.onwall if u[0]==up and abs(u[1]-k)<.05 and u[6]==e[0]];L+=[(u[2],u[3]) for u in U]
            free=s.cut(e,L);s.faces+=free;[L.remove((u[2],u[3])) for u in U if u[4]]      # the strip runs on below a flush panel
            for n,q in s.F.items():
                b=q['box']
                if q['base'] and (min(abs(k-b[0]),abs(k-b[1])) if up else min(abs(k-b[2]),abs(k-b[3])))<9 and ((b[0]-9<k<b[1]+9) if up else (b[2]-9<k<b[3]+9)):L.append((b[2],b[3]) if up else (b[0],b[1]))
            if e[0]!='door' and s.R[e[0]]['kind']=='shower':continue
            T+=s.cut(e,L)
        # join the pieces to runs around the corners
        T=[t for t in T];R=[]
        while T:
            t=T.pop(0);run=[(t[1],t[2]),(t[3],t[4])];m=t[0];go=True;same=lambda n:(n!='door' and s.R[n]['kind']=='bath')==(m!='door' and s.R[m]['kind']=='bath')
            while go:
                go=False
                for q in T:
                    if same(q[0]) and math.dist(run[-1],q[1:3])<.05:run.append(tuple(q[3:5]));T.remove(q);go=True;break
                    if same(q[0]) and math.dist(run[0],q[3:5])<.05:run.insert(0,tuple(q[1:3]));T.remove(q);go=True;break
            if sum(math.dist(a,b) for a,b in zip(run,run[1:]))<2.5:continue
            run=[p for i,p in enumerate(run) if i in(0,len(run)-1) or not ((abs(run[i-1][0]-p[0])<.02 and abs(run[i+1][0]-p[0])<.02) or (abs(run[i-1][1]-p[1])<.02 and abs(run[i+1][1]-p[1])<.02))]
            if len(run)>2 and math.dist(run[0],run[-1])<.05:m0=((run[0][0]+run[1][0])/2,(run[0][1]+run[1][1])/2);run=[m0,*run[1:-1],run[0],m0]      # all the way round: start in the middle of a wall
            bath=m!='door' and s.R[m]['kind']=='bath';R.append(['strip',[[R1(v) for v in p] for p in run]]+(['S_U02_TileFloor'] if bath else []))
        s.P['Trim']=[r for r in R if len(r)==2]
        tile=[r for r in R if len(r)==3]+[['box',b+[0,.55],'S_U02_TileFloor',0] for r in s.R.values() if r['kind']=='bath' for b in r['boxes']]
        for n,o in s.O.items():
            b=s.W[o['wall']]['box'];m=((b[0]+b[1])/2,(b[2]+b[3])/2);v=s.W[o['wall']]['run']=='y';p=[s.kind(*c) for c in(((b[0]-3,m[1]),(b[1]+3,m[1])) if v else ((m[0],b[2]-3),(m[0],b[3]+3)))]
            o['between']=p;assert all(p) or o.get('frame')=='entry',(s.name,'opening',n,'does not lead from a room to a room',p)
            if sum(1 for r in p if r and s.R[r]['kind']=='bath')==1:tile.append(['box',b+[0,1.1],'S_U02_Quartz',.25])
        if tile:s.P['BathFloors']=tile
        s.fittings()
    def spotfree(s,x,y,m=6):return not any(q['box'][0]-m<x<q['box'][1]+m and q['box'][2]-m<y<q['box'][3]+m for q in s.F.values() if q['base'])
    def yaw_of(s,e):dx,dy=e[3]-e[1],e[4]-e[2];return 0 if dx<-.02 else 180 if dx>.02 else 90 if dy<0 else -90      # walking west: a north wall, and so on
    def fittings(s):
        L=s.P.setdefault('Fittings',[]);put=lambda x,y,yaw,z,g:L.append(['wallplate',R1(x),R1(y),yaw,[0,z,g]]);used=[]
        for n,o in s.O.items():                              # a switch beside every door, on the side of the handle where there is room
            if 'swings' not in o and o.get('frame')!='none':continue
            b=s.W[o['wall']]['box'];v=s.W[o['wall']]['run']=='y'
            for i,r in enumerate(o['between']):
                if not r or (s.R[r]['kind'] in('closet',) and s.R[o['between'][1-i] or r]['kind']!='closet'):
                    if not r or s.R[r].get('kind')=='closet':continue
                k=(b[0],b[1])[i] if v else (b[2],b[3])[i];w=9.7;latch=[o['to']+w+6,o['from']-w-6] if o.get('hinge','from')=='from' else [o['from']-w-6,o['to']+w+6]
                g='sss' if o.get('frame')=='entry' else 'ss' if s.R[r]['kind']=='bath' else 's'
                other=s.R[o['between'][1-i]]['kind'] if o['between'][1-i] else None
                if s.R[r]['kind'] in('hall','living') and other in('living','hall'):continue
                for t in latch+[latch[0]+(8 if latch[0]>o['to'] else -8)]+([o['track'][1]+12,o['track'][0]-12] if 'track' in o else []):
                    e=next((e for e in s.faces if e[0]==r and abs((e[1] if v else e[2])-k)<1.6 and (abs(e[1]-e[3])<.02)==v and min(e[2:5:2] if v else e[1:4:2])+7<=t<=max(e[2:5:2] if v else e[1:4:2])-7),None)
                    if e is None:continue
                    x,y=(k,t) if v else (t,k)
                    if 'track' in o and i==(0 if o['face'] in('west','north') else 1) and o['track'][0]-4<t<o['track'][1]+4:continue      # not behind the barn door
                    if not s.spotfree(x,y,3) or any(math.dist((x,y),u)<16 for u in used):continue
                    put(x,y,s.yaw_of(e),109,g);used.append((x,y));break
        for e in s.faces:                                    # outlets in the rooms where people live
            if e[0]=='door' or s.R[e[0]]['kind'] not in('living','bed','hall'):continue
            v=abs(e[1]-e[3])<.02;a,c=sorted((e[2],e[4]) if v else (e[1],e[3]));n=0 if c-a<110 else 1 if c-a<290 else 2 if c-a<560 else 3
            for i in range(n):
                t=a+(c-a)*(i+.5)/n;x,y=(e[1],t) if v else (t,e[2])
                if s.spotfree(x,y,8):put(x,y,s.yaw_of(e),44,'o');used.append((x,y))
        for r in s.R.values():
            if r['kind']=='bath' and not r.get('nofan'):b=max(r['boxes'],key=lambda b:(b[1]-b[0])*(b[3]-b[2]));f=next((v for m,v in s.fanat.items() if s.R[m] is r),None);L.append(['fan',*(f or (R1((b[0]+b[1])/2),R1((b[2]+b[3])/2+18))),r['ceiling']])
        caps,smoke=[],[]
        for r in s.R.values():
            if r['kind']=='shower':continue
            for b in sorted(r['boxes'],key=lambda b:-(b[1]-b[0])*(b[3]-b[2]))[:1]:
                w,d=b[1]-b[0],b[3]-b[2];n=2 if max(w,d)>620 else 1
                for i in range(n):
                    t=(i+.5)/n;x,y=(b[0]+w*t+22,b[2]+d*.5-24) if w>=d else (b[0]+w*.5-24,b[2]+d*t+22);
                    while any(math.dist((x,y),q[:2])<34 for q in s.placed['cans']):x,y=(x+9,y) if w>=d else (x,y+9)
                    caps.append([R1(x),R1(y),r['ceiling']])
                if r['kind'] in('living','bed'):smoke.append(next([R1(b[0]+w*.62),R1(b[2]+d*.34+g),r['ceiling']] for g in range(0,200,9) if not any(math.dist((b[0]+w*.62,b[2]+d*.34+g),q[:2])<36 for q in s.placed['cans'])))
        L.append(['spots',caps,smoke])
    # ------------------------------------------------------------ test pictures and the walk
    def pictures(s,Q):
        V={}
        for n,r in s.R.items():
            if r['kind']=='shower':continue
            X0,X1=min(b[0] for b in r['boxes']),max(b[1] for b in r['boxes']);Y0,Y1=min(b[2] for b in r['boxes']),max(b[3] for b in r['boxes']);O=[]
            for i,(x,y,tx,ty) in enumerate(((X0+30,Y0+30,X1,Y1),(X1-30,Y0+30,X0,Y1),(X0+30,Y1-30,X1,Y0),(X1-30,Y1-30,X0,Y0))):
                for step in range(0,9):
                    f=step*.05;px,py=x+(tx-x)*f,y+(ty-y)*f
                    if s.kind(px,py)==n and not any(q['box'][0]-20<px<q['box'][1]+20 and q['box'][2]-20<py<q['box'][3]+20 for q in s.F.values()):O.append((step,i,px,py,tx,ty));break
            O.sort()
            for j,(st,i,px,py,tx,ty) in enumerate(O[:4 if r['kind'] in('living',) else 2]):V[n.lower().replace(' ','_')+('' if j==0 else str(j+1))]=[R1(px),R1(py),158,R1(tx*.8+px*.2),R1(ty*.8+py*.2),112,92]
        return V
    def lightrooms(s,sides):
        """Brightness and colour per room, as in the finished unit on the same side of the tower."""
        k='+'.join(sorted(q['side'] for q in sides));V={'union':((8.3,8000),(7.2,6700),(7.9,8600)),'university':((8.6,5700),(7.2,5200),(8.3,5900)),'5th':((7.8,7900),(6.8,6300),(7.3,9400)),'4th':((9.4,5400),(8.8,5100),(8.9,5200)),'5th+university':((8.4,6600),(7.3,6000),(8.1,7000)),'5th+union':((8.2,7900),(7.3,6900),(7.8,9400)),'4th+union':((9.4,5400),(8.8,5100),(8.9,5200)),'4th+university':((9.4,5400),(8.8,5100),(8.9,5200))};O=[]
        def own(r):                                          # in a corner home a room has the light of the glass it has itself
            t=[q for q in sides if any(abs(b[{'west':0,'east':1,'north':2,'south':3}[q['wall']]]-q['at'])<32 for b in r['boxes'])];return V[t[0]['side'] if len(t)==1 else k],bool(t)
        day=len(sides)>1 and any(own(r)[1] for n,r in s.R.items() if n=='Bath')      # the main bath of a corner home has a window: daylight, also in the shower and the toilet room beside it
        s.rownames={}                                        # room -> its names in light.json
        def wide(b):                                         # half way into the walls, and out through the glass
            b=[b[0]-7,b[1]+7,b[2]-7,b[3]+7]
            for q in sides:
                i={'west':0,'east':1,'north':2,'south':3}[q['wall']]
                if abs(b[i]-q['at'])<32:b[i]=q['at']+(60 if i%2 else -60)
            return [round(v) for v in b]
        for n,r in s.R.items():
            kind=r['kind'];key=n.lower().replace(' and ','_').replace(' ','');dark=dict(hall=(6.2,4400),closet=(5.3,4400),bath=(5.5,3600),shower=(5.5,3600))
            if r.get('small'):continue
            key='bath_'+key if kind in('bath','shower') and not key.startswith(('bath','powder')) else key
            if kind=='closet':dark['closet']=(5.0,3600) if 'aundry' in n else (5.2,3700) if 'oat' in n or 'torage' in n else (5.4,4800)
            if day and n in('Bath','Shower','Toilet room'):dark['bath']=dark['shower']=(7.2,5000)
            U,glass=own(r);inner=kind=='bed' and not glass      # a bedroom without a window: lamps only, as a den
            for i,b in enumerate(r['boxes']):e,w=U[0] if kind=='living' else (5.6,3600) if inner else U[2] if kind=='bed' else dark[kind];s.rownames.setdefault(n,[]).append(key+('_%d'%(i+1) if i else ''));O.append([s.rownames[n][-1],*wide(b),float(r.get('ev',e)),float(r.get('kelvin',w)),kind in('living','bed') and not inner])
        O.sort(key=lambda o:0 if o[7] else 1);n=sum(1 for o in O if o[7])
        for m,b in s.lights:O.insert(n,[m,*wide(b),V[k][1][0],float(V[k][1][1]),True]);n+=1
        return O
    def cleanlook(s,sides):
        """The light by day with the lamps off, for CLEAN in light.json. Rooms that only see the blue sky lose part of the blue; in a corner home with sun that goes per room (`side`). Kitchens and halls far from the glass get a longer exposure (`ev`)."""
        AX={'west':0,'east':1,'north':2,'south':3};blue=('union','5th');sun=any(q['side']=='4th' for q in sides);D_={}
        glass={n:{q['side'] for q in sides if any(abs(b[AX[q['wall']]]-q['at'])<32 for b in r['boxes'])} for n,r in s.R.items()};gives=dict(glass)
        while True:                                          # a room without glass gets the daylight of the room its door leads to
            add={}
            for o in s.O.values():
                a,b=o['between']
                for x,y in((a,b),(b,a)):
                    if x and y and not gives[x] and gives[y]:add[x]=add.get(x,set())|gives[y]
            if not add:break
            gives.update(add)
        U=dict(sky=[1.0,.68,.48],white=6500.,unlit=6500.,lamps_on=dict(sky=[1.0,.84,.72],white=0.,unlit=6500.));E=dict(sky=[1.0,1.0,1.0],white=5800.,unlit=9000.);k=sorted(q['side'] for q in sides)
        C=dict(sky=[1.0,1.0,1.0],white=0.,unlit=4800.) if sun else dict(U) if set(k)<=set(blue) else dict(E,sky=[1.0,.84,.74]) if set(k)&set(blue) else dict(E)      # white 0: every room keeps its own
        cool=[x for n in s.rownames for x in s.rownames[n] if gives[n] and gives[n]<=set(blue) and s.R[n]['kind']!='hall'] if sun or not set(k)<=set(blue) else []
        if cool:C['side']=dict(U,rooms=cool)
        far=lambda b,q:abs(sum(b[:2] if AX[q['wall']]<2 else b[2:])-2*q['at'])/2      # middle of the room to the glass
        ev={}
        for n,r in s.R.items():
            if r['kind']=='hall' and not r.get('small'):ev.update({x:-.5 if gives[n] and '4th' in gives[n] else -1. for x in s.rownames[n]})
        for m,b in s.lights:
            near=min(sides,key=lambda q:far(b,q));d=far(b,near)
            if near['side']!='4th' and d>250:ev[m]=round(-1.3*min(1.,(d-250)/150),2)
        if {q['side'] for q in sides}<=set(blue):                 # a long narrow living room without sun
            for n,r in s.R.items():
                if r['kind']!='living':continue
                deep=max(min(max(abs(e-q['at']) for e in (b[:2] if AX[q['wall']]<2 else b[2:])) for q in sides) for b in r['boxes'])
                if deep>820:ev.update({x:round(-.6*min(1.,(deep-820)/80),2) for x in s.rownames[n]})
        if sun and 'university' in k:C['rooms']={x:4200. for n,r in s.R.items() if r['kind']=='hall' and not r.get('small') for x in s.rownames[n]}
        for n,e in getattr(s,'evs',{}).items():ev.update({x:e for x in s.rownames[n]})      # typed in the recipe
        if ev:C['ev']=ev
        return C
    def write(s):
        x,y=s.at0;sides=[]
        for q in s.sides:
            q=dict(q);w=s.gd(q['wall'])
            if q['wall']!=w or s.flip:
                q['wall']=w;up=w in('west','east')
                if ('x' if up else 'y') in s.flip:q['at']=s.size[0 if up else 1]-q['at']
                if ('y' if up else 'x') in s.flip:
                    L=s.size[1 if up else 0]
                    if 'span' in q:q['span']=[L-q['span'][1],L-q['span'][0]]
                    if 'gap' in q:q['gap']=[[L-b,L-a] for a,b in q['gap']]
                    for k in('corner','trim'):
                        if k in q:q[k]={{'low':'high','high':'low'}[a]:b for a,b in q[k].items()}
            sides.append(q)
        s.lamps()
        for q in sides:                                      # dims the view when a room is set brighter
            up=q['wall'] in('west','east');f=q.get('span',(0,s.size[1 if up else 0]));m=(f[0]+f[1])/2;L=f[1]-f[0];g=1 if q['wall'] in('east','south') else -1
            s.placed['shade'].append(['View_Shade_L04',R1(q['at']+g*44),R1(m),[2.35,R1(L/100+2.4)]] if up else ['View_Shade_L06',R1(m),R1(q['at']+g*44),[R1(L/100+2.4),2.35]])
        D=dict(s.meta,name=s.name,at=dict(level=s.level,x=x,y=y),size=s.size,glass=dict(floor=s.floors[0],floors=s.floors,sides=sides),endposts=True,walls=s.W,openings=s.O,**({'column':s.column} if s.column else {}),ledge=s.ledge,rooms=s.R,fixtures=s.F,parts={},placed=s.placed,walk=[],views={})
        f=f'{H}/{s.name[:4]}.json';dump=lambda:open(f,'w',encoding='utf8',newline='\n').write(json.dumps(D,ensure_ascii=False,indent=1).replace('\n    ',' ').replace('\n   ]',']').replace('\n   }','}'))
        dump();Q=plan.Plan(s.name[:4]);bad=Q.check();s.reach(Q);D['grown']=True;dump();Q=plan.Plan(s.name[:4]);bad+=[q for q in Q.check() if q not in bad];s.derive(Q);bad+=s.trouble;D['parts']=s.P;V=s.pictures(Q);V.update(s.V);D['views']=V
        for n,o in s.O.items():                              # through every door and back
            if o.get('frame')=='entry':b=s.W[o['wall']]['box'];continue
            b=s.W[o['wall']]['box'];v=s.W[o['wall']]['run']=='y';m=((b[0]+b[1])/2,(b[2]+b[3])/2)
            if any(s.R[r].get('small') or s.R[r].get('shallow') for r in o['between']):continue      # shallow: a closet you reach into
            D['walk'].append([[R1(b[0]-55),R1(m[1])],[R1(b[1]+55),R1(m[1])]] if v else [[R1(m[0]),R1(b[2]-55)],[R1(m[0]),R1(b[3]+55)]])
        o=s.O['entry'];b=s.W[o['wall']]['box'];v=s.W[o['wall']]['run']=='y';m=((b[0]+b[1])/2,(b[2]+b[3])/2);i=0 if o['between'][0] else 1;d=(-85 if i==0 else 85)+((b[0]-m[0]) if v else (b[2]-m[1]))*(1 if i==0 else -1)
        D['spot']=[R1(m[0]+d),R1(m[1]),180 if i==0 else 0] if v else [R1(m[0]),R1(m[1]+d),-90 if i==0 else 90]
        solids=[w['box'] for k,w in s.W.items() if not k.startswith('o_')]+([s.column] if s.column else []);X=[v for b in solids for v in b[:2]];Y=[v for b in solids for v in b[2:]];G=[min(X)+0,max(X),min(Y),max(Y)]
        for q in sides:
            i={'west':0,'east':1,'north':2,'south':3}[q['wall']];G[i]=q['at']+60*q['sign'] if 'sign' in q else q['at']+(60 if i%2 else -60)
        for i in range(4):
            if not any({'west':0,'east':1,'north':2,'south':3}[q['wall']]==i for q in sides):G[i]+=(-1 if i%2 else 1)*min(8,abs(G[i]-(0 if i%2==0 else s.size[i//2]))/2)
        D['border']=[R1(v) for v in G];D['area']=[round(x),round(x+s.size[0]),round(y),round(y+s.size[1])];D['shut']=[n for n in s.O]
        if hasattr(s,'hole'):D['except']=s.hole      # a corner of the border that belongs to a neighbour on the same level
        hit=lambda a,b,e=1.2:min(a[1],b[1])-max(a[0],b[0])>e and min(a[3],b[3])-max(a[2],b[2])>e
        for k,q in s.F.items():
            bad+=[f'{k} runs into wall {n}' for n,w in s.W.items() if n[:2]!='o_' and hit(q['box'],w['box'],1.6)]+([f'{k} runs into the column'] if s.column and hit(q['box'],s.column) else [])
            bad+=[f'{k} runs into {n}' for n,p in s.F.items() if n>k and hit(q['box'],p['box'],1.6)]
        for x,y in s.hung:                                   # a thermostat or grille of our own choice: never in a doorway
            bad+=[f'fitting at {x} {y} hangs in door {n}' for n,o in s.O.items() for w in[s.W[o['wall']]] for i in[2 if w['run']=='y' else 0] for r in[w['box']] if r[0]-4<x<r[1]+4 and r[2]-4<y<r[3]+4]
        for n,d in Q.doors().items():                        # the leaf wide open: against no wall, no fixture
            w=d['spec']['w'];a=math.radians(d['open']);e=(d['x']+math.cos(a)*w,d['y']+math.sin(a)*w);z=[min(d['x'],e[0]),max(d['x'],e[0]),min(d['y'],e[1]),max(d['y'],e[1])];z=[z[0]-1,z[1]+1,z[2]-1,z[3]+1]
            bad+=[f'door {n} opens against wall {k}' for k,b in s.W.items() if hit(z,b['box'],1.9)]+[f'door {n} opens against {k}' for k,q in s.F.items() if hit(z,q['box'],1.9)]
        D['light']=s.lightrooms(sides);D['clean']=s.cleanlook(sides);dump();s.D=D;s.Q=Q;return bad
def toilet(s,f,x):
    n='BathToilet';i=2
    while n in s.placed['models']:n=f'BathToilet{i}';i+=1
    s.model(n,'Toilet',f,x);s.box('Toilet',f,[x-20,x+20,0,73],False)
Home.toilet=toilet
