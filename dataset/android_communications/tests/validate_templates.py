"""Validate all Phone/Messages states without the external common renderer."""
from pathlib import Path
import ast,importlib.util,json,subprocess,tempfile
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('data',ROOT/'generators/data.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
E=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
roles={'primary':'#1967d2','on_primary':'#fff','primary_container':'#d6e3ff','on_primary_container':'#102b50','background':'#fff','on_background':'#202124','surface':'#fff','on_surface':'#202124','surface_variant':'#edf1fa','on_surface_variant':'#3c4043','text_secondary':'#5f6368','border':'#8e9399','border_subtle':'#e4e7eb','icon':'#4a5260','error':'#b3261e','on_error':'#fff'}
system={'time_text':'09:41','right_icons':[{'id':'wifi','icon':'wifi'},{'id':'battery','icon':'battery_full'}]}
for p in ROOT.rglob('*.py'):ast.parse(p.read_text())
images=0
for p in (ROOT/'assets').glob('*.webp'):
 with Image.open(p) as image:image.verify();images+=1
count=0;js=False
for page in m.PAGES:
 base=m.generate_data(page)
 assert base['contacts']==m.generate_data(page)['contacts']
 assert base['contacts']!=m.generate_data(page,1)['contacts']
 for state in m.PAGES[page][3]:
  d=m.apply_state(base,state)
  try:html=E.get_template(f'pages/{page}.html').render(app_data=d,system=system,theme={'semantic':roles})
  except Exception as exc:raise RuntimeError(f'{page}/{state}: {exc}') from exc
  soup=BeautifulSoup(html,'html.parser')
  for el in soup.select('[data-class]'):assert el.get('data-semantic'),str(el)[:120]
  for el in soup.select('.icon-only'):assert not el.get('data-class') and not el.select('[data-class="button"]')
  if d['popup_visible']:
   assert soup.select_one('.app-shell')['data-annotation-skip']=='true'
   assert soup.select_one('.sheet')['data-occluder']=='false'
   assert not soup.select('.notification-row[data-class="card"]')
  if state=='sms_chat':
   assert not soup.select('.chat-photo,.voice-note,.reaction')
   assert 'End-to-end encrypted' not in html
   assert not soup.select('[data-semantic="read_receipt"]')
  if d['layout']=='business':assert not d['encrypted'] and len(soup.select('.promotion-label'))>=5
  if d['app']=='phone':assert not soup.select('.offer-card')
  if page=='messages_business':assert len({o['company'] for o in d['offers']})==1
  if not js:
   with tempfile.NamedTemporaryFile(mode='w',suffix='.js') as f:
    f.write(soup.select_one('script').string);f.flush()
    try:subprocess.run(['node','--check',f.name],check=True,capture_output=True);js=True
    except FileNotFoundError:pass
  count+=1
print(json.dumps({'pages':len(m.PAGES),'states':count,'decoded_photos':images,'strict_jinja':'passed','python_syntax':'passed','javascript_syntax':'passed' if js else 'Node unavailable','faker_reproducibility_and_variation':'passed','semantic_seeds':'passed','icon_only_wrapper_policy':'passed','sheet_background_skip':'passed','sms_media_and_rcs_indicators':'passed','business_promotions_without_e2ee':'passed','no_phone_banner_ads':'passed','browser_geometry':'not checked by this script'},indent=2))
