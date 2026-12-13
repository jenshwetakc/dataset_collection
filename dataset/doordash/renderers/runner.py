"""Thin adapter for the project's existing shared renderer. No renderer bundled."""
import argparse, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from social_media.common.all_common import render_page
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.viewport import get_viewports_by_names
from social_media.doordash.generators.pages_generator import PAGE_STATES, generate_data, apply_state, reference_theme
from social_media.doordash.renderers.scroll_target import panel_capture_percent

ROOT = Path(__file__).resolve().parents[1]


async def main(args):
    pages = list(PAGE_STATES) if args.page == 'all' else [args.page]
    if args.page != 'all' and args.page not in PAGE_STATES: raise ValueError(args.page)
    if args.states and args.page == 'all': raise ValueError('--states requires a specific --page')
    viewports = get_viewports_by_names(args.viewports)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            for seed in range(args.seed, args.seed + args.samples):
                for page in pages:
                    base = generate_data(seed, page)
                    for state in args.states or PAGE_STATES[page]:
                        data = apply_state(base, state)
                        for viewport in viewports:
                            system = generate_system_data(style='macos', viewport=viewport)
                            scrolls = [0] if data['popup_visible'] else [35] if state == 'category_scrolled' else [0,
                                                                                                                   50,
                                                                                                                   100]
                            if page in ['store_reviews', 'item_customizer']:
                                anchor = await panel_capture_percent(browser, data, reference_theme(args.theme), system,
                                                                     viewport)
                                scrolls = [0, anchor] if anchor > 1 else [0]
                            await render_page(browser=browser, sample_index=seed,
                                              page_type='doordash_' + page + '_' + state, template_name=page + '.html',
                                              context_key='app_data', page_data=data, system=system,
                                              theme=reference_theme(args.theme), viewport=viewport,
                                              template_dir=ROOT / 'templates', output_root=ROOT / 'output',
                                              output_subdir=page,
                                              annotation_profiles=['big_components', 'small_elements'],
                                              capture_full_page=args.full_page, capture_viewports=True,
                                              scroll_percentages=scrolls, save_visualizations=True)
        finally:
            await browser.close()


def cli():
    p = argparse.ArgumentParser();
    p.add_argument('--page', default='all');
    p.add_argument('--states', nargs='+');
    p.add_argument('--seed', type=int, default=0);
    p.add_argument('--samples', type=int, default=1);
    p.add_argument('--theme', choices=['light', 'dark'], default='light');
    p.add_argument('--viewports', nargs='+', default=['small_mobile', 'desktop_fhd']);
    p.add_argument('--full-page', action='store_true');
    a = p.parse_args()
    if a.samples < 1: p.error('--samples must be positive')
    asyncio.run(main(a))


if __name__ == '__main__': cli()
