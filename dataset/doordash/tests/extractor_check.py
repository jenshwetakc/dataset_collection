"""Checks the project's original shared extractor; does not ship that module."""
import argparse,asyncio,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent));sys.path.insert(0,str(ROOT/'tests'))
from validate import html
from playwright.async_api import async_playwright
from social_media.common.all_common import extract_annotations
async def main(args):
 report=[]
 cases=[('discover','cookie_banner',320,568),('dashmart','cookie_preferences',1440,1000),('checkout','delivery_instructions',390,844),('grocery_aisle','substitution_dialog',1440,1000),('order_tracker','contact_dasher',1440,1000),('store_menu','delivery',1440,1000),('store_reviews','reviews_scrolled',1440,1000)]
 async with async_playwright() as p:
  b=await p.chromium.launch(executable_path=args.browser,args=['--no-sandbox'])
  for page,state,w,h in cases:
   tab=await b.new_page(viewport={'width':w,'height':h});await tab.set_content(html(page,state));await tab.wait_for_timeout(70)
   anns=await extract_annotations(tab,w,h,1);by={a['semantic']:a for a in anns};classes=sorted(set(a['class'] for a in anns))
   assert 'mouse_pointer' in by,(page,state,'pointer missing')
   assert all(not (a['class']=='button' and a['semantic'].endswith('_icon')) for a in anns)
   if state=='cookie_banner':
    required=['popup_title','reject_cookies_hit_target','manage_cookies','accept_cookies_hit_target','popup_close_icon']
    for key in required:assert key in by,(state,key,list(by))
    assert 'cookie_explanation' in by
   if state.endswith('dialog') or state in ['cookie_banner','cookie_preferences','delivery_instructions','contact_dasher']:
    assert 'dialog' in classes and 'text' in classes,(state,classes)
    assert 'global_search' not in by,'Popup background labels leaked'
   if state=='delivery':
    assert 'store_info' in by and 'store_info_icon' in by
    assert 'cart_icon' in by and 'cart_hit_target' in by
    assert 'add_item_0_icon' in by and 'add_item_0_hit_target' not in by
    # The combined icon/text button excludes the outer padded hit area.
    inner=by['store_info']['bbox_css'];outer=await tab.locator('[data-semantic="store_info_hit_target"]').bounding_box();assert inner['width']<outer['width']
   if state=='reviews_scrolled':
    assert await tab.eval_on_selector('#review-feed','e=>e.scrollTop')>0
    assert any(a['semantic'].startswith('review_') for a in anns)
   report.append(dict(page=page,state=state,viewport=[w,h],exported=len(anns),classes=classes,passed=True));print(page,state,len(anns),flush=True);await tab.close()
  await b.close()
 (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps({'shared_extractor':'Original project-supplied all_common.py, unmodified','cases':report,'passed':True},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);asyncio.run(main(p.parse_args()))
