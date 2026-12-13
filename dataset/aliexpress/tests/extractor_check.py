"""Representative export checks using the existing shared annotation extractor."""
import asyncio,argparse,json
from validate import ROOT,Environment,FileSystemLoader,StrictUndefined,select_autoescape,async_playwright,render
CASES=[
 ('home','recommended',1366,950,['chrome_tab_8','aliexpress_logo','header_search_action_hit_target','header_search_action_icon','page_scroll_thumb']),
 ('home','cookie_banner',320,750,['cookie_banner','cookie_accept_hit_target','cookie_accept_icon','popup_close_icon']),
 ('category','cookie_dialog',390,844,['cookie_dialog','cookie_essential','cookie_ads']),
 ('search','filters_dialog',390,844,['filters_dialog','filter_min','filter_price_slider','filter_option_1']),
 ('search','sort_popover',390,844,['sort_popover','popup_option_2','popup_option_2_icon']),
 ('product','selected',1366,950,['product_main_image','variant_2_hit_target','buy_now_hit_target','buy_now_icon']),
 ('product','gallery_dialog',390,844,['gallery_dialog','gallery_main_image','gallery_previous_icon','gallery_next_icon']),
 ('product','shipping_dialog',390,844,['shipping_dialog','shipping_country','shipping_option_1']),
 ('product','coupon_dialog',390,844,['coupon_dialog','coupon_code','coupon_apply_check','coupon_apply_hit_target']),
 ('reviews','review_dialog',390,844,['review_dialog','review_rating_0_icon','review_title','request_details']),
 ('checkout','payment_dialog',390,844,['payment_dialog','payment_name','payment_number','form_save_hit_target']),
 ('checkout','confirmation_dialog',390,844,['confirmation_dialog','confirmation_icon','confirm_ack','confirm_action_hit_target']),
 ('returns','upload_dialog',390,844,['upload_dialog','upload_zone','upload_progress','upload_choose_icon']),
 ('notifications','notifications_drawer',390,844,['notifications_drawer','popup_notice_0','popup_notice_icon_0']),
 ('home','recommended',1366,950,['footer_aliexpress_logo','footer_app_store','footer_app_store_logo','footer_google_play_logo']),
]
async def settle(p):
 await p.evaluate('document.fonts.ready')
 await p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
async def main(args):
 from social_media.common.all_common import extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True));results=[]
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);p=await b.new_page()
  for name,state,w,h,expected in CASES:
   await p.set_viewport_size(dict(width=w,height=h));await p.set_content(render(env,name,state,'light'));await settle(p)
   if expected[0].startswith('footer_'):await p.locator('footer').scroll_into_view_if_needed();await settle(p)
   labels=await extract_annotations(p,w,h,1);by={x['semantic']:x for x in labels};missing=[x for x in expected if x not in by]
   assert 'popup_close_hit_target' not in by and 'notification_menu_hit_target' not in by
   if expected[0].startswith('footer_'):
    r=await p.locator('[data-semantic="footer_aliexpress_logo"]').bounding_box();assert r['width']<240,r
   results.append(dict(page=name,state=state,viewport=[w,h],expected=expected,missing=missing,annotations=len(labels)))
  await b.close()
 (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps(results,indent=2));print('Cases',len(results),'missing',[x for x in results if x['missing']]);assert all(not x['missing'] for x in results)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
