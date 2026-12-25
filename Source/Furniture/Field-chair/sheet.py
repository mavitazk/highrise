# side by side: photo, model, outline of the model over the photo.  sheet.py out views...
import sys,numpy as np
from PIL import Image,ImageFilter
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad";R=[]
for v in sys.argv[2:]:
    a=Image.open(f'{S}/ref/FD1-LNGCHA-{v}.png').convert('RGB').resize((900,900));b=Image.open(f'{S}/m_{v}.png').convert('RGB').resize((900,900));g=np.array(b.convert('L').filter(ImageFilter.FIND_EDGES)).astype(int);c=np.array(a);c[g>24]=(255,0,0);R.append(np.hstack([np.array(a),np.array(b),c]))
Image.fromarray(np.vstack(R)).save(f'{S}/{sys.argv[1]}',quality=88)
