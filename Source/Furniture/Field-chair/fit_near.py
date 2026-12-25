"""blender -b --factory-startup -P fit_near.py : which things does the old and the new chair cut into, and how close is the nearest thing?"""
import json,os,numpy as np
from mathutils.bvhtree import BVHTree
H=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/Field-chair/near';b=open(H+'.bin','rb').read();p=0;S={}
for k,n,v,t in json.load(open(H+'.json')):
    V=np.frombuffer(b,'f4',v*3,p).reshape(-1,3);p+=v*12;T=np.frombuffer(b,'i4',t,p).reshape(-1,3);p+=t*4;S.setdefault(k,[]).append((n,V,T))
for k,L in S.items():
    o=L[0][1];lo=o.min(0)-12;hi=o.max(0)+12;B={}
    for n,V,T in L:
        if n not in('OLD','NEW'):q=V[T];T=T[((q.max(1)>lo)&(q.min(1)<hi)).all(1)]
        if len(T):B[n]=(BVHTree.FromPolygons(V.tolist(),T.tolist()),V,T)
    for n in B:
        if n in('OLD','NEW'):continue
        r=[]
        for w in('OLD','NEW'):
            t,V,T=B[w];h=t.overlap(B[n][0])
            if h:z=V[T[[a for a,_ in h]]].reshape(-1,3);r.append('%s cuts %d, z %.1f..%.1f'%(w,len(h),z[:,2].min()-L[0][1][:,2].min(),z[:,2].max()-L[0][1][:,2].min()))
            else:
                d=min((x[3] for x in(B[n][0].find_nearest(q.tolist(),20) for q in V[::25]) if x[3] is not None),default=99);r.append('%s clear %.1f cm'%(w,d))
        if 'cuts' in ' '.join(r) or any(float(x.split()[2])<5 for x in r if 'clear' in x):print('FIT',k,n,' | '.join(r))
