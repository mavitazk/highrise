"""Checks homes.json. Needs no Unreal: python Source/Units/homes/check_homes.py
It finds wrong floors, places and sizes. Whether the rooms inside match was judged by eye, plan beside plan (2026-12-24).
Add -web to compare it with the website's floor map as it is today (reads one public file, saves nothing)."""
import json,os,sys
from collections import Counter,defaultdict
H=os.path.dirname(os.path.abspath(__file__));D=json.load(open(H+'/homes.json',encoding='utf8'));P,M,L=D['plans'],D['models'],D['levels'];bad=[]
def need(ok,*t):
 if not ok:bad.append(' '.join(map(str,t)))
def homes(n):p=P[n];return[f"{f}{p['number']}" for f in range(p['floors'][0],p['floors'][1]+1)]
def area(q):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])))/2
def inside(q,x,y):
 r=False
 for a,b in zip(q,q[1:]+q[:1]):
  if (a[1]>y)!=(b[1]>y) and x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]):r=not r
 return r
# 1 every home once, no gaps in the numbers
C=Counter(h for n in P for h in homes(n));need(all(v==1 for v in C.values()),'twice:',[h for h,v in C.items() if v>1])
F=defaultdict(dict)
for n in P:
 for h in homes(n):F[int(h[:2])][h[2:]]=n
need(sorted(F)==[39,*range(41,59)],'floors',sorted(F))
for f,h in F.items():need(sorted(h)==['%02d'%i for i in range(1,len(h)+1)],'numbers on floor',f,sorted(h))
need(len(C)==191,'homes',len(C))
# 2 no two homes of one floor overlap, and every label is in its home
seen=set()
for f,h in F.items():
 k=tuple(sorted(h.items()))
 if k in seen:continue            # floors with the same homes need testing once
 seen.add(k)
 for y in range(5,1000,12):
  for x in range(5,1000,12):
   w=[k for k,n in h.items() if inside(P[n]['outline'],x+.3,y+.3)]
   if len(w)>1:need(False,'floor',f,'overlap',w,x,y);break
for n,p in P.items():need(inside(p['outline'],*p['label']) and p['bedrooms']>0,'label or type',n)
# 3 every model: known plans, one floor each time, and standing where those homes are
S=3659/1000;T=3845                       # the website's square is about 36.6 m wide by its own floor areas; our tower is 38.45 m, so measure from the nearest side
used=Counter(n for m in M.values() for n in m['plans']);need(all(v==1 for v in used.values()),'plan with two models',used)
def off(a0,a1,b0,b1):
 """How far the model's middle is from the home's, in cm, along one side of the tower. A home at the windows of a side is measured from that side. For one in the middle, the extra 1.86 m of our tower may be on either side of it, so only what goes beyond that counts."""
 d=(a0+a1-b0-b1)/2;G=T-3659
 if b0<20:return d
 if b1>3639:return d-G
 return min(d,0) or max(d-G,0)
far={};size={}
for k,m in M.items():
 need(m['level'] in L,'level',k);x0,x1,y0,y1=m['area']
 for n in m['plans']:
  need(n in P,k,'unknown plan',n)
  if n not in P:continue
  q=P[n]['outline'];xs=[p[0]*S for p in q];ys=[(1000-p[1])*S for p in q]
  d=(round(off(x0,x1,min(xs),max(xs))),round(off(-y1,-y0,min(ys),max(ys))));far[k+' '+n]=d;need(max(map(abs,d))<60,k,'stands',d,'cm from',n)
  z=(round(x1-x0-max(xs)+min(xs)),round(y1-y0-max(ys)+min(ys)));size[k+' '+n]=z;need(max(map(abs,z))<160,k,'is',z,'cm wider and deeper than',n)
B=list(M.items())      # the areas are loose rectangles around units with corners, so a small overlap is normal
for i,(a,m) in enumerate(B):
 for b,n in B[i+1:]:
  if m['level']==n['level']:
   p,q=m['area'],n['area'];dx=min(p[1],q[1])-max(p[0],q[0]);dy=min(p[3],q[3])-max(p[2],q[2]);need(min(dx,dy)<170 or 'except' in m or 'except' in n,a,'and',b,'overlap',dx,dy)
# 4 the window panels: every floor from 41 has one pattern, and which built homes have the windows of their floor
N=D['panels'];G={f:k for k in 'ABC' for f in N[k]['floors']};need(sorted(G)==list(range(41,59)) and sum(len(N[k]['floors']) for k in 'ABC')==18,'panel patterns per floor',sorted(G))
ALL=[k for k,m in M.items() if m.get('windows')=='all'];need(sorted([*N['built'],*ALL])==sorted(M) and set(N['built'].values())<=set('ABC'),'panels: units',sorted(N['built']))
ok={k:[h for n in m['plans'] if n in P for h in homes(n) if k in ALL or G.get(int(h[:2]))==N['built'].get(k)] for k,m in M.items()}
built=[h for m in M.values() for n in m['plans'] if n in P for h in homes(n)]
print(len(P),'plans,',len(C),'homes,',len(F),'floors;',len(M),'models give',len(built),'homes')
print('model against home, cm to the right and up:',far)
print('model minus home, cm wide and deep:',size)
print('homes with the windows of their floor:',sum(map(len,ok.values())),'|',', '.join(k+' '+'/'.join(h[:2] for h in v) for k,v in ok.items()))
for k,m in M.items():
 c=L[m['level']]['corridor'];h=[x for n in m['plans'] if n in P for x in homes(n)]
 if not h:continue
 d=[x for x in h if c and c[0]<=int(x[:2])<=c[1]];print(' ',k,h[0]+(' to '+h[-1] if len(h)>1 else ''),'| front door opens from the corridor on:',', '.join(d) or 'none, there is no corridor on this level')
# the short list for the apartment: up to date, no name or number twice on a floor, every unit with a tag of its own and lights that do not overlap a neighbour on the same floor (the wall between 12 and 13 has a step: their borders overlap, "except" gives each its own part of that corner)
sys.path.insert(0,H);sys.dont_write_bytecode=True;import make_list;R=make_list.make(D);O=make_list.OUT
need(os.path.exists(O) and open(O,encoding='utf8').read()==make_list.text(R),'the short list is old: run make_list.py')
for w,F in(('name',lambda u,f:u['names']),('number',lambda u,f:[u['homes'][f]])):
 for x,n in Counter((f,y) for u in R['units'] for f in u['homes'] for y in F(u,f)).items():need(n==1,w,x,'is there',n,'times')
for u in R['units']:
 if 'spot' not in u:continue
 b=u['border'];need(b[0]+60<u['spot'][0]<b[1]-60 and b[2]+30<u['spot'][1]<b[3]-30,'you arrive outside',u['key']);v=[w for w in R['units'] if 'spot' not in w and w['button']==u['button']];need(len(v)==1,'the button of',u['key'],'is not there')
need(len({u['tag'] for u in R['units']})==len(R['units']),'two units with the same tag')
def parted(u,v):      # the two "except" corners together cover the whole overlap
 a,b,p,q=u['border'],v['border'],u.get('except'),v.get('except')
 x=max(a[0],b[0]),min(a[1],b[1]);y=max(a[2],b[2]),min(a[3],b[3])
 if p or q:      # one home leaves the whole corner to the other (4102 and 4103)
  if any(r and r[0]<=x[0] and r[1]>=x[1] and r[2]<=y[0] and r[3]>=y[1] for r in(p,q)):return True
 if not p or not q:return False
 lo,hi=sorted((p,q),key=lambda r:r[2])
 return all(r[0]<=x[0] and r[1]>=x[1] for r in(p,q)) and lo[2]<=y[0]+10 and lo[3]==hi[2] and hi[3]>=y[1]
def at(w):q=M[w['key']]['area'];return (q[0],q[2]) if 'spot' in w else {'L10':(0,937.6),'U03':(55.3,-329)}.get(w['key'],(0,0))      # a home from a plan file starts at its own corner, the older ones at the corner of the tower
for i,u in enumerate(R['units']):
 for v in R['units'][:i]:
  a,b=[[b+at(w)[j//2] for j,b in enumerate(w['border'])] for w in(u,v)];U,V=[{'border':[b+at(w)[j//2] for j,b in enumerate(w['border'])],**({'except':[b+at(w)[j//2] for j,b in enumerate(w['except'])]} if 'except' in w else {})} for w in(u,v)];need(parted(U,V) or u['built']!=v['built'] or not set(u['homes'])&set(v['homes']) or min(a[1],b[1])-max(a[0],b[0])<=30 or min(a[3],b[3])-max(a[2],b[2])<=30,'borders overlap:',u['key'],v['key'])
print('apartment now:',sum(len(u['homes']) for u in R['units']),'homes; exceptions until the moves are done:',', '.join(k for k in D['today'] if k!='about') or 'none','; with an old place:',', '.join(k for k in D['old_place'] if k!='about'))
if '-web' in sys.argv:
 import urllib.request,gzip
 r=urllib.request.urlopen(urllib.request.Request('(address left out)',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read();r=gzip.decompress(r) if r[:2]==b'\x1f\x8b' else r
 W={json.loads(p['name'])['name']:(p['bedroom_count'],p['bathroom_count']) for p in json.loads(r)['data']['floor_plans']}
 for n,v in W.items():need(n in P and (P[n]['bedrooms'],P[n]['baths'])==v,'website differs:',n,v)
 print('website today:',len(W),'plans on its map; not on it:',sorted(set(P)-set(W)))
print('PASS' if not bad else 'WRONG\n '+'\n '.join(bad));sys.exit(bool(bad))
