"""Check intended bounds using the user's shared extractor; no previews or screenshots."""
import argparse,asyncio,sys
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parents[1]))
from social_media.common.all_common import extract_annotations
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.disneyplus_simulator.generators.pages_generator import generate_data,apply_state,adapt_to_viewport,reference_theme
async def main(args):
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
 async with async_playwright() as pw:
  opts={'headless':True}
  if args.browser_executable:opts.update(executable_path=args.browser_executable,args=['--no-sandbox','--disable-gpu'])
  browser=await pw.chromium.launch(**opts);page=await browser.new_page()
  try:
   for name,state,w,h,category in [('home','featured',1366,768,'laptop'),('home','featured',768,1024,'tablet'),('home','featured',320,568,'mobile'),('player','paused',320,568,'mobile'),('player','audio_dialog',320,568,'mobile')]:
    data=adapt_to_viewport(apply_state(generate_data(0,name),state),{'width':w,'category':category})
    await page.set_viewport_size({'width':w,'height':h});await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=reference_theme('dark'),system=generate_system_data(style='macos',icon_density='full')));await page.evaluate('document.fonts.ready')
    anns=await extract_annotations(page,w,h,1);by={a['semantic']:a for a in anns}
    if name=='home':assert 'hero_artwork' in by,'Transparent hero overlay hid the visible artwork'
    if name=='home' and w==1366:
     for key in ['desktop_nav_1','header_profile_name']:
      el=page.locator('[data-class="button"][data-semantic="'+key+'"]');content=await el.bounding_box();wrapper=await el.locator('..').bounding_box();assert content['width']<wrapper['width'];assert abs(by[key]['bbox_css']['width']-content['width'])<0.1
     for key in ['hero_play_hit_target','hero_trailer_hit_target']:
      box=await page.locator('button[data-semantic="'+key+'"]').bounding_box();assert abs(by[key]['bbox_css']['width']-box['width'])<0.1
    if name=='home' and w==768:assert 'compact_nav_home_icon' in by and 'compact_nav_home_hit_target' not in by and 'desktop_nav_1' not in by
    if name=='player' and not data['popup_visible']:assert 'playback_toggle_icon' in by and 'playback_toggle_hit_target' not in by and by['playback_seek']['bbox_css']['height']>=15
    if data['popup_visible']:assert all(a['class'] in {'dialog','icon','button','section'} for a in anns),'Modal background included'
    print(f'PASS {name}/{state} {w}x{h}: {len(anns)} visible annotations')
  finally:await browser.close()
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--browser-executable');args=parser.parse_args();asyncio.run(main(args))
