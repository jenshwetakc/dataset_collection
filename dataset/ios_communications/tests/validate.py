from pathlib import Path
import sys,json,compileall
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from ios_communications.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[]}
theme={'semantic':{'background':'#f2f2f7','on_background':'#1c1c1e','surface':'#fff','primary':'#007aff','on_primary':'#fff','border':'#8e8e93'}}
count=0
for page,(_,layout,states) in PAGES.items():
 b=generate_data(page);assert b['hero']==generate_data(page)['hero'];assert b['hero']!=generate_data(page,1)['hero']
 for state in states:
  d=apply_state(b,state);html=E.get_template('pages/'+page+'.html').render(app_data=d,system=system,theme=theme);soup=BeautifulSoup(html,'html.parser')
  assert len(soup.select('.ios-status'))==1
  if d['popup_visible']:
   assert soup.select_one('.application')['data-annotation-skip']=='true';assert soup.select_one('.sheet-scrim>[role=dialog]')
   assert soup.select_one('.sheet-scrim')['data-occluder']=='false'
  for button in soup.select('button.icon-only'):
   assert button.get('annotate')=='false' and not button.has_attr('data-class');assert button.select_one('[data-class=icon]')
  for button in soup.select('button.filled,button.outline'):
   if 'icon-only' not in button['class']:assert button.get('data-class')=='button'
  for icon in soup.select('svg.icon'):
   assert icon.select('path,circle,rect,g');assert icon.get('viewbox')=='0 0 24 24'
  if d['app'] in ['phone','contacts','facetime']:assert not soup.select('.business-message')
  if layout=='calls':assert len(soup.select('.nav-tab'))==3
  if layout=='recents':assert len(soup.select('.nav-tab'))==5
  if layout in ['thread','group_thread','compose']:assert soup.select_one('.message-composer')['data-occluder']=='true'
  if state=='missed':assert all(x['missed'] for x in d['calls'])
  if state=='empty':assert not d['people'] and not d['threads'] and not d['calls']
  count+=1
from validate_css import run as validate_css
validate_css()
assert compileall.compile_dir(R,quiet=1)
result={'css_regression':'passed','svg_size_fallback':'22x22 attributes','pages':len(PAGES),'states_rendered_strict':count,'faker_reproducibility':'passed','button_structure':'passed','svg_icon_paths':'passed','modal_suppression':'passed','phone_layout_navigation':'passed','composer_occlusion_flags':'passed','native_call_screens_ad_free':'passed','python_compile':'passed','browser_geometry':'not performed','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
