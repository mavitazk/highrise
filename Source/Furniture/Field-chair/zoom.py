import sys
from PIL import Image
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad";W=[]
for a in sys.argv[2:]:
    v,x0,y0,w=a.split(':');x0,y0,w=float(x0),float(y0),float(w);r=[]
    for p in(f'{S}/ref/FD1-LNGCHA-{v}.png',f'{S}/m_{v}.png'):i=Image.open(p).convert('RGB');n=i.size[0];r.append(i.crop([int(k*n) for k in(x0,y0,x0+w,y0+w)]).resize((950,950),Image.LANCZOS))
    W.append(r)
o=Image.new('RGB',(1900,950*len(W)))
for k,r in enumerate(W):[o.paste(i,(950*c,950*k)) for c,i in enumerate(r)]
o.save(f'{S}/{sys.argv[1]}',quality=88)
