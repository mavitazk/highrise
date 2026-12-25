"""v27: the U02 nightstand without its floor vase, and the vase with its branches as its own piece, pivot at the middle of its foot. blender -b --factory-startup -P vase.py -> fbx/"""
exec(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/L10/sinks.py',encoding='utf-8').read().split("ONLY=")[0])
g=load('U02/k_models.py');keep=g['run'];got=[]
g['run']=lambda src,name:got.append(src);g['nightstand3']();t=got[0]
a=t.index("    vx,vy=35,-9;");e=t.index("    s.finish()",a);V=t[a:e]
for x,y in(("vx,vy=35,-9;","vx,vy=0,0;"),("B_=(-60,vx+17,-30,40)","B_=(-95,vx+17,-21,49)")):assert V.count(x)==1,x;V=V.replace(x,y)     # same shape, moved to the pivot
assert t.count("'SM_B_Nightstand3'")==1
keep(t[:a].replace("'SM_B_Nightstand3'","'SM_B_Nightstand4'")+t[e:],'ns')
keep("def vs():\n    s=C_('SM_B_FloorVase')\n"+V+"    s.finish()\n",'vs')
