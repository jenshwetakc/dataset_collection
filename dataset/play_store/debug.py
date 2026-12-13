"""Export semantic IDs, clipped bounds, hierarchy, and duplicate/overlap diagnostics."""
from __future__ import annotations
import argparse, asyncio, json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright
from .generators.data import generate_data, apply_state
from . import config
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.viewport import get_viewport
ROOT=Path(__file__).resolve().parent
async def inspect(page_name,state,viewport_name,output):
    viewport=get_viewport(viewport_name)
    data=apply_state(generate_data(page_name,0,config.ASSETS_DIR),state)
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=select_autoescape(['html']))
    html=env.get_template(f'pages/{page_name}.html').render(app_data=data,system=generate_system_data(viewport=viewport),theme=generate_accessible_theme(mode='light'))
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True)
        try:
            page=await browser.new_page(viewport={'width':viewport['width'],'height':viewport['height']})
            await page.set_content(html);await page.evaluate('document.fonts.ready');await page.wait_for_function('window.playStoreSemanticsReady===true')
            report=await page.evaluate('window.playStoreAnnotationDebug()')
            output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
            output.write_text(json.dumps(report,indent=2))
            print(f'{len(report["elements"])} elements; {len(report["duplicates"])} duplicate IDs; saved {output}')
        finally:await browser.close()
def cli():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--page',default='apps');parser.add_argument('--state',default='notifications_open')
    parser.add_argument('--viewport',default='small_mobile');parser.add_argument('--output',default='play_store_annotation_debug.json')
    args=parser.parse_args();asyncio.run(inspect(args.page,args.state,args.viewport,args.output))
if __name__=='__main__':cli()
