"""Draws plan files as simple pictures: python look.py 4709 4105 -> %TEMP%/highrise/layouts/look.png. walls black, fixtures blue, rooms named, openings with the leaf standing open, baseboards red, plates green, lamps yellow."""
import json,math,os,sys
from PIL import Image,ImageDraw
import plan
K=1.0;OUT=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/layouts/look.png'
def one(n):
    Q=plan.Plan(n);D=Q.D;W,H=D['size'];i=Image.new('RGB',(int(W+130),int(H+130)),'white');d=ImageDraw.Draw(i);T=lambda x,y:(x+60,y+60);R=lambda b,**k:d.rectangle([*T(b[0],b[2]),*T(b[1],b[3])],**k)
    for r,q in D['rooms'].items():
        for b in q['boxes']:R(b,fill=dict(bed='#eef4ff',bath='#e4f7f3',shower='#d4ecff',closet='#f3ecff',hall='#fff6e4').get(q.get('kind'),'#fbfbfb'))
    for w in Q.blocks:R(w,fill='#333')
    for h in Q.holes:R(h[:4],fill='#ffe2b8')
    for n_,q in D.get('fixtures',{}).items():R(q['box'],outline='#2060d0');d.text(T(q['box'][0]+3,q['box'][2]+2),n_,fill='#2060d0')
    for q in Q.doors().values():a=math.radians(q['open']);w=q['spec']['w'];d.line([T(q['x'],q['y']),T(q['x']+math.cos(a)*w,q['y']+math.sin(a)*w)],fill='#c06000',width=3)
    for g in D['parts'].values():
        for p in g:
            if p[0]=='strip':d.line([T(*v) for v in p[1]],fill='red',width=2)
            elif p[0]=='wallplate':x,y=T(p[1],p[2]);d.ellipse([x-4,y-4,x+4,y+4],fill='#10a030' if p[4][1]>60 else '#80d090')
            elif p[0] in('thermostat','grille'):x,y=T(p[1],p[2]);d.ellipse([x-4,y-4,x+4,y+4],outline='purple',width=2)
    for x,y,z in D['placed']['cans']:x,y=T(x,y);d.ellipse([x-5,y-5,x+5,y+5],fill='#f0c000')
    for a,c,r,q in Q.stretches():
        P=Q.windows(a,c,q);s0=Q.start(a,c,q);g=1 if q['low'] else -1
        for k,col in(('panel','#555'),('sash','#30a0ff'),('jamb','#999'),('mull','#999')):
            for u,v in P[k]:
                e=sorted((s0+g*u,s0+g*v));o=sorted((q['at'],q['at']+q['sign']*(14 if k!='sash' else 26)));R([*o,*e] if q['up'] else [*e,*o],fill=col)
    for r,q in D['rooms'].items():b=max(q['boxes'],key=lambda b:(b[1]-b[0])*(b[3]-b[2]));d.text(T((b[0]+b[1])/2-20,(b[2]+b[3])/2),r,fill='black')
    x,y,a=D.get('spot',(0,0,0));d.ellipse([*T(x-9,y-9),*T(x+9,y+9)],outline='magenta',width=3);d.text((4,4),D['name'],fill='red');return i
I=[one(n) for n in sys.argv[1:]];w=max(i.width for i in I);c=2 if len(I)>1 else 1;rows=[I[k:k+c] for k in range(0,len(I),c)];S=Image.new('RGB',(w*c,sum(max(i.height for i in r) for r in rows)),'white');y=0
for r in rows:
    for k,i in enumerate(r):S.paste(i,(k*w,y))
    y+=max(i.height for i in r)
S.save(OUT);print(OUT,S.size)
