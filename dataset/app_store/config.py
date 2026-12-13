from pathlib import Path
NUM_SAMPLES = 1
PAGE_NAMES = "all"
STATE_NAMES = "all"
SELECTED_VIEWPORTS = [    "small_mobile",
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
MAX_CONCURRENT_WORKERS = 4
ANNOTATION_PROFILES = ["big_components", "small_elements"]
SCROLL_PERCENTAGES = [0, 25, 50, 75, 100]
SAVE_VISUALIZATIONS = True
THEME_MODE = "random"
BRAND_SEED = "#0066CC"
ASSETS_DIR = None  # Optional app-id-specific screenshot override directories.
OUTPUT_ROOT = Path(__file__).resolve().parent / "output"
COMMON_RENDERER_MODULE = "social_media.common.all_common"
