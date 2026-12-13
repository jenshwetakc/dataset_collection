"""Integration checks; provide your shared package on PYTHONPATH."""
import asyncio,argparse,json
from validate import ROOT,Environment,FileSystemLoader,StrictUndefined,select_autoescape,async_playwright,render
CASES=[
 ('home','popular',1366,900,['chrome_tab_3','destination_hit_target','destination_icon','account_menu_icon','airbnb_logo']),
 ('home','destination_popover',390,844,['destination_popover','destination_query','destination_suggestion_1','destination_suggestion_1_icon']),
 ('home','cookie_banner',320,750,['cookie_banner','cookie_accept_hit_target','cookie_accept_icon','popup_close_icon']),
 ('help','cookie_dialog',390,844,['cookie_dialog','cookie_essential','cookie_ads','popup_close_icon']),
 ('search','filters_dialog',390,844,['filters_dialog','price_slider','filter_min','filter_feature_1']),
 ('search','guests_popover',390,844,['guests_popover','guest_minus_1_icon','guest_plus_1_icon','guest_done_hit_target']),
 ('home','date_dialog',390,844,['date_dialog','calendar_next_icon','calendar_tabs','date_20_hit_target']),
 ('listing','share_dialog',1366,900,['share_dialog','share_link','share_copy_hit_target','share_send_icon']),
 ('checkout','payment_dialog',390,844,['payment_dialog','payment_name','payment_number','form_save_hit_target']),
 ('notifications','notification_drawer',390,844,['notification_drawer','popup_notice_0','popup_notice_icon_0']),
 ('checkout','confirmation_dialog',390,844,['confirmation_dialog','popup_status_icon','confirm_ack','confirm_action_hit_target']),
 ('profile','photo_dialog',390,844,['photo_dialog','upload_zone','file_choose_hit_target','upload_icon']),
 ('messages','unread',1366,900,['notification_toast','toast_icon','toast_close_icon','mouse_pointer']),
 ('home','scrolled',1366,900,['chrome_tab_3','mouse_pointer']),
 ('home','popular',1366,900,['footer_airbnb_logo','footer_app_store','footer_app_store_logo','footer_google_play_logo']),
]
async def main(args):
 from social_media.airbnb_simulator.renderers.annotation_renderer import _floating_renderer
 extract_annotations = _floating_renderer().extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
 results=[]
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);page=await b.new_page()
  for p,s,w,h,expected in CASES:
   await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,p,s,'light'));await page.evaluate('document.fonts.ready');await page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   if expected[0].startswith('footer_'):await page.locator('footer').scroll_into_view_if_needed()
   if expected[0]=='message_thread':await page.locator('[data-semantic="message_composer"]').scroll_into_view_if_needed()
   items=await extract_annotations(page,w,h,1);by={a['semantic']:a for a in items}
   missing=[k for k in expected if k not in by]
   # Composer is below the first screen; only check elements visible after scrolling.
   if expected[0]=='message_thread':missing=[k for k in missing if k not in ['message_thread','unread_1']]
   assert 'popup_close_hit_target' not in by and 'account_menu_hit_target' not in by
   results.append(dict(page=p,state=s,viewport=[w,h],annotations=len(items),expected=expected,missing=missing))
  await b.close()
 (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps(results,indent=2));print('Cases',len(results),'missing',[c for c in results if c['missing']]);assert all(not c['missing'] for c in results)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
