"""sheet.py out.jpg cols pic.png ... : pictures side by side with their names."""
import sys,os
from PIL import Image,ImageDraw
o,c,f=sys.argv[1],int(sys.argv[2]),sys.argv[3:];W,H=800,450;S=Image.new('RGB',(W*c,(H+22)*-(-len(f)//c)))
for i,p in enumerate(f):
    x,y=i%c*W,i//c*(H+22);S.paste(Image.open(p).convert('RGB').resize((W,H),3),(x,y+22));ImageDraw.Draw(S).text((x+6,y+4),os.path.basename(p)[:-4],fill='white')
S.save(o,quality=90)
