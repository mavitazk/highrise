"""B: U02 furniture rebuilt from the photos. Blender 5.2 background. Inches in, metres out. Front faces -Y, origin at floor centre.
blender -b --factory-startup -P b_build.py [-- NAME ...]"""
import bpy as b,math,os,sys,random
from math import sin,cos,pi
from mathutils import Vector,Matrix,Euler
D=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(D,'fbx-b');I=.0254
b.ops.wm.read_factory_settings(use_empty=True);C=b.context.scene.collection
def M(n):return b.data.materials.get(n) or b.data.materials.new(n)
class Item:
    def __init__(s,name):s.name=name;s.o=[]
    def raw(s,v,f,m,smooth=True,mods=(),xf=None):
        a=b.data.meshes.new('p');a.from_pydata([(xf@Vector(q) if xf else Vector(q))*I for q in v],[],f);a.materials.append(M(m))
        for p in a.polygons:p.use_smooth=smooth
        o=b.data.objects.new('p',a);C.objects.link(o)
        for t,kw in mods:
            d=o.modifiers.new(t,t)
            for k,x in kw.items():setattr(d,k,x)
        s.o.append(o);return o
    def box(s,x0,y0,z0,x1,y1,z1,m,bev=.08,xf=None):
        v=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        return s.raw(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False,[('BEVEL',dict(width=bev*I,segments=2))] if bev else [],xf)
    def rings(s,R,m,cap=(True,True),xf=None,closed=True,smooth=True,mods=()):
        n=len(R[0]);v=[p for r in R for p in r];f=[];e=n if closed else n-1
        for j in range(len(R)-1):
            for i in range(e):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        if cap[0]:f.append(tuple(range(n))[::-1])
        if cap[1]:f.append(tuple((len(R)-1)*n+i for i in range(n)))
        return s.raw(v,f,m,smooth,mods,xf)
    def lathe(s,prof,m,n=64,cx=0,cy=0,sx=1,sy=1,xf=None):
        return s.rings([[(cx+sx*r*cos(2*pi*i/n),cy+sy*r*sin(2*pi*i/n),z) for i in range(n)] for r,z in prof],m,xf=xf)
    def outline(s,fn,prof,m,n=128,xf=None):    # fn(t)->(x,y); prof [(scale,z)]
        return s.rings([[(fn(i/n)[0]*k,fn(i/n)[1]*k,z) for i in range(n)] for k,z in prof],m,xf=xf)
    def rod(s,pts,m,n=14,flat=None):           # pts [(x,y,z,r)] ; flat=(w,h) for square bars
        R=[]
        for j,(x,y,z,r) in enumerate(pts):
            p=Vector((x,y,z));t=(Vector(pts[min(j+1,len(pts)-1)][:3])-Vector(pts[max(j-1,0)][:3])).normalized()
            a=t.cross(Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))).normalized();c=t.cross(a)
            R.append([tuple(p+r*(cos(2*pi*i/n)*a+sin(2*pi*i/n)*c)) for i in range(n)])
        return s.rings(R,m)
    def prism(s,p0,p1,wx,wy,m,bev=.06):        # leg with horizontal ends
        v=[(p[0]+x*wx/2,p[1]+y*wy/2,p[2]) for p in(p0,p1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        return s.raw(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False,[('BEVEL',dict(width=bev*I,segments=2))])
    def cushion(s,w,d,h,m,loc=(0,0,0),rot=(0,0,0),n=5,crown=0,wr=0,seg=36,taper=0,seed=1):
        xf=Matrix.Translation(loc)@Euler([math.radians(q) for q in rot]).to_matrix().to_4x4();idx={};v=[];f=[];N=(seg,seg,max(8,seg//3))
        def pt(k):
            if k in idx:return idx[k]
            u,y,t=[2*i/j-1 for i,j in zip(k,N)];u,y,t=[math.sin(q*pi/2)*.6+q*.4 for q in(u,y,t)]
            q=(abs(u)**n+abs(y)**n+abs(t)**2.6)**(-1/n) if True else 1
            mx=max(abs(u),abs(y),abs(t));q=mx/((abs(u)**n+abs(y)**n+abs(t)**n)**(1/n)) if mx else 1
            X,Y,T=u*q,y*q,t*q;g=max(0,1-X*X)*max(0,1-Y*Y);e=1-g
            z=h/2*T*(.72+.28*g**.5)+crown*g*(1 if T>0 else .25*-1)
            if wr:z+=(1 if T>0 else 0)*wr*(math.sin(9*X+3*Y+seed)*math.sin(5*Y-2*X+2*seed)*g**.5*.5+e*g**.5*math.sin(13*X*Y+7*X+seed*3)*math.sin(6*Y+seed)*.7)
            idx[k]=len(v);v.append((w/2*X*(1-taper*Y),d/2*Y,z));return idx[k]
        for ax in range(3):
            j,k=(ax+1)%3,(ax+2)%3
            for side in(0,N[ax]):
                def key(x,y):a=[0]*3;a[ax]=side;a[j]=x;a[k]=y;return tuple(a)
                for x in range(N[j]):
                    for y in range(N[k]):
                        q=[pt(key(x,y)),pt(key(x+1,y)),pt(key(x+1,y+1)),pt(key(x,y+1))];f.append(q if side else q[::-1])
        return s.raw(v,f,m,xf=xf)
    def pillow(s,w,h,t,m,loc,rot,seg=30,seed=1,dots=None):   # knife edge, stands in XZ, thickness along Y
        xf=Matrix.Translation(loc)@Euler([math.radians(q) for q in rot]).to_matrix().to_4x4();v=[];f=[]
        for sg in(-1,1):
            o=len(v)
            for i in range(seg+1):
                for j in range(seg+1):
                    u,y=[math.sin((2*q/seg-1)*pi/2) for q in(i,j)];g=max(0,(1-u*u)*(1-y*y))
                    v.append((w/2*u*(1-.075*(1-y*y)*u*u),sg*(t/2*g**.40+.12*g*math.sin(6*u+4*y+seed)),h/2*y*(1-.075*(1-u*u)*y*y)-.05*h*g*(.5)))
            for i in range(seg):
                for j in range(seg):
                    a=o+i*(seg+1)+j;q=(a,a+seg+1,a+seg+2,a+1);f.append(q if sg<0 else q[::-1])
        r=s.raw(v,f,m,xf=xf)
        if dots:
            k=0
            for i in range(-6,7):
                for j in range(-6,7):
                    u,y=i/7.3,j/7.3;g=(1-u*u)*(1-y*y);x=w/2*u;z=h/2*y-.025*h*g;Y=-(t/2*g**.40+.05)
                    s.box(x-.13,Y-.03,z-.13,x+.13,Y+.05,z+.13,dots,0,xf)
        return r
    def tub(s,m,P,zb,shrink,flare,lean,th,rim=.95,yc=0,nt=14):
        """P: [(x,y,ztop)] from back centre to right arm front; mirrored. A bowl that rises to ztop."""
        def cat(q):
            q=[q[0]]+q+[q[-1]];o=[]
            for i in range(1,len(q)-2):
                for k in range(8):
                    t=k/8;o.append([.5*((2*q[i][c])+(-q[i-1][c]+q[i+1][c])*t+(2*q[i-1][c]-5*q[i][c]+4*q[i+1][c]-q[i+2][c])*t*t+(-q[i-1][c]+3*q[i][c]-3*q[i+1][c]+q[i+2][c])*t**3) for c in range(3)])
            return o+[list(q[-1])]
        full=[(-x,y,z) for x,y,z in P[:0:-1]]+list(P);L=cat(full);ym=max(p[1] for p in P);R=[]
        for j in range(nt+1):
            t=j/nt;r=[]
            for x,y,z in L:
                k=shrink+(1-shrink)*math.sin(min(1,t/.5)*pi/2)**.8;zz=zb+(z-zb)*t**1.45;w=max(0,(y-yc)/(ym-yc))
                r.append((x*k*(1+flare*t),yc+(y-yc)*k+lean*w*max(0,zz-zb-3),zz))
            R.append(r)
        N=len(L);V=lambda j,i:Vector(R[max(0,min(nt,j))][max(0,min(N-1,i))]);A=[0]      # round-rimmed shell of thickness th
        for i in range(1,N):A.append(A[-1]+(V(nt,i)-V(nt,i-1)).length)
        O=[]
        def norm(j,i):
            q=(V(j,i+1)-V(j,i-1)).cross(V(j+1,i)-V(j-1,i))
            q=q.normalized() if q.length>1e-9 else Vector((0,0,1));c=Vector((R[nt][i][0],R[nt][i][1]-yc,0));return q if q.dot(c)>0 else -q
        nn=[[norm(j,i) for i in range(N)] for j in range(nt+1)]
        hh=[th/2*math.sqrt(max(0,1-(1-min(1,min(q,A[-1]-q)/(th*.62)))**2)) for q in A]
        for j in range(nt+1):O.append([tuple(V(j,i)+nn[j][i]*hh[i]) for i in range(N)])
        for k in range(1,8):
            a=pi*k/8;r=[]
            for i in range(N):up=(V(nt,i)-V(nt-1,i)).normalized();r.append(tuple(V(nt,i)+nn[nt][i]*hh[i]*cos(a)+up*hh[i]*sin(a)))
            O.append(r)
        for j in range(nt,-1,-1):O.append([tuple(V(j,i)-nn[j][i]*hh[i]) for i in range(N)])
        O.append(O[0]);return s.rings(O[::-1],m,(False,False),closed=False)
    def finish(s,pivot=(0,0,0)):
        dg=b.context.evaluated_depsgraph_get();mats=[];V=[];F=[];MI=[];SM=[]
        for o in s.o:
            e=o.evaluated_get(dg);a=e.to_mesh();n=o.data.materials[0].name
            if n not in mats:mats.append(n)
            k=len(V);V+=[tuple(o.matrix_world@q.co) for q in a.vertices]
            for p in a.polygons:F.append([k+i for i in p.vertices]);MI.append(mats.index(n));SM.append(p.use_smooth)
            e.to_mesh_clear()
        for o in s.o:b.data.objects.remove(o)
        a=b.data.meshes.new(s.name);a.from_pydata([Vector(q)-Vector(pivot) for q in V],[],F)
        for n in mats:a.materials.append(M(n))
        a.polygons.foreach_set('material_index',MI);a.polygons.foreach_set('use_smooth',SM);a.update()
        uv=a.uv_layers.new(name='UVMap')
        for p in a.polygons:
            ax=max(range(3),key=lambda i:abs(p.normal[i]));e=[k for k in range(3) if k!=ax]
            for j in p.loop_indices:q=a.vertices[a.loops[j].vertex_index].co;uv.data[j].uv=(q[e[0]],q[e[1]])
        a.validate();o=b.data.objects.new(s.name,a);C.objects.link(o);b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
        b.ops.export_scene.fbx(filepath=os.path.join(OUT,s.name+'.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE')
        a.calc_loop_triangles();q=[c for c in zip(*[v.co for v in a.vertices])];print('BUILT',s.name,len(a.loop_triangles),'cm',[(round(min(c)*100,1),round(max(c)*100,1)) for c in q],mats)
sq=lambda a,c,n:(lambda t:(a*math.copysign(abs(cos(2*pi*t))**(2/n),cos(2*pi*t)),c*math.copysign(abs(sin(2*pi*t))**(2/n),sin(2*pi*t))))
def field():
    s=Item('SM_B_Field')
    s.tub('Shell',[(0,14,35.6),(6,13.9,35.4),(10.4,12.6,33.6),(13.4,9,28.2),(15.1,3.5,23.6),(15.7,-3,21.4),(15.5,-9,19.6),(14.0,-13.5,16.6)],10.6,.55,.05,.15,2.0,yc=-1)
    s.cushion(29,27,4.5,'Shell',(0,-1.5,12.6),(3,0,0),n=4)
    s.cushion(27,26,6.6,'Cushion',(0,-3.6,16.6),(4,0,0),n=3.6,crown=1.0,wr=.45,seg=60)
    s.cushion(21.5,22,5.4,'Cushion',(0,9.2,26.3),(76,0,0),n=4.6,crown=.9,wr=.28,seg=48,seed=2,taper=-.03)
    s.cushion(15.5,8.6,4.6,'Cushion',(0,4.0,22.4),(66,0,0),n=3.6,crown=.7,wr=.3,seg=36,seed=4)
    for x in(-1,1):
        s.prism((x*14.2,-12.5,0),(x*13.2,-11.4,11.4),.95,.95,'Steel');s.prism((x*12.6,12.6,0),(x*11.4,10.6,11.2),.95,.95,'Steel')
        s.box(x*12.9-.5,-11.6,9.9,x*12.9+.5,11,11.1,'Steel')
    s.box(-13,-11.9,9.9,13,-10.9,11.1,'Steel');s.box(-12,9.9,9.9,12,10.9,11.1,'Steel');s.finish()
def swivel():
    s=Item('SM_B_Swivel')
    s.tub('Shell',[(0,12.2,30),(6.5,11.6,29.4),(11.6,8.4,27.4),(13.9,3,26),(14.3,-3,26),(13.4,-8.4,24.6),(10.8,-12.4,20.8)],10.8,.34,.16,.10,2.4,yc=-1)
    s.cushion(25.5,23.5,6.2,'Shell',(0,-2.0,15.0),(3,0,0),n=3.2,crown=.7,seg=40)
    s.lathe([(1.1,1.2),(1.1,11.2)],'Steel',24)
    for k in range(4):
        a=pi/4+k*pi/2;c,q=cos(a),sin(a);n=(-q,c);w=.62;v=[]
        for r,z0,z1 in((.6,1.5,2.7),(13.6,.35,1.25)):v+=[(c*r+n[0]*w*i,q*r+n[1]*w*i,z) for z in(z0,z1) for i in(-1,1)]
        s.raw(v,[(0,1,3,2),(5,4,6,7),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],'Steel',False,[('BEVEL',dict(width=.1*I,segments=2))]);s.lathe([(.55,0),(.55,.4)],'Steel',14,c*13,q*13)
    s.finish()
def coffee():
    s=Item('SM_B_Swoval');f=sq(15,30,2.75);s.outline(f,[(.93,11.15),(.975,11.3),(.996,11.55),(1,11.72),(1,11.9),(.996,11.97),(.99,12)],'Marble',160)
    for e in(-1,1):
        for x in(-1,1):s.prism((x*10.6,e*20.6,0),(x*1.5,e*17.2,11.15),1.0,3.5,'Steel')
        s.box(-3.2,e*17.2-1.75,10.9,3.2,e*17.2+1.75,11.16,'Steel')
    s.finish()
def chair():
    s=Item('SM_B_DiningChair')
    for x in(-1,1):
        s.rod([(x*8.9,-8.7,0,.52),(x*8.1,-7.7,15.2,.72),(x*8.05,-7.6,16.9,.7)],'Frame')
        s.rod([(x*9.0,10.2,0,.52),(x*8.2,7.7,15,.75),(x*8.0,7.4,18,.74),(x*7.5,7.6,25.6,.6)],'Frame')
        s.box(x*8.1-.45,-7.6,15.0,x*8.1+.45,7.9,16.7,'Frame',.15)
    s.box(-8.1,-8.0,15.0,8.1,-7.1,16.7,'Frame',.15);s.box(-8.2,7.3,15.0,8.2,8.2,16.7,'Frame',.15)
    s.cushion(18.8,17.6,2.9,'Seat',(0,-.3,17.6),(0,0,0),n=4.2,crown=.35,seg=36,taper=.05)
    R=[];n=72
    for i in range(n+1):
        a=math.radians(-86+172*i/n);k=min(1,(1-abs(2*i/n-1))/.16);h=2.35*(1-(1-k)**2)**.5+.02;r=[]
        for q in range(16):
            c,z=cos(2*pi*q/16),sin(2*pi*q/16);c=math.copysign(abs(c)**.7,c);z=math.copysign(abs(z)**.45,z);rad=10.3+.42*c*(.5+.5*k)+.16*h*z
            r.append((rad*sin(a),-.2+rad*cos(a)*.98,25.5+h*z))
        R.append(r)
    s.rings(R,'Frame');s.finish()
def table():
    s=Item('SM_B_DiningTable');s.lathe([(17.7,28.35),(17.95,28.45),(18,28.6),(18,28.85),(17.9,29.0)],'Stone',128)
    s.lathe([(11.6,0),(11.75,.12),(11.6,.35),(9,.55),(5.5,.95),(3.2,1.7),(2.0,3.0),(1.55,4.6),(1.4,7),(1.4,27.3),(4.5,28.0),(4.5,28.35)],'Steel',96);s.finish()
def console():
    s=Item('SM_B_Coles');W,H0,H1=30,6.5,24
    s.box(-W,-9,H1-.85,W,9,H1,'Ash');s.box(-W,-8.7,H0,W,9,H0+.85,'Ash')
    for x in(-W,W-.8):s.box(x,-8.7,H0,x+.8,9,H1,'Ash')
    s.box(-W,8.2,H0,W,8.9,H1,'Ash')
    for x in(-9.75,9.35):s.box(x,-7.6,H0,x+.4,8.2,H1,'Ash')
    for k in range(3):
        x0=-29.1+k*19.45
        for i in range(12):z=H0+1.15+i*1.27;s.box(x0,-9.3,z,x0+19.2,-8.5,z+.78,'Ash',.06)
        for x in(x0+1.0,x0+17.2):s.box(x,-8.5,H0+1,x+1,-8.0,H1-1,'Ash',0)
    for x in(-22,22):
        for y in(-7,7):s.box(x-.4,y-.4,0,x+.4,y+.4,H0,'Steel',.05)
        s.box(x-.4,-7,5.3,x+.4,7,6.1,'Steel',.05)
    for y in(-7,7):s.box(-26,y-.4,5.7,26,y+.4,6.5,'Steel',.05)
    s.finish()
def tv():
    s=Item('SM_B_OLED');s.box(-24.2,-.1,25.9,24.2,.12,53.5,'Bezel',.03);s.raw([(x,-.115,z) for x,z in((-24.0,26.15),(24.0,26.15),(24.0,53.3),(-24.0,53.3))],[(0,1,2,3)],'Screen',False)
    s.box(-21,.1,26.3,21,1.9,38,'Bezel',.3);v=[(x,y,z) for x in(-14,14) for y,z in((-4.25,24.02),(-4.1,24.3),(-1.4,25.9),(1.2,25.9),(4.25,24.4),(4.25,24.02))]
    s.raw(v,[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],'Bezel',False,[('BEVEL',dict(width=.06*I,segments=2))]);s.finish()
def ottoman():
    s=Item('SM_B_Bumper');s.lathe([(7.6,.4),(8.1,.6),(8.45,1.3),(8.5,3),(8.5,14),(8.45,15.2),(8.1,16.1),(7.4,16.6),(5,16.9),(0.01,17)],'Felt',72);s.lathe([(8.3,.0),(8.3,.5)],'Steel',48)
    for z in(1.5,15.5):s.rings([[((8.52+.1*cos(q*pi/4))*cos(2*pi*i/72),(8.52+.1*cos(q*pi/4))*sin(2*pi*i/72),z+.1*sin(q*pi/4)) for i in range(72)] for q in range(9)],'Felt',(False,False))
    s.finish()
def side():
    s=Item('SM_B_Swole');e=lambda t:(10*cos(2*pi*t)*(1+.0*sin(2*pi*t)),7.5*sin(2*pi*t)*(1+.16*cos(2*pi*t)-.06))
    s.outline(e,[(.985,19.62),(1,19.72),(1,19.92),(.99,20)],'Gloss',128);s.lathe([(1.0,.3),(1.0,19.65)],'Gloss',4 and 28,3.2,0)
    s.lathe([(6.9,0),(7,.1),(7,.28),(6.85,.36)],'Gloss',96,2.4,0,1,.8);s.finish()
def rug():
    s=Item('SM_B_Rug');random.seed(3);s.box(-57.6,-48,.02,57.6,48,.42,'Rug',.1)
    for e in(-1,1):
        y=-47.9;v=[];f=[]
        while y<47.9:
            L=2.3+random.uniform(-.45,.2);d=random.uniform(-.35,.35);w=.075;x0=e*57.5
            for t,z in((0,.32),(.45,.2),(1,.08)):
                k=len(v);x=x0+e*L*t;c=y+d*t*t;v+=[(x,c-w,z),(x,c+w,z),(x,c,z+.09)]
                if t:
                    for i in range(3):q=(k-3+i,k-3+(i+1)%3,k+(i+1)%3,k+i);f.append(q if e>0 else q[::-1])
            y+=.21
        s.raw(v,f,'Fringe',False)
        s.box(e*57.55-.12,-48,.1,e*57.55+.12,48,.46,'Fringe',.03)
    s.finish()
W=lambda x,y,z:((x-600)/2.54,(-y-319.1)/2.54,z/2.54)      # room cm to sofa-pivot inches
def textiles():
    s=Item('SM_B_Textiles_v2')                 # v2: pillow poses solved from 8629, 8631, 8632, 8635 and 8639, relative to the sofa
    s.pillow(20.7,20.7,6.4,'Velvet',(-41.9,7.3,26.7),(-43.9,-9.8,40.7),seed=2)
    s.pillow(18.3,18.3,5.6,'Ivory',(38.7,2.9,24.8),(-41.7,3.3,-35.1),seed=5)
    s.pillow(19,19,5.6,'Ivory',(42.1,10.6,25.6),(-34.6,3.0,-59.3),seed=8,dots='Ink')
    v=[];f=[]
    for i in range(65):
        u=i/64
        for j in range(81):
            t=j/80;d=.38*sin(20*u+2*t)+.16*sin(49*u-t);over=min(1,t*4)
            v.append((-24+15*u+1.1*t,24+over*7.75+d*.6,24.4+.55*math.sin(pi*over)-max(0,t-.25)*22+.3*sin(9*u)*(1-over)+d*(1-over)))
            if i*j:a=i*81+j;f.append((a-82,a-1,a,a-81))
    s.raw(v,f,'Throw',mods=[('SOLIDIFY',dict(thickness=.09*I))]);random.seed(5)
    for i in range(70):
        x=-22.9+15*i/69;s.prism((x+random.uniform(-.2,.2),31.8+random.uniform(-.1,.3),5.1),(x,31.8,7.9),.12,.12,'Throw',0)
    p=W(725.3,-58.3,43.2)                      # ottoman: folded cream throw with fringe, grey pillow lying on it
    s.cushion(15.5,14.5,1.5,'Ivory',(p[0],p[1],p[2]+.7),(0,0,8),n=5,crown=.1,wr=.12,seg=30,seed=3)
    s.pillow(19,15,4.6,'PillowGrey',(p[0]+.4,p[1]+.3,p[2]+3.5),(90,0,12),seed=4)
    for i in range(46):
        a=math.radians(8);x=-7.4+14.8*i/45;q=(p[0]+x*cos(a)-7.0*sin(a),p[1]+x*sin(a)+7.0*cos(a));s.rod([(q[0],q[1],p[2]+.8,.1),(q[0]+random.uniform(-.1,.1),q[1]+1.7,p[2]-.1,.08),(q[0]+random.uniform(-.4,.4),q[1]+2.0,p[2]-3.6,.06)],'Ivory',5)
    s.finish()
def book(s,p,w,d,h,a,cover,xf0=None):
    xf=Matrix.Translation(p)@Matrix.Rotation(math.radians(a),4,'Z');s.box(-w/2,-d/2,0,w/2,d/2,.07,cover,.02,xf);s.box(-w/2,-d/2,h-.07,w/2,d/2,h,cover,.02,xf);s.box(-w/2,-d/2,0,-w/2+.07,d/2,h,cover,.02,xf);s.box(-w/2+.05,-d/2+.12,.06,w/2-.12,d/2-.12,h-.06,'Pages',.01,xf)
def vase(s,p,k,ribs=0,m='Porcelain',prof=None):
    prof=prof or [(1.3,0),(2.0,.5),(2.6,1.8),(2.7,2.9),(2.2,4.3),(1.2,5.3),(.85,5.9),(.9,6.7),(1.05,7),(.85,6.95),(.7,6)];n=96
    s.rings([[(p[0]+k*r*(1+ribs*.045*cos(14*2*pi*i/n)*min(1,r/2.4))*cos(2*pi*i/n),p[1]+k*r*(1+ribs*.045*cos(14*2*pi*i/n)*min(1,r/2.4))*sin(2*pi*i/n),p[2]+k*z) for i in range(n)] for r,z in prof],m,(True,False))
def reading():
    s=Item('SM_B_Reading');random.seed(2)
    p=W(426,-131,50.8);book(s,p,7.6,9.6,.95,-28,'Cover_White');book(s,(p[0]+.2,p[1],p[2]+.95),7.0,9.0,.8,-22,'Cover_Ink')
    z=30.5;book(s,W(661,-186,z),8.3,10.8,.28,96,'Cover_Ochre');book(s,W(657,-163,z),8.3,10.8,.24,84,'Cover_White')
    q=W(669,-122,z);xf=Matrix.Translation(q)@Matrix.Rotation(math.radians(98),4,'Z');o=lambda t:[(-8,-2.6),(-5.6,-5.2),(5.6,-5.2),(8,-2.6),(8,2.6),(5.6,5.2),(-5.6,5.2),(-8,2.6)][int(t*8)%8]
    s.outline(o,[(.9,0),(1,.75),(.97,.75),(.87,.16)],'Steel',8,xf)
    for ex,ph in((-2.1,0),(1.9,1)):        # interlocked loop sculpture
        T=[]
        for i in range(48):
            a=2*pi*i/48;c=Vector((ex+3.0*cos(a),1.7*sin(a)*(1 if ph else .8),2.3+(1.5*sin(a) if ph else 1.4*sin(a+1.1))));T.append(c)
        R=[]
        for i,c in enumerate(T+[T[0]]):
            t=(T[(i+1)%48]-T[(i-1)%48]).normalized();a=t.cross(Vector((0,.3,1))).normalized();d=t.cross(a);R.append([tuple(c+.72*(cos(2*pi*k/14)*a+sin(2*pi*k/14)*d)) for k in range(14)])
        s.rings(R,'Bone',(False,False),xf)
    r=W(676,-215,z);xf=Matrix.Translation(r)@Matrix.Rotation(math.radians(70),4,'Z');s.box(-3.2,-.8,0,3.2,.8,.7,'Steel',.25,xf)
    z=73.7;v=W(301,-79,z);vase(s,v,.92,1)
    pts=[(0,0,6),(.3,.2,9),(-.9,.1,12),(-1.7,.3,15.5)];s.rod([(v[0]+a,v[1]+c,v[2]+e,.07) for a,c,e in pts],'Twig',6);s.rod([(v[0]+.2,v[1]+.2,v[2]+8.5,.05),(v[0]+1.8,v[1]+.4,v[2]+11.5,.03)],'Twig',6)
    for a,c,e in[(-1.7,.3,15.5),(-1.1,.5,13.4),(-.6,-.2,11.4),(1.8,.4,11.5),(1.2,.1,10.4),(.1,.5,9.8)]:s.cushion(.9,.9,.75,'Blossom',(v[0]+a,v[1]+c,v[2]+e),n=2.2,seg=8)
    n=W(289,-74,z);book(s,n,5.6,7.8,.32,28,'Cover_Ink');s.rod([(n[0]+4.4,n[1]-2,n[2]+.2,.16),(n[0]+3.2,n[1]+3,n[2]+.2,.16)],'Steel',8)
    s.finish()
def decor():
    s=Item('SM_B_Decor');random.seed(9);z=55.9     # sill and island, seen in 8628, 8632 and 8645
    p=W(10,-268,z);vase(s,p,1,0,'Porcelain',[(1.5,0),(2.2,.6),(2.75,3.5),(2.8,6.5),(2.3,9.2),(1.4,10.6),(1.35,11.2),(1.15,11.1),(1.1,9)])
    for i in range(16):
        a=random.uniform(0,2*pi);d=random.uniform(.5,4.2);h=random.uniform(22,30);b0=Vector((p[0]+.4*cos(a),p[1]+.4*sin(a),p[2]+10));t=Vector((p[0]+d*cos(a),p[1]+d*sin(a),p[2]+h));m_=(b0+t)/2+Vector((0,0,1));s.rod([(*b0,.05),(*m_,.05),(*t,.04)],'Pampas',5)
        e=b0.lerp(m_,.55);q=[(e.lerp(t,k/8),w) for k,w in enumerate((.1,.35,.55,.68,.72,.62,.45,.25,.04))];s.rod([(*c,w) for c,w in q],'Pampas',9)
    for y,k in((-446,.62),(-460,.85)):vase(s,W(9,y,z),k,1,'Porcelain',[(1.6,0),(2.6,.8),(3.1,2.4),(2.7,4),(1.4,4.9),(1.0,5.4),(1.1,5.9),(.9,5.8),(.8,5)])
    q=W(222,-352,92.1);s.lathe([(5.9,0),(6.3,.3),(6.4,2.0),(6.1,2.0),(5.95,.45),(.01,.4)],'Copper',64,q[0],q[1],xf=Matrix.Translation((0,0,q[2])))
    q=W(262,-352,92.1);s.box(q[0]-9,q[1]-6.5,q[2],q[0]+9,q[1]+6.5,q[2]+.12,'Ink',.03)
    for x,r,h in((-3,1.5,5.5),(1.5,1.35,7.5)):s.lathe([(r,.12),(r,h*.8),(r*.75,h),(r*.7,h+.5)],'Gloss',32,q[0]+x,q[1],xf=Matrix.Translation((0,0,q[2])))
    P=lambda x0,y0,z0,x1,y1,z1,m,bev=.1:(lambda a,c:s.box(min(a[0],c[0]),min(a[1],c[1]),a[2],max(a[0],c[0]),max(a[1],c[1]),c[2],m,bev))(W(x0,y0,z0),W(x1,y1,z1))
    P(287,-586,93.5,327,-554,119,'Ink',.35);P(290,-553.9,98,317,-553.4,113,'Gloss',.05);P(291,-553.5,114.5,316,-551.5,115.6,'Copper',.1)        # toaster oven
    for x in(289,325):
        for y in(-584,-556):P(x-.8,y-.8,92,x+.8,y+.8,93.6,'Ink',0)
    P(140,-585,92,178,-552,95,'Board',.25);P(31,-588,92,45,-572,112,'Ink',.3)                                                                   # board, knife block
    for i in range(5):P(33+i*2.2,-584,111,34.4+i*2.2,-581.5,120,'Ink',.05)
    q=W(62,-580,92);s.lathe([(2.2,0),(2.2,10.4)],'Paper',40,q[0],q[1],xf=Matrix.Translation((0,0,q[2])));s.lathe([(2.9,0),(2.9,.35)],'Gloss',40,q[0],q[1],xf=Matrix.Translation((0,0,q[2])));s.lathe([(.25,10.3),(.25,12.2)],'Gloss',12,q[0],q[1],xf=Matrix.Translation((0,0,q[2])))
    q=W(192,-582,92);s.lathe([(2.2,0),(2.45,.2),(2.45,6.2),(2.25,6.3),(2.2,1),(.01,.9)],'Porcelain',40,q[0],q[1],xf=Matrix.Translation((0,0,q[2])))
    for i in range(6):a=i*1.05;s.rod([(q[0]+.5*cos(a),q[1]+.5*sin(a),q[2]+1,.18),(q[0]+2.1*cos(a),q[1]+2.1*sin(a),q[2]+10.5+.6*(i%3),.2),(q[0]+2.5*cos(a),q[1]+2.5*sin(a),q[2]+13+.6*(i%3),.5)],'Board' if i%2 else 'Ink',8)
    s.finish()
def paramount():
    src=open(os.path.join(D,'build.py'),encoding='utf-8-sig').read().split("for x,y,h,col,rx,ry,rz in")[0]
    for a,c in(("block('Chaise arm',(-49,0,17),(4,62,18)","block('Chaise arm',(-49,14,17),(4,34,18)"),('n=(int(W*5),int(L*5),14)','n=(int(W*3.2),int(L*3.2),14)'),('.72*exp(-d/1.7)','.56*exp(-d/2.2)'),('(-49,-29),(-19,-29)','(-49,-29),(-19,-29),(-49,-1)')):
        assert src.count(a)==1,a;src=src.replace(a,c)
    g={'__file__':os.path.join(D,'build.py'),'__name__':'x'};exec(src,g);S=b.context.scene;col=b.data.collections['LIV-01 Paramount']
    def warp(p):     # ahead of the arm the chaise is as wide as the arm's outer face
        x,y,z=[q/I for q in p]
        if x<-17:
            t=min(1,max(0,(-3.0-y)/.9));t=t*t*(3-2*t);x=-17+(x+17)*(1+t*(34/30-1))
        return (x*I,y*I,z*I)
    for o in list(col.objects):
        if o.name.startswith(('Deck','Pulled tuft')) :
            if o.type=='MESH':
                xs=[v.co.x for v in o.data.vertices]
                if min(xs)/I<-40:
                    for v in o.data.vertices:v.co=warp(v.co)
            else:
                P=o.data.splines[0].points
                if min(p.co.x for p in P)/I<-40:
                    for p in P:p.co=(*warp(p.co[:3]),1)
    b.ops.object.select_all(action='DESELECT')
    for o in col.objects:o.select_set(True)
    b.context.view_layer.objects.active=next(o for o in col.objects if o.type=='MESH');b.ops.object.convert(target='MESH');b.ops.object.join();o=b.context.object;o.name='SM_B_Paramount'
    a=o.data
    while a.uv_layers:a.uv_layers.remove(a.uv_layers[0])
    uv=a.uv_layers.new(name='UVMap')
    for p in a.polygons:
        e=[k for k in range(3) if k!=max(range(3),key=lambda i:abs(p.normal[i]))]
        for j in p.loop_indices:q=a.vertices[a.loops[j].vertex_index].co;uv.data[j].uv=(q[e[0]],q[e[1]])
    b.ops.export_scene.fbx(filepath=os.path.join(OUT,'SM_B_Paramount.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE')
    global C;C=S.collection
    a.calc_loop_triangles();q=list(zip(*[v.co for v in a.vertices]));print('BUILT SM_B_Paramount',len(a.loop_triangles),'cm',[(round(min(c)*100,1),round(max(c)*100,1)) for c in q],[m.name for m in a.materials])
ALL=dict(paramount=paramount,field=field,swivel=swivel,coffee=coffee,chair=chair,table=table,console=console,tv=tv,ottoman=ottoman,side=side,rug=rug,textiles=textiles,reading=reading,decor=decor)
for n in(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ALL):ALL[n]()
b.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'check.blend')) if '--' not in sys.argv else None
