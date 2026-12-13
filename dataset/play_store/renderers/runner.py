

from __future__ import annotations
import argparse, asyncio, importlib, random
from pathlib import Path
from playwright.async_api import async_playwright
from social_media.play_store import config

from social_media.play_store.generators.data import PAGES, generate_data, apply_state
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.viewport import get_viewports_by_names, get_all_viewports
ROOT=Path(__file__).resolve().parents[1]
async def run(page_names=None,samples=None,viewport_names=None,assets_dir=None,state_names=None):
    render_page=importlib.import_module(config.COMMON_RENDERER_MODULE).render_page
    names=page_names or config.PAGE_NAMES
    names=list(PAGES) if names=='all' or names==['all'] else names
    unknown=set(names)-set(PAGES)
    if unknown: raise ValueError(f'Unknown pages: {sorted(unknown)}')
    count=config.NUM_SAMPLES if samples is None else samples
    if count<1: raise ValueError('samples must be at least 1')
    vp_names=viewport_names or config.SELECTED_VIEWPORTS
    viewports=get_all_viewports() if vp_names=='all' or vp_names==['all'] else get_viewports_by_names(vp_names)
    states=state_names or config.STATE_NAMES
    if states!='all' and states!=['all']:
        unknown=set(states)-{s for p in names for s in PAGES[p][2]}
        if unknown: raise ValueError(f'Unknown states for selected pages: {sorted(unknown)}')
    assets=config.ASSETS_DIR if assets_dir is None else assets_dir
    semaphore=asyncio.Semaphore(config.MAX_CONCURRENT_WORKERS)
    failures=[];successful=0
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True)
        try:
            async def job(page,sample,data,theme,viewport):
                async with semaphore:
                    try:
                        await render_page(browser=browser,sample_index=sample,page_type=f"{page}_{data['state']}",template_name=f'pages/{page}.html',context_key='app_data',page_data=data,system=generate_system_data(viewport=viewport),theme=theme,viewport=viewport,template_dir=ROOT/'templates',output_root=config.OUTPUT_ROOT,output_subdir=page,annotation_profiles=config.ANNOTATION_PROFILES,min_visible_ratio=.20,capture_full_page=False,capture_viewports=True,scroll_percentages=[0] if data['popup_visible'] else config.SCROLL_PERCENTAGES,save_visualizations=config.SAVE_VISUALIZATIONS)
                        return True
                    except Exception as exc:
                        message=f"{page}/{data['state']}/{viewport['name']}: {exc!r}"
                        print(message);failures.append(message);return False
            for sample in range(count):
                for page in names:
                    base=generate_data(page,sample,assets)
                    mode=random.choice(['light','dark']) if config.THEME_MODE=='random' else config.THEME_MODE
                    theme=generate_accessible_theme(mode=mode)
                    selected=PAGES[page][2] if states=='all' or states==['all'] else [s for s in PAGES[page][2] if s in states]
                    for state in selected:
                        data=apply_state(base,state)
                        results=await asyncio.gather(*(job(page,sample,data,theme,vp) for vp in viewports))
                        successful+=sum(results)
        finally: await browser.close()
    print(f'[PLAY STORE COMPLETE] successful={successful} failed={len(failures)}')
    if failures: raise RuntimeError('\n'.join(failures))
def cli():
    parser=argparse.ArgumentParser(description='Render every selected Play Store page/state for every sample.')
    parser.add_argument('--pages',nargs='+',default=None)
    parser.add_argument('--states',nargs='+',default=None)
    parser.add_argument('--samples',type=int,default=None)
    parser.add_argument('--viewports',nargs='+',default=None)
    parser.add_argument('--assets-dir',type=Path,default=None)
    args=parser.parse_args()
    asyncio.run(run(args.pages,args.samples,args.viewports,args.assets_dir,args.states))
if __name__=='__main__': cli()
