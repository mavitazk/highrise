"""Distance from the shore, for calmer water near land. -> T_Ext_Shore.png, 18 km square like T_Ext_Far: grey = sqrt(metres from land / 1200). Run in Source/City with python-libs."""
import numpy as np,cv2,sys,os
os.chdir('C:/Users/you/Documents/ChatGPT/Highrise/Source/City');sys.path[:0]=['.','../Units/U02']
import pickle
from city import height_grid,SEA
import geo_u02 as G
N=1024;R=9000;s=N/(2*R);px=lambda p:np.round((np.stack([p[:,0]+R,R-p[:,1]],1)*s-.5)*16).astype(np.int32)
H=cv2.resize(height_grid(),(N,N),interpolation=cv2.INTER_AREA)[::-1];land=(H>SEA+2.2).astype(np.uint8)
Z=np.load('work/new_Terrain.npz');T=Z['v'][Z['t'][Z['m']==1]][:,:,:2];T=T[np.abs(T).max((1,2))<9000];lake=np.zeros((N,N),np.uint8)
for a in T:cv2.fillConvexPoly(lake,px(a),1,shift=4)
land[lake>0]=0;SHQ=pickle.load(open('work/shore.pkl','rb'));cv2.polylines(land,[px(SHQ['road']+(0,14))],False,1,int(94*s)+1,shift=4)
for d in pickle.load(open('work/decks.pkl','rb')):cv2.fillPoly(land,[px(d)],1,shift=4)
D=cv2.distanceTransform(1-land,cv2.DIST_L2,5)/s;cv2.imwrite('C:/Users/you/Documents/ChatGPT/Highrise/Source/City/water/T_Ext_Shore.png',(np.clip(np.sqrt(D/1200),0,1)*254+1).astype(np.uint8));print('land %.2f'%land.mean(),'lake %.3f'%lake.mean(),'max',D.max())
