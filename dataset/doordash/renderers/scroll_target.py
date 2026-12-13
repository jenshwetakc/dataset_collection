"""Measure nested panels for the shared renderer's percentage-scroll interface."""
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined,select_autoescape
ROOT=Path(__file__).resolve().parents[1]
async def panel_capture_percent(browser,data,theme,system,viewport):
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape())
 page=await browser.new_page(viewport={'width':viewport['width'],'height':viewport['height']})
 try:
  await page.set_content(env.get_template(data['page']+'.html').render(app_data=data,theme=theme,system=system),wait_until='load')
  return await page.evaluate('''()=>{let e=document.querySelector('#product-options,#review-feed');if(!e)return 0;let target=Math.max(0,e.getBoundingClientRect().top+scrollY-105),max=document.documentElement.scrollHeight-innerHeight;return max>0?Math.min(100,target/max*100):0}''')
 finally:await page.close()
