"""Turns the measured openings (one entry per swing door) into plan.json: where each door hangs, how wide it is, and which models it uses.
The door closes flush with the casing on the side it opens to, and turns around that outer corner, so it never passes through its frame."""
import json,math,sys
S=json.load(open(sys.argv[1]));CT,LIN,GAP=1.8,2.,.3;P={};L={};F={}
S['L04_Door3']=dict(ax='y',a=S['L04_Door3a'][0],c=S['L04_Door3a'][1],face=S['L04_Door3a'][2],outer=941.1,top=243.8,entry=1,**S.pop('L04_Door3x')) if 'L04_Door3a' in S else S.get('L04_Door3')
S={k:v for k,v in S.items() if v and isinstance(v,dict)}
for n,r in sorted(S.items()):
    e=bool(r.get('entry'));yaw,op=r['yaw'],r['open'];h=1 if (op-yaw)%360<180 else -1;t=math.radians(yaw);d=(round(math.cos(t)),round(math.sin(t)));o=(-d[1]*h,d[0]*h);k=0 if r['ax']=='x' else 1;q=1-k
    if e:
        g=1 if r['face']>r['outer'] else -1;assert g==o[q],(n,'entry door opens to the corridor');swing=r['face']+g*CT;far=r['outer']
    else:
        up=o[q]>0;sw=r['sides'][2:] if up else r['sides'][:2];ot=r['sides'][:2] if up else r['sides'][2:];swing=(r['w1'] if up else r['w0'])+o[q]*CT*bool(any(sw));far=(r['w0'] if up else r['w1'])-o[q]*CT*bool(any(ot))
    depth=abs(swing-far);span=r['c']-r['a'];pair=span>120;hinge=(r['a']+LIN+GAP) if d[k]>0 else (r['c']-LIN-GAP);w=(span/2-LIN-GAP-GAP/2) if pair else span-2*LIN-2*GAP;w=min((71.5,72.0,81.5,86.1,86.8,88.9),key=lambda q:abs(q-w));top=round(r['top']-LIN-GAP,1)
    xy=[0,0];xy[k]=hinge;xy[q]=swing;leaf='%s_%d_%s'%('Entry' if e else 'White',round(w*10),'R' if h>0 else 'L');fr='%s_%d_%d_%s%s'%('Entry' if e else 'White',round(w*10),round(depth*10),'R' if h>0 else 'L','_Pair' if pair else '')
    L[leaf]=dict(w=w,top=top,h=h,entry=e);F[fr]=dict(w=w,top=top,h=h,entry=e,depth=round(depth,1),pair=pair);P[n]=dict(x=round(xy[0],2),y=round(xy[1],2),z=r['loc'][2],yaw=yaw,open=op,leaf='SM_B_Leaf2_'+leaf,frame='SM_B_DoorStop_'+fr,old=r['loc'][:2],oldw=r['leafw'],w=w,h=h)
json.dump(dict(doors=P,leaves=L,frames=F),open(__file__.replace('\\','/').rsplit('/',1)[0]+'/plan.json','w'),indent=1);print(len(P),'doors',len(L),'leaves',sorted(L),len(F),'frames');print('moved at most',max(math.dist((p['x'],p['y']),p['old']) for p in P.values()))
