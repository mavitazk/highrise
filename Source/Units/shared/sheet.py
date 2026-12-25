"""python sheet.py folder out.jpg tag a,b,c [cols] [width] : contact sheet of rendered pictures. tag may be e,o to show two tags side by side."""
import sys,os
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Tools/python-libs')
from PIL import Image,ImageDraw
D,out,tags,v=sys.argv[1:5];c=int(sys.argv[5]) if len(sys.argv)>5 else 3;W=int(sys.argv[6]) if len(sys.argv)>6 else 640;H=W*9//16
L=[(t,n) for n in v.split(',') for t in tags.split(',')];S=Image.new('RGB',(c*W,-(-len(L)//c)*(H+16)),'white');d=ImageDraw.Draw(S)
for i,(t,n) in enumerate(L):
    p=f'{D}/{t}-{n}.png';x,y=i%c*W,i//c*(H+16);d.text((x+4,y+2),f'{t} {n}',fill='black')
    if os.path.exists(p):S.paste(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),(x,y+16))
S.save(f'{D}/{out}',quality=88);print(S.size)
