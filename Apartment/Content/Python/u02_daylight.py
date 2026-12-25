"""The light in Play for versions before 117. From 117 on the compiled light does this work (Source/Highrise/HighriseLight.cpp), in Play and in the app alike: change the light there, not here.
This file then only starts the picture button (class Compiled). "Highrise.Light 0" before Play brings the script back everywhere.
Study-only PIE overrides. No writes to maps, Blueprints or engine defaults."""
import unreal as u
import time, math, re, importlib
import u02_rooms
importlib.reload(u02_rooms)
import u02_photo
importlib.reload(u02_photo)

# The numbers stand in Content/Data/light.json, which the app reads too. What each name means is explained below.
globals().update({k:v for k,v in u02_rooms.DATA.items() if k.isupper() and k!="UNITS"})

# PROFILE

def apply_profile(pp):
    for key,value in PROFILE.items():
        pp.set_editor_property('override_'+key,True)
        pp.set_editor_property(key,value)

# RAIN_FOG: with FOG_FALL below: rain hides things after about 4 km
# FOG_START: rain haze begins this far from the camera (cm), so they stay out of the room
# FOG_FALL: rain haze thins out this much more slowly with height than the usual haze
# FOG_DAY: takes the blue out of rain haze by day
# FOG_NIGHT: city light caught in rain haze, full strength once the sky is dark
# Overcast look for the study maps. Press O while playing to switch, or use the Weather row in the control panel (v31 and later). PIE only, nothing is saved.
# ^ OVERCAST
WEATHER_KEY='O'
# O steps through these. fog: times the usual haze; wet: rain, wet roads and roofs, drops on the windows (maps v33 and later).
# ^ WEATHERS
# From v108 on the grey sky has visible shape instead of plain white: smaller patches, more broken edges, darker undersides. Everything else as in OVERCAST.
# ^ OVERCAST2
SKY2_FROM=108;TRY_SKY2=False
# SKY2_STEPS: how much finer the clouds are calculated than before: clear, overcast and rain. Takes the grain out of them; costs 0.3 and 1.0 ms at 3840 x 1600
# LOW: Low clouds: a cloud layer that ends about 30 m below floor 52 and swallows floor 41. Only on maps with the City_LowCloud box (v93 and later)
# LOW_RISE, LOW_DROP: seconds the layer takes to rise into place, and how far below it starts (m)

# Which version is open. The current apartment is /Game/Highrise and has everything switched on. Older ones, in /Game/History and /Game/Drafts, carry their old number
# (v104_...), and each feature below says from which number on it exists (..._FROM). 0: not one of our maps.
CURRENT=9999
def version(path):
    m=re.search(r'(?:^|/)UEDPIE_\d+_(?:(Highrise)|v(\d+)(?:_\w+)?|Main_U02_v(\d+))\.',path)
    return 0 if not m else CURRENT if m.group(1) else int(m.group(2) or m.group(3))

# Rooms away from the big windows get their own exposure while the fixed daylight look is on, as an eye or phone would.
# (name, x0, x1, y0, y1, exposure, white balance, True when the exposure follows the weather)
# They stand per unit in UNITS in light.json, from the starting point of the unit's model. Which unit is where, on which floors and under which number is asked from the compiled part (HighriseHomes),
# which reads Content/Data/homes.json and finds the units in the apartment itself. So a unit that moves takes its light along.
HOMES=u.HighriseHomesLibrary
TRY_EXTRA=False                       # a preview script may switch the rooms of a unit on before its map exists
units={}                              # the units that are finished on this map
def units_for(path):n=version(path);return {k:v for k,v in u02_rooms.UNITS.items() if TRY_EXTRA or n>=v['since']}
# TINT: takes the green cast out of the sky-lit bedroom
# Bathrooms of U02 and U03 without the blue fog tint (the owner, after v23). Maps v23 and later only; every other room keeps its fog.
CLEAR_FROM=23;clear_baths=False
class Spot:
    """The unit (key, entry) and the room around the camera; both can be missing. x, y count from the starting point of the unit."""
    def __init__(self,study):
        p=u.GameplayStatics.get_player_camera_manager(study.world,0).get_camera_location();self.key=HOMES.unit_at(study.world,p);self.unit=units.get(self.key);self.room=None;self.name=''
        if self.unit is None:self.key='';return
        if self.key not in study.origins:study.origins[self.key]=HOMES.unit_origin(study.world,self.key)
        o=study.origins[self.key];self.x=p.x-o.x;self.y=p.y-o.y
        self.room=next((r for r in reversed(self.unit['rooms']) if r[1]<=self.x<=r[2] and r[3]<=self.y<=r[4]),None);self.name=self.room[0] if self.room else ''
        self.haze=self.unit.get('haze',False)      # the outdoor haze stays in this unit
    def tint(self):return next((TINT[r[0]] for r in self.unit['rooms'] if r[0] in TINT and r[1]<=self.x<=r[2] and r[3]<=self.y<=r[4]),0.) if self.key=='U02' else 0.
    def clean(self):return CLEAN.get(self.key) if self.unit and (self.room or not self.haze) else None
    def look(self,ev,white,lit):
        if not self.room:return ev,white
        e,w,weather=self.room[5:8];return (e-(PROFILE['auto_exposure_min_brightness']-ev)*.6 if weather else e,w if lit or weather else UNLIT)
# DUSK_SKY: sky colour multiplier once the sun is down
# DAY_VIEW: brightness of the view by day outside the fixed look, with the sun as high as on 21 December at 14:15
# NIGHT_SKY: the same late at night, when the warm-up would turn it green
# NIGHT_GLOW: extra strength of the city lights at night with the room lamps off
# LAMP_GLOW: extra strength of the city lights at night while the room lamps are on
# DUSK_GLOW: extra strength of the city lights right after sunset
# VIEW_SHADE: 1: the view from U03 and L10 is as bright as from U02's living room; 0: no shade
# UNLIT: windowless rooms with the ceiling lights off: only cool daylight reaches them
# Even floors have the dark cabinets and light floor, odd floors light cabinets and a dark floor. Maps v33 and later; the materials rest on the dark look.
THEME_FROM=33;TRY_THEME=False

# Soft cloudy light: neutral walls and a clearer view in U02's bedroom and office, only in grey weather by day (maps v102 and later). Everywhere else, and at every other time, nothing changes.
SOFT_FROM=102;TRY_SOFT=False
# SOFT_ROOMS
# SOFT: SOFT_VIEW
# SOFT_SUN: height of the sun in degrees: none of it below, all of it above

# Clean mirrors, clean window shadows and softer sharpening are project settings now (Apartment/Config/DefaultEngine.ini), so the editor and the app start the same.
PHOTO_FROM=104      # picture button (P)

class WeatherRow:
    """The Weather row and the O hint in the control panel, copied from the Lights row while playing. The panel asset itself is not changed, so a packaged build, where weather does not run, shows neither."""
    TEXT=('font','color_and_opacity','justification','shadow_offset','shadow_color_and_opacity')
    def __init__(self,panel,pick,weathers=WEATHERS):
        root=panel.get_path_name()+'.WidgetTree_0.'
        find=lambda n:u.find_object(None,root+n)
        self.tree=find('Panel').get_outer();box=find('VB');lights=[find('B_'+n) for n in('LAuto','LOn','LOff')]
        on=max(lights,key=lambda b:b.get_editor_property('background_color').a);off=min(lights,key=lambda b:b.get_editor_property('background_color').a)
        self.looks=[self.look(off),self.look(on)]
        self.add(box,self.text(find('L_Lights'),'WEATHER'),find('L_Lights'))
        track=self.copy(find('Track_L'),('background','brush_color','padding','horizontal_alignment','vertical_alignment'));self.add(box,track,find('Track_L'))
        rows=u.new_object(u.VerticalBox,self.tree);track.set_content(rows);self.buttons=[]      # two by two: four names do not fit side by side
        for i,(name,*_) in enumerate(weathers):
            if i%2==0:row=u.new_object(u.HorizontalBox,self.tree);rows.add_child(row).set_padding(u.Margin(0,4 if i else 0,0,0))
            size=u.new_object(u.SizeBox,self.tree);size.set_height_override(find('SZ_LAuto').get_editor_property('height_override'))
            self.add(row,size,find('SZ_LOff' if i%2 else 'SZ_LAuto'))
            b=self.copy(off,('widget_style','click_method','touch_method'));b.set_editor_property('is_focusable',False);size.set_content(b)
            t=self.text(off.get_child_at(0),name);b.set_content(t);t.slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER);t.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER);t.slot.set_padding(u.Margin())
            b.on_clicked.add_callable(self.press(pick,i));self.buttons.append((b,t))
        for n in('L_Qual','Track_Q'):self.last(box,find(n))      # Quality stays the bottom row
        hints=find('HintRow');rest=[find(k+str(i)) for i in(4,5,6) for k in('HK','HD')]
        for like,words in((find('HK3'),WEATHER_KEY),(find('HD3'),' weather')):self.add(hints,self.text(like,words),like)
        for x in rest:self.last(hints,x)
        self.show(0)
    def press(self,pick,i):
        def go():pick(i)      # Unreal only takes a function without arguments
        return go
    def copy(self,like,keys):
        w=u.new_object(like.get_class(),self.tree)
        for k in keys:w.set_editor_property(k,like.get_editor_property(k))
        return w
    def text(self,like,words):
        t=self.copy(like,self.TEXT);t.set_text(words);return t
    def add(self,box,w,like):
        s=like.slot;keep={k:s.get_editor_property(k) for k in('padding','size','horizontal_alignment','vertical_alignment')};keep={k:v.copy() if hasattr(v,'copy') else v for k,v in keep.items()}
        slot=box.add_child(w)
        for k,v in keep.items():getattr(slot,'set_'+k)(v)
        return slot
    def last(self,box,w):self.add(box,w,w)
    def look(self,b):
        t=b.get_child_at(0);return {k:b.get_editor_property(k) for k in('widget_style','background_color','color_and_opacity')},{k:t.get_editor_property(k) for k in('font','color_and_opacity')}
    def show(self,i):
        for n,(b,t) in enumerate(self.buttons):
            look,words=self.looks[n==i];b.set_editor_property('widget_style',look['widget_style']);b.set_background_color(look['background_color']);b.set_color_and_opacity(look['color_and_opacity']);t.set_font(words['font']);t.set_color_and_opacity(words['color_and_opacity'])

# CLEAN: units that only get light from the blue sky, no sun, look blue as soon as the lamps are off. There, by day, part of the blue is taken out of the sky light (sky),
# and every room gets the same white balance (white; unlit for rooms without a window; rooms for single rooms, such as a bath with warm paint). no_haze: windowless rooms where the outdoor haze is left out. The brightness stays the same. CLEAN_ON switches it. The view itself is not coloured.
CLEAN_FROM=109

class Study:
    last = None
    original = None
    def __init__(self,world,panel):
        self.panel = panel
        self.sun = u.GameplayStatics.get_actor_of_class(world,u.load_class(None,'/SunPosition/SunSky.SunSky_C'))
        self.clock = u.GameplayStatics.get_actor_of_class(world,u.load_class(None,'/Game/Building/BP_TimeOfDay.BP_TimeOfDay_C'))
        self.volume = next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.PostProcessVolume) if a.get_actor_label()=='PostProcessVolume')
        self.light = self.sun.get_component_by_class(u.DirectionalLightComponent)
        self.origins={};self.cans={}
        fog=u.GameplayStatics.get_actor_of_class(world,u.ExponentialHeightFog);self.mist=fog.get_component_by_class(u.ExponentialHeightFogComponent) if fog else None;self.mist_off=self.fog_off=False;self.mist_full=self.mist_now=self.mist.get_editor_property('fog_density') if self.mist else 0
        # Planes outside the U03 and L10 windows (maps v29 and later) that keep the view as bright as it looks from U02's living room.
        self.shades=[a.static_mesh_component.create_dynamic_material_instance(0) for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label().startswith('View_Shade_')];self.through=1.
        self.dusk=any(a.get_actor_label()=='City_Extras' for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor));self.eve=self.glow=0.
        self.room_lights=next((m for m in u.ObjectIterator(u.MaterialParameterCollection) if m.get_name()=='MPC_Lights'),None);self.dusk=self.dusk and self.room_lights is not None
        self.ext=u.load_asset('/Game/U02Study/Ext/MPC_Ext') if self.dusk else None
        self.world = world
        self.puffs=next((a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label()=='City_LowCloud'),None);self.rise=0.
        self.puff=self.puffs.static_mesh_component.create_dynamic_material_instance(0) if self.puffs else None;self.weathers=WEATHERS if self.puffs else WEATHERS[:LOW]
        self.theme=u.load_asset('/Game/U02Study/Theme/MPC_Theme') if TRY_THEME or version(world.get_path_name())>=THEME_FROM else None;self.themed=0.
        self.soft_on=TRY_SOFT or version(world.get_path_name())>=SOFT_FROM;self.soft=0.;self.soft_put=None
        self.clean_on=CLEAN_ON and version(world.get_path_name())>=CLEAN_FROM;self.clean=(1.,1.,1.);self.clean_put=None
        self.bind();c=self.sun.get_component_by_class(u.SkyLightComponent).get_editor_property('light_color');self.sky_base=[(x/255.)**2.2 for x in(c.r,c.g,c.b)]
        self.overcast = False;self.sky=0;self.murk=1.;self.wet=0.
        self.clear = None
        self.row=None
        if self.ext:
            try:self.row=WeatherRow(panel,self.set_sky,self.weathers)
            except Exception as e:u.log_warning('U02 weather row '+str(e))

    def bind(self):
        self.light = self.sun.get_component_by_class(u.DirectionalLightComponent)
        self.cloud = self.sun.get_component_by_class(u.VolumetricCloudComponent)
        self.air = self.sun.get_component_by_class(u.SkyAtmosphereComponent)
        if TRY_SKY2 or version(self.world.get_path_name())>=SKY2_FROM:self.cloud.set_view_sample_count_scale(SKY2_STEPS[bool(getattr(self,'overcast',False))])

    def set_weather(self,overcast):
        if overcast==self.overcast:return
        c,a,l=self.cloud,self.air,self.light
        if self.clear is None:
            self.clear=dict(material=c.get_editor_property('material'),layer=(c.get_editor_property('layer_bottom_altitude'),c.get_editor_property('layer_height')),
                            mie=a.get_editor_property('mie_scattering_scale'),shadow=l.get_editor_property('cast_cloud_shadows'))
            self.grey=u.MaterialLibrary.create_dynamic_material_instance(self.world,self.clear['material'])
            o=OVERCAST2 if TRY_SKY2 or version(self.world.get_path_name())>=SKY2_FROM else OVERCAST
            for k,v in o['scalars'].items():self.grey.set_scalar_parameter_value(k,v)
            for k,v in o.get('vectors',{}).items():self.grey.set_vector_parameter_value(k,u.LinearColor(*v))
        # Editing SunSky properties rebuilds its components, so apply_sky always takes the current ones.
        self.overcast=overcast
        self.apply_sky()
        if self.original is not None:
            pp=self.volume.get_editor_property('settings')
            self.expose(pp)
            self.volume.set_editor_property('settings',pp)
        u.log('U02 weather '+('overcast' if overcast else 'clear'))

    def set_sky(self,i):
        """0 clear, 1 overcast, 2 rain, 3 low clouds."""
        self.sky=i%len(self.weathers);name,grey,self.murk,self.wet=self.weathers[self.sky];self.set_weather(grey);self.high_clouds()
        if self.ext:u.MaterialLibrary.set_scalar_parameter_value(self.sun,self.ext,'Wet',self.wet)
        if self.ext:u.MaterialLibrary.set_scalar_parameter_value(self.sun,self.ext,'Spare',1. if grey else 0.)      # no sun glints on the water in grey weather (M_Ext_Water2)
        self.fog_look()
        if self.row:self.row.show(self.sky)
        return name

    def high_clouds(self):
        """The usual puffy clouds stay away while the low layer is there; its material brings its own thin high cloud."""
        self.bind();self.cloud.set_visibility(self.sky!=LOW)

    def low_clouds(self,dt):
        """The layer rises from below into place, and sinks away when another weather is picked."""
        if self.puff is None:return
        want=1. if self.sky==LOW else 0.
        if want==self.rise:return
        self.rise=min(1.,max(0.,self.rise+(min(dt,.1)/LOW_RISE)*(1 if want else -1.6)));k=self.rise*self.rise*(3-2*self.rise)
        self.puff.set_scalar_parameter_value('Lift',-LOW_DROP*(1-k));self.puff.set_scalar_parameter_value('Amount',min(1.,k*2.5));self.puffs.set_actor_hidden_in_game(self.rise<=0)

    def apply_sky(self):
        overcast=self.overcast
        self.bind()
        want=True if overcast else self.clear['shadow']
        if self.light.get_editor_property('cast_cloud_shadows')!=want:
            self.light.set_editor_property('cast_cloud_shadows',want)
            self.bind()
        c,a=self.cloud,self.air
        if hasattr(self,'beam'):self.light.set_world_rotation(self.beam,False,False)
        c.set_material(self.grey if overcast else self.clear['material'])
        layer=OVERCAST['layer'] if overcast else self.clear['layer']
        c.set_layer_bottom_altitude(layer[0]);c.set_layer_height(layer[1])
        a.set_mie_scattering_scale(OVERCAST['mie'] if overcast else self.clear['mie'])
        c.set_visibility(self.sky!=LOW)

    def expose(self,pp):
        apply_profile(pp)
        if self.overcast:
            pp.set_editor_property('auto_exposure_min_brightness',OVERCAST['ev'])
            pp.set_editor_property('auto_exposure_max_brightness',OVERCAST['ev'])
            pp.set_editor_property('white_temp',OVERCAST['white'])
        self.look=[pp.get_editor_property('auto_exposure_min_brightness'),pp.get_editor_property('white_temp'),0.]

    def soft_light(self,dt,force=False):
        """Ease the soft cloudy light in while the camera is in one of SOFT_ROOMS, and out again. What it changes is put back exactly."""
        if not self.soft_on or not hasattr(self,'beam'):return
        lo,hi=SOFT_SUN;d=min(1.,max(0.,(self.elevation()-lo)/(hi-lo)));at=Spot(self) if self.overcast else None
        room=SOFT_ROOMS.get(at.name) if at and at.key=='U02' else None;want=d*d*(3-2*d) if room else 0.
        if want==self.soft and not force and self.soft_put is None:return
        e=1-2.718**(-min(dt,.1)*2.2);self.soft+=(want-self.soft)*e
        if room and (self.soft_put is None or not hasattr(self,'soft_aim')):self.soft_aim={**SOFT,**room}
        elif room:                                           # straight from one of the rooms to the other: glide
            for k,v in room.items():a=self.soft_aim[k];self.soft_aim[k]=tuple(x+(y-x)*e for x,y in zip(a,v)) if k=='sky' else a+(v-a)*e
        if not hasattr(self,'soft_aim'):return
        aim=self.soft_aim
        if abs(want-self.soft)<.004:self.soft=want
        pp=self.volume.get_editor_property('settings');keys=[x for k in aim if k!='sky' for x in(k,'override_'+k)];now={k:pp.get_editor_property(k) for k in keys}
        if self.soft_put is None:self.soft_base=now;self.soft_sky=getattr(self,'keep_sky',None);self.keep_sky=None
        else:
            for k in keys:                                   # somebody else (room exposure, clock) wrote a new value: that is the new base
                if now[k]!=self.soft_put[k]:self.soft_base[k]=now[k]
        t=self.soft;put=dict(self.soft_base)
        if t>0:
            for k,v in aim.items():
                if k=='sky':continue
                b=self.soft_base[k];put[k]=b+(v-b)*t;put['override_'+k]=True
        if any(now[k]!=put[k] for k in keys):
            for k in keys:pp.set_editor_property(k,put[k])
            self.volume.set_editor_property('settings',pp);pp=self.volume.get_editor_property('settings')
        l=self.sun.get_component_by_class(u.SkyLightComponent)
        if self.soft_sky is None:self.soft_sky=self.sky_base;self.soft_col=None
        if not hasattr(self,'soft_col'):self.soft_col=None
        col=tuple(round(a*(1+(b-1)*t)*c,4) for a,b,c in zip(self.soft_sky,aim['sky'],self.clean))
        if col!=self.soft_col or force:self.soft_col=col;l.set_light_color(u.LinearColor(*col,1.))
        self.soft_put=None if t==0 and want==0 else {k:pp.get_editor_property(k) for k in keys}

    def clean_sky(self,dt):
        """Ease part of the blue out of the sky light while the camera is in one of the CLEAN units by day with the lamps off, and back in."""
        if not self.clean_on or not hasattr(self,'beam'):return
        lo,hi=SOFT_SUN;d=min(1.,max(0.,(self.elevation()-lo)/(hi-lo)));d=d*d*(3-2*d);at=Spot(self) if d else None;c=at.clean() if at else None
        want=tuple(1+(x-1)*d for x in c['sky']) if c and not self.lit(at) else (1.,1.,1.)
        if want!=self.clean:
            e=1-2.718**(-min(dt,.1)*2.2);self.clean=want if max(abs(a-b) for a,b in zip(want,self.clean))<.002 else tuple(a+(b-a)*e for a,b in zip(self.clean,want))
        if self.soft_put is not None:self.clean_put=None;return      # soft_light writes the colour then
        col=tuple(round(a*b,4) for a,b in zip(self.sky_base,self.clean))
        if col!=self.clean_put and (self.clean_put is not None or self.clean!=(1.,1.,1.)):self.clean_put=col;self.sun.get_component_by_class(u.SkyLightComponent).set_light_color(u.LinearColor(*col,1.))

    def soft_undo(self):
        """Put the plain values back for a moment, so the clock does not store the soft light as its own; soft_light carries on from where it was."""
        if self.soft_put is None:return
        pp=self.volume.get_editor_property('settings')
        for k,v in self.soft_put.items():
            if pp.get_editor_property(k)==v:pp.set_editor_property(k,self.soft_base[k])
        self.volume.set_editor_property('settings',pp);self.soft_put=None;self.keep_sky=self.soft_sky

    def lit(self,at=None):
        """The lamps of the unit around the camera are on. Those of other units are switched off by distance."""
        k=(at or Spot(self)).key
        if not k:return True
        if k not in self.cans:self.cans[k]=[a.get_component_by_class(u.LightComponent) for a in u.GameplayStatics.get_all_actors_of_class(self.world,u.Light) if a.get_actor_label().startswith(k+'_Can_')]
        return not self.cans[k] or any(c.is_visible() for c in self.cans[k])

    def follow(self,dt):
        """Ease exposure and white balance toward the room the camera is in."""
        if self.original is None:return
        ev,wt=(OVERCAST['ev'],OVERCAST['white']) if self.overcast else (PROFILE['auto_exposure_min_brightness'],PROFILE['white_temp'])
        at=Spot(self);lit=self.lit(at);want=(*at.look(ev,wt,lit),at.tint())
        c=at.clean() if self.clean_on and not lit else None
        if c:want=(want[0]+math.log2(.2126*self.clean[0]+.7152*self.clean[1]+.0722*self.clean[2]),c.get('rooms',{}).get(at.name,c['unlit'] if want[1]==UNLIT else c['white'] or want[1]),want[2])
        if abs(want[0]-self.look[0])<.01 and abs(want[1]-self.look[1])<5 and abs(want[2]-self.look[2])<.002:return
        k=1-2.718**(-min(dt,.1)*2.2);self.look=[a+(b-a)*k for a,b in zip(self.look,want)]
        if abs(want[0]-self.look[0])<.01:self.look=list(want)
        pp=self.volume.get_editor_property('settings')
        for key in('auto_exposure_min_brightness','auto_exposure_max_brightness'):pp.set_editor_property(key,self.look[0])
        pp.set_editor_property('white_temp',self.look[1]);pp.set_editor_property('white_tint',self.look[2]);self.volume.set_editor_property('settings',pp)

    def fog_look(self):
        """Rain and fog: outside only, reaching higher, and warm with city light after dark. Clear and overcast get the usual haze back."""
        m=self.mist
        if m is None:return
        if not hasattr(self,'mist_was'):self.mist_was=(m.get_editor_property('start_distance'),m.get_editor_property('fog_height_falloff'),m.get_editor_property('enable_volumetric_fog'),*(u.LinearColor(q.r,q.g,q.b,q.a) for q in (m.get_editor_property('fog_inscattering_luminance'),m.get_editor_property('sky_atmosphere_ambient_contribution_color_scale'))))      # copies: the property itself changes with the fog
        thick=self.murk!=1;d,f,v,c,k=self.mist_was
        m.set_start_distance(FOG_START if thick else d);m.set_fog_height_falloff(f*FOG_FALL if thick else f);m.set_volumetric_fog(v and not thick and not self.mist_off)
        m.set_fog_inscattering_color(u.LinearColor(*(a*getattr(self,'city_fog',0.) for a in FOG_NIGHT),1.) if thick else c)
        m.set_sky_atmosphere_ambient_contribution_color_scale(u.LinearColor(*(a+(1-a)*self.eve for a in FOG_DAY),1.) if thick else k)

    def clear_mist(self):
        """The outdoor mist tints lamp-lit rooms blue. Leave it out while the camera is inside a unit with the study's fixed look; U02 and U03 (haze in light.json) keep it, except U03 with the lamps off."""
        if self.mist is None:return
        at=Spot(self);off=self.original is not None and at.unit is not None and not at.haze;c=at.clean() if self.clean_on and self.original is not None and not off else None;dark=bool(c) and not self.lit(at);off=off or dark      # dark: U03 with the lamps off
        if off!=self.mist_off:self.mist.set_volumetric_fog(not off and self.murk==1);self.mist_off=off
        off=off and (at.name in c.get('no_haze',()) if dark else at.name.startswith(('bath','powder')))            # bathroom: no window, but the mirror still picks up the distant haze
        if off!=self.fog_off:self.mist.set_visibility(not off);self.fog_off=off

    def ease_mist(self,dt):
        """Fade the fog out in the bathrooms of U02 and U03 and back in on the way out."""
        if self.mist is None:return
        at=Spot(self) if self.original is not None and clear_baths else None;want=0. if at and at.unit and at.haze and at.name in CLEAR_BATHS else self.mist_full*self.murk
        if want==self.mist_now:return
        self.mist_now+=(want-self.mist_now)*(1-2.718**(-min(dt,.1)*5))
        if abs(want-self.mist_now)<.0004:self.mist_now=want
        self.mist.set_fog_density(self.mist_now)

    def shade_view(self):
        """Rooms with a brighter exposure would wash the city out. Take the same amount off the view; At every other hour the room's exposure stops at its set limit while the sun keeps getting stronger, so the view is taken down with the height of the sun; 1 (no change) after sunset."""
        if not self.shades:return
        base=OVERCAST['ev'] if self.overcast else PROFILE['auto_exposure_min_brightness']
        if self.original is not None:want=min(1.,2**((self.look[0]-base)*VIEW_SHADE))
        elif not hasattr(self,'beam'):return
        else:
            up=math.sin(math.radians(self.elevation()));want=1. if up<=.0005 else min(1.,max(.13,DAY_VIEW*(.232/up)**.5))
            if self.overcast:want=min(1.,want*2**(PROFILE['auto_exposure_min_brightness']-OVERCAST['ev']))
        want+=(SOFT_VIEW-want)*self.soft
        if abs(want-self.through)<.0005:return
        self.through=want
        for m in self.shades:m.set_scalar_parameter_value('Through',want)

    def elevation(self):
        return -math.degrees(math.asin(math.sin(math.radians(self.beam.pitch))))

    def evening(self):
        """After sunset Unreal's sky turns violet under the warm night white balance. Bring it back to the slate blue of a real dusk (maps v30 and later). Sky only; the rooms' lamps are not touched."""
        if not self.dusk or not hasattr(self,'beam'):return
        up=self.elevation();t=min(1.,max(0.,(2.-up)/5.));t=t*t*(3-2*t);k=min(1.,max(0.,(up+9.)/5.));self.lamps=lamps=min(1.,max(0.,u.MaterialLibrary.get_scalar_parameter_value(self.sun,self.room_lights,'LightLevel')));g=DUSK_GLOW*k+(NIGHT_GLOW+(LAMP_GLOW-NIGHT_GLOW)*lamps)*(1-k)      # the city lights keep up with the still-bright sky, and stay visible past lit lamps
        if abs(t-self.eve)<.004 and abs(g-self.glow)<.02:return
        self.glow=g;u.MaterialLibrary.set_scalar_parameter_value(self.sun,self.ext,'Glow',1.+g)
        n=t*(.15+.85*(1-k))
        if self.murk!=1 and max(abs(t-self.eve),abs(n-getattr(self,'city_fog',0.)))>.002:self.eve=t;self.city_fog=n;self.fog_look()
        self.city_fog=n
        self.eve=t;self.air.set_sky_luminance_factor(u.LinearColor(*(1+(n+(f-n)*k-1)*t for f,n in zip(DUSK_SKY,NIGHT_SKY)),1.))

    def finish(self,floor):
        """Cabinets and floor follow the floor number."""
        want=float(floor%2)
        if self.theme is None or want==self.themed:return
        u.MaterialLibrary.set_scalar_parameter_value(self.sun,self.theme,'Light',want);self.themed=want;u.log('U02 finish '+('light' if want else 'dark'))

    def refresh(self):
        self.clear_mist()
        get = self.sun.get_editor_property
        m,d,h = get('Month'),get('Day'),get('SolarTime')
        unit = str(self.panel.get_editor_property('CurUnit'))
        floor = self.clock.get_editor_property('Floor')
        state = (m,d,h,unit,floor)
        self.finish(floor)
        if state == self.last:
            # BP_TimeOfDay can issue a delayed UpdateSun after the UI change.
            actual=self.light.get_world_rotation()
            if abs(actual.pitch-self.beam.pitch)>.001 or abs((actual.yaw-self.beam.yaw+180)%360-180)>.001:
                self.light.set_world_rotation(self.beam,False,False)
            return
        # Seattle civil time, 2026. The widget consumes this switch directly.
        dst = (3,8,2) <= (m,d,h) < (11,1,2)
        rebuilt=False
        for key,value in [('DSTStartDay',8),('DSTEndDay',1),('UseDaylightSavingTime',dst)]:
            if get(key)!=value:self.sun.set_editor_property(key,value);rebuilt=True
        if rebuilt:
            self.bind()
            if self.clear is not None:self.apply_sky()
        self.sun.call_method('UpdateSun')
        self.panel.call_method('UpdateSunTimes')
        # SunSky.Year is locked on instances. Correct its beam in PIE only.
        hour,sec = divmod(round(h*3600)%86400,3600)
        minute,sec = divmod(sec,60)
        pos = u.SunPositionFunctionLibrary.get_sun_position(get('Latitude'),get('Longitude'),get('TimeZone'),dst,2026,m,d,hour,minute,sec)
        rot = u.Rotator(pitch=180-pos.corrected_elevation,yaw=pos.azimuth+get('NorthOffset')-180,roll=180)
        self.beam=rot
        self.light.set_world_rotation(rot,False,False)
        home=HOMES.unit_named(self.world,unit,floor);e=units.get(home);active = e is not None and (not e.get('top_floor_only') or floor==HOMES.top_floor(self.world,home)) and (m,d)==(12,21) and 14<=h<=14.5
        if active!=(self.original is not None):self.soft_undo()
        if active and self.original is None:
            pp=self.volume.get_editor_property('settings')
            self.original={key:pp.get_editor_property(key) for k in PROFILE for key in (k,'override_'+k)}
            self.expose(pp)
            self.volume.set_editor_property('settings',pp)
        elif not active and self.original is not None:
            pp=self.volume.get_editor_property('settings')
            for k,v in self.original.items():pp.set_editor_property(k,v)
            self.volume.set_editor_property('settings',pp)
            self.original=None
        if self.soft_on and self.soft:self.soft_col=None         # the sun may have been rebuilt: tint its sky again
        if self.clean!=(1.,1.,1.):self.clean_put=()
        self.last=state
        u.log('U02 PIE '+str(state)+' fixed='+str(active))

COMPILED_FROM=117
def compiled(path):return version(path)>=COMPILED_FROM and u.SystemLibrary.get_console_variable_int_value('Highrise.Light')>0
class Parts(WeatherRow):
    """The pieces of the control panel that the picture button copies. The compiled panel adds the Weather row itself."""
    def __init__(self,panel):
        root=panel.get_path_name()+'.WidgetTree_0.';find=lambda n:u.find_object(None,root+n);self.tree=find('Panel').get_outer()
        off=min((find('B_'+n) for n in('LAuto','LOn','LOff')),key=lambda b:b.get_editor_property('background_color').a);self.looks=[self.look(off)];self.buttons=[(off,None)]
class Compiled:
    """Play with the compiled light: changes nothing itself. Holds what the picture button and the test scripts ask for."""
    ext=True;weathers=WEATHERS
    def __init__(self,world,panel):
        one=lambda c,k:next(a for a in u.GameplayStatics.get_all_actors_of_class(world,c) if k(a));self.world,self.panel=world,panel;self.since=time.monotonic();self.parts=None
        self.sun=one(u.Actor,lambda a:a.get_name().startswith('SunSky'));self.clock=one(u.Actor,lambda a:a.get_name().startswith('BP_TimeOfDay'));self.volume=one(u.PostProcessVolume,lambda a:a.get_editor_property('unbound') and a.get_editor_property('priority')==0)
        fog=u.GameplayStatics.get_actor_of_class(world,u.ExponentialHeightFog);self.mist=fog.get_component_by_class(u.ExponentialHeightFogComponent) if fog else None
        self.puffs=next((a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label()=='City_LowCloud'),None);self.room_lights=u.load_asset('/Game/Building/MPC_Lights')
    @property
    def row(self):      # after the compiled panel has added its rows, so the picture button stays the last one
        if self.parts is None and time.monotonic()-self.since>.6:self.parts=Parts(self.panel)
        return self.parts
    @property
    def sky(self):return u.SystemLibrary.get_console_variable_int_value('Highrise.Weather')
    @property
    def lamps(self):return min(1.,max(0.,u.MaterialLibrary.get_scalar_parameter_value(self.world,self.room_lights,'LightLevel')))
    @property
    def original(self):      # not None: the tuned room light of 21 December, 14:00 to 14:30, is on
        g=self.sun.get_editor_property;return True if (g('Month'),g('Day'))==(12,21) and 14<=g('SolarTime')<=14.5 and self.unit() in u02_rooms.UNITS else None
    def unit(self):return HOMES.unit_named(self.world,str(self.panel.get_editor_property('CurUnit')),self.clock.get_editor_property('Floor'))
    def set_sky(self,i):i%=len(self.weathers);u.SystemLibrary.execute_console_command(self.world,f'Highrise.Weather {i}');return self.weathers[i][0]
    def set_weather(self,overcast):self.set_sky(int(overcast))
    def refresh(self):pass

study=None
next_check=0
key_down=False
def weather_key():
    # Checked every frame so a quick tap is not missed.
    global key_down
    if study is None or not u.SystemLibrary.is_valid(study.panel):return
    pc=u.GameplayStatics.get_player_controller(study.world,0)
    k=u.Key();k.set_editor_property('key_name',WEATHER_KEY)
    down=bool(pc and pc.is_input_key_down(k))
    if down and not key_down:
        u.SystemLibrary.print_string(study.world,study.set_sky(study.sky+1) if study.ext else (study.set_weather(not study.overcast),'Overcast' if study.overcast else 'Clear')[1],True,False,u.LinearColor(1,1,1,1),1.5)
    key_down=down
def poll(dt):
    global study,next_check,clear_baths,units
    try:
        if study is not None and u02_photo.job is not None and u.SystemLibrary.is_valid(study.panel):      # nothing else moves while a picture is made
            u02_photo.tick(study);return
        if not isinstance(study,Compiled):weather_key()
        if study is not None and not isinstance(study,Compiled) and u.SystemLibrary.is_valid(study.panel):study.clean_sky(dt);study.follow(dt);study.soft_light(dt);study.ease_mist(dt);study.shade_view();study.evening();study.low_clouds(dt)
    except Exception as e:
        if study is not None:u.log_warning('U02 weather key '+str(e))
    try:
        if study is not None and u.SystemLibrary.is_valid(study.panel) and version(study.world.get_path_name())>=PHOTO_FROM:u02_photo.tick(study)
    except Exception as e:
        if study is not None:u.log_warning('U02 photo key '+str(e))
    if time.monotonic()<next_check:return
    next_check=time.monotonic()+.2
    try:
        w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
        if not w or 'UEDPIE_' not in w.get_path_name() or not version(w.get_path_name()):
            u02_photo.stop();study=None
            return
        if study is None or not u.SystemLibrary.is_valid(study.panel):
            if not u.GameplayStatics.get_player_pawn(w,0):return
            panels=u.WidgetLibrary.get_all_widgets_of_class(w,u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C'),False)
            if not panels:return
            study=(Compiled if compiled(w.get_path_name()) else Study)(w,panels[0]);clear_baths=version(w.get_path_name())>=CLEAR_FROM;units=units_for(w.get_path_name())
        study.refresh()
    except Exception:
        import traceback
        u.log_warning('Study daylight disabled '+traceback.format_exc())
        u.unregister_slate_post_tick_callback(handle)
handle=u.register_slate_post_tick_callback(poll)

