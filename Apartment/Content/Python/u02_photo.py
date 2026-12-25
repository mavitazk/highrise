"""Picture button: press P, or Take picture in the control panel. The view is calculated the slow, exact way (path tracing) and saved as a file.
Three shots are taken from the same spot and joined by u02_photo_mix.py: live (the view outside and the colours as seen on screen), mask (what is outside), exact (the room).
Play in the editor only. Everything it changes is put back afterwards; no map is touched. Started from u02_daylight.py."""
import unreal as u
import os,time,subprocess,tempfile,shutil,traceback

KEY='P'
OUT=os.path.join(os.path.expanduser('~'),'Pictures','Highrise')      # outside the project folder, so pictures of the home never end up in Git
WIDTH,HEIGHT=3840,1600       # at least this large; the shape follows the screen
SAMPLES=192                  # light paths per pixel; the noise that is left is cleaned up afterwards
LAMP_SAMPLES=2                # that many times more while the lamps are on: lamplight is the noisiest
SETTLE=5.                    # seconds for the detailed models to load
MASK='/Game/U02Study/Photo/M_Outside'
HERE=os.path.dirname(os.path.abspath(__file__))
LIBS=os.path.abspath(os.path.join(HERE,'..','..','..','Source','Tools','python-libs'))      # numpy and Pillow for the Python that is installed on the PC
EXACT=(('r.RayTracing.Nanite.Mode','1'),                 # the city
       ('r.RayTracing.Culling','0'),
       ('r.PathTracing.EnableReferenceAtmosphere','1'),  # real sky and clouds light the room; without it the blue is missing and everything turns orange
       ('r.PathTracing.ProgressDisplay','0'),('r.PathTracing.Denoiser','1'),
       ('r.PathTracing.SamplesPerPixel',str(SAMPLES)))
CV=u.SystemLibrary
job=None;key_down=False;button=None;last=None      # last: path of the newest picture

def say(w,t,s=4.):CV.print_string(w,t,True,False,u.LinearColor(1,1,1,1),s)

def label(study):
    """U02 2026-12-21 14-11 Clear. The real number of the home, from the list of homes; the floor when there is none."""
    floor=int(study.clock.get_editor_property('Floor'));home=u.HighriseHomesLibrary.home_number(study.world,str(study.panel.get_editor_property('CurUnit')),floor) or f'Floor {floor}';g=study.sun.get_editor_property
    m=round(g('SolarTime')*60)%1440
    return f"{home} 2026-{g('Month'):02d}-{g('Day'):02d} {m//60:02d}-{m%60:02d} {study.weathers[study.sky][0]}"

def free(name):
    os.makedirs(OUT,exist_ok=True);n=1
    while True:
        p=os.path.join(OUT,name+(f' ({n})' if n>1 else '')+'.png')
        if not os.path.exists(p):return p
        n+=1

class Photo:
    def __init__(self,study,width=WIDTH,height=HEIGHT,samples=SAMPLES,path=None,keep=False):
        self.study,self.world,self.samples=study,study.world,samples;self.pc=u.GameplayStatics.get_player_controller(self.world,0)
        v=u.WidgetLayoutLibrary.get_viewport_size(self.world);k=max(width/v.x,height/v.y);self.size=(2*round(v.x*k/2),2*round(v.y*k/2))
        self.lamps=float(getattr(study,'lamps',0.) or 0.);self.samples*=LAMP_SAMPLES if self.lamps>.05 else 1
        self.path=path or free(label(study));self.tmp=tempfile.mkdtemp(prefix='highrise-photo-');self.keep=keep;self.undo=[];self.steps=self.run();self.due=0.
    def cmd(self,c):CV.execute_console_command(self.world,c,self.pc)
    def put(self,k,v):
        old=CV.get_console_variable_string_value(k);self.undo.append(lambda:self.cmd(f'{k} {old}'));self.cmd(f'{k} {v}')
    def shot(self,name,frames):
        p=os.path.join(self.tmp,name+'.png').replace('\\','/');self.cmd(f'r.HighResScreenshotDelay {frames}');self.cmd('HighResShot %dx%d filename="%s"'%(*self.size,p))      # the screen stands still while it is made
        end=time.monotonic()+300
        while not os.path.exists(p):
            if time.monotonic()>end:raise RuntimeError('no picture: '+name)
            yield .1
        yield .2
    def run(self):
        t0=time.monotonic();w=self.world;say(w,'Taking a picture. The screen stands still for about %s.'%('two minutes, because the lamps are on' if self.samples>250 else 'a minute'),2.);yield .7
        pc=self.pc;pc.set_ignore_move_input(True);pc.set_ignore_look_input(True);self.undo.append(lambda:(pc.set_ignore_move_input(False),pc.set_ignore_look_input(False)))
        self.cmd('DisableAllScreenMessages');self.undo.append(lambda:self.cmd('EnableAllScreenMessages'))
        self.put('r.HighResScreenshotDelay',8);self.put('r.ScreenPercentage',100);yield .3      # never pause the game here: that starts the exact picture again in every frame
        yield from self.shot('live',48)
        mat=u.load_asset(MASK);vol=self.study.volume
        if mat:
            vol.add_or_update_blendable(mat,1.);self.undo.append(lambda:vol.add_or_update_blendable(mat,0.));yield .1
            yield from self.shot('mask',3);vol.add_or_update_blendable(mat,0.)
        fog=self.study.mist
        if fog is not None and fog.is_visible():fog.set_visibility(False);self.undo.append(lambda:fog.set_visibility(True))
        puffs=self.study.puffs                              # the low cloud layer only exists for the live view
        if puffs is not None:
            c=puffs.static_mesh_component;v=c.is_visible();c.set_visibility(False);self.undo.append(lambda c=c,v=v:c.set_visibility(v))
        for k,v in EXACT:self.put(k,self.samples if k.endswith('SamplesPerPixel') else v)
        self.cmd('viewmode pathtracing');self.undo.append(lambda:self.cmd('viewmode lit'));yield SETTLE
        self.put('r.RayTracing.Nanite.Update',0);yield .5              # frozen: a model that still loads detail would start the picture again in every frame
        yield from self.shot('exact',self.samples+4)
        self.restore();t1=time.monotonic();say(w,'Finishing the picture...',3.)
        env={**os.environ,'PYTHONPATH':LIBS};env.pop('PYTHONHOME',None)
        with open(os.path.join(self.tmp,'mix.log'),'w') as log:
            p=subprocess.Popen(['py','-3',os.path.join(HERE,'u02_photo_mix.py'),self.tmp,self.path,'%.2f'%self.lamps],env=env,stdout=log,stderr=log,creationflags=0x08000000)
        while p.poll() is None:yield .2
        if p.returncode or not os.path.exists(self.path):
            shutil.copyfile(os.path.join(self.tmp,'exact.png'),self.path);u.log_warning('U02 photo mix '+open(os.path.join(self.tmp,'mix.log')).read()[-1500:]);say(w,'Picture saved without colour matching: '+self.path,8.)
        else:say(w,'Picture saved: '+self.path,6.)
        if not self.keep:shutil.rmtree(self.tmp,ignore_errors=True)      # the three shots, about 40 MB
        global last
        last=self.path;u.log('U02 photo %s %dx%d %.0f s, joined in %.0f s'%(self.path,*self.size,t1-t0,time.monotonic()-t1))
    def restore(self):
        while self.undo:
            try:self.undo.pop()()
            except Exception as e:u.log_warning('U02 photo undo '+str(e))
    def step(self):
        """False when finished."""
        if time.monotonic()<self.due:return True
        try:self.due=time.monotonic()+next(self.steps);return True
        except StopIteration:return False
        except Exception:
            u.log_warning('U02 photo '+traceback.format_exc());self.restore();say(self.world,'The picture did not work.',5.);return False

def take(study,**k):
    global job
    if job is None:job=Photo(study,**k)

class Button:
    """A Take picture button at the bottom of the control panel, and the P hint. Added while playing, like the Weather row; the panel asset is not changed."""
    def __init__(self,study):
        r=study.row;root=study.panel.get_path_name()+'.WidgetTree_0.';find=lambda n:u.find_object(None,root+n);box=find('VB');off=r.buttons[0][0]
        like=find('Track_Q');track=r.copy(like,('background','brush_color','padding','horizontal_alignment','vertical_alignment'));r.add(box,r.text(find('L_Qual'),'PICTURE'),find('L_Qual')).set_padding(u.Margin(0,14,0,find('L_Qual').slot.get_editor_property('padding').bottom));r.add(box,track,like)
        size=u.new_object(u.SizeBox,r.tree);size.set_height_override(find('SZ_LAuto').get_editor_property('height_override'));track.set_content(size)
        look,words=r.looks[0];b=r.copy(off,('widget_style','click_method','touch_method'));b.set_editor_property('is_focusable',False);size.set_content(b);b.set_editor_property('widget_style',look['widget_style']);b.set_background_color(look['background_color']);b.set_color_and_opacity(look['color_and_opacity'])
        t=u.new_object(u.TextBlock,r.tree);t.set_text('Take picture');t.set_font(words['font']);t.set_color_and_opacity(words['color_and_opacity']);b.set_content(t);t.slot.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER);t.slot.set_vertical_alignment(u.VerticalAlignment.V_ALIGN_CENTER);t.slot.set_padding(u.Margin())
        b.on_clicked.add_callable(lambda:take(study));self.panel=study.panel;self.button=b
        hints=find('HintRow')
        for like,words_,left in((find('HK3'),KEY,14),(find('HD3'),' picture',0)):
            q=like.slot.get_editor_property('padding');r.add(hints,r.text(like,words_),like).set_padding(u.Margin(q.left+left,q.top,q.right,q.bottom))

def stop():
    """Play ended."""
    global job,button
    if job is not None:job.restore();job=None
    button=None

def tick(study):
    """Every frame: the key, and the next step of a picture that is being made."""
    global job,key_down,button
    if study.row and (button is None or button and button.panel!=study.panel):
        button=False
        try:button=Button(study)
        except Exception as e:u.log_warning('U02 photo button '+str(e))
    pc=u.GameplayStatics.get_player_controller(study.world,0);k=u.Key();k.set_editor_property('key_name',KEY);down=bool(pc and pc.is_input_key_down(k))
    if down and not key_down:take(study)
    key_down=down
    if job is not None and not job.step():job=None
