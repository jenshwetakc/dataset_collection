"""Check page/review scrollbar movement, capture alignment, active tab and pointer bounds."""
import asyncio,argparse,json
from validate import *
from aliexpress.renderers.scroll_target import review_capture_percent
async def settle(p):
 await p.evaluate('document.fonts.ready');await p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
async def main(args):
 from social_media.common.all_common import extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True);report=dict(scroll=[],review=[],pointer=[])
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);p=await b.new_page()
  for w,h in [(320,568),(390,844),(1366,950)]:
   await p.set_viewport_size(dict(width=w,height=h));await p.set_content(render(env,'home','recommended','light'));await settle(p)
   for n in [0,46,100]:
    await p.evaluate('(n)=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*n/100)',n);await settle(p)
    value=int(await p.locator('.page-scroll-thumb').get_attribute('aria-valuenow'));assert abs(n-value)<=1
    r=await p.locator('.page-scroll-thumb').bounding_box();assert w-13<=r['x']<w and r['width']<=11
    tab=await p.locator('.chrome-tab.active').bounding_box();assert tab['x']>=0 and tab['x']+tab['width']<=w+1
    report['scroll'].append(dict(viewport=[w,h],target=n,display=value))
   await p.locator('.page-scroll-thumb').focus();await p.keyboard.press('Home');await settle(p);assert await p.evaluate('scrollY')==0
   await p.keyboard.press('End');await settle(p);assert int(await p.locator('.page-scroll-thumb').get_attribute('aria-valuenow'))==100
   data=apply_state(generate_data(0,'reviews'),'scrolled');pct=await review_capture_percent(b,data,reference_theme(),system(),dict(width=w,height=h,dpr=1))
   await p.set_content(render(env,'reviews','scrolled','light'));await settle(p)
   # Match the real shared renderer's subsequent percentage-based window scroll.
   await p.evaluate('(n)=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*n/100)',pct);await settle(p)
   top=await p.locator('#review_section').evaluate('(e)=>e.getBoundingClientRect().top');assert abs(top-110)<3,(w,top,pct)
   assert abs(int(await p.locator('.review-scroll-thumb').get_attribute('aria-valuenow'))-45)<=1
   await p.locator('.review-scroll-thumb').focus();await p.keyboard.press('ArrowDown');await settle(p)
   assert int(await p.locator('.review-scroll-thumb').get_attribute('aria-valuenow'))>45
   for n in [0,45,100]:
    await p.locator('.review-scroll').evaluate('(e,n)=>e.scrollTop=(e.scrollHeight-e.clientHeight)*n/100',n);await settle(p)
    value=int(await p.locator('.review-scroll-thumb').get_attribute('aria-valuenow'));assert abs(n-value)<=1
   labels=await extract_annotations(p,w,h,1);by={x['semantic']:x for x in labels}
   assert by['review_scroll_thumb']['class']=='slider' and by['page_scroll_thumb']['class']=='slider'
   assert any(x.startswith('review_star_') for x in by)
   report['review'].append(dict(viewport=[w,h],capture_percent=pct,review_section_top=top,review_positions=[0,45,100],thumb_exported=True))
  for name,state,w,h in [('home','recommended',1366,950),('product','selected',1366,950),('reviews','review_dialog',390,844)]:
   await p.set_viewport_size(dict(width=w,height=h));await p.set_content(render(env,name,state,'light'));await settle(p)
   labels=await extract_annotations(p,w,h,1);by={x['semantic']:x for x in labels};assert by['mouse_pointer']['class']=='icon'
   r=await p.locator('[data-semantic="mouse_pointer"]').bounding_box()
   for key in ['x','y','width','height']:assert abs(r[key]-by['mouse_pointer']['bbox_css'][key])<1
   report['pointer'].append(dict(page=name,state=state,viewport=[w,h],bounds=r))
  await b.close()
 (ROOT/'SCROLL_POINTER_VALIDATION.json').write_text(json.dumps(report,indent=2));print('Page positions',len(report['scroll']),'review viewports',len(report['review']),'pointer cases',len(report['pointer']))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
