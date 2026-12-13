"""Export semantic IDs, parent references and bounds using your local browser."""
from pathlib import Path
import argparse,asyncio,json
from jinja2 import Environment,FileSystemLoader,select_autoescape
from playwright.async_api import async_playwright
from . import config
from .generators.data import generate_data,apply_state
from social_media.common.viewport import get_viewport
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data
ROOT=Path(__file__).resolve().parent
async def inspect(page,state,viewport,output):
    vp=get_viewport(viewport);data=apply_state(generate_data(page,0,config.ASSETS_DIR),state)
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=select_autoescape(['html']))
    html=env.get_template(f'pages/{page}.html').render(app_data=data,system=generate_system_data(style='android',viewport=vp),theme=generate_accessible_theme(seed=config.BRAND_SEED,mode='light'))
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True)
        try:
            tab=await browser.new_page(viewport={'width':vp['width'],'height':vp['height']})
            await tab.set_content(html);await tab.evaluate('document.fonts.ready');await tab.wait_for_function('window.androidCommunicationsReady===true')
            report=await tab.evaluate('window.androidCommunicationsDebug()');target=Path(output);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,indent=2));print(f"Saved {target}: {len(report['elements'])} elements; {len(report['duplicates'])} duplicate IDs")
        finally:await browser.close()
def cli():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--page',default='messages_inbox');p.add_argument('--state',default='all');p.add_argument('--viewport',default='small_mobile');p.add_argument('--output',default='android_communications_debug.json');a=p.parse_args();asyncio.run(inspect(a.page,a.state,a.viewport,a.output))
if __name__=='__main__':cli()
