"""G: fixed room parts for U02, in Unreal room centimetres (X, Y, Z above floor). Blender 5.2 background.
blender -b --factory-startup -P g_rooms.py [-- NAME ...]"""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_a=sys.argv;exec(open(D+'/b_build.py',encoding='utf-8').read().split('ALL=dict(')[0])
K=1/2.54
class R(Item):                                             # all inputs in UE cm; y is mirrored for Blender
    def raw(s,v,f,m,smooth=True,mods=(),xf=None):          # closed shapes always face outward
        if s.mx:xf=Matrix.Diagonal((-1,1,1,1))@(xf or Matrix())
        e={}
        for p in f:
            for i,a in enumerate(p):k=(min(a,p[i-1]),max(a,p[i-1]));e[k]=e.get(k,0)+1
        if all(n==2 for n in e.values()):
            q=[Vector(c) for c in v];o=q[0]
            if sum((q[p[0]]-o).dot((q[p[i]]-o).cross(q[p[i+1]]-o)) for p in f for i in range(1,len(p)-1))*(xf.determinant() if xf else 1)<0:f=[tuple(p)[::-1] for p in f]
        return super().raw(v,f,m,smooth,mods,xf)
    mx=False                                               # True mirrors the parts that follow left to right
    def b(s,x0,x1,y0,y1,z0,z1,m,bev=.15,rz=0,at=(0,0,0)):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1));xf=Matrix.Translation((at[0]*K,-at[1]*K,at[2]*K))@Matrix.Rotation(-math.radians(rz),4,'Z')
        return s.box(x0*K,-y1*K,z0*K,x1*K,-y0*K,z1*K,m,min(bev,.45*min(x1-x0,y1-y0,z1-z0))*K,xf)
    def r(s,P,m,n=16):return s.rod([(x*K,-y*K,z*K,q*K) for x,y,z,q in P],m,n)
    def l(s,prof,m,x=0,y=0,z=0,n=48,sx=1,sy=1):return s.lathe([(max(a,.003)*K,(c+z)*K) for a,c in prof],m,n,x*K,-y*K,sx,sy)
    def poly(s,P,z0,z1,m,bev=.1):                          # extruded polygon
        Q=[(x*K,-y*K) for x,y in P];ar=sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(Q,Q[1:]+Q[:1]))
        if ar<0:Q=Q[::-1]
        n=len(Q);return s.raw([(x,y,z0*K) for x,y in Q]+[(x,y,z1*K) for x,y in Q],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,False,[('BEVEL',dict(width=bev*.01,segments=2))] if bev else [])
    def oval(s,S,m,n=72):                                  # sections (z,cx,cy,a,b,e): superellipse half widths a in x, b in y
        L=[]
        for z,cx,cy,a,c,e in S:
            f=sq(a,c,e);L.append([((cx+f(i/n)[0])*K,-(cy-f(i/n)[1])*K,z*K) for i in range(n)])
        return s.rings(L,m)
# ------------------------------------------------------------------ ledge
def ledge():
    s=R('SM_B_Ledge');Z=55.95;T=54.1;S0,R0=3.91,2.46;fy=-S0;fx=R0;ky=-23.8;kx=22.3;g=.07;P='S_U02_Wall'
    south=[(None,373.6),(435.5,789.5),(804.2,1157.4)];ret=[(None,-595.0),(-613.3,-966.6)]
    for a,c in south:
        s.poly([(-10.6 if a is None else a,fy+g),(c,fy+g),(c,9.5),(-10.6 if a is None else a,9.5)],T,Z,'S_U02_Ledge',.12)
        s.poly([(kx,ky),(c,ky),(c,fy-g),(fx+g,fy-g)] if a is None else [(a,ky),(c,ky),(c,fy-g),(a,fy-g)],T,Z,'S_U02_Ledge',.25)
        x0=kx-.1 if a is None else a;s.b(x0,c,ky+.35,ky+6,50,T+.05,P,0);s.b(x0-4,c,fy-1,fy+1,T-.3,Z-.5,'S_U02_LedgeEdge',0)
    for a,c in ret:
        s.b(-10.7,fx-g,-3.7 if a is None else a,c,T,Z,'S_U02_Ledge',.12)
        s.poly([(fx+g,fy-.35),(kx-.25,ky-.1),(kx-.25,c),(fx+g,c)] if a is None else [(fx+g,a),(kx,a),(kx,c),(fx+g,c)],T,Z,'S_U02_Ledge',.25)
        y0=ky+.1 if a is None else a;s.b(kx-6,kx-.35,y0,c,50,T+.05,P,0);s.b(fx-1,fx+1,y0+5,c,T-.3,Z-.5,'S_U02_LedgeEdge',0)
    # no shade cords (the owner, 2026-12-25)
    s.finish()
# ------------------------------------------------------------------ bathrooms
W5='S_U02_Cabinet2';QZ='S_U02_QuartzGrey';GM='S_U02_Gunmetal';ST='S_U02_Nickel';PO='S_U02_Porcelain';TW='S_U02_TileWall';TF='S_U02_TileFloor'
def vanity(s,x0,x1,yw,xs,paper=None,d=53):
    y1=yw+d;c0,c1=x0+1,x1-1;T0,T1=79.,87.;sw,sd=24.5,16.;cy=yw+30
    s.b(c0,c1,yw,y1-2.2,33,69,W5,.1);[s.b(*q,68.9,T0,W5,0) for q in((c0,c0+2,yw,y1-2.2),(c1-2,c1,yw,y1-2.2),(c0+2,c1-2,yw,yw+2),(c0+2,c1-2,y1-4.2,y1-2.2))]
    a,c=c0,c1;dw=33.;F=y1-2.2                                 # fronts: drawers, two doors, drawers
    def front(p,q,z0,z1):s.b(p+.15,q-.15,F,F+1.9,z0+.15,z1-.15,W5,.12)
    def pull(x,z,vert,L):
        e=F+1.9
        if vert:s.b(x-.55,x+.55,e+2.2,e+3.3,z-L/2,z+L/2,GM,.15);[s.b(x-.55,x+.55,e,e+2.4,z+k*(L/2-.55)-.55,z+k*(L/2-.55)+.55,GM,.05) for k in(-1,1)]
        else:s.b(x-L/2,x+L/2,e+2.2,e+3.3,z-.55,z+.55,GM,.15);[s.b(x+k*(L/2-.55)-.55,x+k*(L/2-.55)+.55,e,e+2.4,z-.55,z+.55,GM,.05) for k in(-1,1)]
    for p in(a,c-dw):
        for z0,z1 in((33,56),(56,T0)):front(p,p+dw,z0,z1);pull(p+dw/2,z1-7,False,18)
    m=(a+c)/2;front(a+dw,m,33,T0);front(m,c-dw,33,T0);pull(m-4.5,62,True,18);pull(m+4.5,62,True,18)
    for q in((x0,xs-sw,yw,y1),(xs+sw,x1,yw,y1),(xs-sw,xs+sw,yw,cy-sd),(xs-sw,xs+sw,cy+sd,y1)):s.b(*q,T0,T1,QZ,0)
    s.b(x0,x1,yw,yw+2,T1,T1+10,QZ,.1)
    e=1.2;zb=71.;s.b(xs-sw-e,xs+sw+e,cy-sd-e,cy+sd+e,zb-e,zb,PO,.1)                        # undermount basin
    for q in((xs-sw-e,xs-sw+.4,cy-sd-e,cy+sd+e),(xs+sw-.4,xs+sw+e,cy-sd-e,cy+sd+e),(xs-sw,xs+sw,cy-sd-e,cy-sd+.4),(xs-sw,xs+sw,cy+sd-.4,cy+sd+e)):s.b(*q,zb-e,T1-1.6,PO,.1)
    s.l([(3.2,0),(3.2,.35),(2.6,.5),(2.4,.3),(.01,.3)],ST,xs,cy-2,zb,32)
    fy=yw+9.5;s.b(xs-2.3,xs+2.3,fy-2.3,fy+2.3,T1,T1+16.5,ST,.25);s.b(xs-2.3,xs+2.3,fy-1,fy+14,T1+11.6,T1+14.2,ST,.25);s.b(xs-2.1,xs+2.1,fy-2.2,fy+7.5,T1+17.3,T1+18.3,ST,.2);s.b(xs-1,xs+1,fy-1,fy+1,T1+16.4,T1+17.4,ST,.05)
    if paper:                                              # holder on the side of the cabinet
        g=paper;x=c0 if g<0 else c1;y=y1-13;q=lambda a:x+g*a # paper: -1 left end, 1 right end
        s.b(q(0),q(1),y-2.5,y+2.5,63,68,GM,.2);s.b(q(.5),q(7.5),y-.6,y+.6,65,66.2,GM,.1);s.r([(q(7),y,65.6,.6),(q(7),y,58,.6)],GM);s.r([(q(7),y-5.4,57.5,.55),(q(7),y+5.4,57.5,.55)],GM)
        s.r([(q(7),y-5,56,2.),(q(7),y-5,56,5.4),(q(7),y+5,56,5.4),(q(7),y+5,56,2.)],'S_U02_Paper',40)
def toilet(s,cx,yw):
    s.oval([(0,cx,yw+36,11.5,26,3.2),(1,cx,yw+36,11.8,26.3,3.2),(9,cx,yw+36.5,11.8,26,3),(20,cx,yw+38,13.2,28,2.7),(29,cx,yw+40,16.2,31,2.45),(35,cx,yw+41,18,32.5,2.35),(39.4,cx,yw+41.3,18.4,32.8,2.3),(40.2,cx,yw+41.3,18.1,32.5,2.3)],PO)
    s.b(cx-13,cx+13,yw+1,yw+26,20,40,PO,3)
    s.oval([(40.3,cx,yw+49,18,24.2,2.3),(41,cx,yw+49,18.5,24.7,2.3),(42.2,cx,yw+49,18.5,24.7,2.3),(42.4,cx,yw+49,18.2,24.4,2.3),(42.9,cx,yw+49,18.4,24.6,2.3),(44.2,cx,yw+48.8,18.5,24.7,2.3),(45.1,cx,yw+48.7,17.6,23.8,2.3),(45.5,cx,yw+48.6,14,20,2.2)],PO)
    s.b(cx-12,cx+12,yw+20,yw+26,40.2,43.4,PO,1)
    f=sq(1,1,4.2);L=[]
    for z,a,k in((40,16.6,0),(41,17.2,0),(74.5,19.2,1)):                                    # tank with a softly bowed front
        L.append([((cx+f(i/72)[0]*a)*K,-(yw+10.2-f(i/72)[1]*8.8+(1.6*k*(1-f(i/72)[0]**2) if f(i/72)[1]<0 else 0))*K,z*K) for i in range(72)])
    s.rings(L,PO);L=[]
    for z,a,q in((74.6,19.9,9.4),(75.2,20.3,9.8),(78,20.3,9.8),(78.8,19.7,9.2)):L.append([((cx+f(i/72)[0]*a)*K,-(yw+10.4-f(i/72)[1]*q+(1.8*(1-f(i/72)[0]**2) if f(i/72)[1]<0 else 0))*K,z*K) for i in range(72)])
    s.rings(L,PO);s.l([(2.6,0),(2.6,.5),(2.2,.7),(.01,.7)],ST,cx,yw+11,78.8,28)
def shower(s,o,dep,wid,Wd,Dp,H=257.):
    """o: back corner on the hinge side. dep, wid: unit axes from the back wall to the glass, and from hinges to plumbing."""
    P=lambda d,w,z:(o[0]+dep[0]*d+wid[0]*w,o[1]+dep[1]*d+wid[1]*w,z)
    def B(d0,d1,w0,w1,z0,z1,m,bev=.15):a,c=P(d0,w0,z0),P(d1,w1,z1);s.b(a[0],c[0],a[1],c[1],z0,z1,m,bev)
    J=11.;t=1.2                                             # furred wall that carries the hinges
    B(0,Dp+1.5,0,J-t,0,H,'S_U02_Wall',0);B(t,Dp-1,J-t,J,6,H,TW,0);B(0,t,J-t,Wd,6,H,TW,0);B(t,Dp-1,Wd-t,Wd,6,H,TW,0)
    a,c=J,Wd-t;G=Dp-3.2
    B(t,Dp-5.5,a,c,0,2.4,PO,.1);B(t,t+3,a,c,0,7,PO,.6);B(Dp-7,Dp,a-.0,c,0,8,PO,.6);B(t,Dp-6,a,a+3,0,7,PO,.6);B(t,Dp-6,c-3,c,0,7,PO,.6)
    for k in range(9):q=t+6+k*(Dp-16)/8;B(q,q+1.2,a+4,c-4,2.3,2.62,PO,.08)
    x,y,_=P((t+Dp-6)/2,(a+c)/2,0);s.l([(5.6,0),(5.6,.4),(5.2,.55),(.01,.5)],ST,x,y,2.6,36);[s.l([(.55,0),(.55,.08)],'S_U02_LedgeEdge',x+3*cos(i*pi/4),y+3*sin(i*pi/4),3.1,10) for i in range(8)]
    dw=60.;e=a+dw                                           # door next to the hinges, then a fixed pane
    B(G,G+1,a+.6,e-.2,9,209,'S_U02_ShowerGlass',.05);B(G,G+1,e+.2,c-.6,8.3,209,'S_U02_ShowerGlass',.05)
    B(G-.8,G+1.8,c-1.6,c,8,209,ST,.1);B(G-.8,G+1.8,e,c,7.9,9.2,ST,.1);B(G+.1,G+.9,e-.25,e+.25,9,209,'S_U02_GlassEdge',0)
    for z in(38,122,190):B(G-1.1,G+2.1,a,a+5.6,z-4.5,z+4.5,ST,.25);B(G-3.6,G+4.6,a-.05,a+.8,z-4.5,z+4.5,ST,.1)
    w=e-7                                                   # pull and towel bar in one piece
    for sg in(1,-1):
        g=G+.5+sg*5.8;pts=[P(g,w,82),P(g,w,103),P(g,w-2,105),P(g,w-40,105)] if sg>0 else [P(g,w,82),P(g,w,105)]
        s.r([(*q,.95) for q in pts],ST,18)
        for q in((w,84),(w-38,105)) if sg>0 else((w,84),(w,103)):s.r([(*P(G+.5,q[0],q[1]),.8),(*P(g,q[0],q[1]),.8)],ST,14)
    m=Dp*.42;zz=208                                         # head and valve on the plumbing wall
    s.r([(*P(m,c+.2,zz),3.),(*P(m,c-.8,zz),3.),(*P(m,c-.8,zz),1.1),(*P(m,c-9,zz+1),1.1),(*P(m,c-15,zz-3),1.1),(*P(m,c-18,zz-8),1.2)],ST,20)
    s.r([(*P(m,c-18,zz-7.5),1.8),(*P(m,c-19,zz-9.5),2.6),(*P(m,c-20,zz-11.5),6.2),(*P(m,c-20.6,zz-13),6.4),(*P(m,c-20.7,zz-13.4),5.8)],ST,36)
    s.r([(*P(m,c+.2,112),7.6),(*P(m,c-.7,112),7.6),(*P(m,c-.9,112),7),(*P(m,c-.9,112),2.4),(*P(m,c-6,112),2.2)],ST,40);s.r([(*P(m,c-4.8,112),.9),(*P(m,c-5.2,100),.8)],ST,14)
def skirt(s,L,h=10.2):
    for x0,x1,y0,y1 in L:s.b(x0,x1,y0,y1,0,h,TF,.1)
def plate(s,ax,p,sd,c,z,w=7.2,h=11.6,k=1,m='S_U02_White'):   # switch (k rockers) or outlet (k=0)
    def B(o0,o1,a,e,z0,z1,m,bev=.08):q=(p+sd*o0,p+sd*o1);s.b(*q,a,e,z0,z1,m,bev) if ax=='x' else s.b(a,e,*q,z0,z1,m,bev)
    W=w+(k-1)*4.6 if k else w;B(0,.55,c-W/2,c+W/2,z-h/2,z+h/2,m,.2)
    if k:
        for i in range(k):q=c+(i-(k-1)/2)*4.6;B(.5,.95,q-1.65,q+1.65,z-3.3,z+3.3,m,.1)
    else:
        B(.5,.75,c-1.7,c+1.7,z-3.4,z+3.4,m,.1)
        for zz in(z-1.7,z+1.7):[B(.74,.8,c+i*.6-.12,c+i*.6+.12,zz-.45,zz+.45,'S_U02_LedgeEdge',0) for i in(-1,1)]
def baths():
    def part(n,fn):s=R('SM_B_Bath'+n);fn(s);s.finish()
    part('2_Vanity',lambda s:vanity(s,880.7,1012.2,-664,948.5,-1));part('2_Toilet',lambda s:toilet(s,841,-664));part('2_Shower',lambda s:shower(s,(649.5,-664),(1,0),(0,1),148.7,92))
    def floor2(s):
        s.b(741.4,1012.4,-664,-515.3,0,.55,TF,0);s.b(921,1012.3,-515.4,-504.5,0,1.1,'S_U02_Quartz',.25)
        skirt(s,[(742,881,-664,-662.8),(742,912,-516.5,-515.3),(1011.2,1012.4,-611,-516)])
    def small2(s):
        s.b(745,808,-519.8,-518.6,118,119.6,ST,.3);[s.b(x-1.4,x+1.4,-518.9,-515.3,117.4,120.2,ST,.2) for x in(747,806)]     # towel bar, as seen in the mirror
        s.b(758,761,-664,-661.4,122,127,ST,.2);s.r([(759.5,-662,126,.6),(759.5,-658.5,126.5,.6)],ST)                          # robe hook
        plate(s,'x',1012.4,-1,-606,108,k=0);plate(s,'y',-515.3,-1,895,112,k=3)
    part('2_Floor',floor2);part('2_Small',small2)
    # main bathroom: same fittings on the modelled layout; no photo, so this room is an assumption
    part('1_Vanity',lambda s:vanity(s,721.1,919,-966.7,820,1));part('1_Toilet',lambda s:toilet(s,969,-966.7));part('1_Shower',lambda s:shower(s,(867.2,-700.3),(0,-1),(1,0),145.2,106))
    def floor1(s):
        s.b(714.9,1012.3,-966.6,-806.4,0,.55,TF,0);s.b(714.9,853,-806.5,-700.4,0,.55,TF,0);s.b(703.5,714.9,-896.8,-805.7,0,1.1,'S_U02_Quartz',.25)
        skirt(s,[(920,1012.3,-966.6,-965.4),(1011.1,1012.3,-965.4,-808),(714.9,852.6,-701.5,-700.3),(714.9,716.1,-796,-701.6),(714.9,716.1,-913,-906),(851.5,852.7,-809,-701.6)])
    def small1(s):plate(s,'x',714.8,1,-912,112,k=2);s.b(1010.6,1011.8,-886,-824,118,119.6,ST,.3);[s.b(1010.4,1012.4,y-1.4,y+1.4,117.4,120.2,ST,.2) for y in(-884,-826)]
    part('1_Floor',floor1);part('1_Small',small1)
# ------------------------------------------------------------------ doors: origin at the hinge, floor; X along the leaf, scaled by the door blueprint
def lever(s,x,side,d,z=100,sc=1.,m=ST):                   # d: direction of the grip along X
    w=lambda a,c,y0,y1,z0,z1,bev=.15:s.b(x+a/sc,x+c/sc,*sorted((y0*side,y1*side)),z0,z1,m,bev)
    w(-2.7,2.7,TH/2,TH/2+.8,z-2.7,z+2.7,.2);w(-1,1,TH/2+.6,TH/2+5.2,z-1,z+1,.2);w(*sorted((-1*d,12.5*d)),TH/2+3.8,TH/2+5.4,z-.95,z+.95,.35)
TH=4.4;LW=99.5;LH=243.          # same outline as SM_DoorLeaf, which the door blueprints scale to each opening
def leaves():
    for nm,m in(('SM_B_LeafWhite','S_U02_Door'),('SM_B_LeafEntry','S_U02_EntryDoor')):
        s=R(nm);sc=.93;s.b(.5,LW,-TH/2,TH/2,1,LH,m,.1);x=LW-6.6/sc
        for q in(1,-1):
            lever(s,x,q,-1,z=104,sc=sc);s.b(x-2.4/sc,x+2.4/sc,*sorted((q*TH/2,q*(TH/2+.7))),87,92,ST,.2)
            if 'Entry' in nm:                              # thin inset line, viewer
                y=q*TH/2;f=(12/sc,LW-12/sc,14,LH-14)
                for a in((f[0],f[1],f[2],f[2]+.7),(f[0],f[1],f[3]-.7,f[3]),(f[0],f[0]+.7/sc,f[2],f[3]),(f[1]-.7/sc,f[1],f[2],f[3])):s.b(a[0],a[1],y-.12,y+.12,a[2],a[3],'S_U02_LedgeEdge',0)
                s.r([(LW/2,y-.1,152,.9),(LW/2,y+q*.4,152,.9)],ST,16)
        for z in(22,116,210):s.r([(-.4/sc,-TH/2-.3,z-5,.75),(-.4/sc,-TH/2-.3,z+5,.75)],ST,12)
        s.finish()
    for nm,d in(('SM_B_LeafFold',0),('SM_B_LeafFoldPull',1)):
        s=R(nm);s.b(.5,LW,-TH/2,TH/2,1,LH,'S_U02_Door',.1)
        if d:[lever(s,LW-5.6/.457,q,-1,z=105,sc=.457) for q in(1,-1)]
        s.finish()
    s=R('SM_B_LeafSlide');s.b(.5,LW,-TH/2,TH/2,1,LH,'S_U02_Door',.1)
    for q in(1,-1):s.b(4,7,*sorted((q*TH/2,q*(TH/2+.5))),84,131,ST,.2);s.b(5,6,*sorted((q*TH/2,q*(TH/2+3))),86,129,ST,.3)
    s.finish()
# ------------------------------------------------------------------ switches, sensors, laundry
def fittings():
    s=R('SM_B_Fittings')
    for a in(('x',1193.8,-1,-520,38,0),('y',-1026.9,1,1163,112,1),('y',-500.7,1,1021.5,112,2),('x',1030.5,1,-560,38,0),('y',-395.5,-1,965,38,0),
     ('x',1193.8,-1,-355,112,2),('y',-21.8,-1,1052,38,0),('x',804.1,1,-263,38,0),('x',20.35,1,-748,38,0),('y',-966.7,1,83,38,0),('y',-613.2,-1,498,112,2),('x',635,-1,-664,112,1),('x',431.8,-1,-940,38,0)):
        ax,p,sd,c,z,k=a;plate(s,ax,p,sd,c,z,k=k)
    y=-395.5;s.b(874,886.5,y-2.4,y,117,127,'S_U02_White',.8);s.b(877,883.5,y-2.6,y-2.3,119.5,124.5,'S_U02_LedgeEdge',.1)   # thermostat
    for x,y,z in((1112,-600,257),(930,-450,257),(330,-790,274),(505,-690,274),(1000,-150,274),(560,-700,274)):s.l([(6.4,0),(6.6,-.6),(6.2,-2.6),(5.2,-3.2),(.01,-3.3)][::-1],'S_U02_White',x,y,z,40)
    s.b(1046,1088,-1033.6,-1028.6,234,239,ST,.4)
    c,D=7.5,'S_U02_Door'                                   # flat white casing around both folding-door closets
    for a,e in((881.7-c,881.7),(1064.6,1064.6+c)):s.b(a,e,-294.4,-292.2,0,233.7+c,D,.15)
    s.b(881.7,1064.6,-294.4,-292.2,233.7,233.7+c,D,.15)
    for a,e in((-724.6-c,-724.6),(-541.8,-541.8+c)):s.b(1192.1,1194.3,a,e,0,233.7+c,D,.15)
    s.b(1192.1,1194.3,-724.6,-541.8,233.7,233.7+c,D,.15)
    for q in((35,75,-750,-749.4),(35,75,-690.6,-690),(35,35.6,-750,-690),(74.4,75,-750,-690)):s.b(*q,273.6,274.3,'S_U02_LedgeEdge',0)   # ceiling access panel
    for q in((2,10.5,-966.9,-965.8),(2,10.5,-614.2,-613),(803.9,805.2,-10.5,-3.5),(1156.6,1157.7,-10.5,-3.5)):s.b(*q,246.5,255.3,'S_U02_LedgeEdge',0)   # close the ends of the shade boxes
    for q in((2,20.6,-968,-966.6),(2,20.6,-613.4,-612.2),(803,804.3,-22,-3.5),(1157.3,1158.5,-22,-3.5)):s.b(*q,246.5,255.3,'S_U02_Wall',0)
    # laundry closet: stacked machines get proper fronts
    x=1211.8;y0,y1=-714.8,-645.9;yc=(y0+y1)/2
    for z in(0,88):
        s.b(x-1.4,x,y0+.5,y1-.5,z+1,z+85,'S_U02_White',.6);s.b(x-1.9,x-1.3,y0+3,y1-3,z+73,z+82,'S_U02_LedgeEdge',.2);s.r([(x-3.6,yc+20,z+77.5,2.4),(x-1.5,yc+20,z+77.5,2.6)],ST,24)
        L=[(x-1.3,23.5),(x-3.6,23.5),(x-4.4,22),(x-4.4,18.4),(x-3,17.6),(x-3,.02)]
        s.r([(a,yc,z+40,q) for a,q in L[:4]],ST,48);s.r([(x-3.9,yc,z+40,18.5),(x-4.0,yc,z+40,18.2),(x-4.6,yc,z+40,9)],'S_U02_BlackGlass',48)
    s.finish()
# ------------------------------------------------------------------ curtains (furniture: Hide removes them)
def curtains():
    s=R('SM_B_Curtains');random.seed(4)
    def panel(t0,t1,b0,b1,m,ph,folds=5,x0=9,amp=3.2,back=None):
        nu,nz=folds*14,40;v=[];f=[]
        for j in range(nz+1):
            q=j/nz;z=246.5-(246.5-56.6)*q;w=q**1.6;a0,a1=t0+(b0-t0)*w,t1+(b1-t1)*w;am=amp*(.75+.45*q)
            for i in range(nu+1):
                u=i/nu;th=2*pi*folds*u+ph+.5*sin(2.2*q+3*u);x=x0+am*sin(th)*(.8+.2*sin(5*u+ph))+1.2*q*sin(3*u+ph);y=a0+(a1-a0)*(u+.018*sin(2*th))
                zz=z+(1.5*abs(sin(3*pi*u+ph)) if j==nz else 0);kick=max(0,(q-.93)/.07);x+=3.2*kick*kick*sin(4*u+ph)
                v.append((x*K,-y*K,zz*K))
                if i and j:c=j*(nu+1)+i;f.append((c-nu-2,c-nu-1,c,c-1))
        s.raw(v,f,m,True,[('SOLIDIFY',dict(thickness=.12*.01))])
    C='M_B_Curtain';panel(-618,-640,-616,-652,C,.3);panel(-640,-648.5,-640,-650,'M_B_CurtainLining',1.1,2,7.5,1.6)
    panel(-737,-759,-740,-774,C,2.0);panel(-820,-838.5,-800,-841,C,.9);panel(-917,-938,-918,-956,C,3.1)
    s.finish()
ALL=dict(ledge=ledge,baths=baths,leaves=leaves,fittings=fittings,curtains=curtains)
if __name__=='__main__' and os.path.basename(_a[_a.index('-P')+1])=='g_rooms.py':
    for n in(_a[_a.index('--')+1:] if '--' in _a else ALL):ALL[n]()
