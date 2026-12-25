"""v24: the towel hook (towelring in U03/kit.py) in U03, L10 and U02, and L10's full-width bathroom counter. blender -b --factory-startup -P hooks.py [-- name,name] -> fbx/, new names so older maps keep theirs."""
import io
exec(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/L10/sinks.py',encoding='utf-8').read().split("ONLY=")[0])
W=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else ['U03','L10','VAN','DEC']
for key,p,f,n in(('U03','U03/u03_models.py','BathSmall','SM_B_U03_BathSmall2'),('L10','L10/l10_models.py','BathSmall','SM_B_L10_BathSmall2'),('VAN','L10/l10_models.py','BathVanity','SM_B_L10_BathVanity3'),('DF','L10/l10_models.py','DoorFrames','SM_B_L10_DoorFrames2'),('TR','L10/l10_models.py','Trim','SM_B_L10_Trim2')):   # DF and TR: v26, blank wall beside the barn door
    if key in W:g=load(p);g['new']=lambda _,n=n:g['U'](n);g['A_'][f]()
if 'DEC' in W:                                              # U02 hall bath: the towel hangs on the hook instead of a made-up bar; everything else as in SM_B_BathDecor3
    k=load('U03/kit.py');g=load('U02/k_models.py');src=open(R+'Source/Units/U02/g_furn.py',encoding='utf-8').read();a=src.index("    towel(s,1011.9,-581,24,136,40)");e=src.index("    # main bathroom: two towels");real=open
    new=src[:a]+"    towel(s,1008.6,-581.4,15,136,40);hookU02(s)\n"+src[e:]
    def hookU02(s):s.__class__=type('X',(s.__class__,),{'put':k['U'].put});s.put(1012.4,-581,90,k['towelring'],0,135.,-1)
    g['hookU02']=hookU02;g['open']=lambda p,*a,**q:io.StringIO(new) if str(p).endswith('g_furn.py') else real(p,*a,**q)
    t=real(R+'Source/Units/U02/k_models.py',encoding='utf-8').read();t=t[t.index('def bathdecor3():'):t.index('ALLK=dict(')].replace("'SM_B_BathDecor3'","'SM_B_BathDecor4'");exec(t,g);g['bathdecor3']()
