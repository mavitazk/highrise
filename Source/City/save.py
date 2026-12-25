"""Applies -Swaps=file.json to the open map and saves it as -As=v109 in /Game/Drafts (must be new). Everything already in the map must stay exactly as it was, except the city pieces named in the file."""
import unreal as u,os,sys,re,json,traceback
S='C:/Users/you/Documents/ChatGPT/Highrise/Source/City';sys.path[:0]=[S,S+'/../Units/U03'];cl=u.SystemLibrary.get_command_line()
f,n=(re.search('-'+k+r'=([\w.]+)',cl).group(1) for k in('Swaps','As'))
try:
 import swaps,stages
 M='/Game/Drafts/'+n;assert not u.EditorAssetLibrary.does_asset_exist(M),M+' exists'
 E=u.get_editor_subsystem(u.EditorActorSubsystem);snap=lambda:{a.get_path_name().split('.')[-1]:json.dumps(stages.state(a),default=str) for a in E.get_all_level_actors()}
 b=snap();added=swaps.apply(S+'/'+f);a=snap();named={k for k in json.load(open(S+'/'+f)) if not k.startswith('shade:')}
 ch=[k for k in b if a.get(k)!=b[k]];lab={k:json.loads(b[k])[0] for k in ch};assert set(lab.values())<=named,lab
 assert len(a)-len(b)==len(added);w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert u.EditorLoadingAndSavingUtils.save_map(w,M);print('B saved',M,'kept',len(b),'changed',sorted(lab.values()),'added',added)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
