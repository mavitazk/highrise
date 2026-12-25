import sys
from PIL import Image
o,c,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);F=sys.argv[5:];W=Image.new('RGB',(c*w,-(-len(F)//c)*h),'white')
for k,f in enumerate(F):i=Image.open(f).convert('RGB');i.thumbnail((w-4,h-4));W.paste(i,(k%c*w,k//c*h))
W.save(o,quality=93)
