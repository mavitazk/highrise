"""shoremap.py out x0 x1 y0 y1 px/m [terrain.npz] : the shore from above, city metres, 250 m grid labels"""
import numpy as np,cv2,sys
sys.path.insert(0,'../Units/U02');import geo_u02 as G
a=sys.argv;x0,x1,y0,y1,s=map(float,a[2:7]);Z=np.load(a[7] if len(a)>7 else 'work/SM_U02_Terrain.npz');v,t,m=Z['v'],Z['t'],Z['m']
W=lambda p:np.stack([(p[...,0]-x0)*s,(y1-p[...,1])*s],-1).astype(np.int32)
im=np.zeros((int((y1-y0)*s),int((x1-x0)*s),3),np.uint8);im[:]=(120,60,20);T=v[t];k=(T[:,:,0].max(1)>x0)&(T[:,:,0].min(1)<x1)&(T[:,:,1].max(1)>y0)&(T[:,:,1].min(1)<y1);T,mi=T[k],m[k]
sea=np.zeros_like(im);z=T[:,:,2].mean(1)-G.SEA+(np.hypot(T[:,:,0].mean(1),T[:,:,1].mean(1))**2/12742e3)
for i in np.argsort(z):cv2.fillPoly(im,[W(T[i])],(150,90,40) if z[i]<=.6 else (90,150,90) if z[i]>3.5 else (120,170,170))
for f in('new_City2','new_Low_SE','new_Low_SW','new_Low_NE','new_Low_NW'):
    Q=np.load(f'work/{f}.npz')['p'];k=(Q[:,:,0].max(1)>x0)&(Q[:,:,0].min(1)<x1)&(Q[:,:,1].max(1)>y0)&(Q[:,:,1].min(1)<y1);Q=Q[k];Q=Q[np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])[:,2]>.2]
    for q in Q:cv2.fillPoly(im,[W(q)],(200,200,200))
for g in range(-12000,12001,250):
    if x0<g<x1:cv2.line(im,(int((g-x0)*s),0),(int((g-x0)*s),im.shape[0]),(60,60,60),1);cv2.putText(im,str(g),(int((g-x0)*s)+2,14),0,.5,(255,255,255),1)
    if y0<g<y1:cv2.line(im,(0,int((y1-g)*s)),(im.shape[1],int((y1-g)*s)),(60,60,60),1);cv2.putText(im,str(g),(2,int((y1-g)*s)-3),0,.5,(255,255,255),1)
for k in('SHORE','HARBOR','WEST'):cv2.polylines(im,[W(np.array([G.xy(*q) for q in getattr(G,k)]))],False,(0,0,255),1)
import pickle
for d in pickle.load(open('work/decks.pkl','rb')):cv2.polylines(im,[W(d)],True,(0,200,255),2)
cv2.imwrite(a[1],im,[1,90]);print(im.shape)
