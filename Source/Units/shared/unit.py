"""Shared by every script in this folder. -Unit=L10 reads L10.json; nothing about a unit is written in the scripts themselves."""
import unreal as u,os,sys,re,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,\-/+=@:%]+)',cl);return m.group(1) if m else d
C=json.load(open(R+'Source/Units/shared/%s.json'%arg('Unit')));U=C['unit'];HOME=R+C['folder']+'/'
TMP=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/';OUT=TMP+U+'/';os.makedirs(OUT+'checks',exist_ok=True)      # test pictures and records: a temporary folder, never the project
def from_ok(w):
 """Is the open map the one -From names? now = the current apartment, otherwise a number."""
 f=arg('From');n=w.get_path_name().split('.')[0].rsplit('/',1)[1];assert n=='Highrise' if f=='now' else re.fullmatch('v%s(_.*)?'%f,n),n
def draft(n):
 t='/Game/Drafts/v%d'%int(n);assert not u.EditorAssetLibrary.does_asset_exist(t),t+' exists';return t
own=lambda n:n.startswith(tuple(C['own']))
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def stages():
 """The unit's own stage list. It uses U03/stages.py for the work, set to this unit's height and pieces."""
 m=load(R+C['stages'],'unit_stages');assert m.base.Z==C['z'] and m.base.own('Unit_%s_X'%U),'stages.py and %s.json disagree'%U;return m
def record():
 """Every actor of the open map: place, meshes, materials, lights, tags, collision, shadow."""
 b=load(R+'Source/Units/U03/stages.py','snap_base');return {a.get_path_name().split('.')[-1]:b.state(a)+[[[str(c.get_collision_profile_name()) if not c.get_editor_property('use_default_collision') else 'mesh',c.get_editor_property('cast_shadow')] for c in a.get_components_by_class(u.StaticMeshComponent)]] for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
def tag_ok(t):assert re.fullmatch(r'\w+',t),t;return t
