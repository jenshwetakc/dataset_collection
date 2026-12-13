from pathlib import Path
import sys,json,compileall,hashlib
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from ios_organizer.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[]};theme={'semantic':{'background':'#f2f2f7','on_background':'#1c1c1e','surface':'#fff','primary':'#007aff','on_primary':'#fff','border':'#8e8e93'}}
count=0;duplicates=[]
for page,(_,layout,states) in PAGES.items():
 b=generate_data(page);assert b['hero_note']==generate_data(page)['hero_note'];assert b['hero_note']!=generate_data(page,1)['hero_note'];seen={}
 for state in states:
  d=apply_state(b,state);html=E.get_template('pages/'+page+'.html').render(app_data=d,system=system,theme=theme);soup=BeautifulSoup(html,'html.parser')
  assert len(soup.select('.ios-status'))==1
  if d['popup_visible']:
   assert soup.select_one('.application')['data-annotation-skip']=='true';assert soup.select_one('.sheet-scrim>[role=dialog]');assert soup.select_one('.sheet-scrim')['data-occluder']=='false'
  for button in soup.select('button.icon-only'):
   assert button.get('annotate')=='false' and not button.has_attr('data-class');assert button.select_one('[data-class=icon]')
  for button in soup.select('button.filled,button.outline'):
   if 'icon-only' not in button['class']:assert button.get('data-class')=='button'
  for icon in soup.select('svg.icon'):assert icon.select('path,circle,rect,g')
  if d['app'] in ['settings','findmy']:assert not soup.select('.demo-promotion')
  if layout=='notes_locked' and state!='unlocked':assert not soup.select('.note-document,.note-hero-image,.note-tags')
  for n in d['all_notes']:
   if n['locked']:assert not n['tags'] and not n['image']
  if layout in ['findmy_people','findmy_devices','findmy_items'] and state=='no_location':assert not soup.select('.map-pin,.map-self')
  if not d['popup_visible'] and state!='notification':
   digest=hashlib.sha256(str(soup.select_one('main')).encode()).hexdigest()
   if digest in seen:duplicates.append([page,seen[digest],state])
   else:seen[digest]=state
  count+=1
assert not duplicates, duplicates
from validate_css import run as validate_css
validate_css()
assert compileall.compile_dir(R,quiet=1)
result={'css_regression':'passed','svg_size_fallback':'22x22 attributes','pages':len(PAGES),'states_rendered_strict':count,'faker_reproducibility':'passed','button_structure':'passed','svg_paths':'passed','modal_suppression':'passed','locked_notes_constraints':'passed','no_location_marker_suppression':'passed','native_settings_findmy_ad_free':'passed','python_compile':'passed','duplicate_main_states':duplicates,'browser_geometry':'not performed; Chromium launch failed on build host','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
