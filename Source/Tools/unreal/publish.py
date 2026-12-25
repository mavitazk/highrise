"""Makes a draft the current apartment. Only after the owner approves it.
bash ue.sh "$(pwd -W)/publish.py" "-Draft=109 -Name=new_sofa" now
The apartment that was current goes to /Game/History/v<its number>_<date>_<name>; the draft becomes /Game/Highrise. The draft file itself stays until you remove it. -Test=1 does the same into /Game/Drafts/test_... and leaves the real ones alone."""
import unreal as u,re,os,datetime,traceback
cl=u.SystemLibrary.get_command_line();arg=lambda k:(re.search('-'+k+r'=(\w+)',cl) or ['',''])[1]
try:
 N=os.path.join(os.path.dirname(os.path.abspath(__file__)),'version.txt');now=int(open(N).read());d,name,test=arg('Draft'),arg('Name'),arg('Test')=='1';A=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 count=lambda:len(u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors())
 src='/Game/Drafts/v'+d;hist='/Game/%s/v%d_%s_%s'%('Drafts/test_History' if test else 'History',now,datetime.date.today().strftime('%Y_%m_%d'),name);cur='/Game/Drafts/test_Highrise' if test else '/Game/Highrise'
 assert d and name,'give -Draft and -Name';assert A.does_asset_exist(src),src+' not found';assert int(d)>now or test,'the draft is not newer than the current v%d'%now;assert not A.does_asset_exist(hist),hist+' exists'
 assert L.load_level('/Game/Highrise');a=count();assert u.EditorLoadingAndSavingUtils.save_map(W(),hist);assert L.load_level(hist) and count()==a,'the copy in History is not complete';print('B kept',hist,a,'pieces')
 assert L.load_level(src);b=count();assert u.EditorLoadingAndSavingUtils.save_map(W(),cur);assert L.load_level(cur) and count()==b,'the new current version is not complete';print('B current',cur,'from',src,b,'pieces')
 if not test:open(N,'w').write(d+'\n')
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
