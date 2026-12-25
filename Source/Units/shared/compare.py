"""python compare.py L10 v22 shared22 : do two records of the map (snap.py) say the same? Prints what differs, split into the unit's own pieces and everything else."""
import sys,json,re,os
R='C:/Users/you/Documents/ChatGPT/Highrise/';C=json.load(open(R+'Source/Units/shared/%s.json'%sys.argv[1]));own=tuple(C['own'])
def rec(t):
    d=json.loads(re.sub(r'\(0x[0-9A-Fa-f]+\) ?','',open(os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/'+C['unit']+'/checks/actors-%s.json'%t).read()));o={}
    for v in d.values():o.setdefault(v[0],[]).append(v)
    return {(k,i):v for k,q in o.items() for i,v in enumerate(sorted(q,key=str))}      # by label: a new actor's internal name differs between runs
def near(a,b):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool):return abs(a-b)<=.02
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(map(near,a,b))
    return a==b
a,b=rec(sys.argv[2]),rec(sys.argv[3]);bad=0
for title,mine in((C['unit'],True),('everything else',False)):
    k=lambda d:{x for x in d if x[0].startswith(own)==mine};A,B=k(a),k(b);ch=[x for x in A&B if not near(a[x],b[x])];bad+=len(ch)+len(A^B)
    print(f'{title}: {len(A)} and {len(B)} pieces, different {len(ch)}, only in the first {sorted(x[0] for x in A-B)}, only in the second {sorted(x[0] for x in B-A)}')
    for x in sorted(ch)[:12]:print('  ',x[0],[(i,p,q) for i,(p,q) in enumerate(zip(a[x],b[x])) if not near(p,q)])
print('RESULT','the same' if not bad else 'DIFFERENT %d'%bad)
