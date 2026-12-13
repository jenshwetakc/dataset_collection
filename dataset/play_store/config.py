from pathlib import Path
NUM_SAMPLES = 1
SELECTED_VIEWPORTS = ["small_mobile",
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
    "ultrawide",]
PAGE_NAMES = "all"
STATE_NAMES = "all"
MAX_CONCURRENT_WORKERS = 4
SCROLL_PERCENTAGES = [0, 25, 50, 75, 100]
ANNOTATION_PROFILES = ["big_components", "small_elements"]
SAVE_VISUALIZATIONS = True
THEME_MODE = "random"
ASSETS_DIR = None  # Optional directory of local images; passed into the generator.
OUTPUT_ROOT = Path(__file__).resolve().parent / "output"
COMMON_RENDERER_MODULE = "social_media.common.all_common"

# NUM_SAMPLES=1
# MAX_CONCURRENT_WORKERS=4
# SELECTED_VIEWPORTS=['small_mobile','ultrawide']
# ANNOTATION_PROFILES=['big_components','small_elements']
# SCROLL_PERCENTAGES=[0,25,50,75,100]
# SAVE_VISUALIZATIONS=True
