"""Camera of the 23 turntable pictures, from the lowest foot in each. -> spin.json, masks.npz (chair and light upholstery)"""
import numpy as np,json,glob,sys
from PIL import Image
from scipy.optimize import least_squares
from cams import proj
REF=sys.argv[1] if len(sys.argv)>1 else 'ref'
J=json.load(open('cams.json'));L=J['legs'];F=np.array([(g*L[i],L[i+1],0) for g in(-1,1) for i in(0,6)])
A=[np.array(Image.open(f'{REF}/spin_{k:02d}.png').convert('RGBA')) for k in range(23)];M=np.array([a[...,3]>127 for a in A]);C=np.array([(a[...,3]>127)&(a[...,:3].astype(int).sum(-1)>270) for a in A])
low=[]
for m in M:y=np.where(m.any(1))[0].max();x=np.where(m[y-3:y+1].any(0))[0];low.append((x.mean(),y+1))
low=np.array(low);print(low.tolist())
def cam(v,k):return [v[0]+v[1]*k,*v[2:5],v[5],v[6],v[7]]
def res(v,full=False):
    d=[]
    for k in range(23):q=proj(cam(v,k),F,1024);j=q[:,1].argmax();e=q[j]-low[k];e[0]*=k not in(0,16);d.append(e)
    d=np.array(d);return d if full else np.r_[d.ravel(),v[5]*3,(v[6]-17)/3,(v[7]-16)/3]
best=None
for s in(-1,1):
    for D in(120,170,250):
        r=least_squares(res,[0,s*np.pi/16,.16,D,D/45*.6,0,17,16],loss='soft_l1',max_nfev=3000)
        if best is None or r.cost<best.cost:best=r
v=best.x;print('cost',best.cost,np.round([np.degrees(v[0]),np.degrees(v[1]),np.degrees(v[2]),*v[3:]],3));print(np.round(np.linalg.norm(res(v,True),axis=1),1))
json.dump([list(cam(v,k)) for k in range(23)],open('spin.json','w'));np.savez_compressed('masks.npz',M=M,C=C)
