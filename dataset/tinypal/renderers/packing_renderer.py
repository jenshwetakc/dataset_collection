from __future__ import annotations

import asyncio
import random
from pathlib import Path

from playwright.async_api import async_playwright

from social_media.common.palette_generator import (
    generate_accessible_theme,
)
from social_media.common.dynamic_system_generator import (
    generate_system_data,
)
from social_media.common.viewport import (
    get_viewports_by_names,
)
from social_media.tinypal.generators.packing_generator import (
    PACKING_STATES,
    apply_packing_state,
    generate_packing_data,
)
from social_media.tinypal.renderers.common_renderer import (
    render_page,
)


TINYPAL_ROOT = Path(__file__).resolve().parents[1]

TEMPLATE_DIR = TINYPAL_ROOT / "templates"
OUTPUT_ROOT = TINYPAL_ROOT / "output"

NUM_SAMPLES = 1  # Number of complete state sweeps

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

SCROLL_PERCENTAGES = [0, 25, 50, 75, 100]

MAX_CONCURRENT_WORKERS = 4


def generate_theme() -> dict:
    mode = (
        random.choice(["light", "dark"])
        if THEME_MODE == "random"
        else THEME_MODE
    )

    return generate_accessible_theme(mode=mode)


async def render_packing_job(
    *,
    browser,
    semaphore: asyncio.Semaphore,
    sample_index: int,
    page_data: dict,
    theme: dict,
    viewport: dict,
) -> dict:
    async with semaphore:
        state = page_data["state"]

        try:
            system = generate_system_data(
                style="random",
                icon_density="random",
                viewport=viewport,
            )

            print(
                f"[TINYPAL PACKING] "
                f"sample={sample_index} "
                f"state={state} "
                f"viewport={viewport['name']} "
                f"theme={theme['mode']}"
            )

            await render_page(
                browser=browser,
                sample_index=sample_index,
                page_type=f"packing_{state}",
                template_name="packing.html",
                context_key="tinypal",
                page_data=page_data,
                system=system,
                theme=theme,
                viewport=viewport,
                template_dir=TEMPLATE_DIR,
                output_root=OUTPUT_ROOT,
                output_subdir="packing",
                annotation_profiles=ANNOTATION_PROFILES,
                capture_full_page=False,
                capture_viewports=True,
                scroll_percentages=(
                    [0]
                    if page_data["popup_visible"]
                    else SCROLL_PERCENTAGES
                ),
                save_visualizations=True,
            )

            return {
                "status": "success",
                "sample_index": sample_index,
                "state": state,
                "viewport": viewport["name"],
            }

        except Exception as error:
            print(
                f"[TINYPAL PACKING FAILED] "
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
    viewports = get_viewports_by_names(
        SELECTED_VIEWPORTS
    )

    semaphore = asyncio.Semaphore(
        MAX_CONCURRENT_WORKERS
    )

    state_order = list(PACKING_STATES)
    random.shuffle(state_order)

    successful = 0
    failed_results = []

    for sample_round in range(NUM_SAMPLES):
        for state_index, state in enumerate(state_order):
            sample_index = sample_round * len(state_order) + state_index
            base_data = generate_packing_data(
                sample_index=sample_index,
            )

            page_data = apply_packing_state(
                base_data,
                state,
            )

            theme = generate_theme()

            results = await asyncio.gather(
                *[
                    render_packing_job(
                        browser=browser,
                        semaphore=semaphore,
                        sample_index=sample_index,
                        page_data=page_data,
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

    print(
        f"[TINYPAL PACKING COMPLETE] "
        f"successful={successful} "
        f"failed={len(failed_results)}"
    )

    if failed_results:
        raise RuntimeError(
            f"{len(failed_results)} packing jobs failed. "
            "See the errors above."
        )


async def run() -> None:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True,
        )

        try:
            await main(browser)
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(run())
