"""read.py file.csv [more] : median ms per frame, then the graphics card's most expensive steps, second half of the recording."""
import csv,sys,statistics as s
csv.field_size_limit(10**9)
for f in sys.argv[1:]:
    r=list(csv.reader(open(f,encoding='utf-8',errors='ignore')));h=r[0];d=[x for x in r[1:] if len(x)>=len(h)-3 and x[0]!=h[0]];d=d[len(d)//2:];M={}
    for i,c in enumerate(h):
        v=[]
        for x in d:
            try:v.append(float(x[i]))
            except:pass
        if len(v)>len(d)//2:M[c]=s.median(v)
    print(f.replace('\\','/').split('/')[-1],len(d),{k:round(M[k],2) for k in('FrameTime','GameThreadTime','RenderThreadTime','GPUTime') if k in M})
    print('  '+', '.join('%s %.2f'%(k.replace('GPU/',''),v) for k,v in sorted(((k,v) for k,v in M.items() if k.startswith('GPU/')),key=lambda q:-q[1])[:26] if v>.05))
