"""Duvet as one heavy, soft sheet laid over the mattress (metres; head at +Y). blender -b --factory-startup -P duvet_sim.py -- name [setting=value ...] -> cache/name.npz with the settled sheet and its flat pattern"""
import sys,os;A=sys.argv[sys.argv.index('--')+1:];U2=os.path.dirname(os.path.abspath(__file__))+'/../../Units/U02';HERE=os.path.dirname(os.path.abspath(__file__));__file__=U2+'/j_models.py';exec(open(__file__,encoding='utf-8').read().split('\nif os.path.basename(_j[')[0])
import numpy as np,time
o=dict(bend=2.,ten=40.,shear=12.,grav=1.,mass=.3,air=1.5,fr=8.,frames=90,W=2.08,L=1.90,HEAD=.42,over=1.0,rip=.035,T=.05,seed=3,selfd=.012,q=6,nx=92,ny=84);o.update({k:float(v) for k,v in(a.split('=') for a in A[1:])});nx,ny=int(o['nx']),int(o['ny']);h=o['T']/2*100
clear()
def box(x0,x1,y0,y1,z0,z1,r):                                # rounded obstacle in centimetres, y as in the model
    m=b.data.meshes.new('b');import bmesh;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);
    for v in bm.verts:v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0));v.co*=.01
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r*.01,segments=5,profile=.5,affect='EDGES');bm.to_mesh(m);c=b.data.objects.new('b',m);b.context.scene.collection.objects.link(c);return collider(c,th=.004,fr=o['fr'])
cols=[box(-73-h,73+h,-104-h,91,10,41.4+h,6+h),box(-85.5,85.5,-109,104,8,19.4+h*.8,1.5),box(-300,300,-300,300,-9,1.2+h,.5)]
v,f=sheet_net(o['W'],o['L'],nx,ny);r=.05;W,L=o['W'],o['L']
for p in v:                                                  # softly rounded corners of the cover
    dx,dy=abs(p.x)-(W/2-r),abs(p.y)-(L/2-r)
    if dx>0 and dy>0:q=math.hypot(dx,dy);m=max(dx,dy)/q;p.x=math.copysign(W/2-r+dx*m,p.x);p.y=math.copysign(L/2-r+dy*m,p.y)
yc=o['HEAD']-L/2;sd=o['seed'];S=[]
for p in v:
    x,y=p.x*(1-.03*o['over']),p.y*(1-.012*o['over'])+yc;d=x*.62+y*.78;n=_n.noise(Vector((x*1.5,y*1.1,sd)));z=.475+h*.01+o['rip']*(math.sin(d*15+n*4.5)*.45+.75*_n.noise(Vector((d*4.2,(x*.78-y*.62)*1.3,sd+5))))+.02;S.append(Vector((x,y,z)))
zt=(41.4+h+.45)*.01
for k,p in enumerate(S):
    if k//(nx+1)>=int(ny*.86) and abs(v[k].x)<.60:S[k]=Vector((v[k].x*(1-.03*o['over']),v[k].y+yc,zt))
rest=[Vector((p.x,p.y+yc,.5)) for p in v];pins={j*(nx+1)+i:1. for j in range(int(ny*.86),ny+1) for i in range(nx+1) if abs(rest[j*(nx+1)+i].x)<.60}
t0=time.time();R=simulate(rest,f,cols,int(o['frames']),start=S,quality=int(o['q']),cq=3,mass=o['mass'],ten=o['ten'],bend=o['bend'],shear=o['shear'],air=o['air'],damp=o.get("damp",14),fr=5.,grav=o['grav'],dist=.004,selfc=bool(o.get("self",0)),selfd=o["selfd"])
P=np.array([tuple(q) for q in R]).reshape(ny+1,nx+1,3);F=np.array([tuple(q)[:2] for q in rest]).reshape(ny+1,nx+1,2);np.savez(HERE+'/cache/'+A[0]+'.npz',P=P,F=F,T=o['T']);print('SIM',A[0],round(time.time()-t0),'s',P.reshape(-1,3).min(0).round(3),P.reshape(-1,3).max(0).round(3))
