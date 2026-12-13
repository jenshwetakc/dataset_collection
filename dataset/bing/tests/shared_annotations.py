"""Optional exported-box checks against the installed common extractor."""
import asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import run_checks as checks
from social_media.common.all_common import extract_annotations
async def main():
 from playwright.async_api import async_playwright
 env=checks.Environment(loader=checks.FileSystemLoader(checks.ROOT/'templates'),undefined=checks.StrictUndefined,autoescape=True)
 results=[]
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True)
  page=await browser.new_page()
  for name,state,w,h in [('web','standard',1366,900),('maps','places',320,800),('images','image_dialog',320,800),('web','feedback_dialog',3840,2160)]:
   await page.set_viewport_size({'width':w,'height':h})
   data=checks.g.apply_state(checks.g.generate_data(0,name),state)
   await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()))
   await page.evaluate('document.fonts.ready')
   annotations=await extract_annotations(page,w,h,1)
   assert annotations,(name,state)
   by={a['semantic']:a for a in annotations}
   if name=='web' and state=='standard':
    assert by['header_rewards']['class']=='button'
    assert by['header_rewards_icon']['class']=='icon'
    for key in ['header_rewards','signin_hit_target','web_top_ad_action_hit_target','expand_answer']:
     box=await page.locator('[data-semantic="'+key+'"]').bounding_box()
     assert key in by,key
     for dim in ['x','y','width','height']:assert abs(box[dim]-by[key]['bbox_css'][dim])<1,(key,dim)
    wrapper=await page.locator('[data-semantic="header_rewards_hit_target"]').bounding_box()
    assert by['header_rewards']['bbox_css']['width']<wrapper['width']
    assert by['header_menu_icon']['class']=='icon'
    assert 'header_menu_hit_target' not in by
   if state.endswith('dialog'):
    assert not any(a['class'] in ['app_bar','status_bar','navigation_bar','logo'] for a in annotations)
    assert any(a['class']=='dialog' for a in annotations)
    if name=='images':assert by['dialog_selected_media']['class']=='image'
   results.append({'page':name,'state':state,'viewport':[w,h],'annotations':len(annotations)})
  await browser.close()
 print(json.dumps(results,indent=2))
if __name__=='__main__':asyncio.run(main())
