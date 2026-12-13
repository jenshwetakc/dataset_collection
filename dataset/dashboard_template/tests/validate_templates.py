"""Run after placing this package in social_media/; no browser required."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
from social_media.dashboard_simulators.generators.pages_generator import PAGE_STATES,generate_data,apply_state
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.classes import ANNOTATION_CLASSES

def main():
 env=Environment(loader=FileSystemLoader(Path(__file__).resolve().parents[1]/'templates'),undefined=StrictUndefined,autoescape=True)
 count=0
 for page,states in PAGE_STATES.items():
  base=generate_data(0,page)
  theme=generate_accessible_theme(seed=base['seed'],mode=base['preferred_mode'])
  for state in states:
   data=apply_state(base,state)
   for style in ['android','ios','windows','macos','ubuntu']:
    html=env.get_template('dashboard.html').render(app_data=data,theme=theme,system=generate_system_data(style=style,icon_density='full'))
    soup=BeautifulSoup(html,'html.parser')
    for el in soup.select('[data-class]'):assert el['data-class'] in ANNOTATION_CLASSES,(page,state,el['data-class'])
    for el in soup.select('button,input,textarea'):assert el.get('data-class'),(page,state,str(el))
    for el in soup.select('input[type="checkbox"]'):assert el['data-class']=='checkbox'
    for el in soup.select('.material-symbols-rounded'):assert el.get('data-class') in {'icon','system_icon'}
    if data['popup_visible']:
     dialog=soup.select_one('[role="dialog"]');assert dialog and not dialog.find_parent(attrs={'data-annotation-skip':'true'})
     for el in soup.select('[data-class]'):assert el is dialog or dialog in el.parents or el.get('data-annotation-skip')=='true' or el.find_parent(attrs={'data-annotation-skip':'true'}),(page,state)
    count+=1
 print(f'PASS: {count} template/platform combinations')
if __name__=='__main__':main()
