import numpy as np,os
_=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'edge.npz'));V,O,VB,VE,du=_['V'],_['O'],float(_['VB']),float(_['VE']),float(_['du']);n=O.shape[1]
def cr(f):return np.stack([(-f**3+2*f*f-f)/2,(3*f**3-5*f*f+2)/2,(-3*f**3+4*f*f+f)/2,(f**3-f*f)/2],-1)
def edge(v,tu):                                             # one row of the shell's edge, v from VE to VB, at columns tu
    q=np.clip((v-VE)/(V[1]-V[0]),0,len(V)-1);j=min(int(q),len(V)-2);R=O[j]*(1-q+j)+O[j+1]*(q-j);t=np.asarray(tu,float)/du;i=np.floor(t).astype(int);return (cr(t-i)[...,None]*R[(i[:,None]+np.arange(-1,3))%n]).sum(1)
def patch(tv,tu,P):                                         # put the edge over rows of a surface; tu one list or one per row
    for k,v in enumerate(tv):
        if v<VB:P[k]=edge(v,tu if np.ndim(tu)==1 else tu[k])
    return P
RIM=np.round(np.r_[np.linspace(VE,3.8,13),4-.15,4-.08,4-.035,4.],4)      # rows of the model from the inside end of the roll to the sewn line
