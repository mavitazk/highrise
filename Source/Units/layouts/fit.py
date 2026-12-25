"""Finds how far a home is shifted along its side of the tower: the panels of the website's drawing against the window list. fit(side, floor, panels in cm from the home's corner, place of that corner) -> shifts that fit, best first."""
import plan
cw=plan.cw
def fit(side,floor,P,at,n=3):
    u=cw.J['sides'][side]['unreal'];w=[(a+b)/2-.6 for a,b in cw.wall(side,floor)['panel']];o=[]
    for s in range(-230,231):
        e=[min(((at+p-u['from'])*u['direction']-s-m for m in w),key=abs) for p in P];o.append((round(max(map(abs,e)),1),abs(s),s))
    return [(s,e) for e,_,s in sorted(o)[:n]]
if __name__=='__main__':
    print({f:p for f,p in cw.PAT.items() if f>52})
    T=dict(p5304=('5th',53,.7195,54,1,[535.5,788.5,1299.5],849+14),p5305=('5th',53,.7425,56,1,[165,650,895],1826+14),p5405=('5th',54,.788,86,1,[414,645,1110.5],1826+14))
    for n,(sd,f,s,x0,g,P,at) in T.items():
        q=[(p-x0)*s for p in P];print(n,[round(v) for v in q],[(d,fit(sd,f,q,at+d,2)) for d in(-20,-10,0,10,20)])
