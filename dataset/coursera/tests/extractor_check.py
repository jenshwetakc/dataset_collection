"""Representative export and live scroll-indicator checks against your shared extractor."""
import asyncio,argparse,json
from validate import ROOT,Environment,FileSystemLoader,StrictUndefined,select_autoescape,async_playwright,render
CASES=[
 ('home','recommended',1366,900,['chrome_tab_5','explore_menu_hit_target','explore_menu_icon','notification_menu_icon','coursera_logo','scroll_position_progress','scroll_position_percent']),
 ('home','cookie_banner',320,750,['cookie_banner','cookie_accept_hit_target','cookie_accept_icon','popup_close_icon']),
 ('search','cookie_dialog',390,844,['cookie_dialog','cookie_essential','cookie_ads']),
 ('search','filters_dialog',390,844,['filters_dialog','filter_option_1','filter_hours']),
 ('search','search_popover',390,844,['search_popover','popup_option_1','popup_option_1_icon']),
 ('course','enroll_dialog',390,844,['enroll_dialog','enroll_reminders','enroll_continue_hit_target']),
 ('course','preview_dialog',1366,900,['preview_dialog','popup_preview','preview_play_icon','preview_position']),
 ('player','speed_popover',390,844,['speed_popover','popup_option_3','popup_option_3_icon']),
 ('player','note_dialog',390,844,['note_dialog','popup_message','popup_send_hit_target']),
 ('assignment','upload_dialog',390,844,['upload_dialog','upload_zone','file_choose_hit_target','upload_progress']),
 ('grades','grade_dialog',1366,900,['grade_dialog','rubric_1','rubric_score_1']),
 ('lab','files_drawer',390,844,['files_drawer','popup_item_0','popup_item_icon_0']),
 ('home','scrolled',1366,900,['chrome_tab_5','scroll_position_progress','scroll_position_percent','mouse_pointer']),
 ('home','recommended',1366,900,['footer_coursera_logo','footer_app_store','footer_app_store_logo','footer_google_play_logo']),
]
async def settled(page):
 await page.evaluate('document.fonts.ready')
 await page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
async def main(args):
 from social_media.common.all_common import extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
 results=[];scroll_results=[]
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);page=await b.new_page()
  for p,s,w,h,expected in CASES:
   await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,p,s,'light'));await settled(page)
   if expected[0].startswith('footer_'):await page.locator('footer').scroll_into_view_if_needed();await settled(page)
   items=await extract_annotations(page,w,h,1);by={a['semantic']:a for a in items};missing=[k for k in expected if k not in by]
   assert 'popup_close_hit_target' not in by and 'notification_menu_hit_target' not in by
   results.append(dict(page=p,state=s,viewport=[w,h],annotations=len(items),expected=expected,missing=missing))
  for w,h in [(320,568),(390,844),(1366,900)]:
   await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,'home','recommended','light'));await settled(page)
   for target in [0,25,45,75,100]:
    await page.evaluate('(n)=>window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*n/100)',target);await settled(page)
    value=int(await page.locator('.scroll-track').get_attribute('aria-valuenow'));label=await page.locator('.scroll-percent').text_content();r=await page.locator('.scroll-rail').bounding_box()
    assert abs(value-target)<=1 and label==str(value)+'%',(target,value,label)
    assert r['x']>=0 and r['x']+r['width']<60
    tab=await page.locator('.chrome-tab.active').bounding_box();assert tab['x']>=0 and tab['x']+tab['width']<=w+1,tab
    scroll_results.append(dict(viewport=[w,h],target=target,display=value))
  await b.close()
 report=dict(cases=results,scroll_checks=scroll_results)
 (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps(report,indent=2));print('Cases',len(results),'scroll checks',len(scroll_results),'missing',[c for c in results if c['missing']]);assert all(not c['missing'] for c in results)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
