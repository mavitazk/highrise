"""Checks windows.json against the rules and against the windows of all eleven built units, and draws the sheet. Needs no Unreal: python Source/Units/homes/check_windows.py
-> Docs/Sheets/Units/windows-per-floor.html. Other scripts can use wall(side, floor): every piece on one side of one floor, in cm from the left corner seen from outside."""
import ast,glob,json,math,os,re
H=os.path.dirname(os.path.abspath(__file__));U=os.path.normpath(H+'/..')
J=json.load(open(H+'/windows.json',encoding='utf8'));HOMES=json.load(open(H+'/homes.json',encoding='utf8'));PAN=HOMES['panels'];S=J['strip'];WIDE=3845.
PAT={f:p for p in 'ABC' for f in PAN[p]['floors']};FLOORS=[f for f in range(41,58)]
def panels(p):return [i for i in range(1,19) if i%3!=PAN[p]['without']]
def names(side,f):q=J['sides'][side];return q['floors'].get(str(f),q['open'][PAT[f]]).split()
def post(side,p,i):return J['sides'][side]['posts'].get(p,{}).get(str(i),.5)
def slot(side,p,n):
    k,i=n[0],int(n[1:]);a,b=J['slots'][k];o=i+(post(side,p,i) if k in 'lr' else 0);return (o+a)*S,(o+b)*S
def wall(side,f):
    p=PAT[f];P=panels(p)
    return dict(pattern=p,panel=[((i+J['panel'][0])*S,(i+J['panel'][1])*S) for i in P],post=[(i+post(side,p,i))*S for i in range(20) if i not in P],open=[(n,)+slot(side,p,n) for n in names(side,f)])
# ------------------------------------------------------------------ the windows as built, straight from the model scripts
MOVED={'L10':(0,937.6),'U03':(55.3,-329)};WALLS={}                # WALLS: every window stretch of a unit as (side, place of its left end, length, its windows, x, y, turn)
# U02 has its windows in its shell model (SM_U02_Shell_v8): read from there on 2026-12-24. x, y, turn, windows, length, as window() in U03/kit.py takes them
U02=[(-1.41,0,-90,dict(jamb=[(0,3.9),(224.3,231.8),(286.8,294.5),(414.5,421.9),(477.2,484.6),(587.8,595)],panel=[(231.8,286.8),(421.9,477.2)],mull=[(75.1,82),(164.8,171.7),(536.5,543.5)],sash=[(172.4,223.6),(485.3,535.8)],pane=[(3.9,75.1),(82,164.8),(294.5,414.5),(543.5,587.8)]),595.),
 (-1.41,-613.1,-90,dict(jamb=[(0,6.9),(143.9,150.9),(210.9,217.9),(324.9,331.9)],panel=[(150.9,210.9),(331.9,353.7)],pane=[(6.9,143.9),(217.9,324.9)]),353.7),
 (376,0,180,dict(jamb=[(0,3.3),(369,376)],mull=[(120.3,127.3),(179.7,186.7),(297,304)],sash=[(128,179)],pane=[(3.3,120.3),(186.7,297),(304,369)]),376.),
 (789.6,0,180,dict(jamb=[(0,1.6),(136.6,143.6),(199.1,205.6),(313.6,320.2)],panel=[(143.6,199.1),(320.2,354.2)],mull=[(255,262)],sash=[(262.7,312.9)],pane=[(1.6,136.6),(205.6,255)]),354.2),
 (1157.6,0,180,dict(jamb=[(26.6,33.6),(144.1,151.6),(203.6,211.1),(348.6,353.5)],panel=[(0,26.6),(151.6,203.6)],mull=[(84.1,91.1),(262.6,269.6)],sash=[(34.3,83.4),(211.8,261.9)],pane=[(91.1,144.1),(269.6,348.6)]),353.5)]
def built():
    out={};WALLS.clear()
    for u in 'L01 L04 L06 L09 L10 L12 L13 U02 U03 U05 U06'.split():
        P=list(U02) if u=='U02' else []
        if not P:
            f=glob.glob(f'{U}/{u}/*_models.py')[0];src=open(f,encoding='utf8').read();t=ast.parse(src);g={'math':math}
            for n in t.body:
                if isinstance(n,ast.Assign):
                    try:exec(compile(ast.Module([n],[]),f,'exec'),g)
                    except Exception:pass
            class Rec:
                def put(s,x,y,r,fn,W,L):P.append((x,y,r,W,L))
                def __getattr__(s,k):return lambda *a,**q:None
            g.update(new=lambda *a:Rec(),window=None,s=Rec())
            for n in ast.walk(t):
                if isinstance(n,ast.FunctionDef) and ',window,' in ast.get_source_segment(src,n):
                    for b in n.body:
                        if ',window,' in ast.get_source_segment(src,b):exec(compile(ast.Module([b],[]),f,'exec'),g)
        dx,dy=MOVED.get(u,(0,0));out[u]={}
        for x,y,r,W,L in P:
            x+=dx;y+=dy;side,at={180:('4th',lambda a:x-a),0:('5th',lambda a:WIDE-x-a),90:('university',lambda a:-y-a),-90:('union',lambda a:y-a+3840)}[r]
            WALLS.setdefault(u,[]).append((side,at(0),L,W,x,y,r))
            for k in('panel','sash'):out[u].setdefault(side,{'panel':[],'sash':[]})[k]+=[tuple(sorted((at(a),at(c)))) for a,c in W.get(k,())]
    return out
def compare():
    """Our tower is 185 cm wider than 20 strips. The extra sits somewhere in the middle, so every unit may be shifted along its side as a whole; panels and opening windows must then fit together."""
    bad=0;rows=[]
    for u,sides in sorted(built().items()):
        p=PAN['built'][u];fl=[f for q in HOMES['models'][u]['plans'] for f in range(HOMES['plans'][q]['floors'][0],HOMES['plans'][q]['floors'][1]+1) if PAT.get(f)==p]
        for side,q in sides.items():
            mid=lambda a:sum(a)/2;full=[mid(a) for a in q['panel'] if a[1]-a[0]>40];sash=[mid(a) for a in q['sash']]
            for f in fl:
                w=wall(side,f);P=[mid(a) for a in w['panel']];O=[(mid(a[1:]),a[0]) for a in w['open']];best=None
                for d in range(-230,231):
                    e=[min(abs(m-d-x) for x in P) for m in full]+[min(abs(m-d-x) for x,_ in O) for m in sash]
                    c=(max(e) if e else 0)+abs(d)*.01
                    if best is None or c<best[0]:best=(c,d,max(e) if e else 0)
                _,d,e=best;got=[min(O,key=lambda o:abs(m-d-o[0]))[1] for m in sash];rows.append((u,f,side,len(full),' '.join(sorted(got,key=lambda n:int(n[1:]))) or '-',d,e));bad+=e>16 or len(set(got))<len(got)
    return bad,rows
def rules():
    bad=[]
    for side,q in J['sides'].items():
        for f in FLOORS:
            p=PAT[f];P=panels(p);N=names(side,f);w=wall(side,f)
            for n in N:
                if (n[0] in 'LR')!=(int(n[1:]) in P):bad.append(f'{side} {f}: {n} does not suit pattern {p}')
            if len(set(N))<len(N):bad.append(f'{side} {f}: a window twice')
            for n,a,b in w['open']:
                if a<0 or b>20*S or any(min(b,d)-max(a,c)>2 for c,d in w['panel']):bad.append(f'{side} {f}: {n} runs into a panel or past the corner')
            O=sorted(w['open'],key=lambda o:o[1])
            for x,y in zip(O,O[1:]):
                if y[1]<x[2]-2:bad.append(f'{side} {f}: {x[0]} and {y[0]} overlap')
        for k in q['floors']:
            if q['floors'][k].split()==q['open'][PAT[int(k)]].split():bad.append(f'{side} {k}: listed separately but the same')
    return bad
def sheet():
    T={'4th':('4th Avenue','Union Street','University Street'),'university':('University Street','4th Avenue','5th Avenue'),'5th':('5th Avenue','University Street','Union Street'),'union':('Union Street','5th Avenue','4th Avenue')};o=[]
    for side,q in J['sides'].items():
        t,l,r=T[side];y=0;b=[]
        for f in reversed(FLOORS):
            w=wall(side,f);own=str(f) in q['floors'];un=q.get('unsure',{}).get(str(f),'').split();b.append(f'<text class="f" x="-14" y="{y+19}">{f}</text><text class="p {w["pattern"]}" x="{20*S/4+10}" y="{y+19}">{w["pattern"]}{" *" if own else ""}</text><rect class="g" x="0" y="{y}" width="{20*S/4}" height="26"/>')
            b+=[f'<rect class="s" x="{a/4:.1f}" y="{y}" width="{(c-a)/4:.1f}" height="26"/>' for a,c in w['panel']]+[f'<line x1="{x/4:.1f}" x2="{x/4:.1f}" y1="{y}" y2="{y+26}"/>' for x in w['post']]
            b+=[f'<rect class="o{" u" if n in un else ""}" x="{a/4:.1f}" y="{y+9}" width="{(c-a)/4:.1f}" height="17"><title>{t}, floor {f}: {n}</title></rect>' for n,a,c in w['open']];y+=31
        o.append(f'<section><h2>{t}</h2><p class="c"><span>{l}</span><span>{r}</span></p><svg viewBox="-44 -2 {20*S/4+84} {y}">{"".join(b)}</svg></section>')
    css='body{font:16px/1.5 "Segoe UI",sans-serif;margin:32px auto;max-width:1080px;padding:0 20px;color:#222;background:#faf9f7}h1{font-size:28px;margin:0}h2{font-size:20px;margin:36px 0 0}.c{display:flex;justify-content:space-between;margin:2px 40px 6px;color:#666;font-size:14px}svg{width:100%;display:block}.g{fill:#d3e4f1;stroke:#8aa}.s{fill:#6b6b6b}line{stroke:#47606f;stroke-width:1.6}.o{fill:#fff;stroke:#d9480f;stroke-width:1.8}.u{stroke-dasharray:3 2;fill:#ffe8d9}text{font-size:15px;fill:#333}.f{text-anchor:end}.A{fill:#2457d6}.B{fill:#b85c00}.C{fill:#157a3c}i{display:inline-block;width:14px;height:14px;margin:0 5px -2px 16px;border:1px solid #8aa}'
    d='<!DOCTYPE html><meta charset="utf-8"><title>Windows per floor</title><style>'+css+'</style><h1>Windows per floor</h1><p>Floors 41 to 57, seen from outside, read from the photos on 2026-12-24.</p><p><i style="background:#6b6b6b;margin-left:0"></i>solid panel<i style="background:#fff;border:2px solid #d9480f"></i>opening window<i style="background:#ffe8d9;border:2px dashed #d9480f"></i>not visible on this floor, taken from the other floors &nbsp; <b>*</b> differs from the other floors with the same pattern</p>'+''.join(o)
    open(os.path.normpath(U+'/../../Docs/Sheets/Units/windows-per-floor.html'),'w',encoding='utf8').write(d)
if __name__=='__main__':
    r=rules();print('RULES','fine' if not r else '\n  '.join(['']+r));b,rows=compare()
    for u,f,s,n,g,d,e in rows:print(f'{u} floor {f} {s:10} {n} panels, opening {g:16} shift {d:4} cm, off by {e:4.1f} cm at most',' LOOK' if e>16 else '')
    print('BUILT UNITS','all match' if not b else f'{b} do not match');sheet()
