from __future__ import annotations

import asyncio
import random

from playwright.async_api import async_playwright

from social_media.amazon.generators.customer_service_generator import (
CUSTOMER_SERVICE_STATES,
    generate_customer_service_data,
)
from social_media.amazon.renderers.common_renderer import (
    render_amazon_page,
)
from social_media.common.palette_generator import (
    generate_accessible_theme,
)
from social_media.common.system_generator import (
    generate_system_data,
)
from social_media.common.viewport import (
    get_viewports_by_names,
)


NUM_SAMPLES = 1

SELECTED_VIEWPORTS = [
    # "small_mobile",
    # "standard_android",
    # "standard_iphone",
    # "large_mobile",
    # "mobile_landscape",
    # "tablet_portrait",
    # "large_tablet_portrait",
    # "tablet_landscape",
    # "foldable",
    # "small_laptop",
    # "laptop",
    # "large_laptop",
    # "desktop_fhd",
    # "desktop_qhd",
    # "desktop_4k",
    "ultrawide",
]

ANNOTATION_PROFILES = [
    "big_components",
    "small_elements",
]

THEME_MODE = "random"

CAPTURE_FULL_PAGE = False
CAPTURE_VIEWPORTS = True

SCROLL_PERCENTAGES = [
    0,
    25,
    50,
    75,
    100,
]

MAX_CONCURRENT_WORKERS = 4


def generate_theme() -> dict:
    mode = (
        random.choice(["light", "dark"])
        if THEME_MODE == "random"
        else THEME_MODE
    )
    return generate_accessible_theme(mode=mode)


async def render_customer_service_job(
    *,
    browser,
    semaphore: asyncio.Semaphore,
    sample_index: int,
    amazon: dict,
    system: dict,
    theme: dict,
    viewport: dict,
) -> dict:
    async with semaphore:
        try:
            print(
                f"[AMAZON CUSTOMER SERVICE] "
                f"sample={sample_index} "
                f"viewport={viewport['name']} "
                f"theme={theme['mode']}"
            )

            await render_amazon_page(
                browser=browser,
                sample_index=sample_index,
                page_type="customer_service",
                template_name="customer_service.html",
                context_key="amazon",
                page_data=amazon,
                system=system,
                theme=theme,
                viewport=viewport,
                output_subdir="customer_service",
                annotation_profiles=ANNOTATION_PROFILES,
                capture_full_page=CAPTURE_FULL_PAGE,
                capture_viewports=CAPTURE_VIEWPORTS,
                scroll_percentages=SCROLL_PERCENTAGES,
            )

            return {
                "status": "success",
                "sample_index": sample_index,
                "viewport": viewport["name"],
            }
        except Exception as error:
            print(
                f"[AMAZON CUSTOMER SERVICE FAILED] "
                f"sample={sample_index} "
                f"viewport={viewport['name']} "
                f"error={error}"
            )
            return {
                "status": "failed",
                "sample_index": sample_index,
                "viewport": viewport["name"],
                "error": str(error),
            }


async def main(browser) -> None:
    viewports = get_viewports_by_names(SELECTED_VIEWPORTS)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_WORKERS)
    jobs = []

    for sample_index in range(NUM_SAMPLES):
        for state_index, state in enumerate(CUSTOMER_SERVICE_STATES):
            # Give each state a unique index so its output files don't overwrite
            # another state's files.
            sample_index = sample_index * len(CUSTOMER_SERVICE_STATES) + state_index

            amazon = generate_customer_service_data(state=state)
            # amazon = generate_customer_service_data()
            system = generate_system_data()
            theme = generate_theme()

            print("\n==========================================")
            print("AMAZON CUSTOMER SERVICE SAMPLE", sample_index)
            print("State:", amazon["state"])
            print("Orders:", len(amazon["recent_orders"]))
            print("Chat:", amazon["show_chat"])
            print("Callback:", amazon["show_callback"])
            print("Theme:", theme["mode"])
            print("==========================================")

            for viewport in viewports:
                jobs.append(
                    render_customer_service_job(
                        browser=browser,
                        semaphore=semaphore,
                        sample_index=sample_index,
                        amazon=amazon,
                        system=system,
                        theme=theme,
                        viewport=viewport,
                    )
                )

    results = await asyncio.gather(*jobs)

    successful = sum(
        result["status"] == "success"
        for result in results
    )
    failed = len(results) - successful

    print(
        f"[AMAZON CUSTOMER SERVICE COMPLETE] "
        f"successful={successful} "
        f"failed={failed}"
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