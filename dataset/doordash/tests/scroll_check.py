"""Check the runner's panel capture positions at desktop and mobile sizes."""
import argparse,asyncio,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent));sys.path.insert(0,str(ROOT/'tests'))
from validate import html
from doordash_simulator.generators.pages_generator import generate_data,apply_state,reference_theme
from doordash_simulator.renderers.scroll_target import panel_capture_percent
from playwright.async_api import async_playwright
async def main(args):
 result=[]
 async with async_playwright() as p:
  b=await p.chromium.launch(executable_path=args.browser,args=['--no-sandbox'])
  for w,h in [(320,568),(390,844),(1440,1000)]:
   for page,state,selector in [('item_customizer','instructions_expanded','#product-options'),('store_reviews','reviews_scrolled','#review-feed')]:
    data=apply_state(generate_data(42,page),state)
    percent=await panel_capture_percent(b,data,reference_theme(),{},dict(width=w,height=h))
    tab=await b.new_page(viewport=dict(width=w,height=h));await tab.set_content(html(page,state))
    await tab.evaluate('(p)=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*p/100)',percent);await tab.wait_for_timeout(50)
    values=await tab.eval_on_selector(selector,'e=>({top:e.getBoundingClientRect().top,scroll:e.scrollTop,max:e.scrollHeight-e.clientHeight})')
    assert values['top']>=82 and values['top']<h-100;assert values['scroll']>0
    result.append(dict(page=page,viewport=[w,h],capture_percent=percent,**values));await tab.close()
  await b.close()
 (ROOT/'SCROLL_VALIDATION.json').write_text(json.dumps({'passed':True,'cases':result},indent=2));print('Passed all six panel capture positions')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);asyncio.run(main(p.parse_args()))
