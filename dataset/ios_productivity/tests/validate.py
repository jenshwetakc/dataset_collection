from pathlib import Path
import sys,json,compileall
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
from ios_productivity.generators.data import PAGES,generate_data,apply_state
E=Environment(loader=FileSystemLoader(R/'templates'),undefined=StrictUndefined,autoescape=True)
system={'time_text':'9:41','right_icons':[]}
theme={'semantic':{'background':'#f2f2f7','on_background':'#1c1c1e','surface':'#fff','primary':'#007aff','on_primary':'#fff','border':'#8e8e93'}}
count=0
for page,(_,layout,states) in PAGES.items():
 b=generate_data(page);assert b['hero_memo']==generate_data(page)['hero_memo'];assert b['hero_memo']!=generate_data(page,1)['hero_memo']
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
  if d['app']=='memos' or layout=='wallet_payment':assert not soup.select('.offer-card')
  if layout=='shortcuts_editor':assert len(soup.select('.workflow-action'))==16
  if layout=='shortcuts_actions':assert soup.select('.action-list-row')
  if layout=='wallet_home':
   for stack in soup.select('.stack-item')[:-1]:assert stack.get('data-class')=='card' and not stack.select_one('.payment-card').has_attr('data-class')
  if state=='pending':assert all(t['pending'] for t in d['transactions'])
  if state=='refunds':assert all(t['refund'] for t in d['transactions'])
  if layout!='memos_deleted':assert all(not m['deleted'] for m in d['memos'])
  assert d['weekly_total']==f"${sum(d['weekly_spend'])/100:,.2f}"
  count+=1
from validate_css import run as validate_css
validate_css()
assert compileall.compile_dir(R,quiet=1)
result={'css_regression':'passed','svg_size_fallback':'22x22 attributes','pages':len(PAGES),'states_rendered_strict':count,'faker_reproducibility':'passed','button_structure':'passed','svg_paths':'passed','modal_suppression':'passed','wallet_stack_annotation_structure':'passed','transaction_filters_and_chart_total':'passed','workflow_structure':'passed','native_recording_payment_ad_free':'passed','python_compile':'passed','browser_geometry':'not performed','preview_created':False}
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
