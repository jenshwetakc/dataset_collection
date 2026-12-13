NUM_SAMPLES=1
MAX_CONCURRENT_WORKERS=4
SELECTED_VIEWPORTS=["small_mobile",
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
ANNOTATION_PROFILES=['big_components','small_elements']
SCROLL_PERCENTAGES=[0,25,50,75,100]
SAVE_VISUALIZATIONS=True
# --- data generator knobs ----------------------------------------------------
DATA_SEED='ibkr-v1'        # change to get a completely different set of accounts
EDGE_CASE_RATE=0.35        # share of samples with 1-3 quirks (margin stress, halted symbol, tiny/whale account...)
MAX_ROWS=60                # cap on rows rendered per table (totals still use every row)
BRAND_NAME='Meridian Trader'          # fictional on-screen brand; layout follows a pro brokerage client portal
BRAND_DOMAIN='meridiantrader.example'  # shown in the browser address bar
