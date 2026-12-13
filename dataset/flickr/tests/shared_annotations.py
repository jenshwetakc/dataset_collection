"""Integration checks against an existing shared extractor; no renderer is bundled."""
import argparse,asyncio,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import run_checks as checks
EXPECTED='''() => {
 const dialog=document.querySelector('[role="dialog"]'),clip=dialog.getBoundingClientRect();
 return [...dialog.querySelectorAll('[data-class]')].filter(e=>{
  const r=e.getBoundingClientRect(),s=getComputedStyle(e);
  if(r.width<1||r.height<1||s.visibility==='hidden'||s.display==='none'||+s.opacity===0)return false;
  if(r.left<Math.max(0,clip.left)+1||r.right>Math.min(innerWidth,clip.right)-1||r.top<Math.max(0,clip.top)+1||r.bottom>Math.min(innerHeight,clip.bottom)-1)return false;
  const h=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return h&&(h===e||e.contains(h));
 }).map(e=>({semantic:e.getAttribute('data-semantic'),class:e.getAttribute('data-class')}));
}'''
async def main(args):
 if args.extractor_root:sys.path.insert(0,args.extractor_root)
 from social_media.common.all_common import extract_annotations,filter_annotations_by_profile
 from social_media.common.classes import get_profile_classes
 from playwright.async_api import async_playwright
 env=checks.Environment(loader=checks.FileSystemLoader(checks.ROOT/'templates'),undefined=checks.StrictUndefined,autoescape=True)
 cases=[('home','feed',1366,1000),('photostream','justified',320,900),('photo_detail','share_dialog',390,844),('upload','privacy_dialog',320,900),('home','cookie_dialog',3840,2160)]
 if args.all_popups:
  seen=set()
  for name,states in checks.g.PAGE_STATES.items():
   for state in states:
    if state in seen or not checks.g.apply_state(checks.g.generate_data(0,name),state)['popup_visible']:continue
    seen.add(state)
    for w,h in [(320,900),(1366,1000)]:cases.append((name,state,w,h))
 results=[];missing=[];footer_results=[]
 async with async_playwright() as pw:
  opts={'headless':True}
  if args.browser_executable:opts.update(executable_path=args.browser_executable,args=['--no-sandbox','--disable-gpu'])
  browser=await pw.chromium.launch(**opts)
  try:
   page=await browser.new_page()
   for name,state,w,h in cases:
    await page.set_viewport_size({'width':w,'height':h});data=checks.g.apply_state(checks.g.generate_data(0,name),state)
    await page.set_content(env.get_template(name+'.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()));await page.evaluate('document.fonts.ready')
    annotations=await extract_annotations(page,w,h,1);assert annotations,(name,state,'no annotations')
    by={a['semantic']:a for a in annotations};small=filter_annotations_by_profile(annotations,'small_elements');smallby={a['semantic']:a for a in small}
    if name=='home' and not data['popup_visible']:
     for key in ['top_you','home_upload_hit_target','header_pro_hit_target','header_notifications_icon']:
      assert key in by,key
      rect=await page.locator('[data-semantic="'+key+'"]').bounding_box()
      for dim in ['x','y','width','height']:assert abs(rect[dim]-by[key]['bbox_css'][dim])<1,(key,dim)
     assert by['top_you_icon']['class']=='icon'
     assert 'header_notifications_hit_target' not in by
     hit=await page.locator('[data-semantic="top_you_hit_target"]').bounding_box();assert by['top_you']['bbox_css']['width']<hit['width']
     assert by['feed_image_0']['class']=='image'
    expected=[]
    if data['popup_visible']:
     allowed=set(await page.locator('[role="dialog"] [data-semantic],[role="dialog"][data-semantic]').evaluate_all('(els)=>els.map(e=>e.getAttribute("data-semantic"))'))
     assert all(a['semantic'] in allowed for a in annotations),'popup background annotation leaked'
     assert any(a['class'] in ['dialog','bottom_sheet'] for a in annotations)
     assert by['popup_close_icon']['class']=='icon'
     assert 'popup_close_hit_target' not in by
     expected=await page.evaluate(EXPECTED)
     for item in expected:
      if item['semantic'] not in by:missing.append(dict(page=name,state=state,viewport=[w,h],missing=item))
      if item['class'] in get_profile_classes('small_elements') and item['semantic'] not in smallby:missing.append(dict(page=name,state=state,viewport=[w,h],missing_small=item))
    results.append(dict(page=name,state=state,viewport=[w,h],annotations=len(annotations),small_elements=len(small),fully_visible_popup_elements_checked=len(expected)))
   for w,h in [(320,1000),(1366,1000)]:
    await page.set_viewport_size({'width':w,'height':h});data=checks.g.generate_data(0,'home');await page.set_content(env.get_template('home.html').render(app_data=data,theme=checks.g.reference_theme(),system=checks.fallback_system()));await page.evaluate('document.fonts.ready')
    for area,selector,keys in [('stores','[data-semantic="footer_app_store"]',['footer_flickr_logo','footer_app_store','footer_app_store_logo','footer_google_play','footer_google_play_logo']),('social','[data-semantic="footer_instagram_hit_target"]',['footer_instagram_icon','footer_facebook_icon','footer_youtube_icon'])]:
     await page.locator(selector).scroll_into_view_if_needed();annotations=await extract_annotations(page,w,h,1);by={a['semantic']:a for a in annotations};smallby={a['semantic']:a for a in filter_annotations_by_profile(annotations,'small_elements')}
     for key in keys:
      assert key in by,(w,area,key,'missing footer annotation');assert key in smallby,(w,area,key,'missing small footer annotation')
     for key in ['footer_instagram_hit_target','footer_facebook_hit_target','footer_youtube_hit_target']:assert key not in by,key
     footer_results.append(dict(viewport=[w,h],area=area,keys=keys))
  finally:await browser.close()
 report=dict(cases=results,footer_cases=footer_results,missing=missing);Path(args.output).write_text(json.dumps(report,indent=2));print(json.dumps({'cases':len(results),'footer_cases':len(footer_results),'missing':len(missing),'examples':missing[:12]},indent=2));assert not missing,'visible popup annotations missing'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--browser-executable');p.add_argument('--extractor-root');p.add_argument('--all-popups',action='store_true');p.add_argument('--output',default='shared_annotations.json');asyncio.run(main(p.parse_args()))
