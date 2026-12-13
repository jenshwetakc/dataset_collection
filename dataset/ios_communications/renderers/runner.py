from __future__ import annotations
import argparse, asyncio, importlib, random
from pathlib import Path
from playwright.async_api import async_playwright
from social_media.ios_communications import config
from social_media.ios_communications.generators.data import PAGES, generate_data, apply_state
from social_media.common.viewport import get_all_viewports, get_viewports_by_names
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data

ROOT = Path(__file__).resolve().parents[1]


async def run(page_names=None, samples=None, viewport_names=None, assets_dir=None, state_names=None, apps=None):
    render_page = importlib.import_module(config.COMMON_RENDERER_MODULE).render_page
    chosen_apps = apps or ['phone', 'messages', 'contacts', 'facetime']
    if set(chosen_apps) - {'phone', 'messages', 'contacts', 'facetime'}: raise ValueError(
        'apps must be phone, messages, contacts, facetime')
    names = page_names or config.PAGE_NAMES
    names = [p for p, v in PAGES.items() if p.split('_')[0] in chosen_apps] if names == 'all' or names == [
        'all'] else names
    if set(names) - set(PAGES): raise ValueError('Unknown pages')
    names = [p for p in names if p.split('_')[0] in chosen_apps]
    count = config.NUM_SAMPLES if samples is None else samples
    if count < 1: raise ValueError('samples must be at least 1')
    vpnames = viewport_names or config.SELECTED_VIEWPORTS
    viewports = get_all_viewports() if vpnames == 'all' or vpnames == ['all'] else get_viewports_by_names(vpnames)
    states = state_names or config.STATE_NAMES;
    all_states = states == 'all' or states == ['all']
    if not all_states and set(states) - {s for p in names for s in PAGES[p][2]}: raise ValueError(
        'Unknown states for selected pages')
    sem = asyncio.Semaphore(config.MAX_CONCURRENT_WORKERS);
    failed = [];
    success = 0
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            async def job(page, index, data, theme, vp):
                async with sem:
                    try:
                        await render_page(browser=browser, sample_index=index, page_type=f"{page}_{data['state']}",
                                          template_name=f'pages/{page}.html', context_key='app_data', page_data=data,
                                          system=generate_system_data(style='ios', viewport=vp), theme=theme,
                                          viewport=vp, template_dir=ROOT / 'templates', output_root=config.OUTPUT_ROOT,
                                          output_subdir=page, annotation_profiles=config.ANNOTATION_PROFILES,
                                          capture_full_page=False, capture_viewports=True,
                                          scroll_percentages=[0] if data['popup_visible'] or data['layout'] in [
                                              'keypad', 'call', 'facetime_call',
                                              'video_message'] else config.SCROLL_PERCENTAGES,
                                          save_visualizations=config.SAVE_VISUALIZATIONS)
                        return True
                    except Exception as e:
                        message = f"{page}/{data['state']}/{vp['name']}: {e!r}";
                        failed.append(message);
                        print(message);
                        return False

            for index in range(count):
                for page in names:
                    base = generate_data(page, index)
                    mode = random.choice(['light', 'dark']) if config.THEME_MODE == 'random' else config.THEME_MODE
                    theme = generate_accessible_theme(mode=mode)
                    for state in PAGES[page][2] if all_states else [s for s in PAGES[page][2] if s in states]:
                        data = apply_state(base, state, config.INCLUDE_SYNTHETIC_PROMOTIONS);
                        success += sum(await asyncio.gather(*(job(page, index, data, theme, v) for v in viewports)))
        finally:
            await browser.close()
    print(f'[IOS COMMUNICATIONS COMPLETE] successful={success} failed={len(failed)}')
    if failed: raise RuntimeError('\n'.join(failed))


def cli():
    p = argparse.ArgumentParser();
    p.add_argument('--apps', nargs='+', choices=['phone', 'messages', 'contacts', 'facetime']);
    p.add_argument('--pages', nargs='+');
    p.add_argument('--states', nargs='+');
    p.add_argument('--samples', type=int);
    p.add_argument('--viewports', nargs='+');
    p.add_argument('--assets-dir', type=Path)
    a = p.parse_args();
    asyncio.run(run(a.pages, a.samples, a.viewports, a.assets_dir, a.states, a.apps))


if __name__ == '__main__': cli()
