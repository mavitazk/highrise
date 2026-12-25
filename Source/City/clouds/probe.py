import unreal as u,traceback
try:
 S=u.get_editor_subsystem(u.EditorActorSubsystem);aa=S.get_all_level_actors()
 for a in aa:
  l=a.get_actor_label();tg=[str(t) for t in a.tags]
  if l.startswith(('View_Shade','City','B_','Unit_','Fog','Sun','Sky','Expo','Volumetric','Tower','Building')) or 'City' in tg or isinstance(a,(u.ExponentialHeightFog,)):
   m,e=a.get_actor_bounds(False);print('B',l,a.get_class().get_name(),tg,[round(v) for v in a.get_actor_location().to_tuple()],'lo',[round(x-y) for x,y in zip(m.to_tuple(),e.to_tuple())],'hi',[round(x+y) for x,y in zip(m.to_tuple(),e.to_tuple())])
 for n in ('VolumeTextureFactory','MaterialExpressionSkyAtmosphereViewLuminance','MaterialExpressionSkyAtmosphereDistantLightScatteredLuminance','MaterialExpressionTextureObject','MaterialExpressionSceneDepth','MaterialExpressionSkyAtmosphereLightDirection'):
  c=getattr(u,n,None);print('B has',n,c is not None,[x for x in dir(c) if not x.startswith('_') and x not in dir(u.MaterialExpression)][:20] if c else '')
 print('B vt',[x for x in dir(u.VolumeTexture) if 'source' in x.lower() or 'tile' in x.lower()])
 for c in('r.SeparateTranslucencyScreenPercentage','r.ScreenPercentage','r.AntiAliasingMethod','r.Lumen.HardwareRayTracing','r.TSR.History.ScreenPercentage','r.SeparateTranslucencyUpsampleMode','r.Translucency.StandardSeparated','r.Substrate'):
  print('B cvar',c,u.SystemLibrary.get_console_variable_string_value(c))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
