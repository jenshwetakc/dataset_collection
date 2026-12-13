"""Optional local computed-style smoke check. No screenshots or previews."""
from pathlib import Path
import asyncio,sys
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent))
from ios_tools.generators.data import generate_data,apply_state
async def main():
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(headless=True)
  try:
   for w,h in [(320,568),(390,844),(1366,768)]:
    page=await browser.new_page(viewport={'width':w,'height':h})
    for name,state in [('measure_camera','rectangle'),('magnifier_camera','zoomed'),('notes_editor','table'),('files_folder','grid'),('files_deleted','delete_dialog'),('magnifier_camera','camera_denied_dialog')]:
     html=env.get_template(f'pages/{name}.html').render(app_data=apply_state(generate_data(name),state),theme={'semantic':{},'mode':'light'},system={'time_text':'9:41'})
     await page.set_content(html)
     result=await page.evaluate('''()=>{const s=document.querySelector('.ios-status'),icons=[...document.querySelectorAll('.icon')],sheet=document.querySelector('.sheet'),r=sheet?.getBoundingClientRect();return {flex:getComputedStyle(s).display,height:s.getBoundingClientRect().height,icons:icons.every(x=>{const b=x.getBoundingClientRect();return b.width>0&&b.width<=22&&b.height<=22}),modal:!r||(r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth),overflow:document.documentElement.scrollWidth<=innerWidth}}''')
     assert result['flex']=='flex' and result['height']==42 and result['icons'] and result['modal'] and result['overflow'],(name,state,w,result)
     print(name,state,w,'passed')
    await page.close()
  finally:await browser.close()
if __name__=='__main__':asyncio.run(main())
