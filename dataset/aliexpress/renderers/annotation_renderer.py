"""Use an isolated instance of the installed shared renderer for AliExpress only.

The shared Python file and its imported module are never modified.
Only AliExpress's cookie-banner/toast jobs use the alternate clipping function.
"""
from __future__ import annotations

import importlib.util
from functools import lru_cache

from social_media.common import all_common as shared
from social_media.aliexpress.renderers.occlusion import clip_bbox_against_occluders


@lru_cache(maxsize=1)
def _floating_renderer():
    spec = importlib.util.spec_from_file_location(
        __name__ + "._isolated_common", shared.__file__
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the shared annotation renderer")
    isolated = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(isolated)
    isolated.clip_bbox_against_occluders = clip_bbox_against_occluders
    return isolated


async def render_page(**kwargs):
    data = kwargs.get("page_data", {})
    floating = (
        data.get("state") == "cookie_banner"
        or (data.get("notification_visible") and not data.get("popup_visible"))
    )
    renderer = _floating_renderer() if floating else shared
    return await renderer.render_page(**kwargs)
