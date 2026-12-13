"""Page data for the brokerage screenshot dataset.

Same interface as the Notion module: ``STATES``, ``MODALS``,
``generate_data(page, sample_index, assets_dir)`` and ``apply_state(base, state)``.
Each sample is one simulated account (``world.build_world``); every page is a
view of it (``views.py``), and states re-project the same account (a filter,
a sort, a selected row, an open dialog) rather than relabel the page.
"""
from __future__ import annotations

import copy

from .views import build_page

try:
    from ..config import DATA_SEED as _SEED  # type: ignore
except Exception:  # pragma: no cover
    _SEED = 'ibkr-v1'
try:
    from ..config import EDGE_CASE_RATE as _EDGE  # type: ignore
except Exception:  # pragma: no cover
    _EDGE = 0.35
try:
    from ..config import MAX_ROWS as _MAX_ROWS  # type: ignore
except Exception:  # pragma: no cover
    _MAX_ROWS = 60

STATES = {
    'portfolio': ['overview', 'by_asset_class', 'by_currency', 'selected', 'account_menu', 'notification', 'cookie_banner'],
    'positions': ['all', 'filtered', 'sorted', 'selected', 'column_menu', 'side_peek', 'close_dialog'],
    'orders': ['working', 'filled', 'cancelled', 'selected', 'modify_panel', 'cancel_dialog', 'notification'],
    'order_ticket': ['limit_buy', 'stop_sell', 'bracket', 'option_order', 'preview_dialog', 'margin_warning', 'transmitted'],
    'trades': ['today', 'history', 'selected', 'filtered', 'date_menu', 'detail_panel', 'export_dialog'],
    'watchlist': ['default', 'custom', 'sorted', 'selected', 'column_menu', 'alert_panel', 'add_symbol_dialog'],
    'quote': ['overview', 'depth', 'time_sales', 'news', 'trade_panel', 'alert_dialog', 'notification'],
    'chart': ['intraday', 'daily', 'weekly', 'indicators', 'crosshair', 'indicator_menu', 'compare_panel'],
    'option_chain': ['chain', 'greeks', 'selected', 'strategy', 'expiry_menu', 'strategy_panel', 'order_dialog'],
    'account': ['summary', 'margin', 'cash', 'selected', 'details_panel', 'currency_dialog', 'notification'],
    'performance': ['summary', 'monthly', 'allocation', 'selected', 'period_menu', 'benchmark_panel', 'export_dialog'],
    'transfers': ['history', 'deposit', 'withdraw', 'selected', 'bank_panel', 'confirm_dialog', 'cancel_dialog'],
    'statements': ['activity', 'tax', 'selected', 'custom', 'format_menu', 'delivery_panel', 'generate_dialog'],
    'alerts': ['active', 'triggered', 'inactive', 'selected', 'alert_menu', 'new_alert_dialog', 'notification'],
    'scanner': ['top_gainers', 'top_losers', 'most_active', 'selected', 'scanner_menu', 'filter_panel', 'save_dialog'],
    'news': ['all', 'holdings', 'filtered', 'selected', 'source_menu', 'article_panel', 'notification'],
    'messages': ['inbox', 'unread', 'archived', 'selected', 'detail_panel', 'compose_dialog', 'empty'],
    'settings': ['profile', 'trading_permissions', 'market_data', 'selected', 'security_panel', 'save_dialog', 'signout_dialog'],
}
MODALS = {'close_dialog', 'cancel_dialog', 'preview_dialog', 'margin_warning', 'export_dialog', 'add_symbol_dialog',
          'alert_dialog', 'order_dialog', 'currency_dialog', 'confirm_dialog', 'generate_dialog', 'new_alert_dialog',
          'save_dialog', 'compose_dialog', 'signout_dialog'}


def popup_mode(state):
    if state in MODALS:
        return 'modal'
    if state == 'cookie_banner':
        return 'cookie'
    if state in ('notification', 'transmitted'):
        return 'notification'
    if state == 'side_peek':
        return 'peek'
    if state.endswith('_menu'):
        return 'menu'
    if state.endswith('_panel'):
        return 'panel'
    return None


def _build(page, sample_index, state, assets_dir=None):
    if page not in STATES:
        raise ValueError(f'Unknown page: {page}')
    if state not in STATES[page]:
        raise ValueError(f'Unknown state {state!r} for {page}')
    d = build_page(page, sample_index, state, seed=_SEED, edge=_EDGE, max_rows=_MAX_ROWS)
    mode = popup_mode(state)
    d.update(page=page, state=state, sample_index=sample_index, popup_mode=mode, popup_visible=state in MODALS,
             keyboard_visible=False)
    d.setdefault('pointer_target', 'main_action')
    if mode and not d.get('surface'):
        d['surface'] = dict(title=state.replace('_', ' ').title(), intro='', foot=[('surface_done', 'Done', True)])
    return d


def generate_data(page, sample_index=0, assets_dir=None):
    return _build(page, sample_index, STATES[page][0], assets_dir)


def apply_state(base, state):
    if state not in STATES[base['page']]:
        raise ValueError(state)
    if state == base['state']:
        return copy.deepcopy(base)
    return _build(base['page'], base['sample_index'], state)
