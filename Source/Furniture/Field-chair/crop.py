# close-ups side by side: crop.py out.png picture:x:y:w ... (fractions of the picture's width)
import sys
from PIL import Image
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad/";W=[]
for a in sys.argv[2:]:
    f,x,y,w=a.split(':');i=Image.open(S+f).convert('RGB');n=i.width;x,y,w=[float(k)*n for k in(x,y,w)]
    W.append(i.crop((int(x),int(y),int(x+w),int(y+w))).resize((800,800),Image.LANCZOS))
o=Image.new('RGB',(800*len(W),800))
for k,i in enumerate(W):o.paste(i,(800*k,0))
o.save(S+sys.argv[1])
