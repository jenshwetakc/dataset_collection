"""Shared YouTube screenshot renderer settings.

Edit these defaults here, or override them through runner.py:
    python runner.py --samples 2 --viewports standard_iphone desktop_fhd
"""

from __future__ import annotations

import os


DEFAULT_NUM_SAMPLES = 1
DEFAULT_SELECTED_VIEWPORTS = [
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

NUM_SAMPLES = int(
    os.environ.get("YOUTUBE_RENDER_NUM_SAMPLES", DEFAULT_NUM_SAMPLES)
)
SELECTED_VIEWPORTS = [
    name.strip()
    for name in os.environ.get(
        "YOUTUBE_RENDER_VIEWPORTS",
        ",".join(DEFAULT_SELECTED_VIEWPORTS),
    ).split(",")
    if name.strip()
]

if NUM_SAMPLES < 1:
    raise ValueError("NUM_SAMPLES must be at least 1")
if not SELECTED_VIEWPORTS:
    raise ValueError("Select at least one viewport")
