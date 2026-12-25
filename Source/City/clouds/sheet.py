"""python sheet.py OUT.jpg columns a.png b.png ...   (captions from the file names)"""
import cv2,numpy as np,sys,os
o,n,f=sys.argv[1],int(sys.argv[2]),sys.argv[3:];W=1100;I=[]
for x in f:
    a=cv2.imread(x);a=cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA);t=os.path.basename(x).rsplit('.',1)[0].replace('_',' ');cv2.putText(a,t,(16,34),0,.9,(0,0,0),5,16);cv2.putText(a,t,(16,34),0,.9,(255,255,255),2,16);I.append(a)
h=max(a.shape[0] for a in I);I=[np.pad(a,((0,h-a.shape[0]),(0,0),(0,0))) for a in I];I+=[np.zeros_like(I[0])]*(-len(I)%n);cv2.imwrite(o,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
