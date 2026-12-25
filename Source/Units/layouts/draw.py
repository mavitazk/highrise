"""Draws a plan file with sizes, beside the website's drawing and laid over it. Needs no Unreal: python Source/Units/layouts/draw.py 4704
-> Docs/Sheets/Units/<name>-plan.html. The website's drawing is loaded from its own address when the page is opened, so no copy of it is kept. First checks the file: rooms free of walls, openings inside their wall, doors that open without hitting a wall."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));N=sys.argv[1] if len(sys.argv)>1 else '4704'
D=json.load(open(H+f'/{N}.json',encoding='utf8'));OUT=os.path.normpath(H+f'/../../../Docs/Sheets/Units/{N}-plan.html')
W,O,R,F=D['walls'],D['openings'],D['rooms'],D['fixtures'];LX,LY=D['size'];bad=[]
def hit(a,b,e=.6):return min(a[1],b[1])-max(a[0],b[0])>e and min(a[3],b[3])-max(a[2],b[2])>e
def vert(w):b=W[w]['box'];return b[1]-b[0]<b[3]-b[2]                     # wall runs north to south
def solids():
 for k,w in W.items():
  x0,x1,y0,y1=w['box'];v=vert(k);c=[y0,y1] if v else [x0,x1];cuts=sorted((O[o]['from'],O[o]['to']) for o in w.get('openings',[]));a=c[0]
  for p,q in cuts+[(c[1],None)]:
   if p-a>.4:yield k,([x0,x1,a,p] if v else [a,p,y0,y1])
   a=q
S=list(solids())
def door(o):                                                           # hinge point, free end when shut, free end when open
 q=O[o];b=W[q['wall']]['box'];v=vert(q['wall']);h,f=(q['from'],q['to']) if q['hinge']=='from' else (q['to'],q['from']);L=abs(h-f);s=q['swings'];face={'west':b[0],'east':b[1],'north':b[2],'south':b[3]}[s];g=1 if s in('east','south') else -1
 return ((face,h),(face,f),(face+g*L,h)) if v else ((h,face),(f,face),(h,face+g*L))
# ------------------------------------------------------------------ checks
for r,q in R.items():
 for b in q['boxes']:
  for k,s in S:
   if hit(b,s):bad.append(f'room {r} runs into wall {k}')
for o,q in O.items():
 b=W[q['wall']]['box'];a,c=(b[2],b[3]) if vert(q['wall']) else (b[0],b[1])
 if o not in W[q['wall']].get('openings',[]) or not a<=q['from']<q['to']<=c:bad.append(f'opening {o} is not in its wall')
 if 'hinge' in q:
  p,s,e=door(o);z=[min(p[0],s[0],e[0]),max(p[0],s[0],e[0]),min(p[1],s[1],e[1]),max(p[1],s[1],e[1])]
  for k,t in S:
   if hit(z,t,3):bad.append(f'door {o} may hit wall {k}')
for k,q in F.items():
 for n,s in S:
  if hit(q['box'],s,1.1) and k!='Shaft':bad.append(f'{k} runs into wall {n}')
# ------------------------------------------------------------------ drawing
def box(b,c,x=''):return f'<rect class="{c}" x="{b[0]}" y="{b[2]}" width="{b[1]-b[0]:.1f}" height="{b[3]-b[2]:.1f}" {x}/>'
def line(a,b,c,d,k):return f'<line class="{k}" x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>'
def text(x,y,t,k,rot=0):return f'<text class="{k}" x="{x}" y="{y}"'+(f' transform="rotate(-90 {x} {y})"' if rot else '')+f'>{t}</text>'
def num(v):return f'{v:.0f}'
def chain(P,at,ax,lift=0):                                              # a row of sizes along one side
 o=[];k='dim'
 for a,b in zip(P,P[1:]):
  m=(a+b)/2;small=b-a<30
  if ax=='x':o+=[line(a,at,b,at,k),line(a,at-6,a,at+6,k),line(b,at-6,b,at+6,k),text(m,at-7-(13 if small else 0),num(b-a),'dt')]
  else:o+=[line(at,a,at,b,k),line(at-6,a,at+6,a,k),line(at-6,b,at+6,b,k),text(at-7-(13 if small else 0),m,num(b-a),'dt',1)]
 return ''.join(o)
def arcs():
 o=[]
 for n in O:
  q=O[n]
  if 'hinge' not in q:o.append(box(q['leaf'],'leaf'));continue
  p,s,e=door(n);L=abs(q['from']-q['to']);sw=1 if (s[0]-p[0])*(e[1]-p[1])-(s[1]-p[1])*(e[0]-p[0])>0 else 0
  o.append(line(*p,*e,'leafl')+f'<path class="arc" d="M{s[0]},{s[1]} A{L:.1f},{L:.1f} 0 0 {sw} {e[0]:.1f},{e[1]:.1f}"/>')
 return ''.join(o)
def windows():
 A=D['windows']['A'];o=[line(-8,0,-8,LY,'glass'),line(0,0,0,LY,'glass'),line(D['ledge'],0,D['ledge'],LY,'ledge')]
 for a,b in A['panel']:o.append(box([-14,0,a,b],'panel'))
 for a,b in A['post']:o.append(box([-14,0,a,b],'post'))
 for a,b in A['opening']:o.append(box([-26,-8,a,b],'vent'))
 return ''.join(o)
def fixtures():
 o=[]
 for k,q in F.items():
  b=q['box'];g=' g' if 'guess' in q else '';o.append(box(b,'fix'+g))
  if 'sinks_x' in q:o+=[box([x-22,x+22,9,40],'fix') for x in q['sinks_x']]
  if 'sink_y' in q:o.append(box([b[0]+11,b[0]+48,q['sink_y']-28,q['sink_y']+28],'fix'))
  if k=='Shaft':o+=[line(b[0],b[2],b[1],b[3],'thin'),line(b[1],b[2],b[0],b[3],'thin')]
  if k=='Range':o+=[f'<circle class="fix" cx="{b[0]+x}" cy="{b[2]+y}" r="10"/>' for x in(20,56) for y in(17,45)]
  if 'microwave' in q:o.append(box(q['microwave'],'fix dash'))
 for r in D['rods']:a=r['line'];o.append(line(a[0],a[2],a[1],a[3],'rod'))
 return ''.join(o)
V='-85 -100 1085 885';C=D['drawing_px'];CM=C['cm_per_px'];sc=CM/.298;pic=f'<image href="{D["drawing"]}" width="925" height="626" transform="translate({-157.663*sc-C["x0"]*CM:.3f} {-84*sc-C["y0"]*CM:.3f}) scale({sc:.5f})"/>'
walls=lambda c:''.join(box(s,c) for _,s in S)
LAB=[('Bedroom',195,175),('Living and kitchen',200,520),('Entry hall',800,382),('Closet',527,105),('Bath',745,120),('Laundry',770,600)]
def size(r):b=R[r]['boxes'][0];return b[1]-b[0],b[3]-b[2]
lab=''.join(text(x,y,n,'rn')+text(x,y+20,'%.0f x %.0f'%size(n),'rs') for n,x,y in LAB)+text(490,284,'Niche ?','rs')+text(856,232,'Shower','rs')
mine=windows()+box(D['column'],'col')+fixtures()+walls('wall')+arcs()+lab
XT=[0,399,414,641.5,655.5,930];XB=[0,385,478,522.5,599,691,713,930];YL=[0,324.5,339.5,701.5];YR=[0,285,300,352,443.4,474,701.5]
dims=chain(XT,-48,'x')+chain([0,930],-78,'x')+chain(XB,764,'x')+chain(YL,-42,'y')+chain(YR,976,'y')
def ft(v):i=round(v/2.54);return f"{i//12}'{i%12}&quot;"
def m2(r):return sum((b[1]-b[0])*(b[3]-b[2]) for b in R[r]['boxes'])/1e4
row=''.join(f'<tr><td>{n}</td><td>{size(n)[0]:.0f} x {size(n)[1]:.0f}</td><td>{ft(size(n)[0])} x {ft(size(n)[1])}</td><td>{m2(n):.1f}</td><td>{q["ceiling"]}</td></tr>' for n,q in R.items())
css='''body{margin:0;padding:20px;background:#fff;color:#1c1f23;font:15px/1.45 "Segoe UI",Arial,sans-serif}h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:0 0 6px}p{margin:0 0 14px;max-width:900px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(700px,1fr));gap:20px}svg{width:100%;height:auto;display:block;border:1px solid #d5d9de}td,th{text-align:left;padding:4px 14px 4px 0;border-bottom:1px solid #e3e6ea}table{border-collapse:collapse;margin-bottom:14px}ul{margin:0;padding-left:18px}li{margin-bottom:5px}
.wall{fill:#23272c}.over{fill:#e0301e;fill-opacity:.5}.overl{fill:none;stroke:#e0301e;stroke-width:2}.fix{fill:#fff;stroke:#7b858f;stroke-width:1.2}.dash{stroke-dasharray:5 4;fill:none}.thin{stroke:#7b858f;stroke-width:1}.rod{stroke:#7b858f;stroke-width:1.2;stroke-dasharray:14 7}.col{fill:#9aa3ab}.glass{stroke:#2c7fb8;stroke-width:1.6}.ledge{stroke:#7b858f;stroke-width:1}
.panel{fill:#5d6670}.post{fill:#8d969e}.vent{fill:#cfe6f5;stroke:#2c7fb8}.leaf{fill:#fff;stroke:#23272c;stroke-width:1.4}.leafl{stroke:#23272c;stroke-width:3}.arc{fill:none;stroke:#8d969e;stroke-width:1.2}.dim{stroke:#1f5fa8;stroke-width:1}
.dt{font:13px "Segoe UI",Arial;fill:#1f5fa8;text-anchor:middle}.rn{font:600 17px "Segoe UI",Arial;text-anchor:middle;fill:#1c1f23}.rs{font:14px "Segoe UI",Arial;text-anchor:middle;fill:#4a525a}'''
fl=D['windows']['floors'];page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{D["name"]}, plan</title><style>{css}</style>
<h1>{D["name"]}: plan with sizes</h1><p>Sizes in cm, between finished walls. Traced from the website's drawing, not measured in the building. North is up, the windows are on the left.</p>
<div class="g"><div><h2>Website's drawing</h2><svg viewBox="{V}">{pic}</svg></div><div><h2>Our plan</h2><svg viewBox="{V}">{mine}{dims}</svg></div>
<div><h2>Our walls and fixtures in red over the website's drawing</h2><svg viewBox="{V}">{pic}{walls("over")}{"".join(box(q["box"],"overl") for q in F.values())}</svg></div>
<div><h2>Rooms</h2><table><tr><th>Room</th><th>Size, cm</th><th>Feet</th><th>m2</th><th>Ceiling</th></tr>{row}</table>
<p>For a room with a corner cut out, the size is that of its largest part.</p><h2>Not in the drawing, so a guess</h2><ul><li>All ceiling heights. They are those of our other homes.</li><li>What the niche facing the kitchen is: an open recess, about 150 wide and 30 deep.</li><li>The shaft beside the closet gets a flush panel. The drawing has a small door there, which you had removed in unit 10.</li><li>Closet insides, switches, outlets and grilles.</li></ul>
<h2 style="margin-top:14px">Windows</h2><p>Drawn as on floors {fl["A"][0]} and {fl["A"][1]}. The solid panels (dark) stand elsewhere on the other floors. The opening windows are light blue.</p><p>The bottom wall is thicker than on the website, which draws only its edge. 31 cm is what is left between this home and 4703.</p></div></div></html>'''
if bad:print('NOT RIGHT:',*sorted(set(bad)),sep='\n  ')
else:open(OUT,'w',encoding='utf8',newline='\n').write(page);print('ok',OUT,'| rooms together %.1f m2'%sum(m2(r) for r in R if r!='Niche'))
sys.exit(1 if bad else 0)
