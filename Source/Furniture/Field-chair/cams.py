"""Solves the cameras of the maker's pictures from the chair's legs (sizes from the drawing). Inches; x right, y back from the front edge, z up. -> cams.json
PYTHONPATH=../../Tools/python-libs python cams.py"""
import numpy as np,json
from scipy.optimize import least_squares
K=2800/1932.
# corners of the legs: Ff front foot, Ft front top, Rf rear foot, Rt rear top; side -1 = left as seen from the front
P={'EV_1':(1920,{('Ff',-1):(311,1818),('Ff',1):(1609,1818),('Rf',-1):(480,1517),('Rf',1):(1439,1517),('Ft',-1):(375,1270),('Ft',1):(1545,1270),('Rt',-1):(492,1283),('Rt',1):(1427,1283)}),
'EV_2':(1920,{('Ff',-1):(780,1843),('Ft',-1):(780,1303),('Ff',1):(1752,1655),('Ft',1):(1664,1180),('Rf',-1):(262,1573),('Rt',-1):(316,1335),('Rf',1):(1051,1449)}),
'EV_3':(2800,{('Ff',-1):(1807*K,1818*K),('Ft',-1):(1710*K,1280*K),('Rf',-1):(540*K,1804*K),('Rt',-1):(636*K,1510*K),('Ff',1):(1701*K,1510*K)}),
'EV_4':(1920,{('Rf',-1):(878,1718),('Rt',-1):(940,1438),('Ff',-1):(1803,1557),('Ft',-1):(1716,1124),('Rf',1):(404,1499),('Rt',1):(479,1262)})}
L0=np.array([14.06,.5,0, 12.7,2.5,11.75, 12.4,28.3,0, 11.7,26.1,6.6]);IX=dict(Ff=0,Ft=3,Rf=6,Rt=9)
def rot(az,el):                                              # camera axes (right, down, forward); az 0 = straight in front
    f=np.array([-np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),-np.sin(el)]);r=np.array([np.cos(az),np.sin(az),0]);return np.array([r,np.cross(f,r),f])
def proj(c,X,s=1.):                                          # c: az, el, distance, focal/width, target x,y,z ; principal point = middle
    R=rot(c[0],c[1]);q=(np.asarray(X)-np.array(c[4:7]))@R.T;z=q[...,2]+c[2];return np.stack([.5+c[3]*q[...,0]/z,.5+c[3]*q[...,1]/z],-1)*s
N=list(P);A0=dict(EV_1=0,EV_2=-.6,EV_3=-1.3,EV_4=-2.2)
def res(v):
    L=v[:12];o=list((L-L0)/np.array([.15,.15,.02]*4)*.6)
    for i,n in enumerate(N):
        s,Q=P[n];c=v[12+7*i:19+7*i];X=[(L[IX[k]]*g,L[IX[k]+1],L[IX[k]+2]) for k,g in Q];d=(proj(c,X)-np.array(list(Q.values()))/s)*1920;o+=list(d.ravel()/2);o+=[(c[4]-0)/6,(c[5]-17)/6,(c[6]-17)/6]
    return o
if __name__=='__main__':
    v=list(L0)
    for n in N:v+=[A0[n],.15,110,2.6,0,17,17]
    r=least_squares(res,v,loss='soft_l1',max_nfev=4000);v=r.x;print('cost',r.cost);print('legs',np.round(v[:12],2))
    out={}
    for i,n in enumerate(N):
        s,Q=P[n];c=v[12+7*i:19+7*i];X=[(v[IX[k]]*g,v[IX[k]+1],v[IX[k]+2]) for k,g in Q];d=(proj(c,X)-np.array(list(Q.values()))/s)*1920;print(n,np.round([np.degrees(c[0]),np.degrees(c[1]),*c[2:]],2),'err px',np.round(np.linalg.norm(d,axis=1),1));out[n]=list(c)
    json.dump(dict(cams=out,legs=list(v[:12])),open('cams.json','w'))
