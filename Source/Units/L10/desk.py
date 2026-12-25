"""v26: the U02 desk without its under-desk shelf, and the shelf (with the PC case) as its own piece, pivot at its centre on the floor. blender -b --factory-startup -P desk.py -> fbx/"""
exec(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/L10/sinks.py',encoding='utf-8').read().split("ONLY=")[0])
g=load('U02/k_models.py');t=open(R+'Source/Units/U02/k_models.py',encoding='utf-8').read();t=t[t.index('def desk2():'):];t=t[:t.index('\n# ---')]
for a,b in(("'SM_B_Desk2'","'SM_B_Desk3'"),("    slim(s,-46,-35.6)\\n","")):assert t.count(a)==1,a;t=t.replace(a,b)
exec(t,g);g['desk2']()
s=g['C_']('SM_B_DeskShelf');g['slim'](s,-30.5,-12.7);s.finish()          # in the old desk it stood at (-46,-35.6), so its centre is (-15.5,-22.9)
