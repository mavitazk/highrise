import unreal as u
S=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in S.get_all_level_actors():
 for c in a.get_components_by_class(u.SkyAtmosphereComponent):
  print('B sky',a.get_actor_label(),{k:str(c.get_editor_property(k)) for k in('sky_luminance_factor','rayleigh_scattering_scale','mie_scattering_scale','other_absorption_scale','aerial_pespective_view_distance_scale','height_fog_contribution')if True})
 for c in a.get_components_by_class(u.ExponentialHeightFogComponent):print('B fog',a.get_actor_label(),{k:str(c.get_editor_property(k)) for k in('fog_density','fog_height_falloff','fog_inscattering_luminance','fog_max_opacity','start_distance','enable_volumetric_fog','volumetric_fog_scattering_distribution','sky_atmosphere_ambient_contribution_color_scale')})
 for c in a.get_components_by_class(u.SkyLightComponent):print('B skylight',a.get_actor_label(),{k:str(c.get_editor_property(k)) for k in('intensity','real_time_capture','light_color','lower_hemisphere_is_black')})
 if isinstance(a,u.PostProcessVolume):
  p=a.get_editor_property('settings');print('B ppv',a.get_actor_label(),a.get_editor_property('blend_weight'),a.get_editor_property('priority'),{k:str(p.get_editor_property(k)) for k in('auto_exposure_min_brightness','auto_exposure_max_brightness','auto_exposure_bias','auto_exposure_method','white_temp','white_tint','bloom_intensity','auto_exposure_speed_up','auto_exposure_speed_down','film_slope','color_saturation','bloom_method')},[k for k in('auto_exposure_min_brightness','auto_exposure_max_brightness','auto_exposure_bias','auto_exposure_method','white_temp','bloom_intensity','auto_exposure_speed_up') if p.get_editor_property('override_'+k)])
