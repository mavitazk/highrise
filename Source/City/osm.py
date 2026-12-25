"""Saved OpenStreetMap buildings in city metres. W: list of (polygon Nx2, tags, id)."""
import json,glob,math,numpy as np,os,pickle
C='C:/Claude/Blender/city_osm/';D=os.path.dirname(os.path.abspath(__file__));CACHE=D+'/work/osm.pkl'
A=json.load(open(C+'calib.json'));M=np.array(A['A']);ROT=1.01927
def toxy(lat,lon):
    p=np.stack([(np.asarray(lon)-A['LON0'])*A['KX'],(np.asarray(lat)-A['LAT0'])*A['KY'],np.ones(np.shape(lat))],-1)@M.T
    return np.stack([math.cos(ROT)*p[...,0]-math.sin(ROT)*p[...,1]+19.28,math.sin(ROT)*p[...,0]+math.cos(ROT)*p[...,1]+19.2],-1)
def ways():
    if os.path.exists(CACHE):return pickle.load(open(CACHE,'rb'))
    W={}
    for f in glob.glob(C+'tile_*.json')+glob.glob(C+'sub_*.json'):
        for x in json.load(open(f,encoding='utf-8')).get('elements',[]):
            if x['type']=='way' and x.get('geometry'):g=x['geometry'];W[x['id']]=(toxy([p['lat'] for p in g],[p['lon'] for p in g]),x.get('tags',{}),x['id'])
    W=list(W.values());pickle.dump(W,open(CACHE,'wb'));return W
