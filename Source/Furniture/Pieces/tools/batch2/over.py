# outline check only, cameras as saved
import sys,json,numpy as np,cv2
from PIL import Image
S=np.load(sys.argv[1])['S'];M=384
exec(open('pnp.py').read().split('f=lambda')[0].split('def proj')[1].join(['def proj','']))
for n in sys.argv[2:]:
    q=np.array(json.load(open(f'ref/hcam_{n}.json')));a=np.array(Image.open(f'ref/{n}.png').convert('RGB').resize((M,M),Image.BOX)).astype(int);mask=((a.max(2)-a.min(2))>38).astype(np.uint8)
    o=np.zeros((M,M),np.uint8);u,v=proj(q,S);u,v=np.round(u).astype(int),np.round(v).astype(int);k=(u>=0)&(v>=0)&(u<M)&(v<M);o[v[k],u[k]]=1;m=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));print(n,'IoU %.4f'%((m&mask).sum()/(m|mask).sum()))
    o=np.array(Image.open(f'ref/{n}.png').convert('RGB').resize((M*2,M*2),Image.BOX));B=lambda x:cv2.resize(x,(M*2,M*2),interpolation=0);o[(B(m)==1)&(B(mask)==0)]=(230,40,40);o[(B(m)==0)&(B(mask)==1)]=(40,60,240);Image.fromarray(o).save(f'ref/hfit_{n}.png')
