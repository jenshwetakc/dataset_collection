"""Verify computed CSS and modal containment locally; creates no screenshots."""
from pathlib import Path
import sys,importlib,argparse
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent))
data=importlib.import_module(ROOT.name+'.generators.data')
CASES = [('settings_home', 'overview'), ('notes_editor', 'overview'), ('notes_locked', 'unlock_note_dialog'), ('findmy_devices', 'no_location')]
def main():
 p=argparse.ArgumentParser();p.add_argument('--executable-path');args=p.parse_args()
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
 theme={'semantic':{'background':'#f2f2f7','on_background':'#1c1c1e','surface':'#ffffff','primary':'#007aff','on_primary':'#fff','border':'#8e8e93'}}
 checked=0
 with sync_playwright() as pw:
  launch={'headless':True}
  if args.executable_path:launch['executable_path']=args.executable_path
  browser=pw.chromium.launch(**launch)
  try:
   for width,height in [(320,568),(390,844),(1366,768)]:
    page=browser.new_page(viewport={'width':width,'height':height})
    try:
     for name,state in CASES:
      d=data.apply_state(data.generate_data(name),state)
      html=env.get_template('pages/'+name+'.html').render(app_data=d,system={'time_text':'9:41','right_icons':[]},theme=theme)
      page.set_content(html,wait_until='load')
      result=page.evaluate("""()=>{const status=document.querySelector('.ios-status'),icon=status.querySelector('.icon'),r=icon.getBoundingClientRect(),s=status.getBoundingClientRect(),sheet=document.querySelector('.sheet');return{font:getComputedStyle(document.body).fontFamily,statusDisplay:getComputedStyle(status).display,statusHeight:s.height,iconWidth:r.width,iconHeight:r.height,sheet:sheet?(()=>{const b=sheet.getBoundingClientRect();return{top:b.top,bottom:b.bottom,left:b.left,right:b.right}})():null}}""")
      assert result['statusDisplay']=='flex',(name,state,result)
      assert abs(result['statusHeight']-42)<1,(name,state,result)
      assert 0<result['iconWidth']<=22 and 0<result['iconHeight']<=22,(name,state,result)
      assert 'Times New Roman' not in result['font'],(name,state,result)
      if d['popup_visible']:
       b=result['sheet'];assert b and b['top']>=-1 and b['bottom']<=height+1 and b['left']>=-1 and b['right']<=width+1,(name,state,result)
      checked+=1
    finally:page.close()
  finally:browser.close()
 print('Computed-style checks passed:',checked,'page/state/viewport cases; no screenshots generated')
if __name__=='__main__':main()
