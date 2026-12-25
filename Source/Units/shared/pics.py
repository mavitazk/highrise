"""python pics.py folder v32b v33 : compares two sets of pictures with the same names. Difference per picture (0 to 255; about 1.5 or less is normal) and brightness."""
import sys,os,glob
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Tools/python-libs')
import numpy as np;from PIL import Image
D,a,b=sys.argv[1:4];I=lambda p:np.asarray(Image.open(p).convert('RGB').resize((640,360),Image.BOX),float)
for p in sorted(glob.glob(f'{D}/{b}-*.png')):
    k=os.path.basename(p)[len(b):];q=f'{D}/{a}{k}'
    if os.path.exists(q):x,y=I(q),I(p);print(k[1:-4],'difference',round(abs(x-y).mean(),2),'brightness',round(y.mean()/x.mean(),3))
