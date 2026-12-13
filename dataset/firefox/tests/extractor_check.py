"""Check representative popup and control exports with the existing shared extractor."""
import argparse, asyncio, json
from validate import ROOT, Environment, FileSystemLoader, StrictUndefined, select_autoescape, async_playwright, render

CASES = [
 ('new_tab','shortcuts',1366,900,['address_field','customize_home_hit_target','toolbar_menu_icon']),
 ('new_tab','customize_drawer',320,750,['customize_drawer','popup_close_icon','home_option_1']),
 ('article','cookie_banner',320,750,['cookie_banner','popup_close_icon','accept_cookies_hit_target','accept_cookies_icon']),
 ('article','cookie_dialog',390,844,['cookie_dialog','cookie_essential','cookie_ads','popup_close_icon']),
 ('article','ad_dialog',1366,900,['ad_dialog','popup_sponsor','popup_sponsor_label','popup_sponsor_action_hit_target']),
 ('search','suggestions_popover',390,844,['suggestions_popover','menu_item_1','menu_item_1_icon']),
 ('site_controls','permission_popover',320,750,['permission_popover','permission_remember','permission_allow_hit_target']),
 ('reader','narration_popover',390,844,['narration_popover','narration_play_icon','narration_speed']),
 ('private','find_panel',390,844,['find_panel','find_query','find_highlight','find_next_icon']),
 ('new_tab','shortcuts',1366,900,['footer_firefox_logo','footer_app_store','footer_app_store_logo','footer_google_play_logo']),
]

async def main(args):
    from social_media.common.all_common import extract_annotations
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
    cases=[]
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu'])
        page=await browser.new_page()
        for p,s,w,h,expected in CASES:
            await page.set_viewport_size(dict(width=w,height=h))
            await page.set_content(render(env,p,s,'light'))
            await page.evaluate('document.fonts.ready')
            if expected[0].startswith('footer_'):
                await page.locator('footer').scroll_into_view_if_needed()
            annotations=await extract_annotations(page,w,h,1)
            exported={a['semantic']:a for a in annotations}
            missing=[k for k in expected if k not in exported]
            assert 'popup_close_hit_target' not in exported and 'toolbar_menu_hit_target' not in exported
            cases.append(dict(page=p,state=s,viewport=[w,h],expected=expected,missing=missing))
        await browser.close()
    (ROOT/'EXTRACTOR_VALIDATION.json').write_text(json.dumps(cases,indent=2))
    print('Extractor cases:',len(cases),'missing:',[c for c in cases if c['missing']])
    assert not any(c['missing'] for c in cases)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser');asyncio.run(main(parser.parse_args()))
