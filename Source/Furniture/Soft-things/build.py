"""Puts the new pillows into copies of the two models. Everything else in them stays point for point the same.
blender -b --factory-startup -P build.py -> fbx/SM_B_Textiles_v7.fbx, fbx/SM_B_OttomanThrow2.fbx (Source/Furniture/Pieces/fbx)"""
import sys,os
H='C:/Users/you/Documents/ChatGPT/Highrise/';sys.path.insert(0,H+'Source/Furniture/Pieces');from common import *;from padded import old_part
from mathutils import Vector;from mathutils.bvhtree import BVHTree
C=H+'Source/Furniture/Soft-things/cache/';IN=.0254
def pillow(t,nm,m,tag='a',shift=(0,0,0)):
    z=np.load(C+f'{nm}_{tag}.npz');P=z['P']/IN+np.array(shift);U=z['U'];n=P.shape[1]
    if nm=='velvet':P0=P.copy();P=unfold(P);print('B moved at most %.2f in, points moved %d of %d'%(np.linalg.norm(P-P0,axis=-1).max(),(np.linalg.norm(P-P0,axis=-1)>.02).sum(),P[...,0].size))
    q=P.reshape(2,-1,3);c=q.mean((0,1));N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=2));
    for s in(0,1):
        out=(N[s]*(P[s]-c)).sum()>0;t.grid(P[s],m,U+[0,60*s],flip=out,sharp=80)
    return P,U
def unfold(P,lim=38,rounds=60):                               # where the cloth is pinched so hard that it looks cut, let it relax; the rest stays as it is
    for _ in range(rounds):
        hot=0
        for s in(0,1):
            A=P[s];N=np.cross(np.gradient(A,axis=0),np.gradient(A,axis=1));N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;w=np.zeros(A.shape[:2])
            for ax in(0,1):
                d=np.degrees(np.arccos(np.clip((N*np.roll(N,-1,ax)).sum(-1),-1,1)));sl=[slice(None)]*2;sl[ax]=slice(0,-1);q=np.zeros_like(d);q[tuple(sl)]=d[tuple(sl)];w=np.maximum(w,np.maximum(q,np.roll(q,1,ax)))
            w=(w>lim).astype(float);w[:3]=w[-3:]=0;w[:,:3]=w[:,-3:]=0;hot+=int(w.sum())
            if not w.any():continue
            for _i in range(3):w=np.maximum(w,.85*np.maximum.reduce([np.roll(w,1,0),np.roll(w,-1,0),np.roll(w,1,1),np.roll(w,-1,1)]))
            w[0]=w[-1]=0;w[:,0]=w[:,-1]=0;L=(np.roll(A,1,0)+np.roll(A,-1,0)+np.roll(A,1,1)+np.roll(A,-1,1))/4;P[s]=A+(L-A)*(.8*w)[...,None]
        if _ in(0,rounds-1):print('B pinched points',hot)
        if not hot:break
    return P
def stitches(t,P,m,cols=17,rows=30):                          # the running stitch of the ink-dotted pillow, laid on the new cloth
    n=P.shape[1]-1
    def at(A,x,y):
        i,j=min(n-1,int(x)),min(n-1,int(y));fx,fy=x-i,y-j;return (A[i,j]*(1-fx)+A[i+1,j]*fx)*(1-fy)+(A[i,j+1]*(1-fx)+A[i+1,j+1]*fx)*fy
    c=P.mean((0,1,2))
    for s in(0,1):
        A=P[s]
        for i in range(cols):
            x=n*(.04+.92*i/(cols-1))
            for j in range(rows):
                y=n*(.03+.94*(j+.5)/rows);d=n*.0078;a,b,e0=at(A,x,y-d),at(A,x,y+d),at(A,x+.6,y);u=nz(b-a);e=e0-(a+b)/2;e=nz(e-u*(e@u));w=np.cross(e,u);w=w if w@((a+b)/2-c)>0 else -w;L=np.linalg.norm(b-a)/2;o=(a+b)/2
                R=[[o+u*L*k*q+e*.075*h*q+w*v for k,h in((-1,-1),(-1,1),(1,1),(1,-1))] for v,q in((-.05,1),(.022,1),(.045,.72))];R=np.array(R)
                if np.cross(R[0][1]-R[0][0],R[0][2]-R[0][1])@w<0:R=R[:,::-1]
                t.rings(R,m,sharp=50)
def loose_parts(fbx,mat):
    k=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=fbx);o=[x for x in bpy.data.objects if x not in k and x.type=='MESH'][0];nm=[q.name.split('.')[0] for q in o.data.materials];print('B',os.path.basename(fbx),nm,[(q,sum(f.material_index==i for f in o.data.polygons)) for i,q in enumerate(nm)]);bpy.data.objects.remove(o)
F=H+'Source/Furniture/Pieces/fbx/SM_B_Textiles_v6.fbx';bpy.ops.wm.read_factory_settings(use_empty=True);loose_parts(F,'')
t=Mesh('SM_B_Textiles_v7');pillow(t,'velvet','M_B_Velvet');P,_=pillow(t,'stitch','M_B_Ivory');stitches(t,P,'M_B_CoverInk');pillow(t,'boucle','M_B_Boucle');old_part(t,F,['M_B_Throw2','M_B_ThrowBand','M_B_ThrowFringe']);t.finish()
O=H+'Source/Units/U02/fbx-b/SM_B_OttomanThrow.fbx';loose_parts(O,'');t=Mesh('SM_B_OttomanThrow2');old_part(t,O,['M_B_Ivory']);t.sharp[:]=[110]*len(t.sharp);pillow(t,'ottpillow','M_B_PillowGrey');t.finish();print('B done')
