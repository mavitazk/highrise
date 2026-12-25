"""Draws every window set of every furnished unit, seen from inside with the furniture in front -> Docs/Sheets/Units/window-sets/<unit>.png. Furniture from %TEMP%/highrise/windows/dump.json (what stands where in the apartment).
PYTHONPATH=Source/Tools/python-libs python Source/Units/windows/draw.py [unit ...]"""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];import sets as S
from PIL import Image,ImageDraw,ImageFont
D=json.load(open(os.environ['LOCALAPPDATA']+'/Temp/highrise/windows/dump.json'));OUT=os.path.normpath(H+'/../../../Docs/Sheets/Units/window-sets');os.makedirs(OUT,exist_ok=True)
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',n);K=.62;HH=305;SIDE={'4th':'4th Avenue','5th':'5th Avenue','union':'Union Street','university':'University Street'}
def front(u,w):                                              # furniture within 130 cm of the glass: (t0,t1,z0,z1,distance), t from the left end
    side,p,L,W,x,y,r=w;o=[]
    base=min(d['box'][4] for d in D if 'Home_'+u in d['tags'] and d['label'].startswith('F_'));base=3046. if base>1000 else 31.
    for d in D:
        a=d['box']
        if 'Home_'+u not in d['tags'] or not d['label'].startswith('F_') or 'Rug' in d['mesh'] or a[5]-a[4]>290:continue
        t0,t1,far={180:(x-a[1],x-a[0],y-a[3]),0:(a[0]-x,a[1]-x,a[2]-y),90:(a[2]-y,a[3]-y,x-a[1]),-90:(y-a[3],y-a[2],a[0]-x)}[r]
        if t1<4 or t0>L-4 or far>130 or far<-30 or a[5]-base<45:continue
        o.append((max(t0,0),min(t1,L),max(0,a[4]-base),a[5]-base,far,d['label'][2+len(u)+1:]))
    return sorted(o,key=lambda q:-q[4])
def draw(u):
    G=S.sets(u);R=S.cw.WALLS[u];gap=26;w=int(sum(q[2] for q in R)*K+gap*(len(R)-1));h=int(HH*K);im=Image.new('RGB',(w+260,90+len(G)*(h+44)),'#faf9f7');d=ImageDraw.Draw(im);d.text((20,14),f'{u}: window sets, seen from inside',font=F(26),fill='#222')
    for k,(fl,st) in enumerate(G):
        y0=84+k*(h+44);d.text((20,y0+20),'Floors',font=F(15),fill='#666');d.text((20,y0+38),', '.join(map(str,fl[:4])),font=F(22),fill='#222');d.text((20,y0+72),'as it is now' if st is None else 'new',font=F(17),fill='#157a3c' if st is None else '#d9480f');x0=230
        for i,r in enumerate(R):
            L=r[2];W=r[3] if st is None else st[i][4];X=lambda t:x0+t*K;Z=lambda z:y0+h-z*K
            d.rectangle((X(0),Z(HH),X(L),Z(0)),fill='#ece7df',outline='#999');d.rectangle((X(0),Z(247),X(L),Z(56)),fill='#cfe3f2')
            for n,c in(('panel','#77736d'),('jamb','#3b3b3b'),('mull','#3b3b3b')):
                for a,b in W.get(n,()):d.rectangle((X(a),Z(247),X(b),Z(56)),fill=c)
            for a,b in W.get('sash',()):d.rectangle((X(a)+1,Z(246),X(b)-1,Z(57)),outline='#d9480f',width=2)
            for a,b,z0,z1,far,n in front(u,r):
                d.rectangle((X(a),Z(z1),X(b),Z(z0)),outline='#2457d6',width=2)
                if k==0 and b-a>45:d.text((X(a)+4,Z(z1)+2),n[:14],font=F(11),fill='#2457d6')
            if k==0:d.text((x0,y0-24),SIDE[r[0]],font=F(14),fill='#666')
            x0+=L*K+gap
    im.save(f'{OUT}/{u}.png');return u,im.size
if __name__=='__main__':
    for u in sys.argv[1:] or S.UNITS:print(*draw(u))
