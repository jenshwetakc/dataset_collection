"""Opt-in pointer overlap policy for the existing all_common renderer.

Place beside your app's runner, then replace its render_page import with:
    from .pointer_overlap_renderer import render_page
or, for a standalone script:
    from pointer_overlap_renderer import render_page

No shared module globals or DOM attributes are changed. Each application must
explicitly import this renderer to enable the policy.
"""
from __future__ import annotations

import inspect
from types import FunctionType
from social_media.common import all_common as _common

_POINTER = '#synthetic_pointer, [data-semantic="mouse_pointer"], [data-annotation-pointer="true"]'


class _ElementView:
    """Rewrite only the two relevant JS operations, without changing the DOM."""
    def __init__(self, element, *, ignore_pointer_hits=False,
                 exclude_pointer_occluders=False):
        self._element = element
        self._ignore_hits = ignore_pointer_hits
        self._exclude_occluders = exclude_pointer_occluders

    def __getattr__(self, name):
        return getattr(self._element, name)

    async def evaluate(self, expression, *args, **kwargs):
        import re
        import json
        selector = json.dumps(_POINTER)
        if isinstance(expression, str):
            if self._ignore_hits:
                # Ignore only synthetic pointers; genuine popups still block hits.
                expression = expression.replace(
                    'document.elementFromPoint',
                    '((x,y) => document.elementsFromPoint(x,y).find('
                    f'n => !n.closest({selector})) || null)',
                )
            if self._exclude_occluders:
                expression, count = re.subn(
                    r'''document\.querySelectorAll\(\s*(['"])\[data-occluder="true"\]\1\s*\)''',
                    lambda _: 'Array.from(document.querySelectorAll('
                    '\'[data-occluder="true"]\')).filter('
                    f'n => !n.closest({selector}))',
                    expression,
                )
                if count != 1:
                    raise RuntimeError(
                        'Unsupported all_common occluder implementation: '
                        'expected one data-occluder selector. No fallback applied.'
                    )
        return await self._element.evaluate(expression, *args, **kwargs)


_original_visible = _common.is_actually_visible
_original_occluders = _common.get_effective_occluder_rects


async def _is_pointer(element):
    return await element.evaluate(
        '(el, selector) => el.matches(selector)', _POINTER
    )


async def _visible(element, min_visible_points=2):
    if await _is_pointer(element):
        # Retain original style, size and viewport checks. Pointer overlap itself
        # must not remove the pointer annotation.
        return await _original_visible(element, min_visible_points=0)
    return await _original_visible(
        _ElementView(element, ignore_pointer_hits=True),
        min_visible_points=min_visible_points,
    )


async def _occluders(element, viewport_width, viewport_height):
    if await _is_pointer(element):
        return []  # Pointer box is not cut by GUI occluder rectangles.
    return await _original_occluders(
        _ElementView(element, exclude_pointer_occluders=True),
        viewport_width, viewport_height,
    )


# Clone renderer functions into a private namespace. Patching the shared module
# would affect other apps and concurrent jobs, so never mutate _common here.
_namespace = dict(vars(_common))
for _name, _value in vars(_common).items():
    if inspect.isfunction(_value) and _value.__globals__ is vars(_common):
        _clone = FunctionType(
            _value.__code__, _namespace, _value.__name__,
            _value.__defaults__, _value.__closure__,
        )
        _clone.__kwdefaults__ = _value.__kwdefaults__
        _clone.__annotations__ = dict(_value.__annotations__)
        _namespace[_name] = _clone
_namespace['is_actually_visible'] = _visible
_namespace['get_effective_occluder_rects'] = _occluders
render_page = _namespace['render_page']
