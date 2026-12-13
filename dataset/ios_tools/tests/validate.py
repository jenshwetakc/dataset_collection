from pathlib import Path
import sys,json,hashlib,compileall
from types import SimpleNamespace
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
import tinycss2
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent))
from ios_tools.generators.data import PAGES,generate_data,apply_state
from validate_css import run as css_check,validate_css

def run():
 css_check();env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True);count=0;duplicates=[]
 for mode,semantic in [('light',{}),('dark',{'background':'#111114','on_background':'#f5f5f7','surface':'#232326','primary':'#b1caff','on_primary':'#102044','border':'#808088'})]:
  css=env.get_template('tools.css').render();rules=tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True)
  assert not [r for r in rules if r.type=='error']
  for page,(_,_,states) in PAGES.items():
   base=generate_data(page);seen={}
   assert base==generate_data(page)
   for state in states:
    data=apply_state(base,state);html=env.get_template(f'pages/{page}.html').render(app_data=data,theme={'mode':mode,'semantic':semantic},system={'time_text':'9:41'})
    soup=BeautifulSoup(html,'html.parser')
    assert soup.select_one('main') and soup.select_one('[data-class="app_bar"]')
    assert len(soup.select('[data-class="icon"]'))>=5
    for b in soup.select('button'):
     if not b.get_text(strip=True):assert b.get('annotate')=='false' and not b.has_attr('data-class')
     if 'filled' in b.get('class',[]) or 'outline' in b.get('class',[]):
      if b.get_text(strip=True):assert b.get('data-button-bounds')=='visible'
    if data['popup_visible']:
     assert soup.select_one('.application')['data-annotation-skip']=='true'
     assert soup.select_one('.sheet')['data-occluder']=='false'
    # Strip state metadata to detect identical visible bodies.
    soup.body.attrs.pop('data-state',None)
    digest=hashlib.sha256(str(soup.body).encode()).hexdigest()
    if digest in seen:duplicates.append([mode,page,seen[digest],state])
    seen[digest]=state;count+=1
 assert compileall.compile_dir(ROOT,quiet=1)
 result={'pages':len(PAGES),'states':sum(len(p[2]) for p in PAGES.values()),'theme_state_renders':count,'css_regression':'passed','structural_annotation_checks':'passed','duplicate_bodies':duplicates,'browser_visual_verification':'not run; Chromium unavailable'}
 assert not duplicates, duplicates
 (ROOT/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return duplicates
if __name__=='__main__':run()
