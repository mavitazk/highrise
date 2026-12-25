"""python big.py U06 out.jpg 12.0,14.5 [cols] [width] : chosen moments of the unit's video on one sheet."""
import sys,os,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/Source/Tools/python-libs')
from PIL import Image,ImageDraw
k,out,ts=sys.argv[1:4];c=int(sys.argv[4]) if len(sys.argv)>4 else 2;w=int(sys.argv[5]) if len(sys.argv)>5 else 960;D=f'{R}/{k}/References/frames/';I=[]
for t in ts.split(','):
    f=D+'_b.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i',f'{R}/{k}/References/{k}.mp4','-frames:v','1','-vf',f'scale={w}:-2','-q:v','2',f]);i=Image.open(f).convert('RGB');i.load();ImageDraw.Draw(i).text((5,h_:=40),t,fill='yellow',stroke_width=2,stroke_fill='black');I.append(i)
h=I[0].height;M=Image.new('RGB',(c*w,-(-len(I)//c)*h));[M.paste(i,(n%c*w,n//c*h)) for n,i in enumerate(I)];M.save(D+out,quality=88);os.remove(D+'_b.jpg');print(M.size)
