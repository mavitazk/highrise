"""Reads a plan file and works out what has to be built: solid walls with their openings, ceilings, windows of a floor. Plain Python; used by build.py (Blender) and compare.py.
python Source/Units/layouts/plan.py L10   -> only checks the file."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../homes');import check_windows as cw
JAMB,PANEL,SASH,POST=6.7,55.,52.,8.                          # widths along the glass, as in the units we have; panel without its two jambs
def arrange(side,floor,p0,L,panel=PANEL,corner=(0.,0.),who=''):
    """The windows of one stretch of L cm on one floor. p0 = place of its left end (seen from inside) on that side of the tower, in cm from the left corner seen from outside. corner = width of the posts at a corner of the tower, left and right."""
    w=cw.wall(side,floor);E=[];mid=lambda q:(q[0]+q[1])/2;J=JAMB
    for q in w['panel']:m=mid(q)-.6;E+=[(m-panel/2-J,m-panel/2,'jamb'),(m-panel/2,m+panel/2,'panel'),(m+panel/2,m+panel/2+J,'jamb')]
    for m in w['post']:E.append((m-POST/2,m+POST/2,'mull'))
    for n,x,y in w['open']:
        i=int(n[1:])
        if n[0] in 'LR':m=mid(w['panel'][[int(q[0]//cw.S) for q in w['panel']].index(i)])-.6;e=panel/2+J
        else:m=(i+cw.post(side,w['pattern'],i))*cw.S;e=POST/2
        g=-1 if n[0] in 'Ll' else 1;E+=[tuple(sorted((m+g*e,m+g*(e+SASH))))+('sash',),tuple(sorted((m+g*(e+SASH),m+g*(e+SASH+POST))))+('mull',)]
    K=dict(jamb=[],mull=[],sash=[],panel=[],pane=[]);T=[];l0,l1=corner[0],L-corner[1]
    if corner[0]:K['jamb'].append((0.,l0))
    if corner[1]:K['jamb'].append((l1,L))
    for x,y,k in E:
        x,y=p0-y,p0-x;q=(max(l0,x),min(l1,y))             # seen from inside, left and right change places
        if q[1]-q[0]<1:continue
        if k=='sash':assert y-x-(q[1]-q[0])<8,f'{who}: an opening window runs into a wall at {q}'
        T.append((*q,k))
    t=l0
    for x,y,k in sorted(T)+[(l1,l1,None)]:
        assert x>t-1.5,f'{who}: parts of the window overlap at {x:.1f}'
        if x-t>=12:K['pane'].append((t,x))
        elif x-t>.05:K['jamb'].append((t,x))             # too narrow for glass
        if k:K[k].append((max(x,t),y));t=y
    return K
class Plan:
    def __init__(s,name,floor=None):
        D=s.D=json.load(open(f'{H}/{name}.json',encoding='utf8'));s.name=D['name'];s.file=name;s.H=float(D.get('height',305));s.W,s.O,s.R,s.G=D['walls'],D['openings'],D['rooms'],D['glass'];s.floor=int(floor or s.G['floor'])
        # the sides with glass: wall = the side of the home (west, east, north, south), at = place of the glass. An older file has one side, given by x
        s.sides=[dict(q) for q in s.G['sides']] if 'sides' in s.G else [dict(side=s.G['side'],wall='east' if s.G['x']>D['size'][0]/2 else 'west',at=s.G['x'],shift=s.G.get('shift',0))]
        for q in s.sides:q['up']=q['wall'] in('west','east');q['sign']=1 if q['wall'] in('east','south') else -1;q['yaw']={'west':-90,'east':90,'north':0,'south':180}[q['wall']];q['low']=q['wall'] in('east','north')      # low: seen from inside, the left end is the lower number
        s.east=s.sides[0]['wall']=='east'
        s.blocks=[w['box'] for w in s.W.values()]+([D['column']] if D.get('column') else [])
        s.holes=[]
        for k,q in s.O.items():
            b=s.W[q['wall']]['box'];s.holes.append([b[0],b[1],q['from'],q['to'],q['top']] if s.upright(q['wall']) else [q['from'],q['to'],b[2],b[3],q['top']])
    def upright(s,w):b=s.W[w]['box'];return b[1]-b[0]<b[3]-b[2]            # wall runs along y
    def solid(s,x,y,z):
        return any(b[0]<x<b[1] and b[2]<y<b[3] for b in s.blocks) and not any(h[0]<x<h[1] and h[2]<y<h[3] and z<h[4] for h in s.holes)
    def shell(s):
        """Points and outside faces of all walls together: no faces inside the walls, none where two walls meet."""
        def lines(i,extra=()):
            o=[]
            for v in sorted([b[k] for b in s.blocks for k in(i,i+1)]+[h[k] for h in s.holes for k in(i,i+1)]+list(extra)):
                if not o or v-o[-1]>.02:o.append(v)
            return o
        A=[lines(0),lines(2),sorted({0.,s.H}|{float(h[4]) for h in s.holes})];n=[len(a)-1 for a in A];C=set()
        for i in range(n[0]):
            for j in range(n[1]):
                for k in range(n[2]):
                    if s.solid(*[(a[t]+a[t+1])/2 for a,t in zip(A,(i,j,k))]):C.add((i,j,k))
        P={};V=[];F=[]
        def p(*t):
            if t not in P:P[t]=len(V);V.append(tuple(a[q] for a,q in zip(A,t)))
            return P[t]
        for i,j,k in C:
            for d,q in(((-1,0,0),((0,0,0),(0,0,1),(0,1,1),(0,1,0))),((1,0,0),((1,0,0),(1,1,0),(1,1,1),(1,0,1))),((0,-1,0),((0,0,0),(1,0,0),(1,0,1),(0,0,1))),((0,1,0),((0,1,0),(0,1,1),(1,1,1),(1,1,0))),((0,0,-1),((0,0,0),(0,1,0),(1,1,0),(1,0,0))),((0,0,1),((0,0,1),(1,0,1),(1,1,1),(0,1,1)))):
                if (i+d[0],j+d[1],k+d[2]) not in C:F.append(tuple(p(i+a,j+b,k+c) for a,b,c in q))
        return V,F
    def stretches(s):
        """Free pieces of the outer walls: (from, to, the room behind it, the side of the tower)."""
        out=[]
        for q in s.sides:
            k=2 if q['up'] else 0;g=q['at']+5*q['sign'];full=[float(v) for v in q.get('span',(0,s.D['size'][1 if q['up'] else 0]))];Y=sorted(set(full)|{float(b[i]) for b in s.blocks for i in(k,k+1) if full[0]<b[i]<full[1]});o=[];at=(lambda v:(g,v)) if q['up'] else (lambda v:(v,g))
            for a,c in zip(Y,Y[1:]):
                if c-a<.05 or s.solid(*at((a+c)/2),150):continue
                if o and abs(o[-1][1]-a)<.05:o[-1][1]=c
                else:o.append([a,c])
            def room(v):return min(((max(b[k]-v,v-b[k+1],0),i) for i,r in enumerate(s.R.values()) for b in r['boxes'] if min(abs(b[2-k]-q['at']),abs(b[3-k]-q['at']))<30))[1]      # the nearest, as the middle may lie in a wall
            out+=[(a,c,list(s.R.values())[room((a+c)/2)],q) for a,c in o]
        return out
    def ledges(s,a,c,q):                                     # the ledge under a stretch of windows, without the places where a counter or a tall cabinet stands up to the glass ("gap")
        o=[];t=a
        for g0,g1 in sorted(q.get('gap',[])):
            if g1<=a or g0>=c:continue
            if g0-t>.5:o.append((t,float(g0)))
            t=max(t,float(g1))
        return o+([(t,c)] if c-t>.5 else [])
    # ---------------------------------------------------------------- windows. They run from left to right for someone inside, starting at the left end of a stretch
    def start(s,a,c,q=None):return a if (q or s.sides[0])['low'] else c
    def put(s,a,c,q):v=s.start(a,c,q);return (q['at'],v,q['yaw']) if q['up'] else (v,q['at'],q['yaw'])      # x, y and turn of the left end, as the kit wants it
    def pos(s,v,q=None):                                     # place on that side of the tower, in cm from its left corner seen from outside
        q=q or s.sides[0];u=cw.J['sides'][q['side']]['unreal'];assert (u['axis']=='y')==q['up'],(q['side'],'runs the other way');return (s.D['at'][u['axis']]+v-u['from'])*u['direction']-q.get('shift',0)
    def windows(s,a,c,q=None):
        q=q or s.sides[0];e=q.get('corner',{});l,r=('low','high') if q['low'] else ('high','low');f=[float(v) for v in q.get('span',(0,s.D['size'][1 if q['up'] else 0]))]
        end=dict(low=e.get('low',0) if abs(a-f[0])<.1 else 0,high=e.get('high',0) if abs(c-f[1])<.1 else 0);K=arrange(q['side'],s.floor,s.pos(s.start(a,c,q),q),c-a,corner=(end[l],end[r]),who=f"{s.name} {q['side']} floor {s.floor}")
        if s.D.get('endposts'):                              # a thin post where glass meets a wall, as in the units we have
            L=c-a
            for i,(x,y) in enumerate(K['pane']):
                if x<.1:K['jamb'].append((0.,2.5));x=2.5
                if y>L-.1:K['jamb'].append((L-2.5,L));y=L-2.5
                K['pane'][i]=(x,y)
        return K
    def sets(s):                                             # floors of this home, grouped by the same windows
        o={}
        for f in s.G['floors']:o.setdefault(json.dumps([P.windows(a,c,q) for P in [Plan(s.file,f)] for a,c,_,q in P.stretches()]),[]).append(f)
        return list(o.values())
    def doors(s):
        """Where every swinging door hangs and which leaf and frame it needs: the rules of doors/openings.py, for the openings of a plan file."""
        import math;CT,LIN,GAP=1.8,2.,.3;o={}
        for n,q in s.O.items():
            if 'swings' not in q:continue
            b=s.W[q['wall']]['box'];up=s.upright(q['wall']);w0,w1=(b[0],b[1]) if up else (b[2],b[3]);k=1 if up else 0;e=q.get('frame')=='entry';g=1 if q['hinge']=='from' else -1;t={'north':-1,'south':1,'west':-1,'east':1}[q['swings']]
            assert (q['swings'] in('north','south'))!=up,(n,'swings along its wall')
            yaw={(0,1):0,(0,-1):180,(1,1):90,(1,-1):-90}[k,g];op={'north':-90,'south':90,'west':180,'east':0}[q['swings']];h=1 if (op-yaw)%360<180 else -1
            swing=(w1 if t>0 else w0)+t*CT;far=(w0 if t>0 else w1)-(0 if e else t*CT);span=q['to']-q['from'];pair=bool(q.get('pair'));want=(span/2-LIN-GAP-GAP/2) if pair else span-2*LIN-2*GAP
            w=min((71.5,72.,81.5,86.1,86.8,88.9),key=lambda v:abs(v-want));w=w if abs(w-want)<.35 else round(want,1);top=round(q['top']-LIN-GAP,1);depth=round(abs(swing-far),1);kind='Entry' if e else 'White'
            for m in((1,-1) if pair else (g,)):               # a pair is two doors, each with its own half of the frame
                yaw={(0,1):0,(0,-1):180,(1,1):90,(1,-1):-90}[k,m];h=1 if (op-yaw)%360<180 else -1;hinge=q['from']+LIN+GAP if m>0 else q['to']-LIN-GAP;xy=[0,0];xy[k]=round(hinge,2);xy[1-k]=round(swing,2);r='R' if h>0 else 'L'
                o[n+({1:'_a',-1:'_b'}[m] if pair else '')]=dict(x=xy[0],y=xy[1],yaw=yaw,open=yaw+(op-yaw+180)%360-180,leaf=f'{kind}_{round(w*10)}_{r}',frame=f'{kind}_{round(w*10)}_{round(depth*10)}_{r}'+('_Pair' if pair else ''),pair=n if pair else '',starts=not e and any(r_ and s.R[r_]['kind']=='bed' or r_=='Den' for r_ in q.get('between',[])) and not any(r_ and s.R[r_]['kind'] in('bath','closet') for r_ in q.get('between',[])),spec=dict(w=w,top=top,h=h,entry=e,depth=depth,pair=pair))
        return o
    def missing(s):                                          # leaves and frames that doors/fbx does not have yet, for doors/door_models.py (DOORPLAN)
        F=H+'/../doors/fbx/';D=s.doors().values();return dict(leaves={d['leaf']:d['spec'] for d in D if not os.path.exists(F+f"SM_B_Leaf2_{d['leaf']}.fbx")},frames={d['frame']:d['spec'] for d in D if not os.path.exists(F+f"SM_B_DoorStop_{d['frame']}.fbx")})
    def check(s):
        bad=[];hit=lambda a,b:min(a[1],b[1])-max(a[0],b[0])>.6 and min(a[3],b[3])-max(a[2],b[2])>.6
        for r,q in s.R.items():
            for b in q['boxes']:
                for k,w in s.W.items():
                    if not w.get('column') and hit(b if not s.D.get('grown') else [b[0]+4.6,b[1]-4.6,b[2]+4.6,b[3]-4.6],w['box']):bad.append(f'room {r} runs into wall {k}')
                if s.D.get('column') and hit(b,s.D['column']) and not 'Bedroom' in r:bad.append(f'room {r} runs into the column')
        for o,q in s.O.items():
            b=s.W[q['wall']]['box'];a,c=b[2:] if s.upright(q['wall']) else b[:2]
            if o not in s.W[q['wall']].get('openings',[]) or not a<=q['from']<q['to']<=c:bad.append(f'opening {o} is not in its wall')
            m=(q['from']+q['to'])/2;p=[(x,m) for x in(b[0]-3,b[1]+3)] if s.upright(q['wall']) else [(m,y) for y in(b[2]-3,b[3]+3)]
            if any(s.solid(x,y,100) for x,y in p):bad.append(f'opening {o} is blocked by another wall')
        for a,c,_,q in s.stretches():s.windows(a,c,q)
        return bad
if __name__=='__main__':
    for n in sys.argv[1:] or ['L10']:
        P=Plan(n);print(n,'fine' if not P.check() else P.check(),'| floor',P.floor)
        for a,c,r,q in P.stretches():print('  glass',q['side'],'from',a,'to',c,{k:[(round(x,1),round(y,1)) for x,y in v] for k,v in P.windows(a,c,q).items()})
