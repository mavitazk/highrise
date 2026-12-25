"""Blu Dot Super Swoval coffee table, from the maker's drawing (60 x 30 x 12 in) and pictures ST1_SWOCOF*.
blender -b --factory-startup -P coffee_table.py  -> fbx/SM_B_Swoval2.fbx"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
bpy.ops.wm.read_factory_settings(use_empty=True);s=Mesh('SM_B_Swoval2')
N=640;A,B,EX=15.,30.,3.47                                     # half width, half length, roundness read off the drawing
def base():                                                  # points at even spacing along the outline
    t=np.linspace(0,2*np.pi,40001);c,q=np.cos(t),np.sin(t);P=np.stack([A*np.sign(c)*np.abs(c)**(2/EX),B*np.sign(q)*np.abs(q)**(2/EX)],1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,L[-1],N,endpoint=False);return np.stack([np.interp(u,L,P[:,k]) for k in(0,1)],1)
P=base();T=nz(np.roll(P,-1,0)-np.roll(P,1,0));NN=np.stack([T[:,1],-T[:,0]],1)
ring=lambda d,z:np.c_[P-NN*d,np.full(N,z)]
r=.13
def plate(prof,m,sharp=40):                                  # prof (inset, z) from the underside to the top
    zt=prof[-1][1];wrap=lambda d,z:(P-NN*(d if z>zt-r-1e-6 else -(zt-r-z)))     # the slab picture lies flat on top and folds down over the edge
    U=lambda q:np.stack([q[:,1]+31,1/I-(q[:,0]+16)],1)         # inches on a 62 x 32 in picture of the slab, counted from its top left corner in Unreal
    R=[ring(d,z) for d,z in prof];cl=lambda a:np.concatenate([a,a[:,:1]],1);s.grid(cl(np.array(R)),m,cl(np.array([U(wrap(d,z)) for d,z in prof])),sharp=sharp)
    for j,(d,z) in((0,prof[0]),(-1,prof[-1])):               # flat faces: rings shrinking to the middle, no long thin fan
        q=[R[j]]+[np.c_[(P-NN*d)*k,np.full(N,z)] for k in(.75,.5,.25,.05)];s.grid(cl(np.array(q)),m,cl(np.array([U(a) for a in q])),flip=j==0);s.add(q[-1],[list(range(N))[::-1] if j==0 else list(range(N))],m,uv=U(q[-1]))
arc=[(r-r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(0,np.pi/2,7)]
plate([(d,11.23+e) for d,e in arc]+[(d,12-e) for d,e in arc[::-1]],'M_B_SwovalTop')
plate([(3.6,10.68),(2.42,11.08),(2.35,11.14),(2.35,11.235)],'S_U02_White')
K='Steel'
beam=[(-24.9,10.69),(-22.0,9.1),(22.0,9.1),(24.9,10.69)]     # long beam, seen from the side
s.solid(beam,lambda p:(-2.3,p[0],p[1]),lambda p:(2.3,p[0],p[1]),K,.05)
for e in(-1,1):
    y=e*17.8
    s.solid([(-6.1,10.69),(-2.42,9.08),(2.42,9.08),(6.1,10.69)],lambda p:(p[0],e*20.1-.14,p[1]),lambda p:(p[0],e*20.1+.14,p[1]),K,.03)
    w=[(-1.95,7.4),(-1.05,7.4),(-.55,7.72),(.55,7.72),(1.05,7.4),(1.95,7.4),(1.2,9.2),(-1.2,9.2)]
    s.solid(w,lambda p:(p[0],y-.9,p[1]),lambda p:(p[0],y+.9,p[1]),K,.03)
    for x in(-1,1):                                          # flat steel blades, 2 3/8 in wide, ends cut level with the floor
        q=[(7.8,0),(7.34,0),(7.34-.765*9.5,9.5),(7.8-.765*9.5,9.5)];s.solid(q,lambda p:(x*p[0],y-1.2,p[1]),lambda p:(x*p[0],y+1.2,p[1]),K,.045)
s.solid([(-.33,8.98),(.33,8.98),(.33,10.68),(-.33,10.68)],lambda p:(-2.45,p[0],p[1]),lambda p:(2.45,p[0],p[1]),K,.03)
s.finish()
