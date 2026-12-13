from pathlib import Path
import sys,json,compileall
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from android_workspace.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[{'id':'wifi','icon':'wifi'},{'id':'battery','icon':'battery_full'}]}
theme={'semantic':{'background':'#f8f9ff','on_background':'#1f1f1f','surface':'#edf2fa','primary':'#1967d2','on_primary':'#fff','border':'#747775'}}
font_names=set(TTFont(R/'assets/symbols.ttf').getGlyphOrder());missing=set();count=0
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
  for icon in soup.select('.symbol'):
   if icon.text.strip() not in font_names:missing.add(icon.text.strip())
  if d['app'] in ['settings','recorder'] or layout in ['safe','trash','folder','details']:assert not soup.select('.ad')
  if layout not in ['safe','trash']:assert all(not x['safe'] and not x['trashed'] for x in d['files'])
  if layout=='safe' and state in ['locked','pin_error','unlock_dialog']:assert not soup.select('.file-row')
  if layout=='safe':assert not soup.select('[data-semantic=share_file],[data-semantic=backup_file]')
  if state=='sort_duration':assert [x['duration_seconds'] for x in d['files']]==sorted([x['duration_seconds'] for x in d['files']],reverse=True)
  if state=='sort_name':assert [x['name'] for x in d['files']]==sorted(x['name'] for x in d['files'])
  count+=1
assert not missing, 'Unsupported font icons: '+str(missing)
assert '.setting>span:first-child{flex:1}' not in (R/'templates/style.css').read_text()
assert compileall.compile_dir(R,quiet=1)
result={'pages':len(PAGES),'states_rendered_strict':count,'faker_reproducibility':'passed','button_annotation_structure':'passed','modal_background_suppression':'passed','private_file_filters':'passed','ad_free_native_surfaces':'passed','icon_font_glyphs':'passed','python_compilation':'passed','browser_geometry':'not performed','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
