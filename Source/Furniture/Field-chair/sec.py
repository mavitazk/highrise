import numpy as np;from scipy.spatial import cKDTree
import cv2
z=np.load('inner.npz');P,u=z['P'],z['u'];H=np.load('shell_rim.npy');NR,NU,_=H.shape
from fit import basis
ev=lambda tv,tu:(basis(tv,[t%NU for t in tu],NR)@H.reshape(-1,3)).reshape(len(tv),len(tu),3)
tv=np.arange(2.8,10.01,.05);W=[]
o=ev(np.arange(4,10.01,.05),np.arange(0,NU,.2)).reshape(-1,3);dd=cKDTree(o).query(P.reshape(-1,3))[0].reshape(P.shape[:2]);h=np.where(u<=NU/2)[0]
print('thickness, rows down, columns u',u[h[::8]].round(1));print(dd[5::6][:,h[::8]].round(1))
im=np.full((1500,2400,3),255,'u1')
def pl(p,q,c,ox):cv2.polylines(im,[np.c_[ox+p*34,1400-q*36].round().astype(int)],False,c,2,cv2.LINE_AA)
for k,U in enumerate((0,4,7,NU/2,18,16)):                    # side view y-z of columns
    i=int(abs(u-U).argmin());c=[(0,0,200),(0,120,255),(0,180,0),(200,0,0),(160,0,160),(90,90,90)][k];pl(P[:,i,1],P[:,i,2],c,60);e=ev(tv,[u[i]])[:,0];pl(e[:,1],e[:,2],c,60)
for k,U in enumerate((8.14,10,12,14)):                       # front view x-z
    i=int(abs(u-U).argmin());c=[(0,0,200),(0,120,255),(0,180,0),(200,0,0)][k];q=P[:,i]*[np.sign(P[5,i,0]),1,1];pl(q[:,0],q[:,2],c,1550);e=ev(tv,[u[i]])[:,0];pl(abs(e[:,0]),e[:,2],c,1550)
cv2.imwrite("C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad/own/sec.jpg",im)
