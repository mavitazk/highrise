"""python fit.py L04 [out.jpg] : does each piece of the unit's furniture fit? Uses checks/shapes.* from dump_shapes.py. Two parts clash where their surfaces share 1.5 cm cells.
FIT and ON stand in the unit's stages.py: FIT={piece:(dx,dy,turn or None)} added to the owner's position; ON={soft or loose piece:(piece it belongs to,turn[,(x,y) in that piece's own axes])}."""
import json,sys,os;sys.path.insert(0,"C:/Users/you/Documents/ChatGPT/Highrise/Source/Tools/python-libs")
import numpy as np
from PIL import Image,ImageDraw,ImageFont
U=sys.argv[1];CF=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/%s.json'%U));os.chdir('C:/Users/you/Documents/ChatGPT/Highrise/'+CF['folder']);K_=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/'+U+'/checks/';AR=CF['area'];HALL=CF.get('hall',0)
J=json.load(open(K_+'shapes.json'));f=open(K_+'shapes.bin','rb');S={}
for k,(v,t_) in J['index'].items():V=np.fromfile(f,'<f4',v*3).reshape(-1,3);S[k]=V[np.fromfile(f,'<i4',t_).reshape(-1,3)]
OX,OY=AR[0]-1500,AR[2]-1500
C=1.5
def pts(T):                                                 # points on the surface, no more than a cell apart
    e=np.max([np.linalg.norm(T[:,i]-T[:,(i+1)%3],axis=1) for i in range(3)],0);n=np.ceil(e/C).astype(int).clip(1);o=[]
    b=np.unique(np.ceil(np.log2(n)).astype(int))
    for q in b:
        m=T[np.ceil(np.log2(n)).astype(int)==q];k=2**int(q)
        i,j=np.meshgrid(np.arange(k+1),np.arange(k+1));w=i+j<=k;a,c=i[w]/k,j[w]/k
        for s in range(0,len(m),max(1,4000000//len(a))):
            g=m[s:s+max(1,4000000//len(a))];o.append(cell((g[:,None,0]*(1-a-c)[None,:,None]+g[:,None,1]*a[None,:,None]+g[:,None,2]*c[None,:,None]).reshape(-1,3)))
    return np.unique(np.concatenate(o))
def cell(P):q=np.floor((P-[OX,OY,0])/C).astype(np.int64);return np.unique(q[:,0]<<40|q[:,1]<<20|q[:,2])
def un(c):return np.stack([c>>40,c>>20&0xfffff,c&0xfffff],1)*C+[OX,OY,0]
def at(T,p):a=np.radians(p[3]);R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]);return T@R+np.array(p[:3])
def table():
    t=open('stages.py',encoding='utf-8').read();g={};[exec(l,g) for l in t.splitlines() if l.startswith(('FIT=','ON='))];return g.get('FIT',{}),g.get('ON',{})
FIT,ON=table()
def place(k,new=True):
    p=list(J['pos'][k])
    if new and k in FIT:x,y,r=FIT[k];p[0]+=x;p[1]+=y;p[3]=p[3] if r is None else r
    return p
Z=CF['z'];fix={}
def on(k):
    b,r,*o=ON[k];p=place(b);a=np.radians(p[3]);x,y=o[0] if o else (0,0);return [p[0]+x*np.cos(a)-y*np.sin(a),p[1]+x*np.sin(a)+y*np.cos(a),p[2],p[3]+r]
for k,T in S.items():
    if k.startswith('fix:'):w=T[T[:,:,2].max(1)>Z+.8];w=w[(w[:,:,0].max(1)>AR[0]-60)&(w[:,:,0].min(1)<AR[1]+20)];fix[k[4:]]=pts(w) if len(w) else np.zeros(0,np.int64)
for n,(x,y,yaw,op) in J['doors'].items():                    # the leaf's whole swing counts as taken; doors stand closed in the editor
    k=[q for q in S if q.startswith('fix:%s:'%n)]
    if not k:continue
    T=np.concatenate([S[q] for q in k])-[x,y,0];d=(op-yaw+180)%360-180;fix['swing of '+n]=np.unique(np.concatenate([pts(at(T,[x,y,0,g])) for g in np.linspace(0,d,31)]));[fix.pop(q[4:],None) for q in k]
def clash(a,b):q=un(np.intersect1d(a,b,assume_unique=True));return (len(q),q.min(0).round().tolist(),q.max(0).round().tolist()) if len(q)>3 else None
if __name__=='__main__':
    for new in(False,True):
        P={k:pts(at(S[('new:' if new else 'old:')+k],place(k,new))) for k in J['pos']}
        if new:
            for k in ON:P[k]=pts(at(S['new:'+k],on(k)))
        print('===','UPDATED' if new else 'BEFORE')
        L=sorted(P)
        for i,k in enumerate(L):
            for j in L[i+1:]:
                c=clash(P[k],P[j])
                if c:print(k,'x',j,c)
            for n,g in fix.items():
                c=clash(P[k],g)
                if c:print('   ',k,'x',n,c)
        if new:N=P
        else:B=P
    if len(sys.argv)>2:
        sc=1.3;x0,y0,x1,y1=AR[0]-(480 if AR[0]<500 else 40),AR[2]-40,AR[1]+(480 if AR[0]>=500 else 40),AR[3]+40;W=Image.new('RGB',(int((x1-x0)*sc),int((y1-y0)*sc)*2),'white');d=ImageDraw.Draw(W);ft=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',13)
        for h,P in enumerate((B,N)):
            Y=h*int((y1-y0)*sc);A=np.asarray(W).copy()
            def dot(c,col,lo=Z+5,hi=Z+219):q=un(c);q=q[(q[:,2]>lo)&(q[:,2]<hi)];X=((q[:,0]-x0)*sc).astype(int);Z=((q[:,1]-y0)*sc).astype(int);w=(X>=0)&(X<A.shape[1]-1)&(Z>=0)&(Z<int((y1-y0)*sc)-1);[A.__setitem__((Z[w]+Y+a,X[w]+b),col) for a in(0,1) for b in(0,1)]
            for n,g in fix.items():dot(g,(120,120,120) if 'Shell' in n else (190,190,200))
            for i,(k,g) in enumerate(sorted(P.items())):dot(g,[(200,90,60),(60,120,200),(70,160,90),(170,90,180),(210,160,40),(40,160,170)][i%6],Z)
            W=Image.fromarray(A);d=ImageDraw.Draw(W);d.text((6,Y+4),'UPDATED' if h else 'BEFORE',fill='red',font=ft)
            for k,g in P.items():q=un(g).mean(0);d.text(((q[0]-x0)*sc-18,(q[1]-y0)*sc+Y-8),k,fill='black',font=ft,stroke_width=2,stroke_fill='white')
        W.save(sys.argv[2],quality=90)
