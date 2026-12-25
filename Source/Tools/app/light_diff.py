"""light_diff.py a.txt b.txt : compares two lists written by Highrise.Check and names every value that differs by more than its small allowance."""
import sys,collections
def read(f):
    R={}
    for l in open(f,encoding='utf-8-sig'):
        n,*v=l.strip().split(';');R[n]={k:[float(x) for x in w.split(',')] for k,w in(q.split('=') for q in v)}
    return R
A,B=read(sys.argv[1]),read(sys.argv[2]);OK=dict(look0=.02,look1=.02,look3=12,look4=.003,sun=.0001,skylight=1,Glow=.03,viewleast=.004,viewmost=.004,haze=.0005);D=collections.defaultdict(list)
print(len(A),'and',len(B),'places; missing',len(set(A)^set(B)),'; not at rest',sum(r.pop('still',[1])[0]==0 for R in(A,B) for r in R.values()))
for n in A:
    for k in set(A[n])|set(B.get(n,{})) if n in B else ():
        a,b=A[n].get(k),B[n].get(k)
        if a is None or b is None or any(abs(x-y)>OK.get(k,max(.001,.004*abs(x))) for x,y in zip(a,b)):D[k].append((n,a,b))
print('all values the same' if not D else 'different:')
for k,v in D.items():print(f'{k} in {len(v)} places, such as',v[:3])
sys.exit(bool(D))
