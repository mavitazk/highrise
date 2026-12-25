"""City/capture.py with extra items for -List, to try clouds. Saves nothing.  c:Name=1.2 a number of the cloud material | cv:Name=r/g/b/a a color or 4 numbers | lay:bottom/height in km | vs:2 finer steps through the clouds | c0 back to today's clouds"""
BASE='/Game/U02Study/F/MI_U02_CloudClear'
p='C:/Users/you/Documents/ChatGPT/Highrise/Source/City/capture.py';s=open(p,encoding='utf-8').read()
a="  if n[:2]=='p:':";assert s.count(a)==1
s=s.replace(a,"""  if n[:1]=='w' and hasattr(live.study,'tryc'):live.study.bind();live.study.cloud.set_material(live.study.clear['material'] if live.study.clear else u.load_asset(BASE));del live.study.tryc
  if n=='cn':m=u.load_asset(BASE);L_=u.MaterialEditingLibrary;print('B names',[str(x) for x in L_.get_scalar_parameter_names(m)],{str(x):[round(getattr(L_.get_material_instance_vector_parameter_value(m,x),k),3) for k in 'rgba'] for x in L_.get_vector_parameter_names(m)});continue
  if n[:3]=='vs:':live.study.bind();live.study.cloud.set_editor_property('view_sample_count_scale',float(n[3:]));print('B samples',n);yield .5;continue
  if n=='c0' or n[:2]=='c:' or n[:3] in('cv:','lay'):
   st=live.study;st.bind()
   if n=='c0' or not hasattr(st,'tryc') or st.tryc[0]!=st.sky:
    m=u.MaterialLibrary.create_dynamic_material_instance(w,u.load_asset(BASE))
    if st.overcast:[m.set_scalar_parameter_value(q,x) for q,x in live.OVERCAST['scalars'].items()]
    st.tryc=(st.sky,m);lay=live.OVERCAST['layer'] if st.overcast else (1.6,3.5);st.cloud.set_layer_bottom_altitude(lay[0]);st.cloud.set_layer_height(lay[1])
   m=st.tryc[1]
   if n[:2]=='c:':q,x=n[2:].split('=');m.set_scalar_parameter_value(q,float(x))
   if n[:3]=='cv:':q,x=n[3:].split('=');m.set_vector_parameter_value(q,u.LinearColor(*map(float,x.split('/'))))
   if n[:3]=='lay':q,x=n[4:].split('/');st.cloud.set_layer_bottom_altitude(float(q));st.cloud.set_layer_height(float(x))
   st.cloud.set_material(m);yield .2;continue
"""+a)
s=s.replace("m=re.search('-'+k+r'=([","m=None\n for m in re.finditer('-'+k+r'=([").replace("+=@:]+)',cl);return","+=@:]+)',cl):pass\n return")
exec(compile(s,p,'exec'),dict(globals(),__file__=p))
