import numpy as np
from scipy.spatial.transform import Rotation as Ro
c=np.load('dcam.npy');W,H=5712,4284;R=Ro.from_rotvec(c[:3]).as_matrix()
def ray(p):x,y=430+p[0]/.95,2600+p[1]/.95;d=R.T@np.array([(x-W/2)/c[6],(y-H/2)/c[6],1]);return d
def at(p,z):d=ray(p);return (c[3:6]+d*(z-c[5])/d[2])
A=at((106,1400),0);C=at((1075,1358),0);D=at((724,1148),0);print('A',A.round(1),'C',C.round(1),'D',D.round(1),'front width',np.linalg.norm(C-D).round(2))
# front leg C top
u=(C-D)/np.linalg.norm(C-D);b=np.array([-u[1],u[0],0]);b=b if (A-D)@b>0 else -b      # u: to the near side, b: to the back
O=(C+D)/2;loc=lambda P:np.round([(P-O)@u,(P-O)@b,P[2]],2)
print('A local',loc(A))
for n,p,zs in(('B line kink',(505,948),(15.5,16.5,17.5)),('B 1100',(503,1100),(8,10,12,14)),('B 1580',(488,1580),(0,1,2,4)),('B post at rail',(461,708),(22,23,24,25)),('A kink',(214,860),(15.5,16.5,17.5)),('A post at rail',(212,700),(20,22,24)),('C top',(1022,748),(17,18,19)),('Rail near tip',(634,612),(25.5,26.2,27)),('Rail far tip',(256,455),(25.5,26.2,27)),('rail bottom 350',(350,724),(23,24,25)),('rail left sil',(92,480),(27,28)),('rail top 350',(350,560),(27,28)),('rail top 160',(160,547),(27,28)),('rail top 250',(250,558),(27,28)),('rail top 500',(500,542),(27,28)),('rail in far top',(205,382),(27,28)),('rail far 130 420',(130,420),(27,28)),('seat far front corner',(700,597),(18,19)),('seat back-left',(262,800),(17,18,19)),('seat near belly',(700,890),(14.5,15.5,16.5)),('rail bot 260',(260,719),(23,24,25)),('rail bot 180',(180,695),(23,24,25)),('rail bot 500',(500,708),(23,24,25))):
    print(n,[tuple(loc(at(p,z))) for z in zs])
