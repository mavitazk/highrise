import numpy as np,sys,json
from tc import *
L=[l.strip() for l in open('tc.py').read().split('\n')]
for l in L:
    if l.startswith(("z3=lambda","O3=","O2=","B2=")):exec(l,globals())
r=[9.985,9.962,9.985,10.031,10.104,10.181,10.238,10.231,10.108,9.866,9.435,8.974,8.567,8.229,7.945,7.73,7.564,7.449,7.384,7.357,7.38,7.434,7.53,7.653,7.806,8.01,8.244,8.506,8.798,9.097,9.378,9.562,9.654,9.712,9.758,9.808,9.904,10.023,10.142,10.173,10.046,9.869,9.608,9.266,8.917,8.559,8.252,7.979,7.76,7.587,7.472,7.372,7.322,7.318,7.357,7.449,7.564,7.73,7.914,8.179,8.498,8.851,9.216,9.604,9.939,10.192,10.315,10.315,10.242,10.173,10.108,10.038]
json.dump(r,open('swole_r.json','w'));a=np.radians(np.arange(0,361,5));R=np.interp(th,a,r+r[:1])
for mir in(1,-1):
    T=np.c_[R*np.cos(th),mir*R*np.sin(th),np.full(240,20)];T2=T.copy();T2[:,2]=19.8
    def rs(v):Bp=ell(7,7,v[7],v[8],0,.3);return np.r_[dist(O2,proj(v,T,5712,4284)).ravel()/3,dist(B2,proj(v,Bp,5712,4284)).ravel()/3,(proj(v,np.array([[v[9],v[10],19.6],[v[9],v[10],.4]]),5712,4284)-S2).ravel()/8,(v[6]-3880)/60,(v[7]-1.36)*3,(v[9]-6.32)*3,v[8]*1.5,v[10]*1.5]
    best=None
    for d in range(0,360,30):
        e=np.array([np.cos(np.radians(d)),np.sin(np.radians(d))])*36;s=least_squares(rs,np.r_[cam((e[0],e[1],52),(0,0,11),3880),1.36,0,6.32,0],x_scale=np.r_[.1,.1,.1,10,10,10,100,1,1,1,1],loss='soft_l1',max_nfev=120)
        if best is None or s.cost<best.cost:best=s
    v=best.x;print('mirror' if mir<0 else 'as drawn',round(best.cost,1),'eye',v[3:6].round(1),'f',round(v[6]),'foot',v[7:9].round(2),'post',v[9:11].round(2),'rms px',np.sqrt((rs(v)[:52]**2).mean()).round(2)*3)
    if mir>0:save('p8638',v[:7],5712,4284,(1200,900))
