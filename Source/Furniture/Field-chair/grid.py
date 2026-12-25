"""grid.py photo x0 y0 w h out : crop of one of the owner's photos (1800 x 2400) with a pixel grid, for picking points."""
import sys
from PIL import Image,ImageDraw,ImageEnhance
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad/own/";n,x,y,w,h,o=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
i=Image.open(S+'IMG_%s.jpg'%n).crop((x,y,x+w,y+h));k=1800/max(w,h);i=ImageEnhance.Contrast(i.resize((int(w*k),int(h*k)),Image.LANCZOS)).enhance(1.25);d=ImageDraw.Draw(i);st=100 if max(w,h)>900 else 50
for a in range((x//st+1)*st,x+w,st):d.line([((a-x)*k,0),((a-x)*k,h*k)],fill=(255,230,0) if a%500==0 else (90,200,120));d.text(((a-x)*k+2,2),str(a),fill='red')
for a in range((y//st+1)*st,y+h,st):d.line([(0,(a-y)*k),(w*k,(a-y)*k)],fill=(255,230,0) if a%500==0 else (90,200,120));d.text((2,(a-y)*k+2),str(a),fill='red')
i.save(S+o,quality=88)
