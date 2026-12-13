"""Optional integration checks; run after installing under social_media.
Uses the user's installed extractor; does not provide a common_renderer.
"""
import asyncio
import json
import sys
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
   for name,state,w,h in [('feed','recommended',1366,900),('search','filters_drawer',320,800),('publication','citation_dialog',390,844),('settings','cookie_dialog',3840,2160)]:
    await page.set_viewport_size({'width':w,'height':h})
    data=checks.g.apply_state(checks.g.generate_data(0,name),state)
    await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()))
    await page.evaluate('document.fonts.ready')
    annotations=await extract_annotations(page,w,h,1)
    assert annotations,(name,state,'no annotations')
    by={a['semantic']:a for a in annotations}
    if not data['popup_visible']:
     assert by['top_1']['class']=='button'
     assert by['notifications_icon']['class']=='icon'
     assert 'notifications_hit_target' not in by
     for key in ['top_1','add_research_hit_target','notifications_icon']:
      assert key in by,key
      dom=await page.locator('[data-semantic="'+key+'"]').bounding_box()
      for dimension in ['x','y','width','height']:
       assert abs(dom[dimension]-by[key]['bbox_css'][dimension])<1,(key,dimension)
     plain=await page.locator('[data-semantic="top_1_hit_target"]').bounding_box()
     assert by['top_1']['bbox_css']['width']<plain['width']
    else:
     allowed=set(await page.locator('[role="dialog"] [data-semantic],[role="dialog"][data-semantic]').evaluate_all('(els)=>els.map(e=>e.getAttribute("data-semantic"))'))
     assert all(a['semantic'] in allowed for a in annotations),'popup background annotation leaked'
     assert any(a['class'] in ['dialog','bottom_sheet'] for a in annotations)
     assert by['popup_close_icon']['class']=='icon'
     assert 'popup_close_hit_target' not in by
    results.append(dict(page=name,state=state,viewport=[w,h],annotations=len(annotations)))
  finally:
   await browser.close()
 print(json.dumps(results,indent=2))
if __name__=='__main__':asyncio.run(main())
