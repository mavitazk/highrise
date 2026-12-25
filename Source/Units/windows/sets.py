"""Which windows every furnished unit needs on each of its floors, from the list homes/windows.json. Plain Python: python Source/Units/windows/sets.py  prints them and holds the ones we have against the list.
sets(unit) -> [(floors, stretches or None)]; None = the windows the unit has already. A stretch = (x, y, turn, L, W) as in the unit's model script."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../homes',H+'/../layouts'];import check_windows as cw,plan
cw.built();SHIFT={}
for u,f,side,n,g,d,e in cw.compare()[1]:SHIFT.setdefault((u,side),d)
UNITS=[u for u in cw.WALLS if u!='U03']
ENDS={'U02':[(0,7.2),(6.9,0),(0,0),(0,0),(0,4.9)]}           # U02: posts that hide the ends of its concrete between two rooms, left and right
def floors(u):return [f for q in cw.HOMES['models'][u]['plans'] for f in range(cw.HOMES['plans'][q]['floors'][0],cw.HOMES['plans'][q]['floors'][1]+1)]
def at(u,f):
    full=[b-a for q in cw.WALLS[u] for a,b in q[3].get('panel',()) if 1<a and b<q[2]-1];width=sum(full)/len(full) if full else plan.PANEL;o=[]
    for n,(side,p,L,W,x,y,r) in enumerate(cw.WALLS[u]):
        J=W.get('jamb',());end=[max([b-a for a,b in J if (a<.1 if k==0 else b>L-.1)] or [0]) for k in(0,1)]
        # the post at a corner of the tower stays; it is wider than the strip beside a panel
        p0=p-SHIFT[u,side];c=[end[0] if p>3740 else 0.,end[1] if p-L<100 else 0.]
        c=[max(q) for q in zip(c,ENDS.get(u,[(0,0)]*9)[n])]
        K=plan.arrange(side,f,p0,L,width,c,f'{u} {f} {side}')
        for i,(a,b) in enumerate(K['pane']):                     # a thin post where glass meets a wall, as in the windows we have
            if a<.1:K['jamb'].append((0.,2.5));a=2.5
            if b>L-.1:K['jamb'].append((L-2.5,L));b=L-2.5
            K['pane'][i]=(a,b)
        m=cw.MOVED.get(u,(0,0));o.append((round(x-m[0],3),round(y-m[1],3),r,L,K))
    return o
def sets(u):
    have=cw.PAN['built'][u];o={}
    for f in floors(u):o.setdefault(json.dumps(at(u,f)),[]).append(f)
    return [(fl,None if cw.PAT[fl[0]]==have else json.loads(k)) for k,fl in o.items()]
if __name__=='__main__':
    for u in UNITS:
        print(u,[(fl,'has' if k is None else 'new') for fl,k in sets(u)])
        for f in floors(u):
            if cw.PAT[f]!=cw.PAN['built'][u]:continue
            for (side,p,L,W,*_),(_,_,_,_,K) in zip(cw.WALLS[u],at(u,f)):
                for k in('panel','sash','mull'):
                    A,B=sorted(W.get(k,())),sorted(K[k]);far=max([abs(sum(a)/2-sum(b)/2) for a,b in zip(A,B)] or [0])
                    if len(A)!=len(B) or far>9:print('  LOOK',u,f,side,k,'have',A,'list',[tuple(round(v,1) for v in b) for b in B])
            break
