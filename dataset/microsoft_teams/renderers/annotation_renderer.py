"""Teams-only extraction adjustments; the shared module/file are not modified."""
from functools import lru_cache
import importlib.util
from social_media.common import all_common as shared
from social_media.microsoft_teams.renderers.occlusion import clip_bbox_against_occluders


@lru_cache(maxsize=2)
def _renderer(floating):
    spec = importlib.util.spec_from_file_location(
        __name__ + ("._floating" if floating else "._normal"), shared.__file__)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load shared annotation renderer")
    local = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(local)
    original_occluders = local.get_effective_occluder_rects

    async def effective_occluders(element, viewport_width, viewport_height):
        # extract_annotations has already checked the pointer's actual visibility.
        # An underlying popup must not clip this foreground cursor.
        if await element.get_attribute("data-semantic") == "mouse_pointer":
            return []
        return await original_occluders(element, viewport_width, viewport_height)

    local.get_effective_occluder_rects = effective_occluders
    if floating:
        local.clip_bbox_against_occluders = clip_bbox_against_occluders
    return local


async def render_page(**kwargs):
    data = kwargs.get("page_data", {})
    floating = data.get("popup_mode") in {"cookie", "notification"}
    return await _renderer(floating).render_page(**kwargs)
