"""python frames.py U06 0 60 1.5 [cols] [width] [tag] : overview sheet of the unit's video, one picture every 1.5 s -> <unit>/References/frames/over-<tag>.jpg. frames.py U06 =12.5,14 : single full-size frames."""
import sys,os,subprocess,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/Source/Tools/python-libs')
from PIL import Image,ImageDraw
k=sys.argv[1];V=f'{R}/{k}/References/{k}.mp4';D=f'{R}/{k}/References/frames/'
if sys.argv[2][0]=='=':
    for t in sys.argv[2][1:].split(','):subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i',V,'-frames:v','1','-q:v','2',D+f't{float(t):05.1f}.jpg'])
else:
    a,b,s=map(float,sys.argv[2:5]);c=int(sys.argv[5]) if len(sys.argv)>5 else 6;w=int(sys.argv[6]) if len(sys.argv)>6 else 320;tag=sys.argv[7] if len(sys.argv)>7 else 'all'
    [os.remove(f) for f in glob.glob(D+'_o_*.jpg')];subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',V,'-vf',f'fps=1/{s}:round=up,scale={w}:-2','-q:v','3',D+'_o_%03d.jpg'])
    F=sorted(glob.glob(D+'_o_*.jpg'));h=Image.open(F[0]).height;M=Image.new('RGB',(c*w,-(-len(F)//c)*h));d=ImageDraw.Draw(M)
    for i,f in enumerate(F):M.paste(Image.open(f),(i%c*w,i//c*h));d.text((i%c*w+4,i//c*h+3),'%.1f'%(a+i*s),fill='yellow',stroke_width=2,stroke_fill='black')
    M.save(D+f'over-{tag}.jpg',quality=85);[os.remove(f) for f in F];print(M.size)
