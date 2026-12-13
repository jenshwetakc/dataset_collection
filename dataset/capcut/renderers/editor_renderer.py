from __future__ import annotations

import asyncio
import random
from pathlib import Path

from playwright.async_api import async_playwright

from social_media.common.media_generator import ASSETS_ROOT
from social_media.common.palette_generator import generate_accessible_theme
from social_media.common.dynamic_system_generator import generate_system_data
from social_media.common.viewport import get_viewports_by_names

from social_media.capcut.generators.editor_generator import (
    EDITOR_STATES,
    apply_editor_state,
    generate_editor_data,
)
from social_media.capcut.renderers.common_renderer import render_page


CAPCUT_ROOT = Path(__file__).resolve().parents[1]

TEMPLATE_DIR = CAPCUT_ROOT / "templates"
OUTPUT_ROOT = CAPCUT_ROOT / "output"
MEDIA_DIR = ASSETS_ROOT / "capcut"

NUM_SAMPLES_PER_STATE = 1

SELECTED_VIEWPORTS = [
    "small_mobile",
    "standard_android",
    "standard_iphone",
    "large_mobile",
    "mobile_landscape",
    "tablet_portrait",
    "large_tablet_portrait",
    "tablet_landscape",
    "foldable",
    "small_laptop",
    "laptop",
    "large_laptop",
    "desktop_fhd",
    "desktop_qhd",
    "desktop_4k",
    "ultrawide",
]

ANNOTATION_PROFILES = [
    "big_components",
    "small_elements",
]

THEME_MODE = "random"
CAPTURE_FULL_PAGE = False
CAPTURE_VIEWPORTS = True
SAVE_VISUALIZATIONS = True

SCROLL_PERCENTAGES = [0, 25, 50, 75, 100]
MAX_CONCURRENT_WORKERS = 4


def generate_theme() -> dict:
    mode = (
        random.choice(["light", "dark"])
        if THEME_MODE == "random"
        else THEME_MODE
    )

    return generate_accessible_theme(mode=mode)


async def render_editor_job(
    *,
    browser,
    semaphore: asyncio.Semaphore,
    sample_index: int,
    page_data: dict,
    system: dict,
    theme: dict,
    viewport: dict,
) -> dict:
    async with semaphore:
        state = page_data["state"]

        try:
            print(
                f"[CAPCUT EDITOR] "
                f"sample={sample_index} "
                f"state={state} "
                f"viewport={viewport['name']} "
                f"theme={theme['mode']}"
            )

            scroll_percentages = (
                [0]
                if page_data["popup_visible"] or viewport["width"] > 800
                else SCROLL_PERCENTAGES
            )

            await render_page(
                browser=browser,
                sample_index=sample_index,
                page_type=f"editor_{state}",
                template_name="editor.html",
                context_key="capcut",
                page_data=page_data,
                system=system,
                theme=theme,
                viewport=viewport,
                template_dir=TEMPLATE_DIR,
                output_root=OUTPUT_ROOT,
                output_subdir="editor",
                annotation_profiles=ANNOTATION_PROFILES,
                min_visible_ratio=0.20,
                capture_full_page=CAPTURE_FULL_PAGE,
                capture_viewports=CAPTURE_VIEWPORTS,
                scroll_percentages=scroll_percentages,
                save_visualizations=SAVE_VISUALIZATIONS,
            )

            return {
                "status": "success",
                "sample_index": sample_index,
                "state": state,
                "viewport": viewport["name"],
            }

        except Exception as error:
            print(
                f"[CAPCUT EDITOR FAILED] "
                f"sample={sample_index} "
                f"state={state} "
                f"viewport={viewport['name']} "
                f"error={error!r}"
            )

            return {
                "status": "failed",
                "sample_index": sample_index,
                "state": state,
                "viewport": viewport["name"],
                "error": repr(error),
            }


async def main(browser) -> None:
    viewports = get_viewports_by_names(SELECTED_VIEWPORTS)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_WORKERS)

    successful = 0
    failed_results = []

    sample_index = 0

    for state in EDITOR_STATES:
        for _ in range(NUM_SAMPLES_PER_STATE):
            base_data = generate_editor_data(
                sample_index=sample_index,
                media_dir=MEDIA_DIR,
            )

            page_data = apply_editor_state(base_data, state)
            theme = generate_theme()

            results = await asyncio.gather(
                *[
                    render_editor_job(
                        browser=browser,
                        semaphore=semaphore,
                        sample_index=sample_index,
                        page_data=page_data,
                        system=generate_system_data(
                            style="random",
                            icon_density="random",
                            viewport=viewport,
                        ),
                        theme=theme,
                        viewport=viewport,
                    )
                    for viewport in viewports
                ]
            )

            successful += sum(
                result["status"] == "success"
                for result in results
            )

            failed_results.extend(
                result
                for result in results
                if result["status"] == "failed"
            )

            sample_index += 1

    print(
        f"[CAPCUT EDITOR COMPLETE] "
        f"successful={successful} "
        f"failed={len(failed_results)}"
    )

    if failed_results:
        raise RuntimeError(
            f"{len(failed_results)} CapCut editor jobs failed. "
            "See the job errors above."
        )


async def run() -> None:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)

        try:
            await main(browser)
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(run())