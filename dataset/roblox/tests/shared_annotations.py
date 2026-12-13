"""Check exported boxes using the user's existing common extractor."""
import argparse,asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import run_checks as checks
async def main(args):
 if args.extractor_root:sys.path.insert(0,args.extractor_root)
 from social_media.common.all_common import extract_annotations
 from playwright.async_api import async_playwright
 env=checks.Environment(loader=checks.FileSystemLoader(checks.ROOT/'templates'),undefined=checks.StrictUndefined,autoescape=True)
 results=[]
 async with async_playwright() as pw:
  options={'headless':True}
  if args.browser_executable:options.update(executable_path=args.browser_executable,args=['--no-sandbox','--disable-gpu'])
  browser=await pw.chromium.launch(**options)
  try:
   page=await browser.new_page()
   cases=[('home','for_you',1366,1400),('avatar','customize',320,900),('experience','join_dialog',390,844),('marketplace','cart_drawer',320,800),('settings','cookie_dialog',3840,2160),('game_session','paused',1366,900)]
   for name,state,w,h in cases:
    await page.set_viewport_size({'width':w,'height':h})
    data=checks.g.apply_state(checks.g.generate_data(0,name),state)
    await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()))
    await page.evaluate('document.fonts.ready')
    annotations=await extract_annotations(page,w,h,1)
    assert annotations,(name,state,'no annotations')
    by={a['semantic']:a for a in annotations}
    if name=='home':
     for key in ['top_charts','game_play_0_hit_target','header_notifications_icon']:
      assert key in by,key
      rect=await page.locator('[data-semantic="'+key+'"]').bounding_box()
      for dim in ['x','y','width','height']:
       assert abs(rect[dim]-by[key]['bbox_css'][dim])<1,(key,dim)
     assert by['top_charts']['class']=='button'
     assert by['game_play_0_icon']['class']=='icon'
     assert 'header_notifications_hit_target' not in by
     hit=await page.locator('[data-semantic="top_charts_hit_target"]').bounding_box()
     assert by['top_charts']['bbox_css']['width']<hit['width']
     assert by['game_image_0']['class']=='image'
    if data['popup_visible']:
     allowed=set(await page.locator('[role="dialog"] [data-semantic],[role="dialog"][data-semantic]').evaluate_all('(els)=>els.map(e=>e.getAttribute("data-semantic"))'))
     assert all(a['semantic'] in allowed for a in annotations),'popup background annotation leaked'
     assert any(a['class'] in ['dialog','bottom_sheet'] for a in annotations)
     assert by['popup_close_icon']['class']=='icon'
     assert 'popup_close_hit_target' not in by
     if state=='join_dialog':assert by['popup_experience_image']['class']=='image'
     if state=='cart_drawer':assert by['popup_item_image']['class']=='image'
    results.append(dict(page=name,state=state,viewport=[w,h],annotations=len(annotations)))
  finally:await browser.close()
 Path(args.output).write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--browser-executable');p.add_argument('--extractor-root');p.add_argument('--output',default='shared_annotations.json');asyncio.run(main(p.parse_args()))
