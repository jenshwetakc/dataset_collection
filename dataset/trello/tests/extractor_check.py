"""Representative exports and scrolling checks; shared renderer stays external."""
import asyncio,argparse,json
from validate import ROOT,Environment,FileSystemLoader,StrictUndefined,select_autoescape,async_playwright,render
CASES=[
 ('boards','recent',1366,900,['chrome_tab_2','trello_logo','create_button_hit_target','create_button_icon','notification_menu_icon','workspace_board_0']),
 ('board','selected',1366,950,['kanban_board','board_card_0','board_card_selected_0','board_card_avatar_0','board_card_due_icon_0']),
 ('board','dragging',1366,950,['card_drop_target','board_card_8','mouse_pointer']),
 ('boards','cookie_banner',320,750,['cookie_banner','cookie_accept_hit_target','cookie_accept_icon','popup_close_icon']),
 ('templates','cookie_dialog',390,844,['cookie_dialog','cookie_essential','cookie_ads']),
 ('board','card_dialog',390,844,['card_dialog','popup_card_member_1','popup_card_members_hit_target','popup_card_dates_icon']),
 ('board','filters_popover',390,844,['filters_popover','filter_keyword','filter_member_1']),
 ('card_detail','members_popover',390,844,['members_popover','member_popup_search','choose_member_1','choose_member_avatar_1']),
 ('card_detail','labels_popover',390,844,['labels_popover','choose_label_1','choose_label_badge_1','edit_label_1_icon']),
 ('members','invite_dialog',390,844,['invite_dialog','invite_email','invite_send_hit_target','invite_copy_icon']),
 ('calendar','dates_dialog',390,844,['dates_dialog','date_start','date_due','date_day_24_hit_target']),
 ('workspace','notifications_drawer',390,844,['notifications_drawer','popup_notice_0','popup_notice_avatar_0']),
 ('automation','rule_dialog',390,844,['rule_dialog','rule_trigger','rule_enable','configuration_save_hit_target']),
 ('billing','payment_dialog',390,844,['payment_dialog','payment_name','payment_number','payment_save_hit_target']),
 ('settings','delete_dialog',390,844,['delete_dialog','confirmation_icon','confirm_ack','confirm_action_hit_target']),
 ('boards','recent',1366,900,['footer_trello_logo','footer_app_store','footer_app_store_logo','footer_google_play_logo']),
]
async def settled(p):
 await p.evaluate('document.fonts.ready')
 await p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
async def main(args):
 from social_media.common.all_common import extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
 results=[];scroll_checks=[]
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);page=await b.new_page()
  for p,s,w,h,expected in CASES:
   await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,p,s,'light'));await settled(page)
   if expected[0].startswith('footer_'):await page.locator('footer').scroll_into_view_if_needed();await settled(page)
   labels=await extract_annotations(page,w,h,1);by={x['semantic']:x for x in labels};missing=[x for x in expected if x not in by]
   assert 'popup_close_hit_target' not in by and 'notification_menu_hit_target' not in by
   results.append(dict(page=p,state=s,viewport=[w,h],expected=expected,missing=missing,annotations=len(labels)))
  for w,h in [(320,568),(390,844),(1366,950)]:
   for state in ['all_cards','scrolled']:
    await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,'board',state,'light'));await settled(page)
    pos=await page.evaluate("""()=>({x:document.querySelector('.board-scroll').scrollLeft,y:scrollY,maxY:document.documentElement.scrollHeight-innerHeight})""")
    tab=await page.locator('.chrome-tab.active').bounding_box()
    assert tab['x']>=0 and tab['x']+tab['width']<=w+1,tab
    if state=='scrolled':assert pos['x']>0 and abs(pos['y']/pos['maxY']*100-42)<1,pos
    else:assert pos['x']==0 and pos['y']==0,pos
    scroll_checks.append(dict(viewport=[w,h],state=state,position=pos))
  await b.close()
 report=dict(cases=results,scroll_checks=scroll_checks)
 (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps(report,indent=2));print('Cases',len(results),'scroll checks',len(scroll_checks),'missing',[x for x in results if x['missing']]);assert all(not x['missing'] for x in results)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
