"""Makes the short list of homes that Play and the app read, Apartment/Content/Data/homes.json, from homes.json beside this file. Needs no Unreal: python Source/Units/homes/make_list.py
Run it after every change in homes.json, then check_homes.py. The apartment needs a new Play to see it, the app a new build."""
import json,os
H=os.path.dirname(os.path.abspath(__file__));OUT=os.path.normpath(H+'/../../../Apartment/Content/Data/homes.json')
ORDER=['L04','U06','U05','L09','L12','L06','L13','L01','L10','U03','U02','4704']      # where two borders overlap by a few centimetres, the first one counts
ABOUT=["The homes you can visit. Made by Source/Units/homes/make_list.py; change homes.json there, not this file.",
"levels: z = floor height, base = the floor at which the city stands at its starting height, floors = the floors its hallway belongs to (for a level without a hallway: its homes). Without a hallway the front doors tagged Entry_ stay shut.",
"units: names = as the control panel calls it; tag = on every piece; built = the level its model was made for; level = where it belongs; border x0, x1, y0, y1 from the starting point of its model, which is read from the apartment; homes = floor and real number; was = the same while it still stands where its model was made. spot = where you arrive (x, y, direction) in a home without a button of its own; button is then one of another home on that level."]
def button(k):      # the unit button of the control panel that goes there; the map uses it too
 f=H+'/../shared/%s.json'%k;b=json.load(open(f,encoding='utf8')).get('button') if os.path.exists(f) else None;return b[0] if b else k
def make(D):
 P,M,L,T,O=D['plans'],D['models'],D['levels'],D['today'],D['old_place'];U=[];ORDER_=ORDER+[k for k in M if k not in ORDER]      # homes from a recipe come last
 assert sorted(ORDER_)==sorted(M) and (set(T)|set(O))-{'about'}<=set(M) and not set(T)&set(O)-{'about'}
 def homes(k,m):
  h={f:P[n]['number'] for n in M[k]['plans'] for f in range(P[n]['floors'][0],P[n]['floors'][1]+1)}
  if 'floors' in m:h={f:h.get(f,next(iter(h.values()))) for f in range(m['floors'][0],m['floors'][1]+1)}
  return dict(level=m['level'],homes={str(f):f"{f}{m.get('number') or n}" for f,n in sorted(h.items())})
 for k in ORDER_:
  m={**M[k],**T.get(k,{})};U.append(dict(key=k,button=m.get('button') or button(k),names=m['names'],tag=m['tag'],built=m['built'],border=m['border'],**homes(k,m)))
  if 'spot' in m:U[-1]['spot']=m['spot']            # a home from a plan file: where you arrive
  if 'except' in m:U[-1]['except']=m['except']      # a corner of the border that belongs to the neighbour
  if k in O:U[-1]['was']=homes(k,{**M[k],**O[k]})
 V=[dict(name=k,z=v['z'],base=v['base'],floors=v['corridor'] or [min(f),max(f)],hallway=bool(v['corridor'])) for k,v in L.items() for f in [[int(x) for u in U if u['level']==k for x in u['homes']] or [int(P[n]['floors'][0]) for m in M.values() if m['level']==k for n in m['plans']]] if f]
 G=[dict(number=p['number'],floors=p['floors'],bedrooms=p['bedrooms'],label=p['label'],outline=p['outline']) for p in P.values()]      # the map in the control panel: every home of the building, built or not
 return dict(about=ABOUT,levels=sorted(V,key=lambda v:v['z']),units=U,map=G)      # any number of levels, from low to high
def text(R):
 j=lambda v:json.dumps(v,ensure_ascii=False);return '{\n'+',\n'.join(' "%s": [\n  '%k+',\n  '.join(map(j,v))+'\n ]' for k,v in R.items())+'\n}\n'
if __name__=='__main__':
 R=make(json.load(open(H+'/homes.json',encoding='utf8')));open(OUT,'w',encoding='utf8',newline='\n').write(text(R));print(sum(len(u['homes']) for u in R['units']),'homes in',OUT)
 for u in R['units']:print(' ',u['key'],u['level'],', '.join(u['homes'].values()))
