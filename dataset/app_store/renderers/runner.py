from __future__ import annotations
import argparse, asyncio, importlib, random
from pathlib import Path
from social_media.app_store import config
from social_media.app_store.generators.data import PAGES, generate_data, apply_state
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.viewport import get_all_viewports, get_viewports_by_names

ROOT = Path(__file__).resolve().parents[1]


async def run(page_names=None, samples=None, viewport_names=None, assets_dir=None, state_names=None):
    renderer = importlib.import_module(config.COMMON_RENDERER_MODULE).render_page
    pages = page_names or config.PAGE_NAMES;
    pages = list(PAGES) if pages == 'all' or pages == ['all'] else pages
    if set(pages) - set(PAGES): raise ValueError(f'Unknown pages: {set(pages) - set(PAGES)}')
    n = config.NUM_SAMPLES if samples is None else samples
    if n < 1: raise ValueError('samples must be at least 1')
    names = viewport_names or config.SELECTED_VIEWPORTS
    viewports = get_all_viewports() if names == 'all' or names == ['all'] else get_viewports_by_names(names)
    states = state_names or config.STATE_NAMES;
    all_states = states == 'all' or states == ['all']
    if not all_states and set(states) - {s for p in pages for s in PAGES[p][3]}: raise ValueError(
        'Unknown state for selected pages')
    semaphore = asyncio.Semaphore(config.MAX_CONCURRENT_WORKERS);
    failures = [];
    success = 0
    async with __import__('playwright.async_api', fromlist=['async_playwright']).async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            async def job(page, sample, data, theme, vp):
                async with semaphore:
                    try:
                        system = generate_system_data(style='ios' if vp['width'] < 900 else 'macos', viewport=vp)
                        await renderer(browser=browser, sample_index=sample, page_type=f"{page}_{data['state']}",
                                       template_name=f'pages/{page}.html', context_key='app_data', page_data=data,
                                       system=system, theme=theme, viewport=vp, template_dir=ROOT / 'templates',
                                       output_root=config.OUTPUT_ROOT, output_subdir=page,
                                       annotation_profiles=config.ANNOTATION_PROFILES, capture_full_page=False,
                                       capture_viewports=True,
                                       scroll_percentages=[0] if data['popup_visible'] else config.SCROLL_PERCENTAGES,
                                       save_visualizations=config.SAVE_VISUALIZATIONS, min_visible_ratio=.20)
                        return True
                    except Exception as e:
                        msg = f"{page}/{data['state']}/{vp['name']}: {e!r}";
                        print(msg);
                        failures.append(msg);
                        return False

            for sample in range(n):
                for page in pages:
                    base = generate_data(page, sample, config.ASSETS_DIR if assets_dir is None else assets_dir)
                    mode = random.choice(['light', 'dark']) if config.THEME_MODE == 'random' else config.THEME_MODE
                    theme = generate_accessible_theme(seed=config.BRAND_SEED, mode=mode)
                    selected = PAGES[page][3] if all_states else [s for s in PAGES[page][3] if s in states]
                    for state in selected:
                        data = apply_state(base, state)
                        success += sum(await asyncio.gather(*(job(page, sample, data, theme, v) for v in viewports)))
        finally:
            await browser.close()
    print(f'[APP STORE COMPLETE] successful={success} failed={len(failures)}')
    if failures: raise RuntimeError('\n'.join(failures))


def cli():
    p = argparse.ArgumentParser();
    p.add_argument('--pages', nargs='+');
    p.add_argument('--states', nargs='+');
    p.add_argument('--viewports', nargs='+');
    p.add_argument('--samples', type=int);
    p.add_argument('--assets-dir', type=Path)
    a = p.parse_args();
    asyncio.run(run(a.pages, a.samples, a.viewports, a.assets_dir, a.states))


if __name__ == '__main__': cli()
