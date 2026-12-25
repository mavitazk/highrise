# where does the shell's outside fold or kink? angle between neighbouring rows' normals
import numpy as np
from fit import basis
from edge_ev import patch
H=np.load('shell.npy');NR,NU,_=H.shape
tv=np.round(np.arange(4.,8.4,.05),3);tu=np.arange(0,21,.1)
raw=(basis(tv,tu,NR)@H.reshape(-1,3)).reshape(len(tv),len(tu),3)
for nm,P in(('fitted',raw),('with edge',patch(tv,tu,raw.copy()))):
    a=np.gradient(P,axis=1);b=np.gradient(P,axis=0);N=np.cross(a,b);l=np.linalg.norm(N,axis=-1);N/=l[...,None];av=np.degrees(np.arccos(np.clip((N[1:]*N[:-1]).sum(-1),-1,1)));au=np.degrees(np.arccos(np.clip((N[:,1:]*N[:,:-1]).sum(-1),-1,1)))
    sk=np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.linalg.norm(a,axis=-1)/np.linalg.norm(b,axis=-1),-1,1)))
    print(nm);[print('  turn > 12 deg at v %.2f u %.1f: %.0f'%(tv[j],tu[i],av[j,i])) for j,i in sorted(zip(*np.where(av>12)),key=lambda q:-av[q])[:6]];[print('  sideways at v %.2f u %.1f: %.0f'%(tv[j],tu[i],au[j,i])) for j,i in sorted(zip(*np.where(au>12)),key=lambda q:-au[q])[:6]]
    k=np.unravel_index(np.argmin(np.minimum(sk,180-sk)),sk.shape);print('  cells most sheared: %.0f deg at v %.2f u %.1f'%(min(sk[k],180-sk[k]),tv[k[0]],tu[k[1]]));m=np.linalg.norm(b,axis=-1)/.05;w=np.linalg.norm(a,axis=-1)/.1
    for u in(7,7.5,8,8.5,9,9.5):i=int(round(u/.1));print('  u',u,'column width',w[[0,6,12,20,28,40],i].round(2),'lean',sk[[0,6,12,20,28,40],i].round(0))
