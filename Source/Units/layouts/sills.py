"""Does anything standing in a home run into a window ledge? sills.py [homes]; prints what does, and how deep in cm. Plan files only, no Unreal."""
import sys,glob,plan
bad=0;N=sys.argv[1:] or [p[:4] for p in sorted(glob.glob('[45][0-9][0-9][0-9].json'))]
for n in N:
    P=plan.Plan(n);D=P.D;e=D['ledge']
    for a,c,r,q in P.stretches():
        k=1 if q['up'] else 0;at=q['at'];inside=1 if q['wall'] in('west','north') else -1      # k: the direction the window runs in
        for x0,x1 in P.ledges(a,c,q):
            band=sorted((at,at+inside*e))
            for m,f in D['fixtures'].items():
                b=f['box'] if isinstance(f,dict) else f;run=(b[2],b[3]) if k else (b[0],b[1]);dep=(b[0],b[1]) if k else (b[2],b[3])
                o=min(run[1],x1)-max(run[0],x0);d=min(dep[1],band[1])-max(dep[0],band[0])
                if o>.5 and d>.3:bad+=1;print(n,q['wall'],m,'is',round(d,1),'cm into the ledge over',round(o,1),'cm')
print(len(N),'homes,',bad,'crossings')
