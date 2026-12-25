"""J: room-details pass - simulated cloth, made bed, sinks, lamps, ceiling fittings, small objects. Measured from the owner's photos 8628-8762.
blender -b --factory-startup -P j_models.py [-- NAME ...]   New mesh names throughout, so Main_U02_v6 keeps its own models."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_j=sys.argv;exec(open(D+'/i_models.py',encoding='utf-8').read().split('\nif os.path.basename(_i[')[0])
import bmesh
IN=.0254
# ------------------------------------------------------------------ cloth simulation (metres, Blender axes)
def mesh_ob(n,v,f):
    a=b.data.meshes.new(n);a.from_pydata([tuple(q) for q in v],[],f);a.update();o=b.data.objects.new(n,a);b.context.scene.collection.objects.link(o);return o
def collider(o,th=.004,fr=30.):
    m=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=th;o.collision.thickness_inner=.02;o.collision.cloth_friction=fr;o.collision.damping=.6;return o
def fbx_col(n,**k):                                         # an exported model as an obstacle
    q=set(b.data.objects);b.ops.import_scene.fbx(filepath=os.path.join(OUT,n+'.fbx'));N=[o for o in b.data.objects if o not in q];r=[]
    for o in N:
        if o.type=='MESH':
            v=[o.matrix_world@p.co for p in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons];r.append(collider(mesh_ob('col_'+n,v,f),**k))
    for o in N:b.data.objects.remove(o)
    return r
def simulate(v,f,cols=(),frames=60,pins=None,quality=8,cq=4,mass=.15,ten=15.,bend=.5,shear=5.,air=1.,damp=5.,press=0,shrink=0,selfc=False,dist=.004,fr=20.,grav=1.,start=None,vol=0,pf=1.,selfd=.003):
    import time;t0=time.time();o=mesh_ob('cloth',v,f);o.data.shade_smooth()
    if start:                                               # v is the flat pattern (rest lengths), start the shape it begins from
        k0=o.shape_key_add(name='rest');k1=o.shape_key_add(name='start');k1.data.foreach_set('co',[c for q in start for c in q]);k1.value=1
    md=o.modifiers.new('Cloth','CLOTH');s=md.settings;c=md.collision_settings
    if start:s.rest_shape_key=o.data.shape_keys.key_blocks['rest']
    s.quality=quality;s.mass=mass;s.air_damping=air;s.tension_stiffness=s.compression_stiffness=ten;s.shear_stiffness=shear;s.bending_stiffness=bend;s.tension_damping=s.compression_damping=damp;s.shear_damping=damp;s.bending_damping=.5
    s.shrink_min=s.shrink_max=shrink;s.effector_weights.gravity=grav
    if vol:s.use_pressure=True;s.uniform_pressure_force=0;s.use_pressure_volume=True;s.target_volume=vol;s.pressure_factor=pf     # filled to a volume, like a real insert
    elif press:s.use_pressure=True;s.uniform_pressure_force=press
    if pins:
        g=o.vertex_groups.new(name='pin')
        for i,w in pins.items():g.add([i],w,'REPLACE')
        s.vertex_group_mass='pin';s.pin_stiffness=1.
    c.use_collision=bool(cols);c.collision_quality=cq;c.distance_min=dist;c.friction=fr;c.use_self_collision=selfc;c.self_distance_min=selfd;c.self_friction=5
    sc=b.context.scene;sc.frame_start=1;sc.frame_end=frames;md.point_cache.frame_start=1;md.point_cache.frame_end=frames
    for k in range(1,frames+1):sc.frame_set(k)
    e=o.evaluated_get(b.context.evaluated_depsgraph_get());r=[o.matrix_world@q.co for q in e.data.vertices];b.data.objects.remove(o);print('SIM',len(v),'verts',frames,'frames',round(time.time()-t0,1),'s');return r
def clear():
    for o in list(b.data.objects):b.data.objects.remove(o)
def cushion_net(w,h,n,rc=.03,bulge=.006):                   # two sheets joined at the seam, standing in XZ
    v=[];f=[];ix={}
    for sg in(-1,1):
        for i in range(n+1):
            for j in range(n+1):
                e=i in(0,n) or j in(0,n);k=(0 if e else sg,i,j)
                if k in ix:continue
                x=(i/n-.5)*w;z=(j/n-.5)*h;dx=abs(x)-(w/2-rc);dz=abs(z)-(h/2-rc)
                if dx>0 and dz>0:q=math.hypot(dx,dz);m=max(dx,dz)/q if q else 1;x=math.copysign(w/2-rc+dx*m,x);z=math.copysign(h/2-rc+dz*m,z)
                g=(1-(2*i/n-1)**2)*(1-(2*j/n-1)**2);ix[k]=len(v);v.append(Vector((x,sg*bulge*g**.5 if not e else 0,z)))
        for i in range(n):
            for j in range(n):
                K_=lambda a,c:ix[(0 if a in(0,n) or c in(0,n) else sg,a,c)];q=(K_(i,j),K_(i+1,j),K_(i+1,j+1),K_(i,j+1));f.append(q if sg<0 else q[::-1])
    return v,f,ix
def plump(ix,n,w,h,t,e=.45,seed=1,pull=.06):                # stuffed starting shape for the same net
    v=[None]*len(ix)
    for (sg,i,j),k in ix.items():
        u,y=2*i/n-1,2*j/n-1;g=(1-u*u)*(1-y*y);v[k]=Vector((w/2*u*(1-pull*(1-y*y)*u*u),sg*(t/2*g**e+.004*_n.noise(Vector((u*3,y*3,seed+sg)))*min(1,g*4)),h/2*y*(1-pull*(1-u*u)*y*y)))
    return v
def pose(loc,rot):return Matrix.Translation(Vector(loc)*IN)@Euler([math.radians(q) for q in rot]).to_matrix().to_4x4()
import pickle
CC=os.path.join(D,'cloth-cache');os.makedirs(CC,exist_ok=True)
def keep(n,fn=None):                                         # finished simulations are stored, so parts can run side by side
    p=os.path.join(CC,n+'.pkl')
    if fn is None:v,f,x=pickle.load(open(p,'rb'));return [Vector(q) for q in v],f,x
    v,f,x=fn();pickle.dump(([tuple(q) for q in v],f,x),open(p,'wb'));print('SIM kept',n,'z',round(min(q[2] for q in v)/IN,1),round(max(q[2] for q in v)/IN,1));return v,f,x
class C_(J):
    def cl(s,v,f,m,mods=()):return s.raw([tuple(Vector(q)/IN) for q in v],f,m,True,mods)
def seam(s,v,ix,n,m,r=.10):                                 # fine piping along the joined edge
    P=[(i,0) for i in range(n)]+[(n,j) for j in range(n)]+[(i,n) for i in range(n,0,-1)]+[(0,j) for j in range(n,-1,-1)]
    Q=[Vector(v[ix[(0,*p)]])/IN for p in P];s.rod([(*q,r) for q in Q],m,8)
def sofa_pillow(w,h,loc,rot,cols,t=.145,n=44,frames=50,seed=1,**k):
    M_=pose(loc,rot);v,f,ix=cushion_net(w*IN,h*IN,n);a=dict(press=1.1,mass=.12,ten=30,bend=2,shear=8,damp=15,air=4.,grav=.12,dist=.003,fr=60.);a.update(k)
    return simulate([M_@q for q in v],f,cols,frames,start=[M_@q for q in plump(ix,n,w*IN,h*IN,t,seed=seed)],**a),f,ix,n
def stitches(s,v,ix,n,cols=17,rows=30):                     # black running stitch that follows the settled cloth
    def at(sg,x,y):
        i,j=min(n-1,int(x)),min(n-1,int(y));fx,fy=x-i,y-j;q=lambda a,c:Vector(v[ix[(0 if a in(0,n) or c in(0,n) else sg,a,c)]])/IN
        return (q(i,j)*(1-fx)+q(i+1,j)*fx)*(1-fy)+(q(i,j+1)*(1-fx)+q(i+1,j+1)*fx)*fy
    for sg in(-1,1):
        for i in range(cols):
            x=n*(.04+.92*i/(cols-1))
            for j in range(rows):
                y=n*(.03+.94*(j+.5)/rows);d=n*.0078;p0,p1,px=at(sg,x,y-d),at(sg,x,y+d),at(sg,x+.4,y);u=(p1-p0).normalized();e=(px-(p0+p1)/2);e=(e-u*e.dot(u)).normalized();nn=e.cross(u)*(-sg)*-1
                L=(p1-p0).length/2;M4=Matrix((e,u,nn)).transposed().to_4x4();M4.translation=(p0+p1)/2;s.box(-.075,-L,-.045,.075,L,.045,'Ink',.03,M4)
def sheet_net(w,h,nx,ny):                                   # flat sheet in XY, centred
    v=[Vector(((i/nx-.5)*w,(j/ny-.5)*h,0)) for j in range(ny+1) for i in range(nx+1)];f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];return v,f
def fringe(s,P,N,L,m,r=.055,every=1,seed=1,floor=None):     # twisted yarn ends: P points (inches), N outward dirs, hanging by gravity
    R=random.Random(seed)
    for p,d in zip(P[::every],N[::every]):
        q=Vector(p);l=L*R.uniform(.86,1.08);w=Vector((R.uniform(-.2,.2),R.uniform(-.2,.2),0));pts=[]
        for k in range(6):
            a=k/5;z=q+Vector(d)*(.35*math.sin(a*pi/2))*l*.3+Vector((0,0,-1))*l*(a**1.15)+w*l*.35*a*a+Vector((math.sin(a*9+seed),math.cos(a*8+l),0))*.035
            if floor is not None and z.z<floor:z.z=floor+.02
            pts.append((*z,r*(1.0 if k<4 else .85)))
        s.rod(pts,m,5)
SP=dict(velvet=('M_B_Velvet',20.7,(-41.9,7.3,26.7),(-43.9,-9.8,40.7),{}),stitch=('M_B_Ivory',19,(42.1,10.6,25.6),(-34.6,3.0,-59.3),{}),
 boucle=('M_B_Boucle',18.3,(38.3,3.0,26.6),(-30,3.3,-38),dict(t=.12,grav=.05,fr=15.,air=6.)))
def spill(n):
    clear();cols=fbx_col('SM_B_Paramount');m,w,loc,rot,k=SP[n]
    if n=='boucle':N=14;a,q,_i=cushion_net(19*IN,19*IN,N);M_=pose((42.3,9.6,25.1),(-34.6,3.0,-59.3));cols.append(collider(mesh_ob('c',[M_@z for z in plump(_i,N,19*IN,19*IN,.15)],q),th=.006,fr=8))
    def go():v,f,ix,N=sofa_pillow(w,w,loc,rot,cols,seed=len(n),**k);return v,f,(ix,N)
    keep(n,go)
def throwlay(lay):
    """Folded wool throw over the sofa back (8748, 8749): two layers, pale woven band, long cream fringe."""
    clear();cols=fbx_col('SM_B_Paramount',th=(.004,.017)[lay])      # the upper layer rests a little proud of the frame
    w,L=.56,.80;nx,ny=52,80;y0=27.7*IN;zt=26.6*IN;dx,dl,seed=((.012,-.045,1),(-.006,0,5))[lay];v,f=sheet_net(w,L,nx,ny);c=-16.6*IN+dx;st=[];up=.30+dl
    for q in v:                                             # start bent over the frame with faint ripples, clear of whatever is below
        t=q.y+L/2-up;r=.055+.022*lay;x=c+q.x*.965;rip=.0035*math.sin(q.x*30+seed*2+3*q.y)*min(1,abs(t)*6)
        if t<-r*pi/2:p=(x,y0-r-.004+rip,zt+.004*lay+(t+r*pi/2))
        elif t>r*pi/2:p=(x,y0+r+.004+rip,zt+.004*lay-(t-r*pi/2))
        else:a=t/r;p=(x,y0+r*math.sin(a),zt+.004*lay+r*math.cos(a))
        st.append(Vector(p))
    keep('throw%d'%lay,lambda:(simulate(v,f,cols,85,start=st,mass=.25,ten=90,bend=2.5,shear=30,damp=20,air=9.,dist=.004,fr=6.,cq=4,quality=9),f,(nx,ny)))
def throw4(s):
    for lay,seed in((0,1),(1,5)):
        r,f,(nx,ny)=keep('throw0');row=nx+1                  # second layer of the fold: the same drape, one blanket thickness out and a little short
        if lay:
            a=mesh_ob('n',r,f);N_=[q.normal.copy() for q in a.data.vertices];sg=1 if sum((N_[k].y for k in range(60*row,len(r))),0)>0 else -1;b.data.objects.remove(a);r=[Vector(q)+N_[k]*sg*(.010+.004*_n.noise(Vector((q[0]*9,q[2]*7,1))))+Vector((-.013,0,0)) for k,q in enumerate(r)];ny-=3;r=r[:(ny+1)*row];f=[q for q in f if max(q)<len(r)]
        band=ny-5
        s.cl(r[:(band+1)*row],[q for q in f if max(q)<(band+1)*row],'M_B_Throw2',[('SOLIDIFY',dict(thickness=.0045,offset=0))])
        s.cl(r[band*row:],[tuple(i-band*row for i in q) for q in f if min(q)>=band*row],'M_B_ThrowBand',[('SOLIDIFY',dict(thickness=.0047,offset=0))])
        e=[Vector(q)/IN for q in r[ny*row:]];P=[]
        for i in range(nx):
            for a in(0,.5):P.append(e[i].lerp(e[i+1],a))
        fringe(s,P,[(0,.3,0)]*len(P),3.4,'M_B_ThrowFringe',.06,1,seed)
def textiles4():
    s=C_('SM_B_Textiles_v4')
    for n in SP:
        v,f,(ix,N)=keep(n);s.cl(v,f,SP[n][0])
        if n=='stitch':stitches(s,v,ix,N)
    throw4(s);s.finish()
# ------------------------------------------------------------------ made bed (bed centimetres: head at -Y, as in g_furn.bed)
def boxcol(x0,x1,y0,y1,z0,z1,r=0,**k):                      # rounded obstacle in UE cm
    a=C_('t');a.b(x0,x1,y0,y1,z0,z1,'x',r);o=a.o[-1];dg=b.context.evaluated_depsgraph_get();m=o.evaluated_get(dg).to_mesh();v=[o.matrix_world@q.co for q in m.vertices];f=[tuple(p.vertices) for p in m.polygons];b.data.objects.remove(o)
    return collider(mesh_ob('box',v,f),**k)
def bedcols():return [boxcol(-73,73,-103,95,20,43,6),boxcol(-84,84,-107,106,10,20.3,.3),boxcol(-84,84,-113,-107,18,80,.3)]
BW,BL_=1.98,1.80;BN=84
def duvetsim(tag='duvet',**k):
    clear();cols=bedcols();v,f,ix=cushion_net(BW,BL_,BN,rc=.05);M_=Matrix.Translation((0,.50-BL_/2,.49))@Matrix.Rotation(-pi/2,4,'X');st=[M_@q for q in plump(ix,BN,BW,BL_,.10,e=.30,pull=.02,seed=4)]
    a=dict(press=1.0,mass=.12,ten=110,bend=3,shear=40,damp=14,air=2.5,dist=.004,fr=6.,quality=6,cq=3,grav=.5);a.update(k)
    return keep(tag,lambda:(simulate([M_@q for q in v],f,cols,60,start=st,**a),f,(ix,BN)))
def bedpillow(sd):
    clear();cols=bedcols();x=37.5*sd;M_=pose((x*K,(107-24)*K,64.5*K),(-28,0,3*sd));v,f,ix=cushion_net(.70,.48,46,rc=.025)
    keep('bedpillow%d'%(sd>0),lambda:(simulate([M_@q for q in v],f,cols,60,start=[M_@q for q in plump(ix,46,.70,.48,.19,e=.5,pull=.05,seed=3+sd)],vol=0,press=1.0,mass=.12,ten=30,bend=1.2,shear=8,damp=14,air=4,grav=.10,fr=20,dist=.003),f,(ix,46)))
def bed3(tag='duvet'):
    s=C_('SM_B_Bed3');w=84
    s.b(-w,w,-109.5,-107,20,80,'M_B_Birch',.3);s.b(-79,79,-107,106,17.5,20.3,'M_B_Birch',.25);s.b(-66,66,-100,88,3,17.5,'M_B_CoverInk',.3)
    for x in(-66,60):
        for y in(-100,80):s.b(x,x+6,y,y+6,0,3,'M_B_CoverInk',.1)
    s.cu(146,198,22,'M_B_Sheet',0,-4,32,n=9,seg=40)
    v,f,(ix,N)=keep(tag);s.cl(v,f,'M_B_Duvet')
    # top sheet turned back over the duvet: the same surface, lifted a little, with its own soft creases
    a=mesh_ob('n',v,f);n_=[q.normal.copy() for q in a.data.vertices];b.data.objects.remove(a);j0=int(N*.835);R=[]
    for j in range(j0,N+1):
        r=[]
        for i in range(N+1):
            k=ix[(0 if i in(0,N) or j in(0,N) else -1,i,j)];q=Vector(v[k]);g=(j-j0)/(N-j0);c=.004*_n.noise(Vector((q.x*5,q.y*16,3)))+.0022*_n.noise(Vector((q.x*22,q.y*13,8)));r.append(q+n_[k]*(.0075+c+.004*math.sin(pi*min(1,g*5))*(g<.2))+Vector((0,(.006*_n.noise(Vector((q.x*3,1,1)))) if j==j0 else 0,0)))
        R.append(r)
    m=N+1;s.cl([q for r in R for q in r],[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(len(R)-1) for i in range(N)],'M_B_Sheet',[('SOLIDIFY',dict(thickness=.006,offset=0)),('SUBSURF',dict(levels=1,render_levels=1))])
    for i in(0,1):v,f,x=keep('bedpillow%d'%i);s.cl(v,f,'M_B_Sheet')
    s.finish()
# ------------------------------------------------------------------ ottoman blanket and pillow
def ottsim():
    clear();a=C_('t');a.l([(.01,0),(20.5,0),(21.3,1),(21.6,30),(21.6,37.5),(20.9,40.6),(18.8,42.6),(15.5,43.4),(.01,43.6)],'x',0,0,0,96);o=a.o[-1];q=[o.matrix_world@z.co for z in o.data.vertices];fc=[tuple(z.vertices) for z in o.data.polygons];b.data.objects.remove(o);cols=[collider(mesh_ob('c',q,fc),th=.005,fr=5)];w,L=.46,.98;nx,ny=44,94;v,f=sheet_net(w,L,nx,ny);A=Matrix.Rotation(math.radians(8),4,'Z');st=[A@Vector((q.x,q.y,.462+.003*math.sin(q.x*30+q.y*4)-max(0,abs(q.y)-.20)*.5)) for q in v]
    keep('ottthrow',lambda:(simulate(v,f,cols,70,start=st,mass=.2,ten=110,bend=3,shear=40,damp=18,air=6,dist=.005,fr=5,cq=4,quality=8),f,(nx,ny)))
def ottpil():
    clear();cols=[boxcol(-30,30,-30,30,30,44.4,1)];M_=pose((.6,.4,17.5+2.5),(-90,0,14));v,f,ix=cushion_net(.48,.38,40);keep('ottpillow',lambda:(simulate([M_@q for q in v],f,cols,45,start=[M_@q for q in plump(ix,40,.48,.38,.125,seed=9)],press=1.0,mass=.12,ten=30,bend=2,shear=8,damp=15,air=4,grav=.08,fr=20,dist=.003),f,(ix,40)))
def ottoman():
    s=C_('SM_B_OttomanThrow');r,f,(nx,ny)=keep('ottthrow');s.cl(r,f,'M_B_Ivory',[('SOLIDIFY',dict(thickness=.005,offset=0))])
    for row in(0,ny):
        e=[Vector(q)/IN for q in r[row*(nx+1):(row+1)*(nx+1)]];o=(e[0]-Vector(r[(ny//2)*(nx+1)])/IN);o.z=0;o.normalize();fringe(s,[e[i].lerp(e[i+1],a) for i in range(nx) for a in(0,.5)],[o*.4]*(2*nx),2.2,'M_B_Ivory',.055,1,row,floor=.15)
    v,f,x=keep('ottpillow');s.cl(v,f,'M_B_PillowGrey');s.finish()
# ------------------------------------------------------------------ rugs: thick wool that is never perfectly flat
def rugnet(s,w,l,h,m,cell,nub,seed,wav=.35,edge=1.2):
    nx,ny=int(w/cell),int(l/cell);v=[];f=[]
    def pt(i,j):
        x,y=(i/nx-.5)*w,(j/ny-.5)*l;e=min(i,nx-i,j,ny-j)*cell;q=Vector((x,y,seed));o=Vector((_n.noise(Vector((y*.035,seed,1)))*wav*(abs(x)/(w/2))**6,_n.noise(Vector((x*.035,seed,7)))*wav*(abs(y)/(l/2))**6,0))
        z=h*(1-(1-min(1,e/edge))**2)+(nub*(.6*_n.noise(q*1.1)+.7*_n.noise(q*2.6))+.10*_n.noise(q*.05)+.10*_n.noise(Vector((x*.02,y*.09,seed))))*min(1,e/edge+.15);return x+o.x*3,y+o.y*3,max(.03,z)
    for j in range(ny+1):
        for i in range(nx+1):x,y,z=pt(i,j);v.append((x*K,y*K,z*K))
    for j in range(ny):
        for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
    n=len(v);per=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
    for i,j in per:x,y,z=v[j*(nx+1)+i];v.append((x,y,.004))
    for k in range(len(per)):a=per[k];c=per[(k+1)%len(per)];f.append((a[1]*(nx+1)+a[0],n+k,n+(k+1)%len(per),c[1]*(nx+1)+c[0]))
    super(J,s).raw(v,f,m,True);return lambda t,sx:(sx*w/2+_n.noise(Vector((t*.035,seed,1)))*wav*3,t)
def bedrug3():
    s=C_('SM_B_BedRug3');random.seed(4);rugnet(s,262,166,1.75,'M_B_CreamRug',1.15,.62,3)
    for sx in(-1,1):                                        # looped wool ends
        for k in range(150):
            y=-82.5+165*k/149+random.uniform(-.3,.3);x=sx*131;d=random.uniform(1.1,2.3);s.rod([((x-sx*.6)*K,y*K,1.2*K,.42*K),((x+sx*d*.6)*K,(y+random.uniform(-.4,.4))*K,.85*K,.46*K),((x+sx*d)*K,(y+random.uniform(-.7,.7))*K,.4*K,.34*K)],'M_B_CreamRug',6)
    s.finish()
def rug3():
    s=C_('SM_B_Rug3');R=random.Random(3);W_,L_=292.6,243.8;edge=rugnet(s,W_,L_,1.0,'Rug',1.7,.26,6,wav=.25,edge=.9)
    for sx in(-1,1):
        s.rod([((edge(t,sx)[0])*K,t*K,.55*K,.42*K) for t in[-L_/2+L_*k/120 for k in range(121)]],'Fringe',6)
        y=-L_/2+.2
        while y<L_/2-.2:                                    # knotted cotton fringe in loose clumps
            c=1.6*_n.noise(Vector((y*.22,sx*5,2)));l=6.2*(1+.10*_n.noise(Vector((y*.5,sx,4))))*R.uniform(.88,1.05);x=edge(y,sx)[0];q=R.uniform(-.5,.5);pts=[]
            for a in(0,.2,.5,.8,1):pts.append(((x+sx*l*a)*K,(y+(c+q)*a*a+.16*math.sin(a*8+y))*K,(.62-.42*min(1,a*2.2)+.10*abs(math.sin(a*5+y*3)))*K,(.13 if a<.9 else .09)*K))
            s.rod(pts,'Fringe',5);y+=.40
    s.finish()
# ---- PART2
# lathed rings and shades that must stay open: drop the flat end caps the profile helper adds
def uncap(s,k=1):
    import bmesh
    for o in s.o[-k:]:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)>8],context='FACES_ONLY');bm.to_mesh(o.data);bm.free()
# ------------------------------------------------------------------ Close Encounter, from the maker's drawing (inches, front = -Y)
def swivel5():
    s=J('SM_B_Swivel5');n=2.35;y0=1.5;S_=16.0;Lc=15.9+S_;R_=6.7        # straight arm run, then the round back
    zt=lambda y:26.9+(y+8)*.101;zb=lambda y:12.9-(y+8)*.114
    def at(st,z):                                           # station 0 = arm tip .. 1 = middle of the back; z = height
        k=(z-11)/18.3;X=11.4+4.75*k;Yb=9.0+5.6*k;L=st*Lc
        if L<S_-.0:y=-14.3+L*(y0+14.3)/S_;x=X*(1-.045*max(0,(-y-2)/12.3)**2)
        else:a=(L-S_)/(Lc-S_)*pi/2;x=X*max(0,cos(a))**(2/n) if a<pi/2-1e-6 else 0;y=y0+(Yb-y0)*math.sin(a)**(2/n)
        return x,y
    def fn(u,v):
        q=abs(2*u-1);st=1-q;L=st*Lc;y=at(st,20)[1];w=2*v-1;L=L+R_*(1-math.sqrt(max(0,1-w*w)))*(1-min(1,L/(S_*1.05)))**1.0;st=L/Lc;y=at(st,20)[1];c=(zt(y)+zb(y))/2;H=(zt(y)-zb(y))/2;z=c+H*w;x,y=at(st,z);return (x if u<.5 else -x),y,z
    U=[];m=46
    for i in range(m+1):t=i/m;U.append(.5*(.42*t+.58*(1-math.cos(t*pi/2))))
    U=U+[1-q for q in U[::-1][1:]];se=(S_+ .33*(Lc-S_))/Lc/2;U=sorted(set([round(q,5) for q in U]+[round(k+d,5) for k in(se,1-se) for d in(-.006,-.003,0,.003,.006)]))
    Vv=[.5-.5*cos(pi*j/30) for j in range(31)]
    s.slab(fn,0,0,2.55,BO,U=U,Vv=Vv,lip=1.5,crease=(se,1-se),cfix=6)
    seat=lambda x,y:V3((x,y-1.2,15.2+.010*x*x-.012*y-(.020*(-y-6)**2 if y<-6 else 0)))
    s.cush(BO,ell(12.0,12.6,10.4,4.6,2.8),seat,2.15,2.1,nr=34,na=160,p=3.2,seam=.07)
    s.lathe([(1.0,3.0),(1.0,11.2),(.9,11.4)],BL,32);s.lathe([(1.35,2.9),(1.35,4.7),(1.0,4.75)],BL,32)
    for x,y in((1,0),(-1,0),(0,1),(0,-1)):s.raw([(x*r-y*w*o,y*r+x*w*o,z) for r,z,o in((.6,10.8,.8),(7.2,12.9,.7)) for w,z in((-1,z),(1,z),(1,z+.7),(-1,z+.7))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],BL,False,[('BEVEL',dict(width=.08*I,segments=2))])
    for k in range(4):
        a=pi/4+k*pi/2;c,q=cos(a),sin(a);v=[(c*r-q*w*o,q*r+c*w*o,z) for r,lo,hi,o in((.7,2.9,4.55,.62),(14.7,.42,1.75,.56)) for w,z in((-1,lo),(1,lo),(1,hi),(-1,hi))]
        s.raw(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],BL,False,[('BEVEL',dict(width=.12*I,segments=3))]);s.lathe([(.5,0),(.55,.1),(.55,.46)],BK,16,c*14.0,q*14.0)
    s.finish()
# ------------------------------------------------------------------ ceiling fittings (pivot at the ceiling)
S3='S_U02_Steel3'
def disclight():                                            # 5 in surface disc: white rim, frosted face
    s=C_('SM_B_DiscLight');s.l([(6.15,0),(6.3,-.12),(6.3,-1.75),(6.15,-2.05),(5.85,-2.15)][::-1],'L_CanTrim',0,0,0,72);uncap(s);s.l([(.01,-2.12),(3,-2.12),(5.4,-2.08),(5.88,-1.98)],'L_CanLens',0,0,0,72);s.finish()
def fittings2():
    src=open(D+'/g_rooms.py',encoding='utf-8').read().split('def fittings():')[1].split('\n# ----')[0].replace("R('SM_B_Fittings')","C_('SM_B_Fittings2')")
    a=src.index("    y=-395.5;s.b(874");e=src.index("    s.b(1046,1088");src=src[:a]+"    ceilbits(s);thermo(s)\n"+src[e:];g=dict(globals());G_=open(D+'/g_rooms.py',encoding='utf-8').read();exec('def plate('+G_.split('def plate(')[1].split('\ndef ')[0],g);exec('def fx():'+src,g);g['fx']()
def ceilbits(s):
    W_='S_U02_White'
    def cap(x,y,z):s.l([(.01,-.55),(3.9,-.55),(4.2,-.4),(4.25,-.15),(4.1,0)],W_,x,y,z,40)                      # concealed sprinkler cover
    def smoke(x,y,z):
        s.l([(5.6,-3.9),(6.0,-3.4),(6.2,-1.6),(6.8,-1.2),(6.9,-.2),(6.7,0)],W_,x,y,z,56);s.l([(.01,-4.35),(3.4,-4.3),(5.6,-3.9)],W_,x,y,z,56);s.l([(.01,-4.6),(1.1,-4.55),(1.3,-4.3)],W_,x+1.6,y,z,24)
        for k in range(10):a=k*pi/5;s.b(-.9,.9,5.75,6.12,-3.0,-2.3,'S_U02_LedgeEdge',0,math.degrees(a),(x,y,z))
    for x,y in((280,-296),(620,-304)):cap(x,y,305)
    cap(597,-666,274);cap(966,-448,257);cap(1116,-753,257);smoke(627,-446,305);smoke(485,-667,274);smoke(1150,-560,257)
    x,y,z=401,-668,274                                      # bedroom sounder: ringed disc with slots
    s.l([(.01,-1.6),(2.6,-1.6),(8.4,-1.75),(9.6,-1.3),(9.9,-.5),(9.8,0)],W_,x,y,z,72)
    for r in(8.1,7.3,6.5,5.7,4.9):s.r([(x+r*cos(2*pi*k/64),y+r*sin(2*pi*k/64),z-1.78,.16) for k in range(65)],W_,6)
    for r in(3.1,3.7,4.3):
        for q in(0,1):s.r([(x+r*cos(a),y+r*sin(a),z-1.76,.13) for a in[q*pi+.35+1.7*k/14 for k in range(15)]],'S_U02_LedgeEdge',6)
def thermo(s):                                              # 8760: back plate, rounded body, dark screen
    y=-395.5;x,z=880.2,122.;P=lambda w,h,r,d:[(x+a,d,z+c) for a,_,c in loop(-w/2,w/2,-h/2,h/2,0,r,8)]
    Bq=lambda L:[(a*K,-c*K,e*K) for a,c,e in L];s.rings([Bq(P(13.2,13.2,2.2,y)),Bq(P(13.2,13.2,2.2,y-.7)),Bq(P(12.6,12.6,2.,y-.95))],WH);s.rings([Bq(P(10.6,10.6,1.8,y-.9)),Bq(P(11.6,11.6,1.8,y-1.3)),Bq(P(11.6,11.6,1.7,y-2.5)),Bq(P(11,11,1.6,y-2.8))],WH)
    s.rings([Bq(P(8.6,8.2,.5,y-2.7)),Bq(P(8.6,8.2,.5,y-2.9))],BG);s.b(x-1.9,x-.3,y-2.93,y-2.88,z-1.4,z+1.4,'M_B_CoverGrey',0) if 0 else None
# ------------------------------------------------------------------ lamps
def arcpipe(s,P,r,rad,m,n=20):s.tube(P,r,m,rad,n,14)
def floorlamp3():                                           # Trio: recessed perforated tops, knurled knobs, pinhole ring (8754)
    s=C_('SM_B_FloorLamp3');m='M_B_Nickel3';th=math.radians(-177);L=lambda dx,dy:(dx*cos(th)+dy*sin(th),-dx*sin(th)+dy*cos(th))
    s.l([(6.7,0),(6.95,.15),(7.0,.4),(7.0,24.6),(6.9,24.9),(6.6,25.0),(1.7,25.0),(1.65,25.5),(1.3,25.6)],m,0,0,0,96);s.r([(0,0,25,1.2),(0,0,170,1.2)],m,28);s.l([(1.2,0),(1.15,.3),(.9,.45),(.01,.45)],m,0,0,170,28)
    for (dx,dy),z,tilt,(tx,ty) in(((-7,-16.5),151,4,(0,-1)),((15,8),134,34,(-.35,-.94)),((-9,15),112,26,(.43,.9))):
        hx,hy=L(dx,dy);n=math.hypot(hx,hy);u=(hx/n,hy/n);b_=L(tx,ty);k=math.hypot(*b_);a=math.radians(tilt);ax=Vector((-b_[0]/k*sin(a),-b_[1]/k*sin(a),cos(a)))
        s.cy((u[0]*.4,u[1]*.4,z),(u[0],u[1],0),[(1.0,0),(1.7,.5),(1.75,.9),(1.75,2.2),(1.5,2.5),(.62,2.6),(.62,n-8.8),(1.0,n-8.6),(1.05,n-8.0),(1.05,n-6.0)],m,28)
        c=Vector((hx,hy,z));o=c-ax*13
        s.cy(o,ax,[(5.7,1.2),(5.85,.15),(6.0,0),(6.2,.12),(6.25,.4),(6.25,22.9),(6.15,23.2),(5.95,23.3),(5.8,23.2),(5.72,22.9),(5.7,20.9),(5.6,20.7)],m,80);uncap(s)
        s.cy(o,ax,[(5.68,1.3),(5.68,20.6),(.01,20.62)],'M_B_CoverWhite',56);s.cy(o,ax,[(5.66,20.64),(.01,20.7)],m,56)             # white inside, recessed cap
        q=ax.orthogonal().normalized();w=ax.cross(q)
        for i in range(12):e=q*cos(2*pi*i/12)+w*sin(2*pi*i/12);s.cy(o+e*4.1+ax*20.68,ax,[(.30,0),(.30,.05),(.01,.05)],DK,12)
        R=[]
        for zz,k_ in((20.6,1.),(23.6,1.),(23.8,.9)):R.append([tuple((lambda p:(p.x*K,-p.y*K,p.z*K))(o+ax*zz+(q*cos(2*pi*i/48)+w*sin(2*pi*i/48))*(1.05+.05*(i%2))*k_)) for i in range(48)])
        s.rings(R,CH)
        s.cy(o+ax*6,ax,[(.01,0),(1.6,.5),(2.6,2.2),(2.9,4),(2.4,6.2),(1.4,8.6),(1.3,11)],'L_CanLens',32)
        for i in range(24):e=q*cos(2*pi*i/24)+w*sin(2*pi*i/24);s.cy(o+ax*1.7+e*6.24,e,[(.14,0),(.14,.05),(.01,.05)],'M_B_CoverWhite',8)
    s.finish()
def bedlamp3():                                             # Crane: one bent tube, tapered nickel shade, candle bulb (8718, 8719)
    s=C_('SM_B_BedLamp3');m='M_B_Nickel3';c=lambda p:(lambda a,dx,dy:(dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a)))(math.radians(109),p[0]-109,p[1]+927);(px,py),(hx,hy)=c((102,-953)),c((103,-930));d=Vector((hx-px,hy-py,0));n=d.length;d/=n
    W_=lambda t,z:(px+d.x*t,py+d.y*t,z);s.l([(12.6,0),(12.7,.2),(12.7,.7),(12.3,1.0),(3,2.4),(1.5,2.9),(1.25,3.6)],m,px,py,0,80)
    arcpipe(s,[W_(0,2),W_(0,118),W_(n*.80,139.5),W_(n,134),W_(n,118.5)],.78,5.5,m);s.l([(.8,0),(1.25,.2),(1.3,2.2),(1.0,2.5),(.8,2.5)],m,hx,hy,118.4,24)
    s.l([(8.15,101.7),(8.5,101.5),(8.62,101.7),(8.55,102.4),(5.3,117.4),(4.9,118.2),(4.3,118.6),(.8,118.7)],m,hx,hy,0,88);uncap(s);s.l([(8.4,101.9),(5.1,117.3),(.01,117.9)],'M_B_NickelIn',hx,hy,0,72)
    s.l([(1.3,117),(1.35,113.6),(1.5,113.4),(1.75,111.6),(1.5,109.2),(.7,106.8),(.01,105.6)][::-1],'L_CanLens',hx,hy,0,24);s.finish()
def readlamp2():                                            # Verge: thin bent stalk and a small drum head
    s=C_('SM_B_ReadLamp2');m='M_B_LampGrey';a=math.radians(9.6);dx,dy=1103-1117.7,-122+143.1;hx,hy=dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a);L=math.hypot(hx,hy);d=(hx/L,hy/L);bx,by=-d[0]*4,-d[1]*4
    s.l([(12.4,0),(12.65,.2),(12.65,.75),(12.4,1.0),(1.6,1.15),(1.4,1.9),(.8,2.0)],m,bx,by,0,80);q=lambda t,z:(bx+d[0]*t,by+d[1]*t,z)
    arcpipe(s,[q(0,1),q(0,60),q(-9.5,96),q(-6.5,101.6),q(L+4-4.5,103.4)],.72,3.4,m)
    s.l([(5.2,98.75),(5.75,98.6),(5.95,98.9),(5.95,105.6),(5.7,106.1),(5.2,106.2),(.01,106.2)],m,hx,hy,0,64);uncap(s);s.l([(5.3,99.3),(.01,99.5)],'M_B_CoverWhite',hx,hy,0,48);s.l([(1.0,0),(1.0,.9),(.85,1.05),(.01,1.05)],m,hx,hy,106.15,24);s.finish()
def perf(s,cx,yf,cz,a,c,m,pitch=.66,rh=.205,bend_=0,e=2.7): # perforated oval sheet, slightly curved, real holes; UE cm, faces +Y
    v=[];f=[];h3=pitch*math.sqrt(3)/2;ny=int(2*c/h3)+2;nx=int(2*a/pitch)+2;ins=lambda x,z:(abs(x/a)**e+abs(z/c)**e)<=1
    Y=lambda x:yf-bend_*(x/a)**2;hexr=pitch/math.sqrt(3);T=.12
    for j in range(-ny//2,ny//2+1):
        for i in range(-nx//2,nx//2+1):
            x=(i+.5*(j%2))*pitch;z=j*h3
            if not ins(x*1.012,z*1.012):continue
            o=len(v)
            for y_ in(0,-T):
                for r in(hexr,rh):
                    for k in range(6):q=pi/6+k*pi/3;X,Z=x+r*cos(q),z+r*sin(q);t=(abs(X/a)**e+abs(Z/c)**e)**(1/e);(X,Z)=(X/t,Z/t) if t>1 and r==hexr else (X,Z);v.append(((cx+X)*K,-(Y(X)+y_)*K,(cz+Z)*K))
            for k in range(6):
                l=(k+1)%6;f+=[(o+k,o+6+k,o+6+l,o+l),(o+12+l,o+18+l,o+18+k,o+12+k),(o+6+k,o+18+k,o+18+l,o+6+l)]
    super(J,s).raw(v,f,m,False)
    P=[(cx+a*math.copysign(abs(cos(t))**(2/e),cos(t)),0,cz+c*math.copysign(abs(sin(t))**(2/e),sin(t))) for t in[2*pi*k/120 for k in range(121)]];s.r([(x,Y(x-cx)-T/2,z,.13) for x,_,z in P],m,8)
def bedstool2():                                            # stool, three plain books, perforated double-shade lamp (8712, 8714)
    s=C_('SM_B_BedStool2');s.l([(17.4,42.5),(18.1,42.9),(18.3,43.6),(18.1,44.4),(17.6,44.8)],'M_B_AshPale',0,0,0,96)
    for k in range(3):a=math.radians(90+120*k);c,d=cos(a),sin(a);s.r([(17*c,17*d,0,1.35),(17*c,17*d,.3,1.5),(11*c,11*d,42.7,2.1)],'M_B_ShelfWhite',20)
    for j,(w,h,mm) in enumerate(((22,2.3,'M_B_CoverWhite'),(20,1.9,'M_B_CoverSand'))):
        z=44.8+j*2.3;a=5*j-4
        s.b(-w/2,w/2,-7.4,7.4,0,.22,mm,.06,a,(1,7.4,z));s.b(-w/2,w/2,-7.4,7.4,h-.22,h,mm,.06,a,(1,7.4,z));s.b(-w/2,w/2,7.2,7.4,0,h,mm,.06,a,(1,7.4,z));s.b(-w/2+.4,w/2-.4,-7.0,7.2,.2,h-.2,'M_B_Pages',0,a,(1,7.4,z))
    m='M_B_LampCream';y=-6.5;s.l([(4.6,44.8),(4.85,44.9),(4.85,45.3),(4.2,45.8),(4.1,46.2),(4.1,63.2),(3.9,63.4),(3.7,63.2),(3.7,60)],m,0,y,0,56);s.l([(.01,60.6),(2.6,61),(3,64),(2.2,68),(.01,69.6)],'L_CanLens',0,y,0,28)
    perf(s,0,y-4.7,74,14.6,24.5,m,bend_=-3.6);perf(s,0,y+4.75,67,8.9,14.8,m,bend_=1.6);s.cy((0,y+4.7,57.5),(0,1,0),[(1.1,0),(1.15,.2),(1.15,.75),(.95,.95),(.01,.95)],m,24);s.r([(0,y-4.8,57.5,.4),(0,y+4.8,57.5,.4)],m,10);s.finish()
def orb2():                                                 # opal globe with a flat foot
    s=C_('SM_B_Orb2');R=12.7;P=[(R*math.sin(t),12.0-R*cos(t)) for t in[.34+(pi-.34)*k/40 for k in range(41)]];s.l([(.01,.02),(4.0,.02)]+P,'OrbGlass',0,0,0,96);s.finish()
# ------------------------------------------------------------------ sinks and vanities
def rrect(x0,x1,y0,y1,r,n=10):
    o=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for k in range(n+1):q=math.radians(a+90*k/n);o.append((cx+r*cos(q),cy+r*sin(q)))
    return o
def basin(s,x0,x1,y0,y1,zt,zb,m,dx,dy,r=2.2,taper=.7,fr=3.,dr=4.4,slope=.9):   # undermount bowl with coved floor falling to the drain
    den=lambda P:[(a[0]+(c[0]-a[0])*i/9,a[1]+(c[1]-a[1])*i/9) for j,(a,c) in enumerate(zip(P,P[1:]+P[:1])) for i in(range(9) if j%11==10 else (0,))]   # points along the straight sides keep the drain round
    I_=lambda k,z,rr:[(x,y,z) for x,y in den(rrect(x0+k,x1-k,y0+k,y1-k,rr))];L=[I_(0,zt,r),I_(.12,zt-.5,r),I_(taper,zb+fr,r)]
    for k in range(1,7):a=pi/2*k/6;L.append(I_(taper+fr*(1-cos(a)),zb+fr*(1-math.sin(a)),r+fr*.5*(1-cos(a))))
    base=L[-1];C=[(dx+dr*cos(t),dy+dr*sin(t)) for t in[math.atan2(y-dy,x-dx) for x,y,_ in base]]
    for k in range(1,9):t=k/8;L.append([(p[0]+(c[0]-p[0])*t,p[1]+(c[1]-p[1])*t,zb-slope*t**.8) for p,c in zip(base,C)])
    e=1.;out=[I_(-e,zt,r+e),I_(-e,zb+fr,r+e),I_(taper-e+1.5,zb-slope-1.2,r+1)];cen=[[(dx+(c[0]-dx)*.98,dy+(c[1]-dy)*.98,zb-slope-1.2) for c in C]]
    A=[[(x*K,-y*K,z*K) for x,y,z in q] for q in cen+out[::-1]+L];A.append([(x*K,-y*K,z*K) for x,y,z in cen[0]]);s.rings(A,m,(False,False))
def slabhole(s,X0,X1,Y0,Y1,z0,z1,holes,m):                  # stone slab with rounded, softly eased openings; holes along X
    xs=[X0]+[(a[1]+c[0])/2 for a,c in zip(holes,holes[1:])]+[X1]
    for h,(a,c) in zip(holes,zip(xs,xs[1:])):
        P=rrect(h[0],h[1],h[2],h[3],h[4]);cx,cy=(h[0]+h[1])/2,(h[2]+h[3])/2;O=[]
        for x,y in P:t=min((((c if x>cx else a)-cx)/(x-cx)) if abs(x-cx)>1e-6 else 1e9,(((Y1 if y>cy else Y0)-cy)/(y-cy)) if abs(y-cy)>1e-6 else 1e9);O.append((cx+(x-cx)*t,cy+(y-cy)*t))
        for q in((a,Y0),(c,Y0),(a,Y1),(c,Y1)):i=min((i for i in range(len(O)) if (P[i][0]>cx)==(q[0]>cx) and (P[i][1]>cy)==(q[1]>cy)),key=lambda i:(O[i][0]-q[0])**2+(O[i][1]-q[1])**2);O[i]=q      # each corner of the slab from its own quarter: on a long counter two corners took the same point, and a triangle stayed open
        J_=lambda Q,z,k=0:[((x+(k if x>cx else -k))*K,-(y+(k if y>cy else -k))*K,z*K) for x,y in Q];s.rings([J_(O,z1),J_(P,z1,.22),J_(P,z1-.07,.06),J_(P,z1-.25),J_(P,z0),J_(O,z0),J_(O,z1)],m,(False,False),smooth=False)
def drain(s,x,y,z,r,m,black=True):
    s.l([(r+.5,.05),(r+.4,.25),(r-.1,.3),(r-.5,0),(r-.6,-1.2)],m,x,y,z,48);uncap(s);s.l([(.01,-1.3),(r-.55,-1.1)],BK if black else m,x,y,z,40)
    if black:[s.b(.5,r-.7,-.14,.14,-1.2,-.85,DK,.05,k*45,(x,y,z)) for k in range(8)]
SK=(80.,138.,-584.5,-543.)                                  # kitchen bowl
def kitcab2():
    src=open(D+'/h_models.py',encoding='utf-8').read().split('def kitcab():')[1].split('def faucet():')[0].replace("H('SM_B_KitCab')","C_('SM_B_KitCab2')").replace("s.b(a,c,KB,q,10,71 if a<30 else 88,CB,0)","[s.b(*t_,CB,0) for t_ in(((20.4,206.6,KB,q,10,62),(20.4,76,KB,q,62,71),(142,206.6,KB,q,62,71),(76,142,q-2,q,62,71)) if a<30 else((a,c,KB,q,10,88),))]").replace("s.b(74,144,q-1.5,q,71,88,CB,0)","s.b(74,144,q-1.5,q,70,88,CB,0)")
    a=src.index("    sx0,sx1,sy0,sy1=");e=src.index("    s.b(20.4,330.1,-595.6");src=src[:a]+"""    x0,x1,y0,y1=SK;slabhole(s,20.4,206.5,KB,-532,88,92,[(x0,x1,y0,y1,2.2)],QW);s.b(283.3,331.9,KB,-532,88,92,QW,0)
    basin(s,x0-.35,x1+.35,y0-.35,y1+.35,87.98,67.2,S3,109,-568,2.4);drain(s,109,-568,66.3,4.6,S3)
"""+src[e:];g=dict(globals());exec('def kc():'+src,g);g['kc']()
def faucet2():                                              # 8727, 8728: brushed pull-down gooseneck, side lever, slotted air gap
    s=C_('SM_B_Faucet2');x,y,z=109.,-589.6,92.;m=S3
    s.l([(2.75,0),(2.75,.35),(2.45,.5),(2.4,.7),(2.4,11.2),(2.25,11.5),(1.75,11.6)],m,x,y,z,48);R=10.2
    A=[(x,y,z+11),(x,y,z+31)]+[(x,y+R*(1-cos(t)),z+31+R*math.sin(t)) for t in[pi*k/28 for k in range(1,29)]]+[(x,y+2*R,z+27.4)];s.r([(*p,1.62) for p in A],m,28)
    s.cy((x,y+2*R,z+27.6),(0,0,-1),[(1.62,0),(1.8,.05),(1.85,.3),(1.85,10.4),(1.7,10.8),(1.45,10.8),(1.4,10.3),(.01,10.3)],m,36);s.cy((x,y+2*R,z+27.9),(0,0,-1),[(1.66,0),(1.66,.35)],DK,36)
    s.cy((x+2.1,y,z+7.4),(1,0,0),[(1.55,0),(1.55,3.4),(1.45,3.7),(.01,3.7)],m,32);s.r([(x+4.6,y,z+7.4,.45),(x+5.6,y+.6,z+6.9,.42),(x+9.4,y+3.4,z+4.8,.36),(x+9.6,y+3.5,z+4.7,.3)],m,14)
    s.l([(2.15,0),(2.15,.3),(1.95,.4),(1.95,5.6),(1.8,5.95),(.01,6)],m,x+19,y+.4,z,36);[s.b(-.95,.95,1.8,2.0,h,h+.35,DK,0,0,(x+19,y+.4,z)) for h in(3.4,4.3)];s.finish()
def vanity2(s,x0,x1,yw,XS,paper=None,d=53):
    """Floating cabinet with one or two undermount basins, as photographed in the hall bathroom (8671, 8672)."""
    src=open(D+'/g_rooms.py',encoding='utf-8').read().split('def vanity(')[1].split('def toilet(')[0];src=src[src.index('\n')+1:]
    a=src.index("    for q in((x0,xs-sw,yw,y1)");e=src.index("    s.b(x0,x1,yw,yw+2,T1");src=src[:a]+"    slabhole(s,x0,x1,yw,y1,T0,T1,[(q-sw,q+sw,cy-sd,cy+sd,1.6) for q in XS],QZ)\n"+src[e:]
    a=src.index("    e=1.2;zb=71.");e=src.index("    if paper:");src=src[:a]+"""    for xs in XS:
        basin(s,xs-sw-.3,xs+sw+.3,cy-sd-.3,cy+sd+.3,T0-.02,71.5,PO,xs,cy-2,1.8,1.6,4.,2.6,.5);s.l([(2.9,.1),(2.8,.35),(2.2,.4),(2.0,.1),(1.9,.7),(1.6,.85),(.01,.9)],S3,xs,cy-2,71.0,36)
        fy=yw+9.5;m=S3;s.b(xs-2.5,xs+2.5,fy-2.5,fy+2.5,T1,T1+.5,m,.15);s.b(xs-2.2,xs+2.2,fy-2.2,fy+2.2,T1+.4,T1+16.2,m,.3);s.b(xs-2.2,xs+2.2,fy-1,fy+14.4,T1+11.4,T1+13.8,m,.3);s.cy((xs,fy+12.6,T1+11.5),(0,0,-1),[(1.1,0),(1.1,.4),(.9,.45),(.01,.3)],DK,20)
        s.b(xs-1.1,xs+1.1,fy-1.1,fy+1.1,T1+16.1,T1+17.0,m,.05);s.b(xs-2.1,xs+2.1,fy-2.2,fy+8,T1+16.9,T1+17.8,m,.3)
"""+src[e:]
    if len(XS)>1:                                          # pairs of doors under the basins, drawers between them
        a=src.index("    for p in(a,c-dw):");e=src.index("    for xs in XS:") if "    slabhole" not in src else src.index("    slabhole")
        src=src[:a]+"""    w=68.
    for p in(a,c-w):
        front(p,p+w/2,33,T0);front(p+w/2,p+w,33,T0);pull(p+w/2-4.5,62,True,18);pull(p+w/2+4.5,62,True,18)
    for z0,z1 in((33,48.5),(48.5,64),(64,T0)):front(a+w,c-w,z0,z1);pull((a+c)/2,z1-6,False,18)
"""+src[e:]
    src=src.replace("y1=yw+d;c0,c1","sw,sd=24.5,16.;y1=yw+d;c0,c1",1);g=dict(globals());exec('def vn(s,x0,x1,yw,XS,paper,d,xs=0):\n'+src,g);g['vn'](s,x0,x1,yw,XS,paper,d,XS[0])
XT=(771.,869.)
def van1():s=C_('SM_B_Bath1_Vanity2');vanity2(s,721.1,919,-966.7,XT,1);s.finish()
def van2():s=C_('SM_B_Bath2_Vanity2');vanity2(s,880.7,1012.2,-664,(948.5,),-1);s.finish()
def showerset(s,P,m,c,zz):                                  # Delta-style head (8742) and valve (8741)
    pt=lambda d,w,z:P(d,w,z);s.r([(*pt(m,c+.2,zz),3.1),(*pt(m,c-.7,zz),3.1),(*pt(m,c-1.1,zz),2.4),(*pt(m,c-1.2,zz),1.15)],S3,32)
    A=[pt(m,c-1,zz),pt(m,c-8,zz+.6),pt(m,c-15.5,zz-5)];s.tube([tuple(a) for a in A],1.08,S3,4.5,18,10);h=Vector(pt(m,c-15.5,zz-5));ax=(Vector(pt(m,c-20.5,zz-13.5))-h).normalized()
    s.cy(h-ax*.6,ax,[(1.2,0),(1.9,.6),(2.1,1.6),(1.6,2.6),(1.7,3.0),(2.6,3.4),(2.8,5.4),(6.9,6.1),(7.6,6.6),(7.7,7.2),(7.7,8.8),(7.4,9.2),(.01,9.3)],S3,56);q=ax.orthogonal().normalized();w=ax.cross(q);o=h+ax*8.72
    for r,n in((1.2,5),(2.8,9),(4.4,14),(5.9,18)):
        for i in range(n):t=2*pi*i/n+r;s.cy(o+(q*cos(t)+w*sin(t))*r,ax,[(.3,0),(.26,.18),(.01,.2)],DK,8)
    e=Vector(pt(m,c-1,112))-Vector(pt(m,c,112));e.normalize();o=Vector(pt(m,c,112));s.cy(o,e,[(8.7,0),(8.75,.2),(8.6,.6),(6,1.1),(3.6,1.25),(3.4,1.3)],S3,72);s.cy(o,e,[(3.3,1.2),(3.3,4.2),(3.0,4.4),(3.0,5.2),(3.2,5.4),(3.2,8.4),(2.9,8.8),(.01,8.9)],S3,48)
    k=Vector(pt(m+1,c,112))-Vector(pt(m,c,112));z=Vector((0,0,1));s.r([(*(o+e*7),1.2),(*(o+e*7-z*3.4),1.15),(*(o+e*7-z*3.6),.95),(*(o+e*7-z*10),1.0),(*(o+e*7-z*10.3),.8)],S3,20);s.r([(*(o+e*3.6),1.0),(*(o+e*4.2+k*4.6+z*1.6),1.0),(*(o+e*4.6+k*9.4+z*3.6),.95),(*(o+e*4.6+k*9.7+z*3.7),.8)],S3,18)
def shower2(s,o,dep,wid,Wd,Dp,H=257.,mosaic=False):
    src=open(D+'/g_rooms.py',encoding='utf-8').read().split('def shower(')[1].split('def skirt(')[0];src=src[src.index('"""',src.index('"""')+3)+4:]
    a=src.index("    m=Dp*.42;zz=208");src=src[:a]+"    showerset(s,P,Dp*.42,c,206)\n"
    if mosaic:
        a=src.index("    B(t,Dp-5.5,a,c,0,2.4");e=src.index("    dw=60.;e=a+dw");src=src[:a]+"    mosaicfloor(s,P,B,t,Dp,a,c)\n"+src[e:]
        src=src.replace("e-.2,9,209","e-.2,12,209").replace("c-.6,8.3,209","c-.6,11.4,209").replace("c-1.6,c,8,209","c-1.6,c,11,209").replace("e,c,7.9,9.2","e,c,10.9,12.2").replace("e+.25,9,209","e+.25,12,209")
    g=dict(globals(),TW='S_U02_TileWall');exec('def sh(s,o,dep,wid,Wd,Dp,H):\n'+src,g);g['sh'](s,o,dep,wid,Wd,Dp,H)
def mosaicfloor(s,P,B,t,Dp,a,c):                            # 2 in stone mosaic falling to a square drain, stone curb (8738, 8739)
    d1=Dp-12;B(t,d1,a,c,0,1.5,'M_B_Grout',0);B(d1,Dp+1.2,a-.0,c,0,11,'S_U02_Quartz',.35);R=random.Random(12);p=5.35;nd=int((d1-t)/p);nw=int((c-a)/p);od=(d1-t-nd*p)/2+t;ow=(c-a-nw*p)/2+a;dc,wc=t+(d1-t)*.5,(a+c)/2;dc=od+round((dc-od)/p)*p;wc=ow+round((wc-ow)/p)*p
    for i in range(nd):
        for j in range(nw):
            d,w=od+i*p,ow+j*p
            if abs(d+p/2-dc)<p and abs(w+p/2-wc)<p:continue
            B(d+.17,d+p-.17,w+.17,w+p-.17,1.2,1.85+R.uniform(-.03,.03),R.choice(('M_B_Mosaic1','M_B_Mosaic1','M_B_Mosaic2','M_B_Mosaic3')),.12)
    for k in range(5):                                      # drain: nested square slots
        q=5.2-k*1.0;[B(*z_,1.4,1.95,S3,.08) for z_ in((dc-q,dc-q+.62,wc-q,wc+q),(dc+q-.62,dc+q,wc-q,wc+q),(dc-q,dc+q,wc-q,wc-q+.62),(dc-q,dc+q,wc+q-.62,wc+q))]
    B(dc-5.2,dc+5.2,wc-5.2,wc+5.2,1.4,1.55,DK,0);B(dc-.5,dc+.5,wc-.5,wc+.5,1.5,1.95,S3,.05)
def shw1():s=C_('SM_B_Bath1_Shower2');shower2(s,(867.2,-700.3),(0,-1),(1,0),145.2,106,mosaic=True);s.finish()
def shw2():s=C_('SM_B_Bath2_Shower2');shower2(s,(649.5,-664),(1,0),(0,1),148.7,92);s.finish()
# ------------------------------------------------------------------ office shelf: Blu Dot NeedWant Narrow (42 x 19 x 73 in), front = +Y, left = -X
def lumbar():
    clear();cols=[boxcol(-52,52,-23,23,-3,2.6,.2)];W,H=88,43;M_=pose((0,0,(2.6+8.6)/2.54),(-90,0,0));v,f,ix=cushion_net(W*K*IN if 0 else W*.01,H*.01,56,rc=.02)
    keep('lumbar',lambda:(simulate([M_@q for q in v],f,cols,50,start=[M_@q for q in plump(ix,56,W*.01,H*.01,.155,e=.46,pull=.045,seed=6)],press=1.0,mass=.12,ten=30,bend=1.4,shear=8,damp=15,air=4,grav=.12,fr=20,dist=.003),f,(ix,56)))
def on_net(v,ix,n):
    def at(u,w,sg=-1):
        x,y=(u+1)/2*n,(w+1)/2*n;x=max(0,min(n,x));y=max(0,min(n,y));i,j=min(n-1,int(x)),min(n-1,int(y));fx,fy=x-i,y-j;q=lambda a,c:Vector(v[ix[(0 if a in(0,n) or c in(0,n) else sg,a,c)]])/IN
        return (q(i,j)*(1-fx)+q(i+1,j)*fx)*(1-fy)+(q(i,j+1)*(1-fx)+q(i+1,j+1)*fx)*fy
    return at
def vase2(s,X,Y,Z,rz=0):                                    # two-necked ribbed clay vase (8771, 8779), 22 cm tall
    from mathutils import Matrix as Mx
    q0=set(b.data.objects);t=C_('t')
    def lobe(sx):
        P=[(0,4.2,3.4,3.6),(1.2,5.0,4.6,4.6),(3.5,5.2,5.6,5.5),(6.5,4.7,6.1,6.0),(9.5,4.0,5.6,5.7),(12,3.6,4.5,4.9),(14.5,3.4,3.3,3.8),(17,3.2,2.35,2.7),(19.5,3.1,1.95,2.0),(22,3.2,2.0,1.95)];R=[]
        for k in range(45):
            z=22*k/44;i=max(j for j in range(len(P)-1) if P[j][0]<=z+1e-9);a,c=P[i],P[i+1];g=(z-a[0])/(c[0]-a[0]);g=g*g*(3-2*g) if 0 else g;cx,wx,wy=[a[m]+(c[m]-a[m])*g for m in(1,2,3)];R.append([(sx*cx+wx*cos(2*pi*n/48),wy*math.sin(2*pi*n/48),z) for n in range(48)])
        return R
    for sx in(-1,1):t.rings(lobe(sx),'x')
    t.rings([[(5.6*k*cos(2*pi*n/40),3.45*k*math.sin(2*pi*n/40),z) for n in range(40)] for z,k in((.1,1.18),(1.0,1.38),(3.5,1.68),(6.5,1.76),(9,1.66),(11,1.40),(12.6,1.02),(13.8,.55))],'x')
    N=[o for o in b.data.objects if o not in q0];a0=N[0]
    bm=__import__('bmesh').new()
    for o in N:me=o.data;bm.from_mesh(me)
    me=b.data.meshes.new('v');bm.to_mesh(me);o=b.data.objects.new('v',me);b.context.scene.collection.objects.link(o);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.17*IN;w=o.modifiers.new('s','SMOOTH');w.factor=.8;w.iterations=70
    e=o.evaluated_get(b.context.evaluated_depsgraph_get()).to_mesh();V=[Vector(p.co)/IN for p in e.vertices];NN=[p.normal.copy() for p in e.vertices];F_=[tuple(p.vertices) for p in e.polygons]
    for k in N+[o]:b.data.objects.remove(k)
    c,d=cos(math.radians(rz)),math.sin(math.radians(rz));O=[]
    for p,n in zip(V,NN):
        ph=(p.x*.93+(p.z-8)*.30+.028*(p.z-8)*p.x*.6)/.74;am=min(1,max(0,(p.z-.4)/1.2))*min(1,max(0,(21.0-p.z)/1.));p=p+n*(.13*(abs(math.sin(pi*ph))**.7-.5)*2*am if abs(n.z)<.95 else 0);O.append(((X+p.x*c-p.y*d)*K,-(Y+p.x*d+p.y*c)*K,(Z+p.z)*K))
    s.raw(O,F_,'M_B_Clay')
    for sx in(-1,1):s.cy((X+sx*3.2*c,Y+sx*3.2*d,Z+21.3),(0,0,1),[(1.35,.72),(.01,.71)],DK,20)
def knot2(s,X,Y,Z,R=7.6,r=2.75):                            # two strands side by side through a three-lead, four-bight ball knot (8782)
    N=360
    def P(t,off):
        a=t*3*2*pi;f=2+cos(4*a/3);la=(f-2)*.98;h=math.sin(8*a/3);R_=R+2.35*h
        df=-(4/3)*math.sin(4*a/3)*.98;L=math.hypot(cos(la),df);la2=la+off/R_*cos(la)/L;a2=a-off/R_*df/L/max(.35,cos(la));return Vector((R_*cos(la2)*cos(a2),R_*cos(la2)*math.sin(a2),R_*math.sin(la2)))
    for off in(-r*.94,r*.94):
        T=[P(i/N,off) for i in range(N)];RR=[]
        for i in range(N+1):
            p=T[i%N];t=(T[(i+1)%N]-T[(i-1)%N]).normalized();a=t.cross(p).normalized();c=t.cross(a);RR.append([tuple(((Vector((X,-Y,Z))+Vector((p.x,-p.y,p.z))+r*(cos(2*pi*k/18)*Vector((a.x,-a.y,a.z))+math.sin(2*pi*k/18)*Vector((c.x,-c.y,c.z))))*K)) for k in range(18)][::-1])
        s.rings(RR,'M_B_KnotGrey',(False,False))
def hexpot(s,X,Y,Z,rz):                                     # nested planter: six folded petals per layer (8770, 8781)
    m='M_B_ShelfWhite'
    for a0,h0,a1,h1 in((7.2,.3,12.3,9.2),(6.3,.6,9.6,13.4)):
        for k in range(6):
            q=math.radians(rz+60*k);n=Vector((cos(q),math.sin(q),0));t=Vector((-math.sin(q),cos(q),0));w0,w1=a0*math.tan(pi/6)-.12,a1*math.tan(pi/6)-.28;rr=.9;o=[]
            for x,z in((-w0,0),(w0,0)):o.append((x,z))
            for cx,cz,a in((w1-rr,1-0,0),(-w1+rr,1-0,90)):
                for j in range(5):g=math.radians(a+90*j/4);o.append((cx+rr*cos(g),1+(rr*math.sin(g)-rr)/(h1-h0)))
            def pt(p,k_):x,z=p;q_=Vector((X,Y,Z))+n*(a0+(a1-a0)*z+k_)+t*x;return (q_.x*K,-q_.y*K,(q_.z+h0+(h1-h0)*z)*K)
            L=len(o);s.raw([pt(p,0) for p in o]+[pt(p,-.18) for p in o],[tuple(range(L))[::-1],tuple(range(L,2*L))]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],m,False)
        s.rings([[(( X+a0/cos(pi/6)*cos(math.radians(rz+30+60*k)))*K,-(Y+a0/cos(pi/6)*math.sin(math.radians(rz+30+60*k)))*K,(Z+z)*K) for k in range(6)] for z in(h0-.2,h0)],m,smooth=False)
    H=lambda a,z:[((X+a/cos(pi/6)*cos(math.radians(rz+30-60*k)))*K,-(Y+a/cos(pi/6)*math.sin(math.radians(rz+30-60*k)))*K,(Z+z)*K) for k in range(6)]
    s.rings([H(4.9,.7)[::-1],H(5.7,16.8)[::-1],H(5.5,16.8)[::-1],H(4.7,1.2)[::-1]],m,smooth=False)
    for k in range(6):                                      # small round perforations, both faces
        q=math.radians(rz+60*k);n=(cos(q),math.sin(q));t=(-n[1],n[0])
        for i in range(8):
            for z in(15.9,15.1,14.3,13.5,12.7):
                a=4.9+.8*(z-.7)/16.1;u=(i-3.5)*.72
                for sg in(1,-1):d=a+.005 if sg>0 else a-.21;s.cy((X+n[0]*d+t[0]*u,Y+n[1]*d+t[1]*u,Z+z),(sg*n[0],sg*n[1],0),[(.13,.0),(.13,.012),(.01,.012)],DK,6)
def headset(s,X,Y,Z,rz):                                    # plain visor headset on its charging disc
    c,d=cos(math.radians(rz)),math.sin(math.radians(rz));G=lambda x,y,z:((X+x*c-y*d)*K,-(Y+x*d+y*c)*K,(Z+z)*K);s.l([(9,0),(9.3,.3),(9.2,1.3),(8.4,1.7),(.01,1.7)],BK,X+6.5*-d*1,Y+6.5*c,Z,56)
    R=[]                                                    # visor: a curved, rounded shell; its front (+Y) is dark glass
    for k,(y,sx,sz) in enumerate(((0,.86,.80),(.6,.95,.93),(1.6,1,1),(4.6,1,1),(6.2,.985,.97),(7.2,.95,.9),(7.8,.88,.78))):
        o=[]
        for i in range(64):a=2*pi*i/64;x=9.4*sx*math.copysign(abs(cos(a))**.55,cos(a));z=4.6*sz*math.copysign(abs(math.sin(a))**.62,math.sin(a))-(1.0*max(0,1-abs(x)/3.2) if math.sin(a)<0 else 0);o.append(G(x,y+4-.030*x*x,z+7.6))
        R.append(o)
    s.rings(R[:5],'M_B_CoverInk');s.rings(R[4:],BG)
    s.rings([[G(8.0*k*cos(a)*1.0,4.4-2.4*g-.030*(8*k*cos(a))**2,7.8+3.9*k*math.sin(a)) for a in[2*pi*i/48 for i in range(48)]] for g,k in((0,1),(.7,.97),(1.1,.88),(1.0,.75),(.2,.6))],BK)
    for a,e in((-1,1),):                                    # strap: flat band from temple to temple
        L=[]
        for i in range(61):
            t=pi*i/60;x=9.0*cos(t);y=1.6-15.5*math.sin(t)**.9;h=1.5-.35*math.sin(t);n=Vector((cos(t),-math.sin(t),0));z=9.2+1.0*math.sin(t);L.append([G(x+n.x*q,y+n.y*q,z+w) for q,w in((.35,-h),(.55,0),(.35,h),(-.35,h),(-.45,0),(-.35,-h))])
        s.rings(L,'M_B_CoverInk')
    s.rings([[G(6.2*k*cos(a),-13.2+g,10.2+3.9*k*math.sin(a)) for a in[2*pi*i/40 for i in range(40)]] for g,k in((-.6,.9),(0,1),(1.2,1),(2.2,.86),(2.7,.5))],BK)
def offshelf3():
    s=C_('SM_B_OffShelf3');m='M_B_BlackSteel';W,Dp,H=53.35,24.1,185.4;p=1.5;TOP=[2.9,48.2,93.8,139.2]
    for x in(-W,W-p):
        for y in(-Dp,Dp-p):s.b(x,x+p,y,y+p,.4,H,m,.12);s.l([(1.0,0),(1.0,.45)],BK,x+p/2+(2 if x<0 else -2),y+p/2+(1.2 if y<0 else -1.2),0,14)
    for z in TOP+[H]:                                       # rails with the panel set 5 mm below their top edge
        a,c=z-2.4,z+.45 if z<H else z;a=c-2.6
        for q in((-W+p,W-p,-Dp,-Dp+1.1),(-W+p,W-p,Dp-1.1,Dp),(-W,-W+1.1,-Dp+p,Dp-p),(W-1.1,W,-Dp+p,Dp-p)):s.b(*q,a,c,m,.1)
        s.b(-W+1.2,W-1.2,-Dp+1.2,Dp-1.2,c-1.3,c-.5,m,.05)
        for x in(-22,22):s.b(x-1.6,x+1.6,-Dp+1.1,Dp-1.1,a+.1,c-1.25,m,.05)
    for sg in(1,-1):                                        # one bar on the front, the opposite one on the back
        y0,y1=(Dp-.35,Dp+1.0) if sg>0 else(-Dp-1.0,-Dp+.35);x0,x1=-16.3*sg,16.3*sg;h=.78;v=[(x+e,y,z) for z,x in((.5,x1),(H,x0)) for y in(y0,y1) for e in(-h,h)]
        s.raw([(x*K,-y*K,z*K) for x,y,z in v],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,False,[('BEVEL',dict(width=.1*K*IN,segments=2))])
    z=TOP[3];hexpot(s,-28,0,z,10);s.l([(12.6,0),(13.0,.25),(13.0,1.3),(12.7,1.6)],'M_B_WhiteMarble',29,1,z,72);vase2(s,29,0,z+1.6,-14)
    z=TOP[2];knot2(s,-27,0,z+11.6);s.bk(26,1,z,36,29,4.2,'M_B_CoverWhite',4);s.bk(28,-1,z+4.2,29,23,3.1,'M_B_CoverInk',1)
    z=TOP[1];X,Y=-38,-6                                     # router: glossy rounded slab, slightly narrower at the foot
    def slab_(k,y,g):
        o=loop(-9.1*k,9.1*k,.0+11*(1-k),22.4-11.2*(1-k),0,4.2,9);a=math.radians(-12);L=[]
        for x,_,zz in o:x*=.90+.10*min(1,zz/16);yy=y;L.append(((X+x*cos(a)-yy*math.sin(a))*K,-(Y+x*math.sin(a)+yy*cos(a))*K,(z+zz)*K))
        return L
    s.rings([slab_(k,y,0) for y,k in((-4.4,.90),(-4.1,.95),(-3.2,.985),(-1.8,1),(1.8,1),(3.2,.985),(4.1,.95),(4.4,.90))],'M_B_GlossWhite')
    headset(s,-8,3,z,-28)
    a=-4;c=(27,0,z);w=(-16.5,16.5);s.b(*w,-11,10.6,.4,1.3,'M_B_CoverGrey',.15,a,c);s.b(-16.2,16,-10.6,10.2,1.3,2.2,'M_B_CoverInk',.3,a,c);s.b(-16.2,16,-10.6,10.2,2.2,8.0,'M_B_CoverWhite',.8,a,c);s.b(-16.6,16.5,-11,11.2,8.0,8.7,'M_B_Navy',.25,a,c);s.b(-16.6,16.5,10.5,11.2,0.3,8.7,'M_B_Navy',.25,a,c)
    v,f,(ix,N)=keep('lumbar');s.cl(v,f,'M_B_Linen');at=on_net(v,ix,N)          # embroidered branching lines (8785)
    U_=lambda p:(max(-.965,min(.965,p[0]/44)),max(-.93,min(.93,p[1]/21.5)))
    def line(P,w=.62,n=None):
        Q=[];
        for a,c in zip(P,P[1:]):
            k=max(2,int(math.hypot(c[0]-a[0],c[1]-a[1])/1.4));Q+=[(a[0]+(c[0]-a[0])*i/k,a[1]+(c[1]-a[1])*i/k) for i in range(k)]
        Q.append(P[-1]);out=[]
        for q in Q:
            u,y=U_(q);p0=at(u,y);e=(at(min(1,u+.02),y)-at(u-.02,y)).cross(at(u,min(1,y+.03))-at(u,y-.03)).normalized();out.append((*(p0+e*(-.01)),w/2.54*.5))
        s.rod(out,'M_B_CoverInk',8)
    C0=lambda t:(-15+19*t+3.0*math.sin(pi*t),21.3-42.6*t);line([C0(k/12) for k in range(13)],.85)          # trunk, back to front
    J_=C0(.60);B1=(15,21.3);line([J_,B1],.85)
    for k in range(9):                                      # left field, falling towards the front left corner
        a=C0(.02+.119*k);d=min((a[0]+43.6)/1,(a[1]+21.2)/.36);line([a,(a[0]-d*.5,a[1]-d*.5*.30),(a[0]-d,max(-21.2,a[1]-d*.36))])
    for k in range(6):                                      # right field from the branch, then from the lower trunk
        t=k/5.4;a=(B1[0]+(J_[0]-B1[0])*t,B1[1]+(J_[1]-B1[1])*t);d=min(43.6-a[0],(a[1]+21.2)/.42);line([a,(a[0]+d,a[1]-d*.42)])
    for t in(.74,.88):a=C0(t);d=min(43.6-a[0],(a[1]+21.2)/.42);line([a,(a[0]+d,a[1]-d*.42)])
    for t in(.17,.32,.46):a=C0(t);g=(B1[0]-J_[0])/(B1[1]-J_[1]);line([a,(a[0]+(21.3-a[1])*g,21.3)])
    s.finish()
# ------------------------------------------------------------------ small room pieces (UE cm)
def blossom(s,p,d,r,m='M_B_Blossom'):                       # five cupped petals and a yellow centre
    d=Vector(d).normalized();q=d.orthogonal().normalized();w=d.cross(q);p=Vector(p);v=[];f=[];C=lambda a:(a.x*K,-a.y*K,a.z*K)
    for k in range(5):
        a=2*pi*k/5;e=q*cos(a)+w*math.sin(a);t=q*-math.sin(a)+w*cos(a);o=len(v);v+=[C(p),C(p+e*r*.55+t*r*.38+d*r*.18),C(p+e*r*1.0+t*r*.26+d*r*.42),C(p+e*r*1.08+d*r*.48),C(p+e*r*1.0-t*r*.26+d*r*.42),C(p+e*r*.55-t*r*.38+d*r*.18)];f+=[(o,o+1,o+2,o+3),(o,o+3,o+4,o+5)]
    s.raw(v,f,m,True,[('SOLIDIFY',dict(thickness=.03*K*IN,offset=0))]);s.cy(p+d*r*.12,d,[(r*.16,0),(r*.18,r*.12),(.01,r*.2)],'M_B_CoverMustard',7)
def branch(s,P,r0,r1,rng,nf,size,twigs=0,box_=None):        # tapering stem with side twigs, buds and flowers
    P=[Vector(p) for p in P];Q=[]
    for i in range(len(P)-1):
        a,c=P[i],P[i+1]
        for k in range(5):Q.append(a.lerp(c,k/5)+Vector([rng.uniform(-.25,.25) for _ in 'xyz'])*(0 if i==0 and k==0 else 1))
    Q.append(P[-1]);n=len(Q)-1;s.r([(*q,r0+(r1-r0)*i/n) for i,q in enumerate(Q)],'M_B_Twig',8)
    fit=lambda q:q if not box_ else Vector((max(box_[0],min(box_[1],q.x)),max(box_[2],min(box_[3],q.y)),q.z))
    for k in range(nf):
        i=rng.randint(int(n*.25),n);c=Q[i];d=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.2,1))).normalized();e=fit(c+d*rng.uniform(.8,2.2));s.r([(*c,.12),(*e,.1)],'M_B_Twig',5)
        if rng.random()<.62:blossom(s,e,d,size*rng.uniform(.8,1.15))
        else:s.cy(e,d,[(.01,0),(.3*size,.25*size),(.34*size,.6*size),(.01,1.0*size)],'M_B_Bud',8)
    return Q
def nightstand2():                                          # Li'l Something: bent sheet body on slim legs, inset wood top; vase beside it (8745)
    s=C_('SM_B_Nightstand2');m='M_B_ShelfWhite';R=21.6
    for a in(45,135,225,315):c,d=cos(math.radians(a)),math.sin(math.radians(a));s.r([(18.6*c,18.6*d,.1,.62),(17.6*c,17.6*d,23.2,.85)],m,14)
    s.l([(.01,22.6),(21.0,22.6),(21.5,22.8),(21.5,23.4),(21.2,23.6),(.01,23.6)],m,0,0,0,80)
    g=math.radians(52);s.surf(lambda u,v:(lambda t:(R*cos(t),R*math.sin(t),22.7+25.6*v))(pi/2+g+(2*pi-2*g)*u),72,2,m,.35)          # open at the front (+Y)
    s.l([(R-.2,46.9),(R+.2,46.9),(R+.2,48.3),(R-.2,48.3),(R-.2,46.9)],m,0,0,0,80);uncap(s);s.l([(.01,46.2),(20.9,46.2),(21.2,46.5),(21.2,47.6),(20.9,47.9),(.01,47.9)],'M_B_AshPale',0,0,0,80)
    s.bk(-2,2,23.6,23,17,2.6,'M_B_CoverInk',-8);s.bk(-1,2,26.2,21,15,1.9,'M_B_CoverSand',-3)
    s.cy((-8,6,47.9),(0,0,1),[(4.9,0),(5,.1),(5,.45),(.01,.5)],'M_B_CoverGrey',40)                                              # felt coaster
    tl=Vector((.45,.55,.70)).normalized();c=Vector((8,-5,54.8));R_=[(8.2*math.sin(t),-8.2*cos(t)) for t in[pi/2*k/12 for k in range(1,13)]];s.cy(c,tl,[(.01,-8.2)]+R_+[(8.0,.15),(7.8,0)]+[(7.7*math.sin(t),-7.7*cos(t)) for t in[pi/2*k/10 for k in range(9,0,-1)]]+[(.01,-7.7)],'M_B_GlossWhite',48);s.l([(3.4,0),(3.4,.4),(1.6,1.0),(1.4,1.6)],'M_B_GlossWhite',8,-5,47.9,28)
    vx,vy=35,-9;s.l([(7.2,0),(8.3,.5),(9.4,4),(10.6,13),(11.0,24),(10.8,36),(9.6,44),(7.2,49),(4.6,51.6),(3.7,53),(3.55,60.4),(3.75,60.9),(3.45,61.1),(3.1,60.4),(3.1,52)],'M_B_VaseMatte',vx,vy,0,72)
    rng=random.Random(8);B_=(-60,vx+17,-30,40);z=60
    t=branch(s,[(vx,vy,50),(vx-.5,vy,66),(vx+1.5,vy+1,84),(vx-1,vy+1,104),(vx-5,vy+3,128),(vx-9,vy+3,152),(vx-10,vy+4,172)],.75,.22,rng,20,1.5,box_=B_)
    for i,L in((7,[(-14,6,14),(-30,10,24),(-48,14,30),(-62,16,33)]),(9,[(-10,8,16),(-24,14,28),(-36,18,34)]),(12,[(8,4,18),(13,8,38),(15,12,58)]),(17,[(6,8,14),(12,14,26),(15,20,36)]),(20,[(-8,-3,14),(-16,-6,30)])):
        a=t[i];q=branch(s,[a]+[a+Vector(p) for p in L],.42,.13,rng,11,1.45,box_=B_)
        for j in(5,9):
            if j<len(q):e=q[j]+Vector((rng.uniform(-7,5),rng.uniform(0,7),rng.uniform(7,12)));branch(s,[q[j],q[j].lerp(e,.5)+Vector((0,0,1)),e],.18,.09,rng,4,1.35,box_=B_)
    s.finish()
def ribvase(s,x,y,z):                                       # glazed vase with twisted flutes (8756) and one blossom branch (8755)
    P=[(3.4,0),(4.4,.4),(5.9,2.6),(7.3,6),(7.7,9),(7.0,12),(5.2,14.6),(3.5,16.2),(2.9,17.2),(2.95,18),(3.5,18.6),(3.6,19.1),(3.3,19.4),(2.8,19.2),(2.5,18.2),(2.4,16)];n=144;L=[]
    for k,(r,h) in enumerate(P):
        g=.13*max(0,min(1,(16.2-h)/5))*min(1,(h+.6)/3) if k<9 else 0;L.append([((x+r*(1-g*abs(cos(6*(2*pi*i/n+h*.030)))**3.0*1.0+g*.25)*cos(2*pi*i/n))*K,-(y+r*(1-g*abs(cos(6*(2*pi*i/n+h*.030)))**3.0+g*.25)*math.sin(2*pi*i/n))*K,(z+h)*K) for i in range(n)][::-1])
    s.rings(L,'M_B_Glaze',(True,False));rng=random.Random(4)
    q=branch(s,[(x+1,y,z+6),(x-1.6,y+.6,z+20),(x-5,y+2,z+30),(x-10,y+4,z+42),(x-14,y+5,z+56),(x-16,y+6,z+66)],.42,.12,rng,9,1.7);blossom(s,q[9]+Vector((1.6,1.2,.6)),(.5,.7,.5),2.3);blossom(s,q[8]+Vector((-1.5,1,.5)),(-.5,.7,.4),2.0);branch(s,[q[13],q[13]+Vector((3,1,4)),q[13]+Vector((5,2,8))],.18,.08,rng,2,1.3)
def tablevase():s=C_('SM_B_TableVase');ribvase(s,0,0,0);s.finish()
def mug(s,x,y,z,rz,m='M_B_CoverWhite'):                      # stoneware mug stored upside down
    s.l([(4.1,0),(4.35,.2),(4.4,6.6),(4.1,7.6),(3.5,7.9),(3.2,8.3),(2.9,8.3),(2.8,7.9),(.01,7.9)],m,x,y,z,48);a=math.radians(rz);s.tube([(x+cos(a)*4.1,y+math.sin(a)*4.1,z+6.3),(x+cos(a)*7.6,y+math.sin(a)*7.6,z+6.0),(x+cos(a)*7.4,y+math.sin(a)*7.4,z+2.2),(x+cos(a)*4.1,y+math.sin(a)*4.1,z+1.8)],.62,m,1.7,12,6)
def kitdecor3():                                            # open shelf (8729): two kettles above, two mugs and a pour-over jug below
    s=C_('SM_B_KitDecor3');z=157.8;bkm='M_B_ToasterBlack';mug(s,30.5,-566,z,20);mug(s,37.5,-577,z,20)
    x,y=49,-571;g=[(6.0,.3),(6.4,1.2),(6.3,3),(4.6,8),(2.4,12),(2.2,13),(2.6,14.4),(4.6,18.5),(6.6,22.6),(6.45,22.7),(4.4,18.5),(2.4,14.4),(2.0,13),(2.2,12),(4.4,8),(6.1,3),(6.1,1.4),(.01,.6)];s.l(g,'S_U02_ShowerGlass',x,y,z,56);s.l([(3.6,9.8),(4.1,10),(3.0,12.4),(3.0,13.4),(4.0,15.8),(3.6,16)],'M_B_WarmWood',x,y,z,48);uncap(s);s.r([(x+3.3*cos(a),y+3.3*math.sin(a),z+12.9,.18) for a in[2*pi*k/24 for k in range(25)]],'M_B_StoolSeat',6);s.cy((x+.6,y+3.9,z+12.6),(0,1,0),[(.01,0),(.7,.2),(.8,.8),(.01,1.3)],'M_B_StoolSeat',14)
    z=209.3;x,y=36,-571;s.l([(7.2,0),(7.5,.3),(7.4,1.4),(5.6,12.6),(5.2,13.2),(4.6,13.4),(4.5,13.9),(.9,14.3),(.8,15.0),(1.2,15.4),(1.2,16.3),(.01,16.5)],bkm,x,y,z,56);s.tube([(x-6.2,y+1,z+3.2),(x-10,y+1.6,z+3.8),(x-9.4,y+1.5,z+10),(x-12.4,y+2,z+14.4),(x-14.2,y+2.2,z+13.8)],.48,bkm,1.8,12,7);s.tube([(x+5.2,y-.6,z+12.2),(x+10.6,y-1,z+13.0),(x+9.4,y-1,z+3.4)],.85,bkm,2.2,12,7)
    x,y=50.5,-572;s.l([(6.6,0),(6.9,.3),(6.9,1.6),(6.5,1.9),(6.4,17.2),(6.0,18.4),(4.6,18.9),(.01,19)],bkm,x,y,z,56);s.tube([(x+5.6,y+.8,z+16.6),(x+8.4,y+1.1,z+16.6),(x+8.4,y+1.1,z+4),(x+5.6,y+.8,z+4)],.75,bkm,1.6,12,7) if 0 else s.tube([(x+4.4,y+4.8,z+16.4),(x+6.0,y+7.2,z+16.2),(x+6.0,y+7.2,z+4.2),(x+4.4,y+4.8,z+4.0)],.75,bkm,1.6,12,7);s.finish()
def counter2():                                             # counter as before; soap pump and board follow 8728, steel jar removed
    src=open(D+'/h_models.py',encoding='utf-8').read().split('def counter():')[1].split('def sills():')[0].replace("H('SM_B_Counter')","C_('SM_B_Counter2')");L=[q for q in src.split('\n') if "'M_B_CoverGrey',98,-590" not in q]
    src='\n'.join(L).replace("(156,-558,92)","(166,-566,92)").replace("s.finish()","soap(s,91,-590,92.);s.finish()");g=dict(globals());exec('def cn():'+src,g);g['cn']()
def soap(s,x,y,z,m='M_B_CoverWhite'):                         # rounded ceramic pump bottle
    s.l([(4.2,0),(4.6,.4),(4.7,1.2),(4.7,9.4),(4.2,11),(2.9,12.0),(2.7,12.4),(2.7,13.4),(3.4,13.7),(3.5,14.0),(3.5,15.6),(3.2,15.9),(.01,16)],m,x,y,z,48);s.b(-.75,.75,0,6.2,14.4,15.6,m,.35,-12,(x,y,z))
def bench2():
    """Split bench: two bent planks with a gap that widens towards the floor, and a two-part tweed pad (8761, 8762)."""
    s=C_('SM_B_Bench2');m='M_B_GreyOak';bv=[('BEVEL',dict(width=.25*.01,segments=2))]
    for sy in(-1,1):
        s.b(-76.2,76.2,*sorted((sy*.7,sy*19)),41.2,45.7,m,.3)
        for sx in(-1,1):
            v=[(x,sy*y,z) for z,y0,y1,xo in((0,6.4,18.4,72.6),(41.3,.7,19,76.2)) for x,y in((sx*(xo-4.4),y0),(sx*xo,y0),(sx*xo,y1),(sx*(xo-4.4),y1))];o=s.raw([(x*K,-y*K,z*K) for x,y,z in v],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],m,False,bv);bm=__import__('bmesh').new();bm.from_mesh(o.data);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data)
    nx,ny=120,34;R_=random.Random(2);W,Dp=73.5,18.2                                           # pad: two channels sewn together, soft edges
    def top(x,y):
        e=min(1,(W-abs(x))/2.6);f=min(1,(Dp-abs(y))/2.6);c=min(1,abs(y)/3.2);q=lambda t:math.sqrt(max(0,1-(1-t)**2));return 46.0+3.6*q(e)*q(f)*(.22+.78*q(c))+.22*_n.noise(Vector((x*.07,y*.12,3)))*min(e,f)
    X_=[W*math.copysign(1-(1-abs(t))**1.6,t) for t in[2*i/nx-1 for i in range(nx+1)]];Y_=[Dp*(2*j/ny-1) for j in range(ny+1)];Y_=[-Dp*(1-(1-abs(t))**1.0) if t<0 else Dp*(1-(1-t)**1.0) for t in[y/Dp for y in Y_]]
    v=[(x*K,-y*K,top(x,y)*K) for y in Y_ for x in X_];n=len(v);f=[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(ny) for i in range(nx)];per=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)];v+=[(v[j*(nx+1)+i][0],v[j*(nx+1)+i][1],45.8*K) for i,j in per];N=len(per)
    f+=[(per[k][1]*(nx+1)+per[k][0],per[(k+1)%N][1]*(nx+1)+per[(k+1)%N][0],n+(k+1)%N,n+k) for k in range(N)];s.raw(v,f,'M_B_BenchTweed')
    src=open(D+'/g_furn.py',encoding='utf-8').read().split('def bench():')[1].split('def halldecor():')[0];src=src[src.index('    def shoe('):];g=dict(globals());exec('def sh(s):\n'+src,g);g['sh'](s)
def bathdecor2():                                           # as before, plus an orderly main bathroom: striped mat, folded towels, one tray
    src=open(D+'/g_furn.py',encoding='utf-8').read().split('def bathdecor():')[1].split('def kitdecor():')[0].replace("F('SM_B_BathDecor')","C_('SM_B_BathDecor2')");i=src.index("    s.b(885,940,-862,-812");src=src[:i]+"    mainbath(s,towel,bt);s.finish()\n";g=dict(globals());exec('def bd():'+src,g);g['bd']()
def mainbath(s,towel,bt):
    x0,x1,y0,y1=878,962,-866,-816;s.b(x0,x1,y0,y1,.55,1.7,'M_B_Pages',.4)
    for i in range(12):x=x0+2.2+i*6.8;s.b(x,x+3.2,y0+.6,y1-.6,1.5,1.85,'M_B_CoverInk',.1)
    towel(s,1012,-857,42,120.5,46);z=87.
    s.b(-12,12,-6,6,0,1.1,'M_B_WhiteMarble',.35,0,(820,-944,z));soap(s,813.5,-944,z+1.1);s.l([(3.4,0),(3.6,.3),(3.6,8.6),(3.4,8.8),(3.2,8.6),(3.2,.8),(.01,.7)],'S_U02_Porcelain',826.5,-944,z+1.1,40)
    for k,(x,y,m) in enumerate(((827.5,-943.4,'M_B_CoverInk'),(825.6,-944.6,'M_B_CoverWhite'))):s.r([(x,y,z+2.4,.4),(x+(1.6 if k==0 else -1.4),y+.6,z+18.5,.38)],m,8);s.b(-.5,.5,-.5,.5,16.8,19.4,'M_B_CoverWhite',.2,0,(x+(1.55 if k==0 else -1.35),y+.6,z))
    for k in range(3):s.b(-15,15,-9.5,9.5,k*4.3,k*4.3+4.1,'M_B_Sheet',1.7,k*1.2,(902,-946,z))                                      # folded hand towels
def reading2():                                             # table books and tray as before; the dining vase is its own piece now
    src=open(D+'/b_build.py',encoding='utf-8').read().split('def reading():')[1].split('def decor():')[0].replace("Item('SM_B_Reading')","C_('SM_B_Reading2')");a=src.index("v=W(301,-79,z)");e=src.index("    n=W(289,-74,z)");src=src[:a]+"\n"+src[e:];g=dict(globals());exec('def rd():'+src,g);g['rd']()
# ---- END2
def ptest(tag,t=.15,**k):
    clear();a=dict(grav=.03,mass=.12,ten=30,bend=2,shear=8,damp=15,air=4.,frames=40);a.update(k);w=19*IN;v,f,ix=cushion_net(w,w,44);v=simulate(v,f,(),start=plump(ix,44,w,w,t),**a);s=C_('SM_T_'+tag);s.cl(v,f,'M_B_Ivory');s.finish()
ALLJ=dict(textiles4=textiles4,duvet=duvetsim,duv2=lambda:duvetsim('duvet2',press=2.2,bend=8,grav=.8),bp0=lambda:bedpillow(-1),bp1=lambda:bedpillow(1),bed3=bed3,ottsim=ottsim,ottpil=ottpil,ottoman=ottoman,bedrug3=bedrug3,rug3=rug3)
for _k in SP:ALLJ['sp_'+_k]=(lambda q:lambda:spill(q))(_k)
for _k in(0,):ALLJ['th%d'%_k]=(lambda q:lambda:throwlay(q))(_k)
T=dict(a=dict(vol=.014,pf=3),b=dict(vol=.014,pf=10),c=dict(vol=.014,pf=30),d=dict(vol=.017,pf=10,bend=.3),e=dict(press=.6),f=dict(press=1.5),g=dict(vol=.014,pf=10,bend=8,ten=50),h=dict(vol=.017,pf=10,bend=1,shrink=-.02,t=.17))
for _k in T:ALLJ['t'+_k]=(lambda q:lambda:ptest(q,**T[q]))(_k)
ALLJ.update(swivel5=swivel5,disclight=disclight,fittings2=fittings2,floorlamp3=floorlamp3,bedlamp3=bedlamp3,readlamp2=readlamp2,bedstool2=bedstool2,orb2=orb2,kitcab2=kitcab2,faucet2=faucet2,van1=van1,van2=van2,shw1=shw1,shw2=shw2)
ALLJ.update(offshelf3=offshelf3,lumbar=lumbar)
ALLJ.update(nightstand2=nightstand2,tablevase=tablevase,kitdecor3=kitdecor3,counter2=counter2,bench2=bench2,bathdecor2=bathdecor2)
ALLJ.update(reading2=reading2)
#MORE
if os.path.basename(_j[_j.index('-P')+1])=='j_models.py':
    import traceback
    for n in(_j[_j.index('--')+1:] if '--' in _j else ALLJ):
        try:ALLJ[n]()
        except Exception:print('BUILT FAIL',n,traceback.format_exc()[-900:].replace('\n',' | '))
