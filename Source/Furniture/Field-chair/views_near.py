"""Which saved camera views show each unit's Field chair."""
import json,os,math
C={'U02':(490,-94),'L13':(2400,475),'L04':(80,-2250),'L06':(689,-3761),'L09':(3761,-3757),'L12':(3540,-86),'L01':(1499,-81),'L10':(3490,-2166),'U05':(110,-3536),'U06':(1470,-4366),'U03':(257,-1135)}
for un,(cx,cy) in C.items():
    p='Units/%s.json'%un;c=json.load(open(p)) if os.path.exists(p) else {}
    v=c.get('views') or '../../Units/U02/study-views.json';V=json.load(open(v));r=[]
    for n,q in V.items():
        if not isinstance(q,list) or len(q)<7:continue
        x,y,z,yaw,pitch,roll,fov=q[:7];d=math.hypot(cx-x,cy-y);a=(math.degrees(math.atan2(cy-y,cx-x))-yaw+180)%360-180
        if abs(a)<fov*.4 and d<650:r.append((round(d),n,round(a)))
    print(un,v,'z',c.get('z'),c.get('button'),len(V),sorted(r)[:7])
