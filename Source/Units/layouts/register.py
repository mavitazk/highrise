"""Puts homes made by recipes.py on the lists: the model in homes/homes.json, the light of its rooms in Apartment/Content/Data/light.json, and the short list for the apartment (make_list.py). Can be run again after a change.
python Source/Units/layouts/register.py 115 4709 4105 ...      115 = the number of the draft they first stand in; keep = only the light of homes that are already in"""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__));HOMES=H+'/../homes/homes.json';LIGHT=H+'/../../../Apartment/Content/Data/light.json';since=sys.argv[1];J=lambda v:json.dumps(v,ensure_ascii=False)
h=open(HOMES,encoding='utf8').read();l=open(LIGHT,encoding='utf8').read()
if '"fourth"' not in h:h=h.replace('"base": 59, "corridor": null}}','"base": 59, "corridor": null}, "fourth": {"z": 9076, "base": 68, "corridor": null}}');assert '"fourth"' in h
for n,z,b,q in(('fifth',12091,77,'fourth'),('sixth',15106,86,'fifth'),('seventh',18121,95,'sixth'),('eighth',21136,104,'seventh')):      # 53 to 55 on the fifth; the sixth takes what does not fit beside them (5305) or beside 5603 (5703, 5707); the seventh has the corners of 53 to 55, the eighth those of 56 and 57
    if '"%s": {"z"'%n not in h:h,k=re.subn(r'("%s": \{"z": \d+, "base": \d+, "corridor": null\})'%q,r'\1, "%s": {"z": %d, "base": %d, "corridor": null}'%(n,z,b),h);assert k==1,n
def block(t,head,key,text):                                  # adds or replaces "key": ... just under the line `head`
    a=t.index(head)+len(head);m=re.compile(r'\n    "%s": '%key).search(t,a)
    end=t.index('\n  }',a)
    if m and m.start()<end:
        i=m.start()+1;j=t.index('\n    }' if t[m.end()]=='{' and t[m.end()+1]=='\n' else '\n',i)+1;j=t.index('\n',j)+1 if t[j:j+5]=='    }' else j;t=t[:i]+t[j:]
    return t[:a]+'\n'+text+t[a:] if t[a]!='\n' else t[:a+1]+text+'\n'+t[a+1:]
for n in sys.argv[2:]:
    D=json.load(open(f'{H}/{n}.json',encoding='utf8'));m=dict(level=D['at']['level'],plans=[D['name']],area=D['area'],names=['Home '+n],tag='B_'+n,built=D['at']['level'],border=D['border'],button='U02',spot=D['spot'],windows='all',**({'except':D['except']} if 'except' in D else {}));line='  "%s": %s,\n'%(n,J(m))
    h=re.sub(r'  "%s": \{"level".*\n'%n,'',h);h=h.replace(' "models": {\n',' "models": {\n'+line,1)
    k=sorted(q['side'] for q in D['glass']['sides'])
    rooms=',\n'.join('        '+J(r) for r in D['light']);l=block(l,'\n  "UNITS": {',n,'    "%s": {\n      "since": %d,\n      "rooms": [\n%s\n      ]\n    },'%(n,int(re.search(r'\n    "%s": \{\n      "since": (\d+)'%n,l).group(1)) if since=='keep' else int(since),rooms))
    l=block(l,'\n  "CLEAN": {',n,'    "%s": %s,'%(n,J(D['clean'])))
json.loads(h);json.loads(l);open(HOMES,'w',encoding='utf8',newline='\n').write(h);open(LIGHT,'w',encoding='utf8',newline='\n').write(l);print('registered',sys.argv[2:])
