"""Verify the simulated pointer's exported bounds at varied scene positions."""
import argparse,asyncio,json
from validate import ROOT,Environment,FileSystemLoader,StrictUndefined,select_autoescape,async_playwright,render
async def main(args):
 from social_media.common.all_common import extract_annotations
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True));results=[]
 async with async_playwright() as pw:
  b=await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu']);page=await b.new_page()
  for name,state,w,h in [('boards','recent',320,750),('board','selected',1366,950),('board','dragging',1366,950),('board','card_dialog',390,844)]:
   await page.set_viewport_size(dict(width=w,height=h));await page.set_content(render(env,name,state,'light'));await page.evaluate('document.fonts.ready');await page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   labels=await extract_annotations(page,w,h,1);pointer=next(x for x in labels if x['semantic']=='mouse_pointer');rect=await page.locator('[data-semantic="mouse_pointer"]').bounding_box()
   assert pointer['class']=='icon'
   for key in ['x','y','width','height']:assert abs(rect[key]-pointer['bbox_css'][key])<1
   results.append(dict(page=name,state=state,viewport=[w,h],pointer_bounds=rect))
  await b.close()
 (ROOT/'POINTER_VALIDATION.json').write_text(json.dumps(results,indent=2));print('Pointer cases passed:',len(results))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--browser');asyncio.run(main(a.parse_args()))
