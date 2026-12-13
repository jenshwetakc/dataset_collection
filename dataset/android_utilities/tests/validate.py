import sys,json,compileall
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from android_utilities.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[{'id':'wifi','icon':'wifi'},{'id':'battery','icon':'battery_full'}]}
theme={'semantic':{'background':'#f8f9ff','on_background':'#1f1f1f','surface':'#edf2fa','primary':'#1967d2','on_primary':'#fff','border':'#747775'}}
count=0;digests={}
for page,(_,layout,states) in PAGES.items():
 b=generate_data(page);assert b['profile']==generate_data(page)['profile'];assert b['profile']!=generate_data(page,1)['profile']
 for state in states:
  d=apply_state(b,state);html=E.get_template('pages/'+page+'.html').render(app_data=d,system=system,theme=theme)
  soup=BeautifulSoup(html,'html.parser');assert bool(soup.select('[role=dialog]'))==d['popup_visible']
  if d['popup_visible']:assert soup.select_one('.application')['data-annotation-skip']=='true'
  for button in soup.select('button.icon-only'):
   assert button.get('annotate')=='false' and not button.has_attr('data-class');assert button.select_one('[data-class=icon]')
  for button in soup.select('button.filled,button.outline'):
   if not 'icon-only' in button['class']:assert button.get('data-class')=='button'
  assert not soup.select('.symbol [data-class=button]')
  assert not d['ads'] or layout in ['agenda','history','world','tasks']
  count+=1
assert compileall.compile_dir(R,quiet=1)
result={'pages':len(PAGES),'states':count,'strict_templates':'passed','faker_reproducibility':'passed','icon_only_policy':'passed','filled_outline_policy':'passed','modal_suppression':'passed','python_compile':'passed','browser_geometry':'not performed; validate on the rendering host','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
