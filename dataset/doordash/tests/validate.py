"""Browser verification without the shared renderer; writes only a JSON report."""
import argparse,asyncio,json,sys
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined,select_autoescape
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent))
from doordash_simulator.generators.pages_generator import PAGE_STATES,generate_data,apply_state,reference_theme
ENV=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape())
def html(page,state,seed=42,mode='light'):
 return ENV.get_template(page+'.html').render(app_data=apply_state(generate_data(seed,page),state),theme=reference_theme(mode),system={})
async def main(args):
 results=[];errors=[]
 a=generate_data(42);assert a==generate_data(42);assert a['user']!=generate_data(43)['user'];assert a['reviews']!=generate_data(43)['reviews']
 async with async_playwright() as p:
  browser=await p.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu'])
  for width,height,mode in [(1440,1000,'light'),(390,844,'light'),(320,568,'dark')]:
   tab=await browser.new_page(viewport={'width':width,'height':height})
   for page,states in PAGE_STATES.items():
    for state in states:
     js_errors=[];tab.on('pageerror',lambda e:js_errors.append(str(e)))
     await tab.set_content(html(page,state,mode=mode),wait_until='load');await tab.wait_for_timeout(30)
     metrics=await tab.evaluate('''()=>{let popup=document.querySelector('.popup'),r=popup?.getBoundingClientRect();return {overflow:document.documentElement.scrollWidth-innerWidth,active:[...document.querySelectorAll('.browser-tab')].findIndex(x=>x.classList.contains('active')),popup:r?{x:r.x,y:r.y,b:r.bottom,right:r.right}:null,ads:document.querySelectorAll('[data-semantic$="_label"]').length,badIconButtons:[...document.querySelectorAll('.icon-only')].filter(x=>x.getAttribute('data-annotate')!=='false'||x.hasAttribute('data-class')).length,images:[...document.images].filter(x=>!x.complete||x.naturalWidth===0).length,ready:document.documentElement.dataset.ready,labels:[...document.querySelectorAll('[data-class]')].length}}''')
     fail=[]
     if metrics['overflow']>2:fail.append('horizontal overflow')
     if metrics['active']!=1:fail.append('active tab')
     if metrics['badIconButtons']:fail.append('icon wrapper')
     if metrics['images']:fail.append('images')
     if metrics['popup']:
      r=metrics['popup']
      if r['x']<0 or r['y']<82 or r['b']>height+1 or r['right']>width:fail.append('popup bounds')
     if js_errors:fail+=js_errors
     row={'page':page,'state':state,'viewport':[width,height],'mode':mode,'annotations_in_dom':metrics['labels'],'failures':fail};results.append(row)
     if fail:errors.append(row)
   await tab.close()
  # Verify actual nested scroll and the explicit right-side slider response.
  tab=await browser.new_page(viewport={'width':1440,'height':1000})
  await tab.set_content(html('store_reviews','reviews_scrolled'));await tab.wait_for_timeout(60)
  review=await tab.eval_on_selector('#review-feed','e=>({top:e.scrollTop,max:e.scrollHeight-e.clientHeight})');assert review['top']>0
  await tab.set_content(html('discover','delivery'));await tab.wait_for_timeout(40)
  await tab.locator('#page-thumb').focus();await tab.keyboard.press('End');await tab.wait_for_timeout(50)
  scroll=await tab.evaluate('({y:scrollY,value:document.querySelector("#page-thumb").getAttribute("aria-valuenow")})');assert scroll['y']>0 and int(scroll['value'])>=99
  await tab.close();await browser.close()
 report={'scenarios':sum(map(len,PAGE_STATES.values())),'page_templates':len(PAGE_STATES),'browser_cases':len(results),'failed':len(errors),'faker_seed_reproducible':True,'faker_seed_variation':True,'nested_review_scroll':review,'page_scroll_end':scroll,'cases':results};(ROOT/'VALIDATION.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='cases'}));
 if errors:print(json.dumps(errors[:20],indent=2));raise SystemExit(1)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--browser',required=True);asyncio.run(main(ap.parse_args()))
