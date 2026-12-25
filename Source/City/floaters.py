"""Lists pieces of work/new_City2.npz that hang in the air: connected components whose lowest corners have nothing under them."""
import numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
def find(P,minh=20.):
    v=np.round(P.reshape(-1,3),2);_,i=np.unique(v,axis=0,return_inverse=True);i=i.reshape(-1,3);n=i.max()+1
    a=np.r_[i[:,0],i[:,1]];b=np.r_[i[:,1],i[:,2]];_,l=cc(coo_matrix((np.ones(len(a)),(a,b)),(n,n)),directed=False);c=l[i[:,0]];m=c.max()+1
    lo=np.full((m,3),1e9);hi=-lo;np.minimum.at(lo,c,P.min(1));np.maximum.at(hi,c,P.max(1));return c,lo,hi
if __name__=='__main__':
    P=np.load('work/new_City2.npz')['p'];c,lo,hi=find(P);s=np.flatnonzero((lo[:,2]>-215+25)&(np.hypot(*(lo[:,:2]+hi[:,:2]).T/2)<1500));out=[]
    for k in s:
        x=(lo[k]+hi[k])/2;o=np.flatnonzero((lo[:,0]<=x[0])&(hi[:,0]>=x[0])&(lo[:,1]<=x[1])&(hi[:,1]>=x[1])&(lo[:,2]<lo[k,2]-.01)&(hi[:,2]>=lo[k,2]-1.2))
        t=P[np.isin(c,o)][:,:,:]
        def inside(p):
            a,b,d=t[:,0,:2],t[:,1,:2],t[:,2,:2];cr=lambda o_,e:(e[:,0]-o_[:,0])*(p[1]-o_[:,1])-(e[:,1]-o_[:,1])*(p[0]-o_[:,0]);A=cr(a,b),cr(b,d),cr(d,a);ar=np.abs((b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0]))>1e-3
            return bool((ar&(((A[0]>=0)&(A[1]>=0)&(A[2]>=0))|((A[0]<=0)&(A[1]<=0)&(A[2]<=0)))).any())
        if not len(o) or not inside(x):out.append((k,(c==k).sum(),lo[k].round(1).tolist(),(hi[k]-lo[k]).round(1).tolist()))
    print(len(s),len(out));out.sort(key=lambda o:np.hypot(*o[2][:2]));[print(o) for o in out[:25]]
