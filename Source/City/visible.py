"""Which buildings fill the view from U02, U03 and L10. Casts sight lines from each unit's windows at the city model and names the hits from the saved map data. Reads C:/Claude/Blender only, writes nothing.
blender -b --factory-startup -P visible.py -- U02 (corner) | U02-side (long window wall) | U03 | L10-41 | L10-52   (share = part of all visible building area; yaw = Unreal yaw)"""
import bpy,numpy as np,math,json,glob,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='C:/Claude/Blender/unreal_export/City_Buildings_v4.fbx');o=bpy.context.selected_objects[0];o.data.transform(o.matrix_world);m=o.data
v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
_,w=np.unique((v*50).round().astype(np.int64),axis=0,return_inverse=True);w=w.ravel()
e=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',e);e=w[e.reshape(-1,2)];l=np.arange(w.max()+1)
while True:
    q=l.copy();mn=np.minimum(l[e[:,0]],l[e[:,1]]);np.minimum.at(q,e[:,0],mn);np.minimum.at(q,e[:,1],mn);q=q[q]
    if (q==l).all():break
    l=q
l=np.unique(l[w],return_inverse=True)[1].ravel();n=l.max()+1
lo=np.full((n,3),1e9);hi=-lo
for a in range(3):np.minimum.at(lo[:,a],l,v[:,a]);np.maximum.at(hi[:,a],l,v[:,a])
print('OUT bounds',v.min(0),v.max(0),'parts',n)
# OSM names -> same frame
A=json.load(open('C:/Claude/Blender/city_osm/calib.json'));M=np.array(A['A']);rot=1.01927;W={}
for f in glob.glob('C:/Claude/Blender/city_osm/tile_*.json')+glob.glob('C:/Claude/Blender/city_osm/sub_*.json'):
    for x in json.load(open(f,encoding='utf-8')).get('elements',[]):
        if x['type']=='way' and x.get('geometry'):W[x['id']]=x
B=[]
for x in W.values():
    g=np.array([[(p['lon']-A['LON0'])*A['KX'],(p['lat']-A['LAT0'])*A['KY'],1] for p in x['geometry']]);p=g@M.T
    if np.hypot(*p.mean(0))>2500:continue
    q=np.stack([math.cos(rot)*p[:,0]-math.sin(rot)*p[:,1]+19.28,math.sin(rot)*p[:,0]+math.cos(rot)*p[:,1]+19.2],1);B.append((q,x))
def ins(c,P):
    r=False
    for (x0,y0),(x1,y1) in zip(P,np.roll(P,-1,0)):
        if (y0>c[1])!=(y1>c[1]) and c[0]<(x1-x0)*(c[1]-y0)/((y1-y0) or 1e-9)+x0:r=not r
    return r
def bld(c):
    best=None
    for q,x in B:
        if (q.min(0)<=c).all() and (q.max(0)>=c).all() and ins(c,q):
            a=np.ptp(q[:,0])*np.ptp(q[:,1]);t=x['tags'];s=(0 if 'name' in t else 1,-a)
            if best is None or s<best[0]:best=(s,x)
    return best[1] if best else None
polys=[tuple(p.vertices) for p in m.polygons];bv=BVHTree.FromPolygons([tuple(p) for p in v],polys);fl=np.array([l[p[0]] for p in polys])
SEA=-259.76
def cast(eye,y0,y1):
    H={};step=.4;N=0
    for yaw in np.arange(y0,y1,step):
        for pit in np.arange(-50,25,step):
            N+=1;a=math.radians(-yaw);b=math.radians(pit);d=Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))
            o_=Vector(eye);r=None
            for _ in range(6):
                r=bv.ray_cast(o_,d,9000)
                if r[0] is None or (r[0]-Vector(eye)).length>15:break
                o_=r[0]+d*.05
            if r[0] is None:continue
            k=fl[r[2]];h=H.setdefault(k,[0.,1e9,[]]);h[0]+=math.cos(b);h[1]=min(h[1],(r[0]-Vector(eye)).length);h[2].append((yaw,pit))
    return H,N
zu=lambda fl:(3046+160-(5061-(fl-50)*335))/100;zl=lambda fl:(31+160-(5061-(fl-41)*335))/100
ARG=sys.argv[-1]
V={'U02':((.6,2.2,zu(52)),80,240),'U02-side':((4.,.4,zu(52)),20,160),'U03':((.4,13.5,zu(52)),120,240),'L10-41':((37.6,22.5,zl(41)),-60,60),'L10-52':((37.6,22.5,zl(52)),-60,60)}
V={ARG:V[ARG]}
print('OUT eye heights above sea',{k:round(a[0][2]-SEA) for k,a in V.items()})
G={}
for name,(eye,a,b) in V.items():
    H,N=cast(eye,a,b);agg={}
    for k,(s,d,p) in H.items():
        c=(lo[k,:2]+hi[k,:2])/2;x=bld(c);key=x['id'] if x else 'part%d'%k;t=x['tags'] if x else {}
        g=agg.setdefault(key,[0,1e9,[],t,-1e9,1e9,c]);g[0]+=s;g[1]=min(g[1],d);g[2]+=p;g[4]=max(g[4],hi[k,2]);g[5]=min(g[5],lo[k,2])
    T=sum(g[0] for g in agg.values());print('OUT ==',name,'buildings hit',len(agg));run=0
    for i,(key,g) in enumerate(sorted(agg.items(),key=lambda z:-z[1][0])[:32]):
        run+=g[0];p=np.array(g[2]);t=g[3]
        print('OUT %2d %-34s share%5.1f%% sum%4.0f%% dist%5.0f h%4.0f top+%4.0f yaw%4.0f..%4.0f mat=%s col=%s lv=%s xy=%d,%d'%(i+1,str(t.get('name',key))[:34],100*g[0]/T,100*run/T,g[1],g[4]-g[5],g[4]-SEA,p[:,0].min(),p[:,0].max(),t.get('building:material'),t.get('building:colour'),t.get('building:levels'),*g[6]))
