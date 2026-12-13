"""Rectangle subtraction for AliExpress's non-modal floating surfaces."""
from __future__ import annotations


def subtract_rectangle(box: dict, cover: dict) -> list[dict]:
    x, y = box["x"], box["y"]
    right, bottom = x + box["width"], y + box["height"]
    left_i, top_i = max(x, cover["x"]), max(y, cover["y"])
    right_i = min(right, cover["x"] + cover["width"])
    bottom_i = min(bottom, cover["y"] + cover["height"])
    if left_i >= right_i or top_i >= bottom_i:
        return [dict(box)]
    # Four non-overlapping strips; none intersects the cover.
    candidates = [
        (x, y, right-x, top_i-y),
        (x, bottom_i, right-x, bottom-bottom_i),
        (x, top_i, left_i-x, bottom_i-top_i),
        (right_i, top_i, right-right_i, bottom_i-top_i),
    ]
    return [dict(x=a, y=b, width=w, height=h)
            for a, b, w, h in candidates if w > 0 and h > 0]


def clip_bbox_against_occluders(box: dict, occluders: list[dict]) -> dict | None:
    # Preserve alternatives until all occluders have been subtracted.
    fragments = [dict(box)]
    for cover in occluders:
        fragments = [part for fragment in fragments
                     for part in subtract_rectangle(fragment, cover)]
        if not fragments:
            return None
    # The shared export format uses one rectangle per element.
    return max(fragments, key=lambda r: r["width"] * r["height"])
