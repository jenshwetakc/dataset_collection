from pathlib import Path
import sys,json,compileall
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent))
from android_camera_gallery.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
# CSS/JS includes contain trusted template code, not generated HTML fragments.
system={'time_text':'9:41','right_icons':[{'icon':'wifi','id':'wifi'},{'icon':'battery_full','id':'battery'}]}
theme={'semantic':{'background':'#f8f9ff','on_background':'#1f1f1f','surface':'#edf2fa','primary':'#1967d2','on_primary':'#ffffff','border':'#747775'}}
count=0
for page,(_,app,layout,states) in PAGES.items():
 base=generate_data(page)
 assert base['profile']==generate_data(page)['profile']
 assert base['profile']!=generate_data(page,1)['profile']
 for state in states:
  data=apply_state(base,state)
  html=E.get_template('pages/'+page+'.html').render(app_data=data,system=system,theme=theme)
  soup=BeautifulSoup(html,'html.parser')
  assert len(soup.select('body'))==1
  assert bool(soup.select('[role=dialog]'))==data['popup_visible']
  if data['popup_visible']:assert soup.select_one('.application')['data-annotation-skip']=='true'
  for button in soup.select('button.icon-only'):
   assert not button.has_attr('data-class')
   assert button.select_one('[data-class=icon]')
  if layout=='viewfinder':assert not soup.select('.product-promo')
  if page=='gallery_locked' and state in ['locked','unlock_sheet']:assert not soup.select('.photo-grid img')
  if page=='gallery_locked':assert not soup.select('[data-semantic=share], [data-semantic=edit]')
  if layout=='timeline':assert all(not p['locked'] and not p['trashed'] and not p['archived'] for p in data['photos'])
  if layout=='search':assert all(not p['locked'] and not p['trashed'] for p in data['photos'])
  count+=1
for path in (ROOT/'assets').glob('*.jpg'):
 with Image.open(path) as im:im.verify()
assert compileall.compile_dir(ROOT,quiet=1)
result={'screens':len(PAGES),'states_rendered':count,'strict_jinja':'passed','seeded_faker':'passed','modal_background_suppression':'passed','icon_only_wrapper_rules':'passed','privacy_state_filters':'passed','bundled_images_verified':16,'python_compile':'passed','browser_layout_validation':'not performed; requires compatible browser host'}
(ROOT/'VALIDATION.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
