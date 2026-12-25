"""Puts the pictures of visit.py on one sheet: python sheet.py out.jpg <columns> <width> 4709-47-living 4105-41-bath ...   (home-floor-view[-off])"""
import sys,os
from PIL import Image,ImageDraw
P=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/layouts/visit/';o,c,w,*N=sys.argv[1:];c,w=int(c),int(w);h=round(w*9/16);S=Image.new('RGB',(c*w,-(-len(N)//c)*h),'white');d=ImageDraw.Draw(S)
for i,n in enumerate(N):
    f=P+n+('' if n.endswith(('-on','-off')) else '-on')+'.png'
    if not os.path.exists(f):print('no picture',n);continue
    x,y=i%c*w,i//c*h;S.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(x,y));d.text((x+8,y+6),n,fill='white',stroke_width=2,stroke_fill='black')
S.save(o,quality=88);print(o,S.size)
