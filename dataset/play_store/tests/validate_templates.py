"""Run without the external common renderer: python play_store/tests/validate_templates.py."""
from pathlib import Path
import ast,importlib.util,json,subprocess,tempfile
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from bs4 import BeautifulSoup
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('play_store_data',ROOT/'generators/data.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
roles={'primary':'#0b6b3a','on_primary':'#ffffff','primary_container':'#c4eed0','on_primary_container':'#062e16','background':'#ffffff','on_background':'#202124','surface':'#ffffff','on_surface':'#202124','surface_variant':'#f1f3f4','on_surface_variant':'#3c4043','text_secondary':'#5f6368','border':'#9aa0a6','border_subtle':'#e8eaed','icon':'#3c4043'}
system={'time_text':'09:41','right_icons':[{'icon':'wifi','id':'wifi'}]}
e=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
for p in ROOT.rglob('*.py'):ast.parse(p.read_text())
images=0
for p in (ROOT/'assets').rglob('*.webp'):
 with Image.open(p) as image:image.verify();images+=1
states=0
for page in m.PAGES:
 base=m.generate_data(page)
 assert base['reviews']==m.generate_data(page)['reviews'], 'Faker must be deterministic'
 assert base['reviews']!=m.generate_data(page,1)['reviews'], 'Samples must vary'
 assert len({review['name'] for review in base['reviews']})>20
 for state in m.PAGES[page][2]:
  d=m.apply_state(base,state)
  html=e.get_template(f'pages/{page}.html').render(app_data=d,theme={'semantic':roles},system=system)
  soup=BeautifulSoup(html,'html.parser')
  for el in soup.select('[data-class]'):assert el.get('data-semantic'),str(el)[:100]
  for button in soup.select('button.icon-only'):assert not button.get('data-class') and not button.select('[data-class="button"]')
  if d['popup_visible']:
   assert soup.select_one('.shell')['data-annotation-skip']=='true'
   assert soup.select_one('.dialog')['data-occluder']=='false'
   assert not soup.select('.dialog .list-row[data-class="card"]')
   assert soup.select_one('.mouse-pointer.popup-pointer')
  if states==0:
   with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as tmp:
    tmp.write(soup.select_one('script').string);tmp.flush()
    try:subprocess.run(['node','--check',tmp.name],check=True,capture_output=True)
    except FileNotFoundError:pass
  states+=1
print(json.dumps({'states_rendered':states,'images_verified':images,'python_syntax':'passed','annotated_elements_have_semantic_seeds':'passed','icon_only_wrappers':'passed','popup_markup':'passed','faker_reproducibility':'passed','javascript_syntax':'passed if Node available','browser_geometry':'not checked by this script'},indent=2))
