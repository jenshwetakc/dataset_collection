"""Validate all pre-rendered themes, including every icon-only wrapper."""
from pathlib import Path
from bs4 import BeautifulSoup

def main():
 root=Path(__file__).resolve().parents[1]/'previews'
 count=0
 for f in sorted(root.glob('*.html')):
  if f.name=='index.html':continue
  soup=BeautifulSoup(f.read_text(),'html.parser')
  for i in soup.select('.material-symbols-rounded'):assert i.get('data-class') in {'icon','system_icon'},(f.name,'missing icon annotation')
  for b in soup.select('button.btn'):
   c=b.select_one('.button-content');assert c is not None
   if 'icon-only' in b['class']:
    assert b['data-annotate']=='false' and not b.has_attr('data-class') and not c.has_attr('data-class'),(f.name,'duplicate icon-only wrapper')
    assert c.select_one('[data-class="icon"]')
   elif 'plain' in b['class']:
    assert b['data-annotate']=='true' and not b.has_attr('data-class') and c['data-class']=='button' and c['data-button-bounds']=='content'
   else:assert b['data-class']=='button' and b['data-button-bounds']=='visible' and not c.has_attr('data-class')
  for b in soup.select('button'):
   # Custom wrappers such as breakpoint toggles also follow icon-only rules.
   if b.select_one('[data-class="icon"]') and not b.get_text(strip=True).replace(b.select_one('[data-class="icon"]').get_text(strip=True),'').strip():
    assert b.get('data-annotate')=='false' and not b.has_attr('data-class'),(f.name,str(b))
  for e in soup.select('input,textarea'):assert e.has_attr('data-class')
  for e in soup.select('input[type="checkbox"]'):assert e['data-class']=='checkbox'
  dialog=soup.select_one('[role="dialog"]')
  if dialog:
   assert not dialog.find_parent(attrs={'data-annotation-skip':'true'})
   for e in soup.select('[data-class]'):assert e is dialog or dialog in e.parents or e.get('data-annotation-skip')=='true' or e.find_parent(attrs={'data-annotation-skip':'true'}),(f.name,'modal background incorrectly included')
  count+=1
 print(f'PASS {count} previews: content bounds, visible bounds, icon preservation, checkboxes, modal exclusion')
if __name__=='__main__':main()
