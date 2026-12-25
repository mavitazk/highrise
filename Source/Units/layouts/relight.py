"""After a change in the light rules of home.py: works out the light of every home from a recipe again and puts it in light.json. Stops if anything but the light would change.
python Source/Units/layouts/relight.py"""
import json,os,sys,subprocess,io,contextlib
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path.insert(0,H);sys.dont_write_bytecode=True;import recipes as r
N=sorted(n[1:] for n in dir(r) if n[0]=='h' and n[1:].isdigit());read=lambda n:open(n+'.json',encoding='utf8').read();LIGHT=('light','clean')
for n in N:
    old=read(n)
    with contextlib.redirect_stdout(io.StringIO()):bad=getattr(r,'h'+n)().write()
    a,b=json.loads(old),json.loads(read(n));q=[k for k in {*a,*b} if k not in LIGHT and a.get(k)!=b.get(k)]
    if q or bad:open(n+'.json','w',encoding='utf8',newline='\n').write(old);print(n,'NOT CHANGED: these would differ too:',q,bad)
subprocess.run([sys.executable,'register.py','keep',*N],check=True)
