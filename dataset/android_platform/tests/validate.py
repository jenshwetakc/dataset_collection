from pathlib import Path
import sys,json,compileall
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from android_platform.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[{'id':'wifi','icon':'wifi'},{'id':'battery','icon':'battery_full'}]}
theme={'semantic':{'background':'#f8f9ff','on_background':'#1f1f1f','surface':'#edf2fa','primary':'#1967d2','on_primary':'#fff','border':'#747775'}}
count=0
for page,(_,layout,states) in PAGES.items():
 b=generate_data(page);assert b['profile']==generate_data(page)['profile'];assert b['profile']!=generate_data(page,1)['profile']
 for state in states:
  d=apply_state(b,state);html=E.get_template('pages/'+page+'.html').render(app_data=d,system=system,theme=theme);soup=BeautifulSoup(html,'html.parser')
  if d['popup_visible']:
   assert soup.select_one('.application')['data-annotation-skip']=='true'
   assert soup.select_one('.scrim>[role=dialog]')
   assert soup.select_one('.scrim')['data-occluder']=='false'
  for button in soup.select('button.icon-only'):
   assert button.get('annotate')=='false' and not button.has_attr('data-class');assert button.select_one('[data-class=icon]')
  for button in soup.select('button.filled,button.outline'):
   if 'icon-only' not in button['class']:assert button.get('data-class')=='button'
  if d['app'] in ['system','installer']:assert not soup.select('.ad')
  if state=='sort_size':assert [f['size'] for f in d['files']]==sorted([f['size'] for f in d['files']],reverse=True)
  if state=='images':assert all(f['ext']=='jpg' for f in d['files'])
  if state=='empty':assert not d['files']
  assert all(el.get('data-occluder')=='false' for el in soup.select('[role=dialog]'))
  count+=1
assert compileall.compile_dir(R,quiet=1)
result={'pages':len(PAGES),'states_rendered_strict':count,'faker_reproducibility':'passed','button_structure':'passed','modal_background_suppression':'passed','security_surfaces_ad_free':'passed','file_filters_and_sorting':'passed','python_compilation':'passed','browser_geometry':'not performed','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
