import numpy as np,json
def ray(n,W):
    c=json.load(open(f'ref/hcam_{n}.json'));R=np.array(c['R']);e=np.array(c['eye']);w,h=c['res'];s=W/w;f=c['lens']/36*max(w,h)*s;cx,cy=w*s/2,h*s/2
    def g(u,v,ax,val):d=R.T@np.array([(u-cx)/f,(v-cy)/f,1]);return (e+d*(val-e[ax])/d[ax]).round(1)
    return g
