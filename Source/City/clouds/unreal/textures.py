"""data/*.bin -> files Unreal can import: work/T_Ext_CloudField.exr, T_Ext_CloudTowers.exr (16-bit float), T_Ext_CloudNoise.tga (128 slices, 16 x 8)."""
import numpy as np,struct,os
os.chdir(os.path.dirname(os.path.abspath(__file__)));D='../data/';O='../../work/clouds/';os.makedirs(O,exist_ok=True)
def exr(path,a):                     # plain half-float scanlines, no compression
    h,w,_=a.shape;at=lambda n,t,b:n.encode()+b'\0'+t.encode()+b'\0'+struct.pack('<i',len(b))+b
    ch=b''.join(c.encode()+b'\0'+struct.pack('<iIii',1,0,1,1) for c in 'ABGR')+b'\0';box=struct.pack('<4i',0,0,w-1,h-1)
    head=struct.pack('<ii',20000630,2)+at('channels','chlist',ch)+at('compression','compression',b'\0')+at('dataWindow','box2i',box)+at('displayWindow','box2i',box)+at('lineOrder','lineOrder',b'\0')+at('pixelAspectRatio','float',struct.pack('<f',1))+at('screenWindowCenter','v2f',struct.pack('<ff',0,0))+at('screenWindowWidth','float',struct.pack('<f',1))+b'\0'
    n=w*8;first=len(head)+8*h;rows=a[:,:,[3,2,1,0]].transpose(0,2,1).astype('<f2')
    with open(path,'wb') as f:
        f.write(head);f.write(struct.pack('<%dQ'%h,*(first+i*(n+8) for i in range(h))))
        for y in range(h):f.write(struct.pack('<ii',y,n));f.write(rows[y].tobytes())
F=np.fromfile(D+'field.bin','f2').reshape(2048,2048,4);exr(O+'T_Ext_CloudField.exr',F)
t=np.fromfile(D+'towers.bin','f2').reshape(1024,1024,2);T=np.zeros((1024,1024,4),'f2');T[:,:,:2]=t;T[:,:,3]=1;exr(O+'T_Ext_CloudTowers.exr',T)
N=np.fromfile(D+'noise.bin','u1').reshape(128,128,128,4);S=N.reshape(8,16,128,128,4).transpose(0,2,1,3,4).reshape(1024,2048,4)
with open(O+'T_Ext_CloudNoise.tga','wb') as f:f.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,2048,1024,32,0x28));f.write(S[:,:,[2,1,0,3]].tobytes())
print(F[0,0],F[5,900],t.min(),t.max(),N[0,0,0],N[3,5,7])
