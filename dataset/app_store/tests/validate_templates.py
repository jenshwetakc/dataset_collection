"""Markup validation without the external shared renderer. Run directly with Python."""
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
from PIL import Image
import importlib.util,ast,json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('data',ROOT/'generators/data.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
ENV=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
ROLES={'primary':'#0066cc','on_primary':'#ffffff','primary_container':'#d9e9ff','on_primary_container':'#173552','background':'#ffffff','on_background':'#1d1d1f','surface':'#ffffff','on_surface':'#1d1d1f','surface_variant':'#f2f2f7','on_surface_variant':'#3a3a3c','text_secondary':'#636366','border':'#8e8e93','border_subtle':'#e5e5ea','icon':'#636366'}
SYSTEM={'time_text':'09:41','right_icons':[{'icon':'wifi','id':'wifi'},{'icon':'battery_full','id':'battery'}]}
for file in ROOT.rglob('*.py'):ast.parse(file.read_text())
images=0
for file in (ROOT/'assets').rglob('*.webp'):
 with Image.open(file) as image:image.verify();images+=1
rendered=0;node_checked=False
for page in m.PAGES:
 base=m.generate_data(page)
 assert base['reviews']==m.generate_data(page)['reviews']
 assert base['reviews']!=m.generate_data(page,1)['reviews']
 for state in m.PAGES[page][3]:
  data=m.apply_state(base,state)
  try:html=ENV.get_template(f'pages/{page}.html').render(app_data=data,system=SYSTEM,theme={'semantic':ROLES})
  except Exception as exc:raise RuntimeError(f'{page}/{state}: {exc}') from exc
  soup=BeautifulSoup(html,'html.parser')
  for el in soup.select('[data-class]'):assert el.get('data-semantic'),str(el)[:100]
  for el in soup.select('.icon-only'):assert not el.get('data-class') and not el.select('[data-class="button"]')
  if data['popup_visible']:
   assert soup.select_one('.application')['data-annotation-skip']=='true'
   assert soup.select_one('.sheet')['data-occluder']=='false'
   assert not soup.select('.sheet .notice-row[data-class="card"]')
   assert soup.select_one('.mouse-pointer.over-popup')
  if page=='arcade':assert not soup.select('.ad-mark')
  if page=='search' and state=='results':assert len(soup.select('.ad-mark'))>=2
  assert soup.select_one('.mouse-pointer').get('data-class')=='icon'
  if not node_checked:
   with tempfile.NamedTemporaryFile(mode='w',suffix='.js') as f:
    f.write(soup.select_one('script').string);f.flush()
    try:subprocess.run(['node','--check',f.name],check=True,capture_output=True);node_checked=True
    except FileNotFoundError:pass
  rendered+=1
print(json.dumps({'page_types':len(m.PAGES),'states_rendered':rendered,'images_decoded':images,'python_syntax':'passed','javascript_syntax':'passed' if node_checked else 'Node unavailable','strict_templates':'passed','faker_variation_and_reproducibility':'passed','annotation_markup':'passed','arcade_without_ads':'passed','search_multiple_labeled_ads':'passed','browser_layout':'not checked by this script'},indent=2))
