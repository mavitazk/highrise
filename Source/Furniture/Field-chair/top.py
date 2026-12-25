"""Top view of the new chair (red) and old (blue) with the things near it: top.py L06 L04 -> checks/top.jpg"""
import json,sys,numpy as np
from PIL import Image,ImageDraw
import os;H=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/Field-chair/near';b=open(H+'.bin','rb').read();p=0;S={}
for k,n,v,t in json.load(open(H+'.json')):
    V=np.frombuffer(b,'f4',v*3,p).reshape(-1,3);p+=v*12;T=np.frombuffer(b,'i4',t,p).reshape(-1,3);p+=t*4;S.setdefault(k,[]).append((n,V,T))
W=[]
for k in sys.argv[1:]:
    o=S[k][0][1];c=(o.min(0)+o.max(0))/2;z=o[:,2].min();im=Image.new('RGB',(900,900),'white');d=ImageDraw.Draw(im);print(k,[n for n,_,_ in S[k]])
    for n,V,T in S[k][2:]+S[k][:2]:
        if 'Slab' in n or 'Shell' in n and 'Unit' not in n:continue
        q=V[T];m=(q[:,:,2].max(1)>z+3)&(q[:,:,2].min(1)<z+24)
        col={'OLD':(60,90,255),'NEW':(230,30,30)}.get(n,(150,150,150) if 'BR1-02' not in n else (40,140,60))
        for t in q[m]:d.line([tuple((x[:2]-c[:2])*5+450) for x in(*t,t[0])],fill=col)
    d.text((10,10),k+' slice 3-24 cm above floor',fill='black');W.append(im)
o=Image.new('RGB',(900*len(W),900))
for i,m in enumerate(W):o.paste(m,(900*i,0))
o.save(H[:-4]+'top.jpg',quality=85)
