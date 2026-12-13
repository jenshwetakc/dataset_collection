"""Optional integration test against the user's installed shared extractor."""
import asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import run_checks as checks
from social_media.common.all_common import extract_annotations
async def main():
 from playwright.async_api import async_playwright
 env=checks.Environment(loader=checks.FileSystemLoader(checks.ROOT/'templates'),undefined=checks.StrictUndefined,autoescape=True)
 results=[]
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(headless=True)
  try:
   page=await browser.new_page()
   for name,state,w,h in [('home','for_you',1366,900),('story','responses_drawer',320,800),('editor','publish_dialog',390,844),('settings','cookie_dialog',3840,2160)]:
    await page.set_viewport_size({'width':w,'height':h})
    data=checks.g.apply_state(checks.g.generate_data(0,name),state)
    await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()))
    await page.evaluate('document.fonts.ready')
    annotations=await extract_annotations(page,w,h,1)
    assert annotations,(name,state,'no annotations')
    by={a['semantic']:a for a in annotations}
    if not data['popup_visible']:
     for key in ['header_write','header_upgrade_hit_target','header_notifications_icon']:
      assert key in by,key
      rect=await page.locator('[data-semantic="'+key+'"]').bounding_box()
      for dim in ['x','y','width','height']:
       assert abs(rect[dim]-by[key]['bbox_css'][dim])<1,(key,dim)
     assert by['header_write']['class']=='button'
     assert by['header_write_icon']['class']=='icon'
     assert 'header_notifications_hit_target' not in by
     hit=await page.locator('[data-semantic="header_write_hit_target"]').bounding_box()
     assert by['header_write']['bbox_css']['width']<hit['width']
    else:
     allowed=set(await page.locator('[role="dialog"] [data-semantic],[role="dialog"][data-semantic]').evaluate_all('(els)=>els.map(e=>e.getAttribute("data-semantic"))'))
     assert all(a['semantic'] in allowed for a in annotations),'popup background annotation leaked'
     assert any(a['class'] in ['dialog','bottom_sheet'] for a in annotations)
     assert by['popup_close_icon']['class']=='icon'
     assert 'popup_close_hit_target' not in by
     if state=='publish_dialog':assert by['publish_preview_image']['class']=='image'
    results.append(dict(page=name,state=state,viewport=[w,h],annotations=len(annotations)))
  finally:await browser.close()
 print(json.dumps(results,indent=2))
if __name__=='__main__':asyncio.run(main())
