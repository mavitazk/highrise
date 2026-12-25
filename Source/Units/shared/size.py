"""python size.py L04 ENT-01 BR1-06 : room range of furniture pieces with U02's models at the unit's present places (no FIT), cm."""
import json,sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../../Tools/python-libs')
import numpy as np
D=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/'+sys.argv[1]+'/checks/shapes';J=json.load(open(D+'.json'));f=open(D+'.bin','rb');S={}
for k,(v,t) in J['index'].items():S[k]=np.fromfile(f,'<f4',v*3).reshape(-1,3);f.seek(t*4,1)
for k in sys.argv[2:] or J['pos']:
    p=J['pos'][k];a=np.radians(p[3]);R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]])
    for w in('old','new'):q=S[w+':'+k]@R+np.array(p[:3]);print(k,w,'at',np.round(p,1).tolist(),'x',q[:,0].min().round(1),q[:,0].max().round(1),'y',q[:,1].min().round(1),q[:,1].max().round(1),'top',(q[:,2].max()-p[2]).round(1))
