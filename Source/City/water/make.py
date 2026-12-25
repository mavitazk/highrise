"""Builds the new water as a NEW material M_Ext_Water2 and its shore map T_Ext_Shore. The old M_Ext_Water stays. Also M_Ext_Far2, the mountains with less and more broken snow (../sky/far.hlsl). Touches no map. The value Calm (0 sun glints, 1 none) is set by u02_daylight.py in grey weather."""
import unreal as u,re,traceback
S='C:/Users/you/Documents/ChatGPT/Highrise/Source/City/import.py';W='C:/Users/you/Documents/ChatGPT/Highrise/Source/City/water/'
try:
 code=open(S,encoding='utf-8').read().split('\ntry:\n night=')[0]
 code=code.replace("'Traf':tx('T_Ext_Traffic')}","'Traf':tx('T_Ext_Traffic'),'Shore':tx('T_Ext_Shore'),'SunDir':(X.MaterialExpressionSkyAtmosphereLightDirection,{}),'Calm':(X.MaterialExpressionCollectionParameter,dict(collection=ext,parameter_name='Spare'))}");assert 'SunDir' in code
 exec(code,globals())
 t=u.AssetImportTask()
 for k,v in dict(filename=W+'T_Ext_Shore.png',destination_path=F[:-1],automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
 T.import_asset_tasks([t]);x=A.load_asset(F+'T_Ext_Shore')
 for k,v in dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_BC7,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP,never_stream=True).items():x.set_editor_property(k,v)
 A.save_loaded_asset(x,False)
 night=next(e.get_editor_property('collection') for e in u.ObjectIterator(u.MaterialExpressionCollectionParameter) if e.get_outer()==A.load_asset('/Game/City/M_City_Matte'));ext=collection()
 s={};k=None
 for l in open(W+'water.hlsl').read().splitlines():
  if l.startswith('//@'):k=l[3:].strip();s[k]=''
  else:s[k]+=l+'\n'
 b=HEAD+s['base'];mat('M_Ext_Water2',b+s['color'],b+s['rough'],b+s['emis'],HEAD+s['normal'],b+s['spec'],None,dict(Win=1.,Street=1.,Amb=1.,Peak=1.,Glint=1.))
 s={};k=None                                                  # quieter mountains: M_Ext_Far2
 for l in open(W+'../sky/far.hlsl').read().splitlines():
  if l.startswith('//@'):k=l[3:].strip();s[k]=''
  else:s[k]+=l+'\n'
 b=HEAD+s['base'];mat('M_Ext_Far2',b+s['color'],b+s['rough'],b+s['emis'],None,b+s['spec'],None,dict(Win=1.,Street=1.,Amb=1.,Peak=1.));print('B done')
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
