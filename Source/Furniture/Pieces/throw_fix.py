"""The sofa throw with its top folds relaxed: in SM_B_Textiles_v5 they passed through each other and showed as sharp triangles. Hang, bands, fringe and pillows stay.
blender -b --factory-startup -P throw_fix.py -> fbx/SM_B_Textiles_v6.fbx"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *;from padded import old_part
from mathutils import Vector;from mathutils.bvhtree import BVHTree
D_=os.path.dirname(os.path.abspath(__file__));IN=.0254
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=D_+'/fbx/SM_B_Paramount2.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0];W=np.array(o.matrix_world);sv=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',sv);sv=(np.c_[sv.reshape(-1,3),np.ones(len(sv)//3)]@W.T)[:,:3]/IN
T=BVHTree.FromPolygons(sv.tolist(),[tuple(p.vertices) for p in o.data.polygons]);print('B sofa box',sv.min(0).round(1),sv.max(0).round(1))
bpy.ops.wm.read_factory_settings(use_empty=True);t=Mesh('SM_B_Textiles_v6');F=D_+'/fbx/SM_B_Textiles_v5.fbx'
old_part(t,F,['M_B_Velvet','M_B_Ivory','M_B_CoverInk','M_B_Boucle']);n0=len(t.V);f0=len(t.F);old_part(t,F,['M_B_Throw2','M_B_ThrowBand','M_B_ThrowFringe'])
V=np.array(t.V[n0:]);Fc=[[i-n0 for i in f] for f in t.F[f0:]];key={};g=np.array([key.setdefault(tuple(np.round(v,3)),len(key)) for v in V]);U=np.zeros((len(key),3));U[g]=V
from collections import Counter
E=Counter()
for f in Fc:
    q=[g[i] for i in f]
    for a,b in zip(q,q[1:]+q[:1]):
        if a!=b:E[(min(a,b),max(a,b))]+=1
ed=np.array(list(E));rim=np.array([E[tuple(e)]==1 for e in ed]);nb=np.zeros(len(U),bool);nb[ed[rim].ravel()]=True;use=rim|~(nb[ed[:,0]]|nb[ed[:,1]])    # rim points follow the rim only
A=np.r_[ed[use],ed[use][:,::-1],ed[~use&~nb[ed[:,0]]],ed[~use&~nb[ed[:,1]]][:,::-1]];deg=np.bincount(A[:,0],minlength=len(U)).clip(1)
print('B welded',len(U),'rim',nb.sum(),'top',U[:,2].max().round(1))
def lap(P):s=np.stack([np.bincount(A[:,0],P[A[:,1],k],minlength=len(P)) for k in range(3)],1)/deg[:,None];return s-P
w0=np.clip((U[:,2]-21.)/4.,0,1);w0=w0*w0*(3-2*w0)
def out(P,gap):
    for i in np.flatnonzero(w0>0):
        c,n,_,d=T.find_nearest(Vector(P[i]))
        if c is None:continue
        s=(Vector(P[i])-c).dot(n)
        if s<gap and d<3.5:P[i]=np.array(c+n*gap)
    return P
P=U.copy()
S_=np.array([float(os.environ.get('XS',.45)),1,1]);N_=int(os.environ.get('ROUNDS',1));G_=.30
for r in range(N_):
    for _ in range(12):P+=.5*w0[:,None]*S_*lap(P)
    P=out(P,G_)
for _ in range(4):P=out(P+.4*w0[:,None]*S_*lap(P),G_)
for _ in range(7):P+=.5*w0[:,None]*S_*lap(P)                 # smooths the ridge left by the sofa's piping
P+=w0[:,None]*np.array([0,.10,.14])

t.V[n0:]=[tuple(v) for v in P[g]];print('B moved most',np.linalg.norm(P-U,axis=1).max().round(2),'in');t.finish()
