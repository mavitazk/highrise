"""How deep: slides the new chair along its own axes and lists the cuts per place. blender -b -P depth.py"""
import json,os,sys,math,numpy as np
from mathutils.bvhtree import BVHTree
H=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/Field-chair/near';b=open(H+'.bin','rb').read();p=0;S={}
YAW=dict(L04=-24,L06=-62,L01=-111,U06=40,L10=-58,U05=-52);ORG=dict(L04=(80,-2250),L06=(689,-3761),L01=(1498.7,-81.4),U06=(1470,-4366),L10=(3490,-2166),U05=(110,-3536))
for k,n,v,t in json.load(open(H+'.json')):
    V=np.frombuffer(b,'f4',v*3,p).reshape(-1,3);p+=v*12;T=np.frombuffer(b,'i4',t,p).reshape(-1,3);p+=t*4;S.setdefault(k,[]).append((n,V,T))
for k,n in(('L04','F_L04_BR1-02'),('L06','F_L06_BR1-02'),('L06','F_L06_OFF-04'),('L01','Unit_L01_Shell'),('L01','F_L01_LIV-09')):
    D={m:(V,T) for m,V,T in S[k]};a=math.radians(YAW[k]);o=np.array(ORG[k]);N,Tn=D['NEW'];z0=N[:,2].min();X=lambda V:np.c_[(V[:,:2]-o)@np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]),V[:,2]-z0]
    Q,Tq=D[n];Q=X(Q);q=Q[Tq];Tq=Tq[((q.max(1)>-75)&(q.min(1)<[75,75,120])).all(1)];B=BVHTree.FromPolygons(Q.tolist(),Tq.tolist())
    for w in('OLD','NEW'):
        V,T=D[w];V=X(V);t=BVHTree.FromPolygons(V.tolist(),T.tolist());h=t.overlap(B);h=[x for x in h if V[T[x[0]]][:,2].max()>2.5]
        if not h:print('DEP',k,n,w,'clear above the floor');continue
        c=np.concatenate([Q[Tq[j]] for j in {j for _,j in h}]);m=V[T[[i for i,_ in h]]].mean(1);R=[]
        for ax,nm in((0,'x'),(1,'y')):
            for s in(-1,1):
                for d in np.arange(.5,12.1,.5):
                    W=V.copy();W[:,ax]+=s*d;e=[x for x in BVHTree.FromPolygons(W.tolist(),T.tolist()).overlap(B) if W[T[x[0]]][:,2].max()>2.5]
                    if not e:R.append(f'{nm}{s*d:+.1f}');break
        print('DEP',k,n,w,'at x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%(m[:,0].min(),m[:,0].max(),m[:,1].min(),m[:,1].max(),m[:,2].min(),m[:,2].max()),'free after moving',R)
V=dict((m,V) for m,V,T in S['L01']);
