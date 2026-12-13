"""Projections of one simulated account into page data.

Every string a template shows is formatted here with the account's own locale
(number style, date style, 12/24h clock, negative style, red-up colours), so
templates stay declarative. Rows share one shape so a single table macro can
render positions, orders, executions, watchlists, scanners, alerts, transfers
and statements:

    row = dict(id, uid, sym, sub, badge, cells=[dict(t=text, tone='pos'|'neg'|'', cls=...)], selected, flags)
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta

from . import lexicon as L
from .market import (R, bs, dp_for, expiries_after, iv_at, risk_free, round_tick, strike_step, tick_for)
from .world import build_world

try:
    from ..config import BRAND_NAME as _BRAND, BRAND_DOMAIN as _DOMAIN  # type: ignore
except Exception:  # pragma: no cover
    _BRAND, _DOMAIN = 'Meridian Trader', 'meridiantrader.example'

KIND_LABEL = {'STK': 'Stock', 'ETF': 'ETF', 'OPT': 'Option', 'FUT': 'Future', 'CASH': 'Forex', 'CRYPTO': 'Crypto',
              'BOND': 'Bond'}
CLASS_LABEL = {'STK': 'Stocks', 'ETF': 'ETFs', 'OPT': 'Options', 'FUT': 'Futures', 'CRYPTO': 'Crypto', 'BOND': 'Bonds'}
NAV = [('portfolio', 'Portfolio', 'pie_chart'), ('positions', 'Positions', 'list_alt'), ('orders', 'Orders', 'receipt_long'),
       ('order_ticket', 'Trade', 'swap_horiz'), ('trades', 'Activity', 'history'), ('watchlist', 'Watchlists', 'visibility'),
       ('quote', 'Quote', 'request_quote'), ('chart', 'Charts', 'candlestick_chart'), ('option_chain', 'Options', 'stacked_line_chart'),
       ('scanner', 'Scanners', 'radar'), ('news', 'News', 'newspaper'), ('account', 'Account', 'account_balance'),
       ('performance', 'Performance', 'insights'), ('transfers', 'Transfer & Pay', 'payments'),
       ('statements', 'Statements', 'description'), ('alerts', 'Alerts', 'notifications_active'),
       ('messages', 'Messages', 'mail'), ('settings', 'Settings', 'settings')]
PAGE_TITLES = {k: v for k, v, _ in NAV}
PAGE_TITLES.update(order_ticket='Order Ticket', trades='Trades & Activity', watchlist='Watchlist', quote='Quote Details',
                   chart='Chart', option_chain='Option Chain', account='Account Summary', performance='Performance Analytics',
                   transfers='Transfer & Pay', scanner='Market Scanner', messages='Message Center')


def build_page(page, sample_index, state, seed, edge, max_rows):
    w = build_world(sample_index, seed, edge)
    v = V(w, page, state, sample_index, seed, max_rows)
    d = v.common()
    d.update(getattr(v, 'p_' + page)())
    return d


class V:
    def __init__(self, w, page, state, idx, seed, max_rows):
        self.w, self.S, self.f = w, w['seed_world'], w['fmt']
        self.page, self.state, self.max_rows = page, state, max_rows
        self.rp = R(f'{seed}:{idx}:{page}')            # stable across states of this page
        self.rs = R(f'{seed}:{idx}:{page}:{state}')    # varies per state
        self.inst = w['inst']
        self.base = w['base']

    # ------------------------------------------------------------- formatting
    def px(self, ins, x):
        if x is None:
            return '—'
        if ins['kind'] == 'CASH':
            dp = 3 if 'JPY' in ins['sym'] else 5
        elif ins['kind'] == 'OPT':
            dp = 2
        elif ins['kind'] == 'BOND':
            dp = 3
        else:
            dp = dp_for(tick_for(ins, x))
            if ins['kind'] == 'FUT' and ins['root'] == 'ZN':
                dp = 4
        return self.f.num(x, dp)

    def money(self, x, ccy=None, dp=2, sign=False):
        s = self.f.num(x, dp if (ccy or self.base) != 'JPY' else 0, sign)
        return f'{s} {ccy}' if ccy else s

    def tone(self, x):
        return 'pos' if x is not None and x > 1e-9 else 'neg' if x is not None and x < -1e-9 else ''

    def cell(self, t, tone='', cls=''):
        return dict(t=t, tone=tone, cls=cls)

    def pnl(self, x, ccy=None, dp=2):
        return self.cell(self.money(x, ccy, dp, sign=True), self.tone(x), 'num')

    def pct(self, x, dp=2):
        return self.cell(self.f.pct(x, dp), self.tone(x), 'num')

    def num(self, t):
        return self.cell(t, '', 'num')

    def loc(self, t):
        return self.S.loc(t)

    def when(self, t, sec=False):
        lt = self.loc(t)
        if lt.date() == self.w['now_local'].date():
            return self.f.time(lt, sec)
        return self.f.date(lt)

    def sym(self, ins):
        k = ins['kind']
        if k == 'OPT':
            und = self.inst[ins['und']]
            return dict(sym=ins['sym'], sub=f"{und['name'][:34]} · {ins['ccy']}", badge='OPT')
        if k == 'FUT':
            return dict(sym=ins['sym'], sub=f"{ins['name']} · {ins['exch']}", badge='FUT')
        if k == 'CASH':
            return dict(sym=ins['sym'], sub='Forex · IDEALPRO', badge='FX')
        if k == 'BOND':
            return dict(sym=ins['sym'], sub=f"{ins['name']} · CUSIP {ins['cusip']}", badge='BOND')
        if k == 'CRYPTO':
            return dict(sym=ins['sym'], sub=f"{ins['name']} · {ins['exch']}", badge='CRYPTO')
        return dict(sym=ins['sym'], sub=f"{ins['name']} · {ins['exch']}" + (f" · {ins['ccy']}" if ins['ccy'] != 'USD' else ''),
                    badge='ETF' if k == 'ETF' else '')

    # ---------------------------------------------------------------- quotes
    def quote(self, ins):
        S = self.S
        last = S.last_px(ins)
        prev = S.prev_close(ins)
        r = R(f"{ins['uid']}:q:{self.w['now'].isoformat()}")
        tick = tick_for(ins, max(last, 1e-6))
        liq = ins.get('avg_vol', 1e5) or 1e5
        if ins['kind'] == 'OPT':
            spr = max(0.01, round(last * 0.04, 2) if last > 0.2 else 0.01)
            bid = max(0.0, round(last - spr * r.uniform(0.3, 0.7), 2))
            ask = round(bid + spr, 2)
        else:
            n_t = 1 if liq > 2e6 else 2 if liq > 3e5 else r.randint(2, 6)
            if ins['kind'] == 'CASH':
                n_t = 1
            bid = round_tick(last - tick * r.randint(0, n_t), tick)
            ask = round_tick(bid + tick * n_t, tick)
        lot = ins.get('lot', 1) or 1
        unit = (lot if lot > 1 else 100) if ins['kind'] in ('STK', 'ETF') else lot
        bsz = max(lot, int(r.lognorm(4, 1.0, 1, 900)) * unit)
        asz = max(lot, int(r.lognorm(4, 1.0, 1, 900)) * unit)
        chg = last - prev
        n = len(ins['c']) if ins['kind'] != 'OPT' else 0
        hi52 = max(ins['h'][-252:]) if n else None
        lo52 = min(ins['l'][-252:]) if n else None
        has_today = S._has_today(ins)
        vol = ins['v'][-1] if n and has_today else 0
        sess = S.sess.get(ins['uid'], {})
        q = dict(last=self.px(ins, last), chg=self.f.num(chg, dp_for(tick) if ins['kind'] != 'CASH' else 5, sign=True),
                 chg_pct=self.f.pct(chg / prev if prev else 0), tone=self.tone(chg), bid=self.px(ins, bid),
                 ask=self.px(ins, ask), bid_size=self.f.qty(bsz), ask_size=self.f.qty(asz), raw_last=last, raw_prev=prev,
                 raw_bid=bid, raw_ask=ask, raw_chg=chg, raw_chg_pct=chg / prev if prev else 0,
                 volume=self.f.compact(vol) if vol else '—', raw_vol=vol,
                 open=self.px(ins, ins['o'][-1]) if n and has_today else '—',
                 high=self.px(ins, ins['h'][-1]) if n and has_today else '—',
                 low=self.px(ins, ins['l'][-1]) if n and has_today else '—', prev=self.px(ins, prev),
                 hi52=self.px(ins, hi52) if hi52 else '—', lo52=self.px(ins, lo52) if lo52 else '—',
                 session=sess.get('label', ''), delayed=ins.get('delayed', False), halted=ins.get('halted', False),
                 raw_hi52=hi52, raw_lo52=lo52)
        if ins['halted']:
            q.update(bid='—', ask='—', bid_size='', ask_size='')
        return q

    # ---------------------------------------------------------- shared chrome
    def common(self):
        w, S, f, rs = self.w, self.S, self.f, self.rs
        b = w['bal']
        h = w['holder']
        now_l = w['now_local']
        nlv = b['nlv']
        prev = b['prev_nlv'] or nlv
        day_chg = b['daily']
        unread = [m for m in self.messages() if m['unread']]
        bench = next(i for i in self.inst.values() if i.get('benchmark'))
        bq = self.quote(bench)
        tick = []
        ri = R(f"{w['acct_id']}:indices")
        for nm, lvl, beta in L.INDICES[:ri.randint(4, 6)]:
            ch = beta * bq['raw_chg_pct'] + ri.gauss(0, 0.002)
            val = lvl * ri.uniform(0.85, 1.15)
            tick.append(dict(label=nm, value=f.num(val, 2), chg=f.pct(ch), tone=self.tone(ch)))
        for pair in ['EUR.USD', 'USD.JPY', 'GBP.USD']:
            ins = self.inst.get(f'CASH:{pair}:IDEALPRO')
            if ins:
                q = self.quote(ins)
                tick.append(dict(label=pair, value=q['last'], chg=q['chg_pct'], tone=q['tone']))
        us = next((u for u, i in self.inst.items() if i['exch'] in ('NASDAQ', 'NYSE')), None)
        markets = [dict(label='US equities', status=S.sess[us]['label'] if us else 'Closed')]
        home_u = next((u for u, i in self.inst.items() if i['kind'] == 'STK' and i['exch'] in L.HOME_EXCH.get(w['home'], [])), None)
        if home_u and w['home'] != 'US':
            markets.append(dict(label=self.inst[home_u]['exch'], status=S.sess[home_u]['label']))
        for m in markets:
            m['tone'] = 'pos' if m['status'] == 'Open' else 'warn' if m['status'] in ('Pre-market', 'After hours') else ''
        banner = None
        if w['margin_state'] == 'call':
            banner = dict(level='error', text=f"Margin deficiency: excess liquidity is {self.money(b['excess'], self.base)}. "
                                              f"Positions may be liquidated without notice unless you deposit funds or reduce positions.")
        elif w['margin_state'] == 'warning':
            banner = dict(level='warn', text=f"Low margin cushion ({f.pct(b['cushion'], 1, sign=False)}). Excess liquidity "
                                             f"{self.money(b['excess'], self.base)} vs maintenance margin {self.money(b['mm'], self.base)}.")
        elif w['halted_uid'] and self.page in ('portfolio', 'positions', 'quote', 'watchlist'):
            hi = self.inst[w['halted_uid']]
            banner = dict(level='info', text=f"Trading in {hi['sym']} is halted since {f.time(self.loc(hi['halt_at']))} {w['tz']} (news pending).")
        tabs = rs.sample(['Mail', 'Calendar', 'Docs — Budget', 'Bank — Online banking', 'Spreadsheet', 'Video', 'Maps',
                          'Market news', 'Tax portal', 'Chat', 'Notes', 'Earnings calendar'], rs.randint(2, 6))
        pos = rs.randint(0, len(tabs))
        tabs.insert(pos, f"{PAGE_TITLES.get(self.page, self.page)} | {_BRAND}")
        accts = [dict(id=w['acct_id'], label=f"{w['acct_id']} · {w['acct_type']}", current=True)]
        for k in range(self.rp.choice([0, 0, 0, 1, 2])):
            accts.append(dict(id=f"U{self.rp.randint(1000000, 19999999)}",
                              label=f"U{self.rp.randint(1000000, 19999999)} · {self.rp.choice(['Joint', 'IRA', 'Trust', 'Individual'])}", current=False))
        accts.append(dict(id=w['paper_id'], label=f"{w['paper_id']} · Paper trading", current=False))
        return dict(
            brand=_BRAND, brand_domain=_DOMAIN, page_title=PAGE_TITLES.get(self.page, self.page.title()),
            holder=dict(name=h['name'], initials=h['initials'], email=h['email'], first=h['first']),
            acct=dict(id=w['acct_id'], type=w['acct_type'], margin=w['margin'], base=self.base,
                      label=f"{w['acct_id']} · {w['acct_type']}"),
            accounts=accts, nav=[dict(page=p, label=l, icon=i, active=(p == self.page)) for p, l, i in NAV],
            ticker=tick, markets=markets, clock=f"{f.time(now_l, sec=True)} {w['tz']}", date_label=f.date(now_l),
            data_mode='Delayed 15 min' if any(i.get('delayed') for i in self.inst.values() if i['kind'] == 'STK') else 'Real-time',
            summary=[dict(key='sum_nlv', label='Net liquidation', value=self.money(nlv, self.base), tone=''),
                     dict(key='sum_daily', label='Daily P&L', value=self.money(day_chg, None, sign=True) + (f" ({f.pct(day_chg / prev)})" if prev else ''), tone=self.tone(day_chg)),
                     dict(key='sum_unreal', label='Unrealized P&L', value=self.money(b['unreal'], None, sign=True), tone=self.tone(b['unreal'])),
                     dict(key='sum_excess', label='Excess liquidity', value=self.money(b['excess']), tone='neg' if b['excess'] < 0 else ''),
                     dict(key='sum_bp', label='Buying power', value=self.money(b['bp']), tone='')],
            banner=banner, unread=len(unread), bell=len([a for a in w['alerts'] if a['status'] == 'Triggered' and a['triggered'] and (w['now'] - a['triggered']).days < 2]),
            browser_tabs=dict(titles=tabs, active=pos + 1), red_up=f.red_up, quirks=sorted(w['quirks']),
            persona=w['persona'], rows=[], cols=[], total_rows=0, surface=None, focus=None, chips=[], notification=None,
            popup_title='', toolbar_tabs=[], empty=None, now_label=f.dt(now_l))

    # ------------------------------------------------------------------ rows
    def pos_rows(self):
        out = []
        for i, p in enumerate(sorted(self.w['positions'], key=lambda p: -abs(p['mv_base']))):
            ins = self.inst[p['uid']]
            q = self.quote(ins)
            s = self.sym(ins)
            mult = 10 if ins['kind'] == 'BOND' else ins['mult']
            cost = p['cost']
            out.append(dict(id=i, uid=p['uid'], kind=ins['kind'], ccy=ins['ccy'], **s, raw=p, q=q,
                            flags=[x for x in ('halted' if ins['halted'] else '', 'delayed' if ins.get('delayed') else '') if x],
                            vals=dict(position=self.f.qty(p['qty']), last=q['last'], chg_pct=self.pct(q['raw_chg_pct']),
                                      avg=self.px(ins, p['avg']) if ins['kind'] != 'OPT' else self.f.num(p['avg'], 4),
                                      cost=self.money(cost), mv=self.money(p['mv']), unreal=self.pnl(p['unreal']),
                                      unreal_pct=self.pct(p['unreal'] / abs(cost) if cost else 0),
                                      daily=self.pnl(p['daily']), realized=self.pnl(p['realized']), ccy=ins['ccy'],
                                      mv_base=self.money(p['mv_base']), weight=self.f.pct(p['mv_base'] / self.w['bal']['nlv'] if self.w['bal']['nlv'] > 0 else 0, 1, sign=False),
                                      bid=q['bid'], ask=q['ask'], vol=q['volume'],
                                      delta=self._delta(ins, p)), selected=False))
        return out

    def _delta(self, ins, p):
        if ins['kind'] != 'OPT':
            return self.f.qty(p['qty']) if ins['kind'] in ('STK', 'ETF') else '—'
        und = self.inst[ins['und']]
        S_ = self.S.last_px(und)
        T = max(1 / 365, (datetime(ins['expiry'].year, ins['expiry'].month, ins['expiry'].day, 16) - self.w['now_et']).total_seconds() / 31536000)
        dlt = bs(S_, ins['strike'], T, risk_free(self.w['now_et'].date()), und['div_yield'], iv_at(und, ins['strike'], S_, T), ins['right'])[1]
        return self.f.num(dlt * p['qty'] * 100, 1)

    POS_COLS = {'position': ('Position', 'num'), 'last': ('Last', 'num'), 'chg_pct': ('Change %', 'num'),
                'avg': ('Avg price', 'num'), 'cost': ('Cost basis', 'num'), 'mv': ('Mkt value', 'num'),
                'unreal': ('Unrealized P&L', 'num'), 'unreal_pct': ('Unrlzd %', 'num'), 'daily': ('Daily P&L', 'num'),
                'realized': ('Realized P&L', 'num'), 'ccy': ('Ccy', ''), 'mv_base': (f'Value (base)', 'num'),
                'weight': ('% of NLV', 'num'), 'bid': ('Bid', 'num'), 'ask': ('Ask', 'num'), 'vol': ('Volume', 'num'),
                'delta': ('Delta', 'num')}

    def pos_columns(self):
        core = ['position', 'last', 'chg_pct', 'avg', 'mv', 'unreal', 'daily']
        extra = ['cost', 'unreal_pct', 'realized', 'ccy', 'mv_base', 'weight', 'bid', 'ask', 'vol', 'delta']
        cols = core + self.rp.sample(extra, self.rp.randint(1, 4))
        order = list(self.POS_COLS)
        if len({p['ccy'] for p in self.w['positions']}) > 1 and 'ccy' not in cols:
            cols.append('ccy')
        return [c for c in order if c in cols]

    def table(self, rows, cols):
        """rows with a vals dict -> generic cells in column order."""
        out = []
        for r in rows:
            cells = []
            for c in cols:
                v = r['vals'][c]
                cells.append(v if isinstance(v, dict) else self.num(v) if self.POS_COLS.get(c, ('', 'num'))[1] == 'num' else self.cell(v))
            out.append(dict(r, cells=cells))
        return out

    def select(self, rows):
        if rows:
            i = self.rs.randint(0, min(len(rows), self.max_rows) - 1)
            rows[i]['selected'] = True
            return rows[i]
        return None

    def cap(self, rows):
        return rows[:self.max_rows]

    # --------------------------------------------------------------- charts
    def line_svg(self, series, w=640, h=200, bench=None, area=True, cls='nlv'):
        if len(series) < 2:
            series = series * 2 if series else [(None, 0.0), (None, 0.0)]
        ys = [v for _, v in series] + ([v for _, v in bench] if bench else [])
        lo, hi = min(ys), max(ys)
        if hi - lo < 1e-9:
            hi, lo = hi + 1, lo - 1
        pad = (hi - lo) * 0.08
        lo, hi = lo - pad, hi + pad
        L_, R_, T_, B_ = 6, w - 64, 8, h - 22

        def xy(i, v, n):
            return L_ + (R_ - L_) * i / max(1, n - 1), B_ - (B_ - T_) * (v - lo) / (hi - lo)

        pts = [xy(i, v, len(series)) for i, (_, v) in enumerate(series)]
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        parts = []
        for k in range(4):
            v = lo + (hi - lo) * (k + 0.5) / 4
            _, y = xy(0, v, 2)
            parts.append(f'<line x1="{L_}" x2="{R_}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                         f'<text x="{R_ + 6}" y="{y + 4:.1f}" class="axis">{self.f.compact(v) if abs(v) >= 1000 else self.f.num(v, 2)}</text>')
        n = len(series)
        for k in range(5):
            i = int((n - 1) * k / 4)
            dt = series[i][0]
            if dt is not None:
                x, _ = xy(i, 0, n)
                lab = self.f.date(dt, year=False) if not isinstance(dt, str) else dt
                parts.append(f'<text x="{x:.1f}" y="{h - 5}" class="axis" text-anchor="middle">{lab}</text>')
        if area:
            parts.append(f'<path d="{d} L{pts[-1][0]:.1f},{B_} L{pts[0][0]:.1f},{B_} Z" class="area {cls}"/>')
        if bench:
            bp = [xy(i, v, len(bench)) for i, (_, v) in enumerate(bench)]
            parts.append('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in bp) + '" class="line bench"/>')
        parts.append(f'<path d="{d}" class="line {cls}"/>')
        parts.append(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.5" class="dot {cls}"/>')
        return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img">' + ''.join(parts) + '</svg>'

    def candle_svg(self, ins, bars, w=900, h=380, sma=(), volume=True, markers=(), cross=None, rsi=False, compare=None):
        """bars: list of (label, o, h, l, c, v)."""
        n = len(bars)
        if n == 0:
            return '<svg viewBox="0 0 10 10"></svg>'
        his = [b[2] for b in bars]
        los = [b[3] for b in bars]
        lo, hi = min(los), max(his)
        if hi - lo < 1e-12:
            hi, lo = hi * 1.01 + 1e-6, lo * 0.99
        pad = (hi - lo) * 0.06
        lo, hi = lo - pad, hi + pad
        L_, R_, T_ = 6, w - 70, 10
        ph = h * (0.62 if rsi else 0.74)
        B_ = T_ + ph
        vb_top, vb_bot = B_ + 8, B_ + (h * 0.14 if volume else 0)
        cw = (R_ - L_) / n

        def y(v):
            return B_ - (B_ - T_) * (v - lo) / (hi - lo)
        parts = []
        for k in range(5):
            v = lo + (hi - lo) * (k + 0.5) / 5
            parts.append(f'<line x1="{L_}" x2="{R_}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="grid"/>'
                         f'<text x="{R_ + 6}" y="{y(v) + 4:.1f}" class="axis">{self.px(ins, v)}</text>')
        vmax = max([b[5] for b in bars] + [1])
        for i, (lab, o, hh, ll, c, v) in enumerate(bars):
            x = L_ + cw * (i + 0.5)
            up = c >= o
            cls = 'cu' if up else 'cd'
            parts.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y(hh):.1f}" y2="{y(ll):.1f}" class="wick {cls}"/>')
            top, bot = y(max(o, c)), y(min(o, c))
            parts.append(f'<rect x="{x - cw * 0.36:.1f}" y="{top:.1f}" width="{max(0.8, cw * 0.72):.1f}" height="{max(0.8, bot - top):.1f}" class="body {cls}"/>')
            if volume and v:
                vh = (vb_bot - vb_top) * v / vmax
                parts.append(f'<rect x="{x - cw * 0.36:.1f}" y="{vb_bot - vh:.1f}" width="{max(0.8, cw * 0.72):.1f}" height="{vh:.1f}" class="vol {cls}"/>')
        for per, cls in sma:
            if n > per:
                pts = []
                for i in range(per - 1, n):
                    m = sum(b[4] for b in bars[i - per + 1:i + 1]) / per
                    pts.append(f'{L_ + cw * (i + 0.5):.1f},{y(m):.1f}')
                parts.append(f'<path d="M{" L".join(pts)}" class="line {cls}"/>')
        if compare:
            c0 = bars[0][4]
            k0 = compare[0]
            pts = [f'{L_ + cw * (i + 0.5):.1f},{y(c0 * compare[i] / k0):.1f}' for i in range(min(n, len(compare)))]
            parts.append(f'<path d="M{" L".join(pts)}" class="line cmp"/>')
        for i, side, lab in markers:
            if 0 <= i < n:
                x = L_ + cw * (i + 0.5)
                yy = y(bars[i][3]) + 12 if side == 'BUY' else y(bars[i][2]) - 12
                pts = f'{x - 5:.1f},{yy + (5 if side == "BUY" else -5):.1f} {x + 5:.1f},{yy + (5 if side == "BUY" else -5):.1f} {x:.1f},{yy - (4 if side == "BUY" else -4):.1f}'
                parts.append(f'<polygon points="{pts}" class="mk {"mb" if side == "BUY" else "ms"}"><title>{lab}</title></polygon>')
        step = max(1, n // 6)
        for i in range(0, n, step):
            parts.append(f'<text x="{L_ + cw * (i + 0.5):.1f}" y="{h - 4}" class="axis" text-anchor="middle">{bars[i][0]}</text>')
        last = bars[-1][4]
        parts.append(f'<line x1="{L_}" x2="{R_}" y1="{y(last):.1f}" y2="{y(last):.1f}" class="lastline"/>'
                     f'<rect x="{R_ + 1}" y="{y(last) - 9:.1f}" width="66" height="18" rx="3" class="lasttag"/>'
                     f'<text x="{R_ + 6}" y="{y(last) + 4:.1f}" class="lasttxt">{self.px(ins, last)}</text>')
        if rsi and n > 15:
            top_r, bot_r = vb_bot + 14, h - 18
            gains = []
            vals = []
            for i in range(1, n):
                gains.append(bars[i][4] - bars[i - 1][4])
            for i in range(14, len(gains) + 1):
                g = sum(x for x in gains[i - 14:i] if x > 0) / 14
                l_ = -sum(x for x in gains[i - 14:i] if x < 0) / 14
                vals.append(100 - 100 / (1 + g / l_) if l_ > 0 else 100.0)
            off = n - len(vals)
            pts = [f'{L_ + cw * (i + off + 0.5):.1f},{bot_r - (bot_r - top_r) * v / 100:.1f}' for i, v in enumerate(vals)]
            for lvl in (30, 70):
                yy = bot_r - (bot_r - top_r) * lvl / 100
                parts.append(f'<line x1="{L_}" x2="{R_}" y1="{yy:.1f}" y2="{yy:.1f}" class="grid dash"/><text x="{R_ + 6}" y="{yy + 4:.1f}" class="axis">{lvl}</text>')
            parts.append(f'<path d="M{" L".join(pts)}" class="line rsi"/>')
        if cross is not None and 0 <= cross < n:
            x = L_ + cw * (cross + 0.5)
            yy = y(bars[cross][4])
            parts.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{T_}" y2="{vb_bot:.1f}" class="cross"/><line x1="{L_}" x2="{R_}" y1="{yy:.1f}" y2="{yy:.1f}" class="cross"/>')
        return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img">' + ''.join(parts) + '</svg>'

    def daily_bars(self, ins, n, weekly=False):
        S = self.S
        nb = len(ins['c'])
        out = []
        if not weekly:
            for t in range(max(0, nb - n), nb):
                d = self.w['dates'][t]
                out.append((self.f.date(d, year=False), ins['o'][t], ins['h'][t], ins['l'][t], ins['c'][t], ins['v'][t], t))
            return out
        wk = {}
        for t in range(max(0, nb - n * 5), nb):
            d = self.w['dates'][t]
            k = d.isocalendar()[:2]
            if k not in wk:
                wk[k] = [d, ins['o'][t], ins['h'][t], ins['l'][t], ins['c'][t], ins['v'][t], t]
            else:
                e = wk[k]
                e[2], e[3], e[4], e[5], e[6] = max(e[2], ins['h'][t]), min(e[3], ins['l'][t]), ins['c'][t], e[5] + ins['v'][t], t
        return [(self.f.date(e[0], year=False) if e[0].year == self.w['now_et'].year else e[0].strftime('%b %y'), *e[1:]) for e in wk.values()][-n:]

    def intraday_bars(self, ins, minutes=5):
        path = ins['intraday']
        if not path:
            return []
        out, bucket = [], []
        step = minutes if len(path) > 300 or minutes > 1 else 1
        t0 = path[0][0]
        for at, p, s in path:
            k = int((at - t0).total_seconds() // (60 * step))
            if bucket and bucket[0][0] != k:
                out.append(bucket)
                bucket = []
            bucket.append((k, at, p, s))
        if bucket:
            out.append(bucket)
        bars = []
        for b in out:
            ps = [x[2] for x in b]
            bars.append((self.f.time(self.loc(b[0][1])), ps[0], max(ps), min(ps), ps[-1], sum(x[3] for x in b), b[0][1]))
        return bars

    # ------------------------------------------------------------ focus pick
    def focus_inst(self, kinds=('STK', 'ETF'), us_only=False, prefer_held=True):
        cands = [self.inst[p['uid']] for p in self.w['positions'] if self.inst[p['uid']]['kind'] in kinds]
        if us_only:
            cands = [c for c in cands if c['ccy'] == 'USD' and c['kind'] in ('STK', 'ETF')]
        if not cands or not prefer_held or self.rp.chance(0.35):
            pool = [i for i in self.inst.values() if i['kind'] in kinds and len(i.get('c', [])) > 30]
            if us_only:
                pool = [i for i in pool if i['ccy'] == 'USD' and i['c'][-1] > 5]
            wl = [self.inst[u] for wl_ in self.w['watchlists'] for u in wl_['uids'] if self.inst[u] in pool]
            cands = (wl if wl and self.rp.chance(0.6) else pool) or cands
        return self.rp.choice(cands)

    # ---------------------------------------------------------------- pages
    def p_portfolio(self):
        w, f, b, st = self.w, self.f, self.w['bal'], self.state
        nlv = b['nlv']
        tiles = [dict(key='tile_nlv', label='Net liquidation value', value=self.money(nlv, self.base),
                      sub=f"{self.money(b['daily'], None, sign=True)} today", tone=''),
                 dict(key='tile_unreal', label='Unrealized P&L', value=self.money(b['unreal'], None, sign=True), sub=f"{len(w['positions'])} positions", tone=self.tone(b['unreal'])),
                 dict(key='tile_realized', label='Realized P&L (today)', value=self.money(b['realized_today'], None, sign=True), sub=f"{len(w['trades']) - w['today_trades_from']} execution{'s' if len(w['trades']) - w['today_trades_from'] != 1 else ''}", tone=self.tone(b['realized_today'])),
                 dict(key='tile_cash', label='Total cash', value=self.money(b['cash']), sub=f"Settled {self.money(b['settled'])}", tone='neg' if b['cash'] < 0 else ''),
                 dict(key='tile_bp', label='Buying power', value=self.money(b['bp']), sub=w['margin'] + ' account', tone=''),
                 dict(key='tile_excess', label='Excess liquidity', value=self.money(b['excess']), sub=f"Cushion {f.pct(b['cushion'], 1, sign=False)}", tone='neg' if b['excess'] < 0 else '')]
        rng_lab = self.rp.choice(['1M', '3M', 'YTD', '1Y', 'All'])
        perf = w['perf']
        n_days = {'1M': 22, '3M': 63, 'YTD': max(2, sum(1 for p in perf if p['d'].year == w['now_et'].year)), '1Y': 252, 'All': len(perf)}[rng_lab]
        ser = [(p['d'], p['nlv']) for p in perf[-n_days:]] + [(w['now_et'].date(), nlv)]
        chart = self.line_svg(ser)
        # allocation
        groups = {}
        mode = 'currency' if st == 'by_currency' else 'class'
        for p in w['positions']:
            ins = self.inst[p['uid']]
            k = ins['ccy'] if mode == 'currency' else CLASS_LABEL.get(ins['kind'], ins['kind'])
            v = p['unreal_base'] if ins['kind'] == 'FUT' else p['mv_base']
            groups[k] = groups.get(k, 0) + v
        if mode == 'currency':
            for k, v in b['cash_by_ccy'].items():
                if abs(v) > 0.005:
                    groups[k] = groups.get(k, 0) + self.S.to_base(v, k)
        else:
            groups['Cash'] = groups.get('Cash', 0) + b['cash']
        tot = sum(abs(v) for v in groups.values()) or 1
        alloc = [dict(label=k, value=self.money(v), pct=f.pct(abs(v) / tot, 1, sign=False), width=round(100 * abs(v) / tot, 1),
                      tone='neg' if v < 0 else '', idx=i) for i, (k, v) in enumerate(sorted(groups.items(), key=lambda kv: -abs(kv[1])))]
        rows = self.pos_rows()
        cols = ['position', 'last', 'chg_pct', 'mv', 'unreal', 'daily']
        rows = self.table(rows, cols)
        if st in ('by_asset_class', 'by_currency'):
            key = (lambda r: r['ccy']) if st == 'by_currency' else (lambda r: CLASS_LABEL.get(r['kind'], r['kind']))
            rows.sort(key=lambda r: (key(r), -abs(r['raw']['mv_base'])))
            prev = None
            for r in rows:
                g = key(r)
                r['group'] = g if g != prev else None
                prev = g
        sel = self.select(rows) if st == 'selected' else None
        acts = []
        tmap = {t['uid']: t for t in w['trades']}
        for t in reversed(w['trades'][-6:]):
            ins = self.inst[t['inst']]
            acts.append(dict(id=len(acts), text=f"{'Bought' if t['side'] == 'BUY' else 'Sold'} {f.qty(t['qty'])} {ins['sym']} @ {self.px(ins, t['px'])}",
                             when=self.when(t['at']), tone='pos' if t['side'] == 'BUY' else 'neg'))
        news = self.news_items()[:4]
        d = dict(tiles=tiles, chart_svg=chart, chart_range=rng_lab, chart_ranges=['1D', '1M', '3M', 'YTD', '1Y', 'All'],
                 alloc=alloc, alloc_mode='Currency' if mode == 'currency' else 'Asset class',
                 cols=[(self.POS_COLS[c][0], 'num') for c in cols], rows=self.cap(rows), total_rows=len(rows),
                 activity=acts, news=news, toolbar_tabs=[('overview', 'Overview'), ('by_asset_class', 'By asset class'), ('by_currency', 'By currency')],
                 empty=None if rows else dict(title='No positions yet', text='Fund your account or place your first trade to see positions here.', action='Deposit funds'))
        if st == 'account_menu':
            d['surface'] = dict(title='Accounts', menu=[('account_circle', a['label']) for a in self.common()['accounts']] +
                                [('group_add', 'Link another account'), ('swap_horiz', 'Switch to paper trading')], foot=[])
        elif st == 'notification':
            fills = w['trades'][w['today_trades_from']:]
            if fills:
                t = fills[-1]
                ins = self.inst[t['inst']]
                txt = f"Order filled: {'Bought' if t['side'] == 'BUY' else 'Sold'} {f.qty(t['qty'])} {ins['sym']} @ {self.px(ins, t['px'])}"
            elif w['ledger']:
                e = w['ledger'][-1]
                txt = f"{e['kind']}: {self.money(e['amt'], e['ccy'], sign=True)} posted {f.date(self.loc(e['at']))}"
            else:
                txt = 'Your account is ready to fund.'
            d['surface'] = dict(title='Notification', intro=txt, icon='check_circle', foot=[('surface_view', 'View', False), ('surface_done', 'Dismiss', True)])
        elif st == 'cookie_banner':
            d['surface'] = dict(title='Cookie preferences', intro='We use essential cookies to keep you signed in. Optional cookies help us improve the platform. (Synthetic notice.)',
                                form=[dict(type='check', key='cookie_essential', label='Strictly necessary', on=True),
                                      dict(type='check', key='cookie_perf', label='Performance', on=False),
                                      dict(type='check', key='cookie_marketing', label='Marketing', on=False)],
                                foot=[('cookie_reject', 'Reject optional', False), ('cookie_accept', 'Accept all', True)])
        return d

    def p_positions(self):
        f, st = self.f, self.state
        rows = self.pos_rows()
        cols = self.pos_columns()
        chips = []
        if st == 'filtered' and rows:
            kinds = sorted({r['kind'] for r in rows})
            ccys = sorted({r['ccy'] for r in rows})
            opt = self.rs.choice(['kind'] * 2 + (['ccy'] if len(ccys) > 1 else []) + ['winners', 'losers'])
            if opt == 'kind':
                k = self.rs.choice(kinds)
                rows = [r for r in rows if r['kind'] == k]
                chips.append(f'Asset class: {CLASS_LABEL.get(k, k)}')
            elif opt == 'ccy':
                c = self.rs.choice(ccys)
                rows = [r for r in rows if r['ccy'] == c]
                chips.append(f'Currency: {c}')
            elif opt == 'winners':
                rows = [r for r in rows if r['raw']['unreal'] > 0]
                chips.append('Unrealized P&L > 0')
            else:
                rows = [r for r in rows if r['raw']['unreal'] < 0]
                chips.append('Unrealized P&L < 0')
        if st == 'sorted' and rows:
            key, lab = self.rs.choice([(lambda r: r['raw']['unreal'], 'Unrealized P&L'), (lambda r: r['raw']['daily'], 'Daily P&L'),
                                       (lambda r: r['sym'], 'Instrument'), (lambda r: r['q']['raw_chg_pct'], 'Change %'),
                                       (lambda r: r['raw']['mv_base'], 'Market value')])
            rev = self.rs.chance(0.6)
            rows.sort(key=key, reverse=rev)
            chips.append(f"Sorted by {lab} {'↓' if rev else '↑'}")
        rows = self.table(rows, cols)
        sel = self.select(rows) if st in ('selected', 'side_peek', 'close_dialog', 'column_menu') and rows else None
        if st == 'column_menu' and sel:
            sel['selected'] = False
        tot = dict(mv=self.money(sum(r['raw']['mv_base'] for r in rows), self.base),
                   unreal=self.pnl(sum(r['raw']['unreal_base'] for r in rows)),
                   daily=self.pnl(sum(r['raw']['daily_base'] for r in rows)))
        d = dict(cols=[(self.POS_COLS[c][0], self.POS_COLS[c][1]) for c in cols], rows=self.cap(rows), total_rows=len(rows),
                 chips=chips, totals=tot,
                 empty=None if rows else dict(title='No positions' if not chips else 'No positions match this filter',
                                              text='Positions appear here after your orders fill.' if not chips else 'Clear the filter to see all positions.',
                                              action='Open order ticket' if not chips else 'Clear filter'))
        if st == 'column_menu':
            on = set(cols)
            d['surface'] = dict(title='Columns', form=[dict(type='check', key=f'col_{c}', label=self.POS_COLS[c][0], on=c in on) for c in self.POS_COLS],
                                foot=[('surface_reset', 'Reset', False), ('surface_apply', 'Apply', True)])
        if st in ('side_peek', 'close_dialog') and sel:
            ins = self.inst[sel['uid']]
            p = sel['raw']
            q = sel['q']
            ex = [t for t in self.w['trades'] if t['inst'] == sel['uid']][-12:]
            if st == 'side_peek':
                d['surface'] = dict(title=f"{sel['sym']}", intro=sel['sub'],
                                    kv=[('Position', f.qty(p['qty']), ''), ('Last', f"{q['last']} {q['chg_pct']}", q['tone']),
                                        ('Average cost', self.px(ins, p['avg']) if ins['kind'] != 'OPT' else f.num(p['avg'], 4), ''),
                                        ('Cost basis', self.money(p['cost'], ins['ccy']), ''), ('Market value', self.money(p['mv'], ins['ccy']), ''),
                                        ('Unrealized P&L', self.money(p['unreal'], ins['ccy'], sign=True), self.tone(p['unreal'])),
                                        ('Daily P&L', self.money(p['daily'], ins['ccy'], sign=True), self.tone(p['daily'])),
                                        ('Realized P&L (since open)', self.money(p['realized'], ins['ccy'], sign=True), self.tone(p['realized'])),
                                        ('Opened', f.date(self.loc(p['opened'])), '')],
                                    entries=[dict(title=f"{'Buy' if t['side'] == 'BUY' else 'Sell'} {f.qty(t['qty'])} @ {self.px(ins, t['px'])}",
                                                  sub=f"{f.dt(self.loc(t['at']))} · {t['venue']}",
                                                  right=self.money(t['realized'], None, sign=True) if t['realized'] else f"Comm {self.money(t['comm'])}",
                                                  tone=self.tone(t['realized'])) for t in reversed(ex)],
                                    entries_title='Executions', foot=[('peek_close_pos', 'Close position', False), ('peek_trade', 'Trade', True)])
            else:
                side = 'SELL' if p['qty'] > 0 else 'BUY'
                px = q['raw_bid'] if side == 'SELL' else q['raw_ask']
                comm = self.S.commission(ins, abs(p['qty']), px, side)
                mult = 10 if ins['kind'] == 'BOND' else ins['mult']
                est_real = (px * mult - p['avg'] * mult) * p['qty'] - comm
                d['surface'] = dict(title=f"Close {sel['sym']} position", intro=f"{'Sell' if side == 'SELL' else 'Buy to cover'} {f.qty(abs(p['qty']))} {sel['sym']} at market.",
                                    kv=[('Order', f"{side} {f.qty(abs(p['qty']))} MKT DAY", ''), ('Estimated price', self.px(ins, px), ''),
                                        ('Estimated amount', self.money(abs(p['qty']) * px * mult, ins['ccy']), ''),
                                        ('Commission (est.)', self.money(comm, ins['ccy']), ''),
                                        ('Estimated realized P&L', self.money(est_real, ins['ccy'], sign=True), self.tone(est_real))],
                                    warn='Market orders execute at the best available price, which may differ from the estimate.' if not ins['halted'] else f"{sel['sym']} is halted. The order will queue until trading resumes.",
                                    foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Transmit', True)])
        return d

    # ------------------------------------------------------------- orders
    def order_rows(self, orders):
        f = self.f
        out = []
        tmap = {t['uid']: t for t in self.w['trades']}
        for i, o in enumerate(orders):
            ins = self.inst[o['inst']]
            s = self.sym(ins)
            price = (self.px(ins, o['lmt']) if o['lmt'] is not None else '') + (
                (' / ' if o['lmt'] is not None else '') + f"stop {self.px(ins, o['aux'])}" if o['aux'] is not None and o['otype'] in ('STP', 'STP LMT') else '')
            if o['otype'] == 'TRAIL':
                price = f"trail {self.px(ins, o['aux'])}" + (f" · stop {self.px(ins, o['trail_stop'])}" if o.get('trail_stop') else '')
            if o['otype'] in ('MKT', 'MOC'):
                price = 'MKT'
            if not price:
                price = 'MID' if o['otype'] == 'MIDPRICE' else 'REL'
            fills = [tmap[u] for u in o['fills']]
            avg = (sum(t['px'] * t['qty'] for t in fills) / sum(t['qty'] for t in fills)) if fills else None
            stc = {'Working': 'working', 'Filled': 'filled', 'Partially filled': 'partial', 'Cancelled': 'cancelled',
                   'Rejected': 'rejected', 'Inactive': 'inactive', 'Pre-submitted': 'presub', 'Pending cancel': 'working'}[o['status']]
            sub_t = o['submitted']
            q = self.quote(ins)
            out.append(dict(id=i, uid=o['id'], **s, raw=o, q=q, status=o['status'], stc=stc, selected=False, flags=[],
                            cells=[self.cell(self.when(sub_t, sec=True), '', 'mono'),
                                   self.cell(o['side'].title() if o['side'] == 'BUY' else 'Sell', 'pos' if o['side'] == 'BUY' else 'neg', 'side'),
                                   self.num(f.qty(o['qty'])),
                                   self.cell(L.ORDER_TYPES.get(o['otype'], o['otype']) + (' (child)' if o['parent'] else '')),
                                   self.num(price), self.cell(o['tif'] + (' +ORTH' if o.get('outside_rth') else '')),
                                   self.num(f"{f.qty(o['filled'])}/{f.qty(o['qty'])}"),
                                   self.num(self.px(ins, avg) if avg is not None else '—'),
                                   self.num(q['last']),
                                   dict(t=o['status'], tone='', cls='status st-' + stc)],
                            reason=o['reason'], children=None))
        return out

    ORDER_COLS = [('Time', ''), ('Action', ''), ('Qty', 'num'), ('Type', ''), ('Price', 'num'), ('TIF', ''),
                  ('Filled', 'num'), ('Avg fill', 'num'), ('Last', 'num'), ('Status', '')]

    def p_orders(self):
        st, f = self.state, self.f
        orders = self.w['orders']
        active = [o for o in orders if o['status'] in ('Working', 'Partially filled', 'Pre-submitted', 'Inactive')]
        if st in ('working', 'modify_panel', 'cancel_dialog'):
            sel_o = active
        elif st == 'filled':
            sel_o = [o for o in orders if o['status'] in ('Filled', 'Partially filled')]
        elif st == 'cancelled':
            sel_o = [o for o in orders if o['status'] in ('Cancelled', 'Rejected')]
        else:
            sel_o = orders
        rows = self.order_rows(sel_o)
        sel = self.select(rows) if st in ('selected', 'modify_panel', 'cancel_dialog') else None
        counts = dict(working=len(active), filled=sum(1 for o in orders if o['status'] in ('Filled', 'Partially filled')),
                      cancelled=sum(1 for o in orders if o['status'] in ('Cancelled', 'Rejected')))
        d = dict(cols=self.ORDER_COLS, rows=self.cap(rows), total_rows=len(rows),
                 toolbar_tabs=[('working', f"Open ({counts['working']})"), ('filled', f"Filled ({counts['filled']})"),
                               ('cancelled', f"Cancelled ({counts['cancelled']})"), ('selected', 'All orders')],
                 empty=None if rows else dict(title={'working': 'No open orders', 'filled': 'No filled orders today',
                                                     'cancelled': 'No cancelled or rejected orders'}.get(st, 'No orders'),
                                              text='Orders you transmit today appear here.', action='New order'))
        if st == 'modify_panel' and sel:
            o, ins = sel['raw'], self.inst[sel['raw']['inst']]
            d['surface'] = dict(title=f"Modify order #{o['id']}", intro=f"{o['side']} {f.qty(o['qty'])} {sel['sym']} · {L.ORDER_TYPES.get(o['otype'], o['otype'])}",
                                form=[dict(type='input', key='mod_qty', label='Quantity', value=f.qty(o['qty'] - o['filled'])),
                                      dict(type='input', key='mod_price', label='Limit price' if o['lmt'] is not None else 'Stop price',
                                           value=self.px(ins, o['lmt'] if o['lmt'] is not None else (o['aux'] or sel['q']['raw_last']))),
                                      dict(type='select', key='mod_tif', label='Time in force', value=o['tif']),
                                      dict(type='toggle', key='mod_orth', label='Allow outside regular hours', on=bool(o.get('outside_rth')))],
                                kv=[('Bid / Ask', f"{sel['q']['bid']} / {sel['q']['ask']}", ''), ('Last', sel['q']['last'], sel['q']['tone'])],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_apply', 'Modify order', True)])
        if st == 'cancel_dialog':
            if sel:
                o = sel['raw']
                d['surface'] = dict(title=f"Cancel order #{o['id']}?",
                                    intro=f"{o['side']} {f.qty(o['qty'] - o['filled'])} {sel['sym']} {L.ORDER_TYPES.get(o['otype'], o['otype'])} ({o['tif']}) will be cancelled." +
                                          (f" {f.qty(o['filled'])} already filled will stay in your position." if o['filled'] else ''),
                                    form=[dict(type='check', key='cancel_children', label='Also cancel attached orders', on=bool(o.get('oca')))] if o.get('oca') else [],
                                    foot=[('surface_cancel', 'Keep order', False), ('surface_confirm', 'Cancel order', True)])
            else:
                d['surface'] = dict(title='Cancel all orders?', intro='There are no open orders to cancel.', foot=[('surface_done', 'OK', True)])
        if st == 'notification':
            c = next((o for o in orders if o['status'] == 'Cancelled'), None) or next((o for o in orders if o['status'] == 'Filled'), None)
            if c:
                ins = self.inst[c['inst']]
                d['surface'] = dict(title='Order update', icon='info',
                                    intro=f"Order #{c['id']} {c['status'].lower()}: {c['side']} {f.qty(c['qty'])} {ins['sym']} {L.ORDER_TYPES.get(c['otype'], c['otype'])}",
                                    foot=[('surface_done', 'Dismiss', True)])
            else:
                d['surface'] = dict(title='Order update', icon='info', intro='No order activity yet today.', foot=[('surface_done', 'Dismiss', True)])
        return d

    # ---------------------------------------------------------- order ticket
    def p_order_ticket(self):
        w, f, st, S, b = self.w, self.f, self.state, self.S, self.w['bal']
        if st == 'option_order':
            und = self.focus_inst(us_only=True)
        elif st == 'stop_sell':
            held = [self.inst[p['uid']] for p in w['positions'] if p['qty'] > 0 and self.inst[p['uid']]['kind'] in ('STK', 'ETF')]
            und = self.rp.choice(held) if held else self.focus_inst()
        else:
            und = self.focus_inst()
        ins = und
        q = self.quote(und)
        tick = tick_for(und, q['raw_last'])
        held_p = next((p for p in w['positions'] if p['uid'] == und['uid']), None)
        side, otype, qty, lmt, aux, tif = 'BUY', 'LMT', 0, None, None, 'DAY'
        legs = []
        nlv = max(b['nlv'], 1)
        unit = S.to_base(q['raw_last'] * und['mult'], und['ccy'])
        lot = und.get('lot', 1) or 1
        qty = max(lot, int(nlv * self.rp.uniform(0.02, 0.1) / max(unit, 1e-9) // lot) * lot)
        if st in ('limit_buy', 'preview_dialog', 'transmitted', 'bracket'):
            lmt = round_tick(q['raw_bid'] - tick * self.rp.randint(0, 5), tick)
        if st == 'margin_warning':
            qty = max(lot, int((max(b['avail'], 0) * self.rp.uniform(2.5, 6) + nlv) / max(unit, 1e-9) // lot) * lot)
            lmt = round_tick(q['raw_ask'], tick)
        if st == 'stop_sell':
            side, otype = 'SELL', 'STP'
            qty = abs(held_p['qty']) if held_p and held_p['qty'] > 0 else qty
            aux = round_tick(q['raw_last'] * (1 - self.rp.uniform(0.03, 0.1)), tick)
        if st == 'bracket':
            legs = [dict(label='Take profit', side='SELL', type='Limit', price=self.px(und, round_tick(lmt * 1.06, tick))),
                    dict(label='Stop loss', side='SELL', type='Stop', price=self.px(und, round_tick(lmt * 0.95, tick)))]
        opt = None
        if st == 'option_order':
            exps = [e for e in expiries_after(w['now_et'].date(), 6, 3) if (e - w['now_et'].date()).days >= 5]
            exp = self.rp.choice(exps[:6])
            stp = strike_step(q['raw_last'])
            right = self.rp.choice(['C', 'P'])
            K = round((math.ceil(q['raw_last'] / stp) + (self.rp.randint(0, 3) if right == 'C' else -self.rp.randint(1, 4))) * stp, 2)
            ins = S.opt_inst(und, exp, K, right)
            oq = self.quote(ins)
            qty = self.rp.randint(1, 10)
            lmt = round(((oq['raw_bid'] + oq['raw_ask']) / 2), 2)
            opt = dict(exp=f.date(exp), strike=f.num(K, 2), right='Call' if right == 'C' else 'Put', sym=ins['sym'],
                       bid=oq['bid'], ask=oq['ask'], last=oq['last'], mid=f.num(lmt, 2))
        mult = 100 if ins['kind'] == 'OPT' else (10 if ins['kind'] == 'BOND' else ins['mult'])
        px_est = lmt if lmt is not None else (aux or q['raw_last'])
        amt = qty * px_est * mult
        comm = S.commission(ins, qty, px_est, side)
        amt_b = S.to_base(amt, ins['ccy'])
        if w['margin'] == 'Cash':
            im_chg = mm_chg = 0.0
        elif ins['kind'] == 'OPT':
            im_chg = mm_chg = 0.0
        else:
            im_chg, mm_chg = (0.5 * amt_b, 0.25 * amt_b) if side == 'BUY' else ((-0.5 if held_p else 0.5) * amt_b, (-0.25 if held_p else 0.3) * amt_b)
            if w['margin'] == 'Portfolio Margin':
                im_chg, mm_chg = im_chg * 0.55, mm_chg * 0.5
        if w['margin'] == 'Cash':
            after_avail = b['avail'] - (amt_b + S.to_base(comm, ins['ccy']) if side == 'BUY' else 0)
        else:
            after_avail = b['avail'] - im_chg - (amt_b if ins['kind'] == 'OPT' and side == 'BUY' else 0)
        impact = [('Order value', self.money(amt, ins['ccy']), ''), ('Commission (est.)', self.money(comm, ins['ccy']), '')]
        if w['margin'] == 'Cash':
            impact.append(('Settled cash', f"{self.money(b['settled'])} → {self.money(b['settled'] - (amt_b if side == 'BUY' else 0))}", ''))
        else:
            impact += [('Initial margin', f"{self.money(b['im'])} → {self.money(b['im'] + im_chg)}", ''),
                       ('Maintenance margin', f"{self.money(b['mm'])} → {self.money(b['mm'] + mm_chg)}", '')]
        impact += [
                   ('Available funds after', self.money(after_avail), 'neg' if after_avail < 0 else ''),
                   ('Equity with loan', self.money(b['elv'] - S.to_base(comm, ins['ccy'])), '')]
        types = ['Limit', 'Market', 'Stop', 'Stop Limit', 'Trailing Stop', 'Midprice', 'Market on Close']
        tlabel = {'LMT': 'Limit', 'STP': 'Stop'}[otype]
        ticket = dict(side=side, qty=f.qty(qty), type=tlabel, types=types, lmt=self.px(ins, lmt) if lmt is not None else '',
                      aux=self.px(ins, aux) if aux is not None else '', tif=tif, tifs=['DAY', 'GTC', 'IOC', 'OPG', 'GTD'],
                      amount=self.money(amt, ins['ccy']), comm=self.money(comm, ins['ccy']), legs=legs, opt=opt,
                      orth=self.rp.chance(0.3), held=f.qty(held_p['qty']) if held_p else '0',
                      avg=self.px(und, held_p['avg']) if held_p else '—', bracket=st == 'bracket',
                      kind_tabs=['Stock', 'Options', 'Futures', 'Forex'] if ins['kind'] != 'OPT' else ['Stock', 'Options', 'Futures', 'Forex'],
                      kind_active='Options' if ins['kind'] == 'OPT' else 'Stock')
        depth = self.depth(und, 5)
        d = dict(focus=dict(sym=und['sym'], name=und['name'], exch=und['exch'], ccy=und['ccy'], badge=self.sym(und)['badge']),
                 fq=q, ticket=ticket, impact=impact, depth=depth, ord_label=f"{side} {f.qty(qty)} {ins['sym']} {tlabel} {ticket['lmt'] or ticket['aux']} {tif}",
                 recent=self.order_rows([o for o in w['orders'] if o['inst'] in (und['uid'], ins['uid'])][:5]))
        if st == 'preview_dialog':
            d['surface'] = dict(title='Order preview', intro=d['ord_label'], kv=impact,
                                warn=('Market data is delayed; the estimated price may differ.' if q['delayed'] else ''),
                                foot=[('surface_cancel', 'Edit', False), ('surface_confirm', 'Transmit', True)])
        if st == 'margin_warning':
            need = im_chg if w['margin'] != 'Cash' else amt_b + S.to_base(comm, ins['ccy'])
            d['surface'] = dict(title='Order rejected', icon='error',
                                intro=f"Insufficient funds: this order needs about {self.money(need, self.base)} of {'initial margin' if w['margin'] != 'Cash' else 'settled cash'}, "
                                      f"but available funds are {self.money(b['avail'], self.base)}.",
                                kv=impact[:5], foot=[('surface_cancel', 'Close', False), ('surface_confirm', 'Reduce size', True)])
        if st == 'transmitted':
            d['surface'] = dict(title='Order transmitted', icon='check_circle',
                                intro=f"#{self.rp.randint(1000, 9999)} {d['ord_label']} · Status: {'Submitted' if q['session'] == 'Open' else 'Pre-submitted (market closed)'}",
                                foot=[('surface_view', 'View orders', False), ('surface_done', 'OK', True)])
        return d

    def depth(self, ins, n=10):
        q = self.quote(ins)
        if q['halted']:
            return []
        r = R(f"{ins['uid']}:depth")
        tick = tick_for(ins, q['raw_last'])
        venues = L.US_VENUES if ins['ccy'] == 'USD' and ins['kind'] in ('STK', 'ETF') else L.EXCH_VENUES.get(ins['exch'], [ins['exch']])
        bids, asks = [], []
        pb, pa = q['raw_bid'], q['raw_ask']
        lot = ins.get('lot', 1) or 1
        unit = (lot if lot > 1 else 100) if ins['kind'] in ('STK', 'ETF') else lot
        for i in range(n):
            bids.append(dict(px=self.px(ins, pb), size=self.f.qty(max(unit, int(r.lognorm(3 + i, 0.9)) * unit)), venue=r.choice(venues)))
            asks.append(dict(px=self.px(ins, pa), size=self.f.qty(max(unit, int(r.lognorm(3 + i, 0.9)) * unit)), venue=r.choice(venues)))
            pb = round_tick(pb - tick * r.choice([1, 1, 1, 2, 3]), tick)
            pa = round_tick(pa + tick * r.choice([1, 1, 1, 2, 3]), tick)
        return [dict(i=i, b=bids[i], a=asks[i]) for i in range(n)]

    # ---------------------------------------------------------------- trades
    def trade_rows(self, trades):
        f = self.f
        out = []
        for i, t in enumerate(trades):
            ins = self.inst[t['inst']]
            s = self.sym(ins)
            code = t['code'].replace(';', ' ').strip()
            out.append(dict(id=i, uid=t['uid'], **s, raw=t, selected=False, flags=[],
                            cells=[self.cell(f.dt(self.loc(t['at']), sec=True), '', 'mono'),
                                   self.cell('Buy' if t['side'] == 'BUY' else 'Sell', 'pos' if t['side'] == 'BUY' else 'neg', 'side'),
                                   self.num(f.qty(t['qty'])), self.num(self.px(ins, t['px'])),
                                   self.num(self.money(t['proceeds'])), self.num(self.money(-t['comm'])),
                                   self.pnl(t['realized']) if t['realized'] else self.num('0.00' if f.num_style == 'us' else f.num(0, 2)),
                                   self.cell(t['venue']), self.cell(code), self.cell(ins['ccy'] if ins['kind'] != 'CASH' else ins['pair'][1])]))
        return out

    TRADE_COLS = [('Date/Time', ''), ('Action', ''), ('Qty', 'num'), ('Price', 'num'), ('Proceeds', 'num'), ('Comm', 'num'),
                  ('Realized P&L', 'num'), ('Exchange', ''), ('Code', ''), ('Ccy', '')]

    def p_trades(self):
        w, st, f = self.w, self.state, self.f
        today = w['trades'][w['today_trades_from']:]
        recent = [t for t in w['trades'] if (w['now'] - t['at']).days <= 7]
        trades = list(reversed(today if st == 'today' else recent if st in ('history', 'date_menu') else w['trades'][-120:]))
        chips = []
        if st == 'filtered' and trades:
            sym = self.rs.choice(trades)['inst']
            trades = [t for t in reversed(w['trades']) if t['inst'] == sym][:80]
            chips.append(f"Symbol: {self.inst[sym]['sym']}")
        if st == 'today':
            chips.append(f"Today · {f.date(w['now_local'])}")
        if st in ('history', 'date_menu'):
            chips.append('Last 7 days')
        rows = self.trade_rows(trades)
        sel = self.select(rows) if st in ('selected', 'detail_panel') else None
        tot_comm = sum(r['raw']['comm'] for r in rows if r['raw']['comm_ccy'] == self.base)
        tot_real = sum(self.S.to_base(r['raw']['realized'], r['raw']['comm_ccy']) for r in rows)
        d = dict(cols=self.TRADE_COLS, rows=self.cap(rows), total_rows=len(rows), chips=chips,
                 totals=dict(comm=self.money(-tot_comm, self.base), real=self.pnl(tot_real)),
                 toolbar_tabs=[('today', 'Today'), ('history', 'Last 7 days'), ('selected', 'Recent 120')],
                 empty=None if rows else dict(title='No executions today' if st == 'today' else 'No executions',
                                              text='Executions appear here as soon as orders fill.', action='View orders'))
        if st == 'date_menu':
            d['surface'] = dict(title='Date range', menu=[('today', 'Today'), ('date_range', 'Last 7 days'), ('calendar_month', 'Month to date'),
                                                          ('event', 'Year to date'), ('edit_calendar', 'Custom range…')], foot=[])
        if st == 'detail_panel' and sel:
            t = sel['raw']
            ins = self.inst[t['inst']]
            d['surface'] = dict(title=f"Execution {t['exec_id']}", intro=f"{sel['sym']} · {sel['sub']}",
                                kv=[('Time', f.dt(self.loc(t['at']), sec=True) + ' ' + w['tz'], ''), ('Side', t['side'], ''),
                                    ('Quantity', f.qty(t['qty']), ''), ('Price', self.px(ins, t['px']), ''),
                                    ('Proceeds', self.money(t['proceeds'], ins['ccy'] if ins['kind'] != 'CASH' else ins['pair'][1]), ''),
                                    ('Commission', self.money(-t['comm'], t['comm_ccy']), ''),
                                    ('Realized P&L', self.money(t['realized'], t['comm_ccy'], sign=True), self.tone(t['realized'])),
                                    ('Exchange', t['venue'], ''), ('Order ID', str(t['order_id'] or '—'), ''),
                                    ('Settlement date', f.date(t.get('settle')) if t.get('settle') else '—', ''),
                                    ('Code', t['code'].replace(';', ' ') or '—', '')],
                                foot=[('surface_done', 'Close', True)])
        if st == 'export_dialog':
            d['surface'] = dict(title='Export executions', form=[dict(type='select', key='export_format', label='Format', value=self.rs.choice(['CSV', 'Excel', 'PDF'])),
                                                                 dict(type='select', key='export_range', label='Period', value='Last 7 days'),
                                                                 dict(type='check', key='export_comm', label='Include commission detail', on=True)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Export', True)])
        return d

    # ------------------------------------------------------------ watchlist
    WL_COLS = {'last': ('Last', 'num'), 'chg': ('Change', 'num'), 'chg_pct': ('Change %', 'num'), 'bid': ('Bid', 'num'),
               'ask': ('Ask', 'num'), 'vol': ('Volume', 'num'), 'hi': ('High', 'num'), 'lo': ('Low', 'num'),
               'range52': ('52W range', ''), 'pe': ('P/E', 'num'), 'mcap': ('Mkt cap', 'num'), 'div': ('Div yield', 'num'),
               'pos': ('Position', 'num'), 'iv': ('Opt IV', 'num')}

    def wl_row(self, i, ins):
        q = self.quote(ins)
        f = self.f
        p = next((p for p in self.w['positions'] if p['uid'] == ins['uid']), None)
        pe = (q['raw_last'] / (ins['p0'] / ins['pe0'])) if ins.get('pe0', -1) > 0 else None
        mcap = ins.get('shares', 0) * q['raw_last']
        rng52 = ''
        if q['raw_hi52'] and q['raw_lo52'] and q['raw_hi52'] > q['raw_lo52']:
            rng52 = f"{q['lo52']} – {q['hi52']}"
        vals = dict(last=q['last'], chg=self.cell(q['chg'], q['tone'], 'num'), chg_pct=self.cell(q['chg_pct'], q['tone'], 'num'),
                    bid=q['bid'], ask=q['ask'], vol=q['volume'], hi=q['high'], lo=q['low'], range52=rng52,
                    pe=f.num(pe, 1) if pe else '—', mcap=f.compact(mcap) if mcap and ins['kind'] == 'STK' else '—',
                    div=f.pct(ins['div_yield'], 2, sign=False) if ins.get('div_yield') else '—',
                    pos=f.qty(p['qty']) if p else '', iv=f.pct(ins['iv'], 1, sign=False) if ins['kind'] in ('STK', 'ETF') and ins['ccy'] == 'USD' else '—')
        s = self.sym(ins)
        flags = [x for x in ('halted' if ins['halted'] else '', 'delayed' if q['delayed'] else '', 'held' if p else '') if x]
        return dict(id=i, uid=ins['uid'], **s, q=q, vals=vals, selected=False, flags=flags, kind=ins['kind'])

    def p_watchlist(self):
        w, st = self.w, self.state
        wls = w['watchlists']
        idx = 0 if st != 'custom' or len(wls) == 1 else self.rp.randint(1, len(wls) - 1)
        wl = wls[idx]
        rows = [self.wl_row(i, self.inst[u]) for i, u in enumerate(wl['uids'])]
        core = ['last', 'chg', 'chg_pct', 'bid', 'ask', 'vol']
        cols = core + self.rp.sample(['hi', 'lo', 'range52', 'pe', 'mcap', 'div', 'pos', 'iv'], self.rp.randint(1, 4))
        cols = [c for c in self.WL_COLS if c in cols]
        chips = []
        if st == 'sorted' and rows:
            key, lab = self.rs.choice([(lambda r: r['q']['raw_chg_pct'], 'Change %'), (lambda r: r['sym'], 'Symbol'),
                                       (lambda r: r['q']['raw_vol'], 'Volume')])
            rev = self.rs.chance(0.6)
            rows.sort(key=key, reverse=rev)
            chips.append(f"Sorted by {lab} {'↓' if rev else '↑'}")
        rows = [dict(r, cells=[(r['vals'][c] if isinstance(r['vals'][c], dict) else self.cell(r['vals'][c], '', 'num' if self.WL_COLS[c][1] == 'num' else '')) for c in cols]) for r in rows]
        sel = self.select(rows) if st in ('selected', 'alert_panel') else None
        d = dict(cols=[self.WL_COLS[c] for c in cols], rows=self.cap(rows), total_rows=len(rows), chips=chips,
                 wl_tabs=[dict(i=i, name=x['name'], count=len(x['uids']), active=i == idx) for i, x in enumerate(wls)],
                 wl_name=wl['name'],
                 empty=None if rows else dict(title='This watchlist is empty', text='Add symbols to follow quotes here.', action='Add symbol'))
        if st == 'column_menu':
            d['surface'] = dict(title='Watchlist columns', form=[dict(type='check', key=f'wcol_{c}', label=self.WL_COLS[c][0], on=c in cols) for c in self.WL_COLS],
                                foot=[('surface_reset', 'Reset', False), ('surface_apply', 'Apply', True)])
        if st == 'alert_panel':
            r = sel or (rows[0] if rows else None)
            if r:
                ins = self.inst[r['uid']]
                lvl = round_tick(r['q']['raw_last'] * (1 + self.rs.choice([-1, 1]) * self.rs.uniform(0.02, 0.1)), tick_for(ins, r['q']['raw_last']))
                d['surface'] = dict(title=f"Price alert · {r['sym']}", kv=[('Last', r['q']['last'], r['q']['tone'])],
                                    form=[dict(type='select', key='alert_cond', label='Condition', value='Price is greater than or equal to' if lvl > r['q']['raw_last'] else 'Price is less than or equal to'),
                                          dict(type='input', key='alert_level', label='Price', value=self.px(ins, lvl)),
                                          dict(type='select', key='alert_method', label='Notify by', value=self.rs.choice(['Mobile push', 'Email', 'Mobile push + email'])),
                                          dict(type='toggle', key='alert_repeat', label='Repeat', on=False)],
                                    foot=[('surface_cancel', 'Cancel', False), ('surface_apply', 'Create alert', True)])
        if st == 'add_symbol_dialog':
            cands = [i for i in self.inst.values() if i['kind'] in ('STK', 'ETF') and i['uid'] not in wl['uids']]
            qry = self.rs.choice(cands)['sym'][:self.rs.randint(1, 3)] if cands else 'A'
            hits = [i for i in cands if i['sym'].startswith(qry) or i['name'].upper().startswith(qry.upper())][:7] or cands[:5]
            d['surface'] = dict(title=f"Add to “{wl['name']}”", form=[dict(type='input', key='add_symbol_search', label='Symbol or company', value=qry)],
                                entries=[dict(title=h['sym'], sub=f"{h['name']} · {h['exch']}", right=KIND_LABEL[h['kind']], tone='') for h in hits],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Add', True)])
        return d

    # ---------------------------------------------------------------- quote
    def news_text(self, item):
        r = R(f"news:{item['seed']}")
        ins = self.inst.get(item['inst']) if item['inst'] else None
        co = ins['name'] if ins else 'Markets'
        tk = ins['sym'] if ins else ''
        others = [i for i in self.inst.values() if i['kind'] == 'STK']
        co2 = r.choice(others)['name'] if others else 'a rival'
        slots = dict(co=co, tk=tk, co2=co2, bank=r.choice(L.BANKS), q=r.randint(1, 4), product=r.choice(L.PRODUCTS),
                     pct=f"{abs(item['ret']) * 100:.1f}" if item['ret'] else str(r.randint(2, 18)),
                     pt=self.f.num((ins['c'][-1] if ins else 100) * r.uniform(1.05, 1.4), 0), n=r.randint(1, 12),
                     sector=ins['sector'] if ins else 'Tech', div=self.f.num((ins['c'][-1] * ins.get('div_yield', 0.01) / 4) if ins else 0.25, 2),
                     date=self.f.date(self.w['now_et'] + timedelta(days=r.randint(3, 30)), year=False), idx=r.choice(['US 500 Index', 'Small Cap 2000', 'Tech 100']),
                     n2=r.choice(['two', 'three', 'one']), pct2=f"{r.uniform(2.0, 4.9):.1f}", eps=self.f.num(r.uniform(0.2, 4), 2),
                     x=f"{r.uniform(1.5, 4):.1f}", dir='higher' if item['ret'] >= 0 else 'lower', time=r.choice(['8:30 AM', '4:30 PM', '5:00 PM']),
                     pe=str(r.randint(9, 45)))
        head = item['tpl'].format(**slots)
        body = ' '.join(s.format(**slots) for s in r.sample(L.NEWS_SENT, r.randint(2, 4)))
        return head, body

    def news_items(self):
        out = []
        for i, n in enumerate(self.w['news']):
            h, b = self.news_text(n)
            ins = self.inst.get(n['inst']) if n['inst'] else None
            out.append(dict(id=i, head=h, body=b, source=n['source'], when=self.f.ago(self.loc(n['at'])), sym=ins['sym'] if ins else '',
                            tone=self.tone(n['ret']) if ins else '', uid=n['inst'], held=bool(ins and any(p['uid'] == ins['uid'] for p in self.w['positions'])),
                            selected=False, at=n['at']))
        return out

    def p_quote(self):
        w, f, st = self.w, self.f, self.state
        ins = self.focus_inst(kinds=('STK', 'ETF'))
        q = self.quote(ins)
        p = next((p for p in w['positions'] if p['uid'] == ins['uid']), None)
        bars = self.intraday_bars(ins, 5) or [(b[0], *b[1:6]) for b in self.daily_bars(ins, 30)]
        mini = self.candle_svg(ins, [b[:6] for b in bars], w=720, h=240, volume=True)
        pe = (q['raw_last'] / (ins['p0'] / ins['pe0'])) if ins.get('pe0', -1) > 0 else None
        nb = len(ins['c'])
        eo = ins.get('earn_off')
        next_earn = None
        if eo is not None:
            k = 63 - ((nb - 1 + eo) % 63)
            dd = w['dates'][-1]
            while k > 0:
                dd += timedelta(days=1)
                if dd.weekday() < 5:
                    k -= 1
            next_earn = dd
        stats = [('Open', q['open']), ('High', q['high']), ('Low', q['low']), ('Prev close', q['prev']), ('Volume', q['volume']),
                 ('Avg volume', f.compact(ins.get('avg_vol', 0))), ('52W high', q['hi52']), ('52W low', q['lo52']),
                 ('Market cap', f.compact(ins.get('shares', 0) * q['raw_last']) + ' ' + ins['ccy'] if ins['kind'] == 'STK' else '—'),
                 ('P/E', f.num(pe, 2) if pe else '—'), ('Dividend yield', f.pct(ins['div_yield'], 2, sign=False) if ins['div_yield'] else '—'),
                 ('Beta', f.num(ins['beta'], 2)), ('Implied vol', f.pct(ins['iv'], 1, sign=False)),
                 ('Next earnings', f.date(next_earn) if next_earn else '—'), ('Sector', ins['sector']), ('Exchange', ins['exch'])]
        prints = []
        for at, px, sz in list(reversed(ins['intraday']))[:24]:
            r = R(f'{at.isoformat()}{ins["uid"]}')
            prints.append(dict(time=f.time(self.loc(at), sec=True), px=self.px(ins, px), size=f.qty(max(1, int(sz / max(1, r.randint(20, 200))))),
                               venue=r.choice(L.US_VENUES if ins['ccy'] == 'USD' else L.EXCH_VENUES.get(ins['exch'], [ins['exch']]))))
        news = [n for n in self.news_items() if n['uid'] == ins['uid']] + [n for n in self.news_items() if not n['uid']][:3]
        ords = self.order_rows([o for o in w['orders'] if o['inst'] == ins['uid']])
        d = dict(focus=dict(sym=ins['sym'], name=ins['name'], exch=ins['exch'], ccy=ins['ccy'], conid=ins['conid'], kind=KIND_LABEL[ins['kind']],
                            badge=self.sym(ins)['badge']), fq=q, mini_svg=mini, stats=stats, depth=self.depth(ins, 10), prints=prints,
                 news=news[:8], q_orders=ords,
                 qpos=dict(qty=f.qty(p['qty']), avg=self.px(ins, p['avg']), mv=self.money(p['mv'], ins['ccy']),
                           unreal=self.pnl(p['unreal'], ins['ccy']), daily=self.pnl(p['daily'], ins['ccy'])) if p else None,
                 toolbar_tabs=[('overview', 'Overview'), ('depth', 'Market depth'), ('time_sales', 'Time & sales'), ('news', 'News')])
        if st == 'trade_panel':
            side = 'SELL' if p and p['qty'] > 0 and self.rs.chance(0.5) else 'BUY'
            qty = f.qty(abs(p['qty'])) if p and side == 'SELL' else f.qty(max(ins.get('lot', 1), 100 if q['raw_last'] < 100 else 10))
            d['surface'] = dict(title=f"{'Buy' if side == 'BUY' else 'Sell'} {ins['sym']}", kv=[('Bid', f"{q['bid']} × {q['bid_size']}", ''), ('Ask', f"{q['ask']} × {q['ask_size']}", '')],
                                form=[dict(type='input', key='qt_qty', label='Quantity', value=qty),
                                      dict(type='select', key='qt_type', label='Order type', value='Limit'),
                                      dict(type='input', key='qt_price', label='Limit price', value=q['bid'] if side == 'BUY' else q['ask']),
                                      dict(type='select', key='qt_tif', label='Time in force', value='DAY')],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Preview order', True)])
        if st == 'alert_dialog':
            lvl = round_tick(q['raw_last'] * (1 + self.rs.choice([-1, 1]) * self.rs.uniform(0.03, 0.12)), tick_for(ins, q['raw_last']))
            d['surface'] = dict(title=f"New alert · {ins['sym']}", form=[dict(type='select', key='qa_type', label='Alert type', value='Price'),
                                                                        dict(type='select', key='qa_op', label='Operator', value='>=' if lvl > q['raw_last'] else '<='),
                                                                        dict(type='input', key='qa_level', label='Value', value=self.px(ins, lvl)),
                                                                        dict(type='toggle', key='qa_rth', label='Only during regular trading hours', on=True)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Create', True)])
        if st == 'notification':
            d['surface'] = dict(title='Alert', icon='notifications_active',
                                intro=(f"{ins['sym']} moved {q['chg_pct']} today, last {q['last']}." if q['raw_chg'] else f"{ins['sym']} added to “{w['watchlists'][0]['name']}”."),
                                foot=[('surface_done', 'Dismiss', True)])
        return d

    # ---------------------------------------------------------------- chart
    def p_chart(self):
        w, f, st = self.w, self.f, self.state
        ins = self.focus_inst(kinds=('STK', 'ETF', 'FUT', 'CRYPTO'))
        q = self.quote(ins)
        markers = []
        if st == 'intraday' or (st in ('indicator_menu',) and ins['intraday']):
            bars = self.intraday_bars(ins, self.rp.choice([1, 5, 5, 15]) if len(ins['intraday']) < 300 else 5)
            if not bars:
                bars = self.daily_bars(ins, 60)
                period = '3M · Daily'
            else:
                period = '1D · 5 min'
                for t in w['trades'][w['today_trades_from']:]:
                    if t['inst'] == ins['uid']:
                        i = next((k for k, b in enumerate(bars) if b[6] >= t['at']), len(bars)) - 1
                        markers.append((max(0, i), t['side'], f"{t['side']} {f.qty(t['qty'])} @ {self.px(ins, t['px'])}"))
        elif st == 'weekly':
            bars = self.daily_bars(ins, 104, weekly=True)
            period = '2Y · Weekly'
        else:
            n = self.rp.choice([66, 126, 252]) if st != 'crosshair' else 90
            bars = self.daily_bars(ins, n)
            period = {66: '3M', 126: '6M', 252: '1Y', 90: '4M'}[n] + ' · Daily'
            t0 = bars[0][6]
            for t in w['trades']:
                if t['inst'] == ins['uid'] and t['t'] >= t0:
                    markers.append((t['t'] - t0, t['side'], f"{t['side']} {f.qty(t['qty'])} @ {self.px(ins, t['px'])}"))
        sma = []
        if st in ('daily', 'indicators', 'crosshair', 'compare_panel', 'weekly'):
            sma = [(20, 'sma1'), (50, 'sma2')] if len(bars) > 60 else [(10, 'sma1')]
        cross = self.rs.randint(len(bars) // 3, len(bars) - 1) if st == 'crosshair' and bars else None
        compare = None
        bench = next(i for i in self.inst.values() if i.get('benchmark'))
        if st == 'compare_panel' and bars and len(bars[0]) > 6 and isinstance(bars[0][6], int):
            compare = [bench['c'][min(b[6], len(bench['c']) - 1)] for b in bars]
        svg = self.candle_svg(ins, [b[:6] for b in bars], sma=sma, markers=markers, cross=cross, rsi=st == 'indicators', compare=compare)
        ohlc = None
        if cross is not None:
            b = bars[cross]
            ohlc = [('Date', b[0]), ('O', self.px(ins, b[1])), ('H', self.px(ins, b[2])), ('L', self.px(ins, b[3])), ('C', self.px(ins, b[4])),
                    ('Vol', f.compact(b[5]) if b[5] else '—'), ('Chg', f.pct(b[4] / bars[cross - 1][4] - 1) if cross else '—')]
        legend = [('sma1', f"SMA {sma[0][0]}")] if sma else []
        if len(sma) > 1:
            legend.append(('sma2', f'SMA {sma[1][0]}'))
        if st == 'indicators':
            legend.append(('rsi', 'RSI 14'))
        if compare:
            legend.append(('cmp', bench['sym']))
        d = dict(focus=dict(sym=ins['sym'], name=ins['name'], exch=ins['exch'], ccy=ins['ccy'], badge=self.sym(ins)['badge']), fq=q,
                 chart_svg=svg, period=period, legend=legend, ohlc=ohlc, markers=len(markers),
                 intervals=['1m', '5m', '15m', '1h', '1D', '1W'], ranges=['1D', '5D', '1M', '3M', '6M', '1Y', '2Y', '5Y'],
                 tools=[('show_chart', 'Line'), ('candlestick_chart', 'Candles'), ('timeline', 'Trend line'), ('horizontal_rule', 'Horizontal line'),
                        ('text_fields', 'Text'), ('straighten', 'Measure'), ('zoom_in', 'Zoom')])
        if st == 'indicator_menu':
            d['surface'] = dict(title='Indicators', form=[dict(type='input', key='ind_search', label='Search', value='')],
                                menu=[('show_chart', 'Moving average (SMA)'), ('show_chart', 'Exponential MA (EMA)'), ('ssid_chart', 'Bollinger Bands'),
                                      ('monitoring', 'RSI'), ('stacked_line_chart', 'MACD'), ('bar_chart', 'Volume'), ('area_chart', 'VWAP'),
                                      ('multiline_chart', 'Stochastic')], foot=[])
        if st == 'compare_panel':
            d['surface'] = dict(title='Compare symbols', form=[dict(type='input', key='cmp_search', label='Add symbol', value=bench['sym'])],
                                entries=[dict(title=bench['sym'], sub=bench['name'], right=self.quote(bench)['chg_pct'], tone=self.quote(bench)['tone'])],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_apply', 'Apply', True)])
        return d

    # ----------------------------------------------------------- option chain
    def p_option_chain(self):
        w, f, st, S = self.w, self.f, self.state, self.S
        held_opts = [self.inst[p['uid']] for p in w['positions'] if self.inst[p['uid']]['kind'] == 'OPT']
        if held_opts and self.rp.chance(0.6):
            und = self.inst[self.rp.choice(held_opts)['und']]
        else:
            und = self.focus_inst(us_only=True)
        q = self.quote(und)
        Sx = q['raw_last']
        today = w['now_et'].date()
        exps = [e for e in expiries_after(today, 6, 9) if e >= today][:12]
        held_exp = [o['expiry'] for o in held_opts if o['und'] == und['uid'] and o['expiry'] >= today]
        ei = exps.index(held_exp[0]) if held_exp and held_exp[0] in exps else self.rp.randint(0, min(5, len(exps) - 1))
        exp = exps[ei]
        stp = strike_step(Sx)
        atm = round(Sx / stp) * stp
        n_side = self.rp.choice([6, 8, 10])
        strikes = [round(atm + k * stp, 2) for k in range(-n_side, n_side + 1) if atm + k * stp > 0]
        T = max(1 / (365 * 24), (datetime(exp.year, exp.month, exp.day, 16) - w['now_et']).total_seconds() / 31536000)
        r = risk_free(today)
        pos_map = {self.inst[p['uid']]['sym']: p for p in w['positions'] if self.inst[p['uid']]['kind'] == 'OPT'}
        from .market import opt_symbol
        rows = []
        rr = R(f"{und['uid']}:{exp}:chain")
        for i, K in enumerate(strikes):
            cells = {}
            for right in ('C', 'P'):
                iv = iv_at(und, K, Sx, T)
                pr, dl, gm, th, vg = bs(Sx, K, T, r, und['div_yield'], iv, right)
                spr = max(0.01, round(pr * 0.04 + 0.01, 2))
                bid = max(0.0, round(pr - spr / 2, 2))
                ask = round(bid + spr, 2) if pr > 0.005 else 0.01
                m = abs(math.log(K / Sx))
                oi = int(rr.lognorm(1800 * math.exp(-m * 12), 0.8))
                vol = int(oi * rr.uniform(0.02, 0.6))
                sym = opt_symbol(und['sym'], exp, K, right)
                p = pos_map.get(sym)
                cells[right] = dict(bid=f.num(bid, 2), ask=f.num(ask, 2), last=f.num(pr, 2) if vol else '—', iv=f.pct(iv, 1, sign=False),
                                    delta=f.num(dl, 3), gamma=f.num(gm, 4), theta=f.num(th, 3), vega=f.num(vg, 3), oi=f.compact(oi) if oi >= 1000 else str(oi),
                                    vol=f.compact(vol) if vol >= 1000 else str(vol), itm=(K < Sx) if right == 'C' else (K > Sx),
                                    pos=f.qty(p['qty']) if p else '')
            rows.append(dict(id=i, strike=f.num(K, 2), raw_k=K, c=cells['C'], p=cells['P'], atm=abs(K - Sx) < stp / 2 + 1e-9, selected=False))
        sel = self.select(rows) if st in ('selected', 'order_dialog', 'strategy', 'strategy_panel') else None
        if sel and st in ('strategy', 'strategy_panel'):
            j = rows.index(sel)
            if j + 1 < len(rows):
                rows[j + 1]['selected'] = True
        greeks = st == 'greeks'
        d = dict(focus=dict(sym=und['sym'], name=und['name'], exch=und['exch'], ccy=und['ccy'], badge=self.sym(und)['badge']), fq=q,
                 exps=[dict(i=i, label=f.date(e, year=e.year != today.year) + f" ({(e - today).days}d)", active=i == ei) for i, e in enumerate(exps)],
                 exp_label=f.date(exp), dte=(exp - today).days, chain=rows, greeks=greeks,
                 chain_meta=[('Underlying', q['last']), ('IV (ATM)', f.pct(iv_at(und, atm, Sx, T), 1, sign=False)), ('Days to expiry', str((exp - today).days)),
                             ('Rate', f.pct(r, 2, sign=False)), ('Multiplier', '100')],
                 toolbar_tabs=[('chain', 'Prices'), ('greeks', 'Greeks'), ('strategy', 'Strategy builder')])
        if st in ('strategy', 'strategy_panel', 'order_dialog') and sel:
            j = rows.index(sel)
            k1 = sel['raw_k']
            k2 = rows[j + 1]['raw_k'] if j + 1 < len(rows) else k1 + stp
            c1 = bs(Sx, k1, T, r, und['div_yield'], iv_at(und, k1, Sx, T), 'C')[0]
            c2 = bs(Sx, k2, T, r, und['div_yield'], iv_at(und, k2, Sx, T), 'C')[0]
            debit = round(c1 - c2, 2)
            n_c = self.rs.randint(1, 10)
            strat = dict(name='Bull call spread', legs=[f"Buy {n_c} {und['sym']} {f.date(exp, year=False)} {f.num(k1, 2)} Call", f"Sell {n_c} {und['sym']} {f.date(exp, year=False)} {f.num(k2, 2)} Call"],
                         debit=self.money(debit * 100 * n_c, 'USD'), max_profit=self.money((k2 - k1 - debit) * 100 * n_c, 'USD'),
                         max_loss=self.money(debit * 100 * n_c, 'USD'), breakeven=f.num(k1 + debit, 2))
            d['strategy'] = strat
            if st == 'strategy_panel':
                d['surface'] = dict(title=strat['name'], entries=[dict(title=l, sub='', right='', tone='') for l in strat['legs']],
                                    kv=[('Net debit', strat['debit'], ''), ('Max profit', strat['max_profit'], 'pos'), ('Max loss', strat['max_loss'], 'neg'),
                                        ('Breakeven', strat['breakeven'], '')], foot=[('surface_cancel', 'Clear', False), ('surface_confirm', 'Create order', True)])
            if st == 'order_dialog':
                c = sel['c']
                n_c = self.rs.randint(1, 10)
                mid = (float(c['bid'].replace(',', '.').replace("'", '').replace(' ', '')) if False else None)
                pr = bs(Sx, k1, T, r, und['div_yield'], iv_at(und, k1, Sx, T), 'C')[0]
                oi = S.opt_inst(und, exp, k1, 'C')
                comm = S.commission(oi, n_c, pr, 'BUY')
                d['surface'] = dict(title=f"Buy {und['sym']} {f.date(exp, year=False)} {sel['strike']} Call",
                                    kv=[('Bid / Ask', f"{c['bid']} / {c['ask']}", ''), ('Delta', c['delta'], ''), ('Implied vol', c['iv'], ''),
                                        ('Est. cost', self.money(pr * 100 * n_c, 'USD'), ''), ('Commission (est.)', self.money(comm, 'USD'), '')],
                                    form=[dict(type='input', key='od_qty', label='Contracts', value=str(n_c)),
                                          dict(type='input', key='od_limit', label='Limit price', value=f.num(round(pr, 2), 2)),
                                          dict(type='select', key='od_tif', label='Time in force', value='DAY')],
                                    foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Preview', True)])
        if st == 'expiry_menu':
            d['surface'] = dict(title='Expiration', menu=[('event', x['label']) for x in d['exps']], foot=[])
        return d

    # --------------------------------------------------------------- account
    def p_account(self):
        w, f, st, b, S = self.w, self.f, self.state, self.w['bal'], self.S
        m = lambda x: self.money(x)
        sec_fut = b['fut_pnl']
        rows = [('Net liquidation value', b['nlv'], b['nlv'] - sec_fut, sec_fut, True),
                ('Total cash', b['cash'], b['cash'], 0, False),
                ('Settled cash', b['settled'], b['settled'], 0, False),
                ('Stock market value (long)', b['long_stk'], b['long_stk'], 0, False),
                ('Stock market value (short)', -b['short_stk'], -b['short_stk'], 0, False),
                ('Option market value', b['opt_mv'], b['opt_mv'], 0, False),
                ('Bond market value', b['bond_mv'], b['bond_mv'], 0, False),
                ('Crypto market value', b['crypto_mv'], b['crypto_mv'], 0, False),
                ('Futures unrealized P&L', b['fut_pnl'], 0, b['fut_pnl'], False),
                ('Accrued dividends', b['div_accr'], b['div_accr'], 0, False),
                ('Accrued interest', b['int_accr'], b['int_accr'], 0, False)]
        rows = [r for r in rows if r[4] or abs(r[1]) > 0.004 or r[0] in ('Total cash', 'Stock market value (long)')]
        margin_rows = [('Equity with loan value', b['elv']), ('Initial margin', b['im']), ('Maintenance margin', b['mm']),
                       ('Available funds', b['avail']), ('Excess liquidity', b['excess']), ('Buying power', b['bp']),
                       ('Gross position value', b['gpv']), ('SMA', b['sma']) if w['margin'] != 'Cash' else ('Settled cash', b['settled']),
                       ('Look-ahead maint. margin', b['lookahead_mm'] if w['margin'] != 'Cash' else 0.0)]
        bal = [dict(id=i, label=l, total=m(t), sec=m(s), com=m(c) if c else '—', strong=strong, tone='neg' if t < 0 else '', selected=False)
               for i, (l, t, s, c, strong) in enumerate(rows)]
        mrg = [dict(id=i, label=l, value=m(v), tone='neg' if v < 0 else '') for i, (l, v) in enumerate(margin_rows)]
        cash = []
        for i, (k, v) in enumerate(sorted(b['cash_by_ccy'].items(), key=lambda kv: (kv[0] != self.base, kv[0]))):
            if abs(v) < 0.005 and k != self.base:
                continue
            rate = S.fx(k) / S.fx(self.base)
            cash.append(dict(id=i, ccy=k, cash=self.money(v), settled=self.money(b['settled_by_ccy'].get(k, v)),
                             accrued=self.money(b['accrued_by_ccy'].get(k, 0.0)), rate=f.num(rate, 4 if k != 'JPY' else 6),
                             base=self.money(S.to_base(v, k)), tone='neg' if v < 0 else '', selected=False))
        gauge = max(0.0, min(1.0, b['cushion']))
        reqs = []
        for p in sorted(w['positions'], key=lambda p: -abs(p['mv_base']))[:12]:
            ins = self.inst[p['uid']]
            rate = (0.25 if p['qty'] > 0 else 0.3) if ins['kind'] in ('STK', 'ETF') else (1.0 if ins['kind'] == 'CRYPTO' else 0.0)
            if w['margin'] == 'Portfolio Margin':
                rate *= 0.5
            if w['margin'] == 'Cash':
                rate = 0.0
            mmv = abs(p['mv_base']) * rate if ins['kind'] != 'FUT' else S.to_base(ins['maint'] * abs(p['qty']), 'USD')
            reqs.append(dict(sym=ins['sym'], kind=KIND_LABEL[ins['kind']], mv=m(p['mv_base']), req=m(mmv), pct=f.pct(mmv / b['mm'], 1, sign=False) if b['mm'] else '—'))
        d = dict(bal=bal, mrg=mrg, cash=cash, gauge=round(gauge * 100, 1), cushion=f.pct(b['cushion'], 1, sign=False), leverage=f.num(b['leverage'], 2) + '×',
                 reqs=reqs, margin_state=w['margin_state'], acct_meta=[('Account', w['acct_id']), ('Type', f"{w['acct_type']} · {w['margin']}"),
                                                                          ('Base currency', self.base), ('Opened', f.date(w['opened'])),
                                                                          ('Commission plan', w['pricing']), ('As of', f"{f.dt(w['now_local'])} {w['tz']}")],
                 toolbar_tabs=[('summary', 'Balances'), ('margin', 'Margin'), ('cash', 'Cash by currency')])
        if st == 'selected':
            self.select(bal)
        if st == 'details_panel':
            d['surface'] = dict(title='Net liquidation value', intro='How your NLV is calculated (base currency):',
                                kv=[(r['label'], r['total'], r['tone']) for r in bal[1:]] + [('= Net liquidation value', bal[0]['total'], '')],
                                foot=[('surface_done', 'Close', True)])
        if st == 'currency_dialog':
            others = [c for c in cash if c['ccy'] != self.base]
            k = others[0]['ccy'] if others else self.rs.choice([c for c in ('USD', 'EUR', 'GBP', 'JPY') if c != self.base])
            amt = self.rs.choice([1000, 2500, 5000, 10000, 25000])
            rate = S.fx(self.base) / S.fx(k)
            d['surface'] = dict(title='Convert currency', form=[dict(type='select', key='fx_from', label='From', value=self.base),
                                                                dict(type='select', key='fx_to', label='To', value=k),
                                                                dict(type='input', key='fx_amount', label=f'Amount ({self.base})', value=f.num(amt, 2))],
                                kv=[('Indicative rate', f"1 {self.base} = {f.num(rate, 4)} {k}", ''), ('You receive (est.)', self.money(amt * rate, k), ''),
                                    ('Commission (est.)', self.money(2.0, 'USD'), '')],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Convert', True)])
        if st == 'notification':
            e = next((e for e in reversed(w['ledger']) if e['kind'] in ('Dividend', 'Deposit', 'Interest')), None)
            d['surface'] = dict(title='Balance update', icon='account_balance',
                                intro=(f"{e['kind']} {self.money(e['amt'], e['ccy'], sign=True)} posted on {f.date(self.loc(e['at']))}." if e else 'Balances refreshed.'),
                                foot=[('surface_done', 'Dismiss', True)])
        return d

    # ----------------------------------------------------------- performance
    def p_performance(self):
        w, f, st = self.w, self.f, self.state
        perf = w['perf']
        if not perf:
            perf = [dict(d=w['now_et'].date(), nlv=w['bal']['nlv'], r=0.0, cum=0.0, bench=0.0, flow=0.0)]
        period = self.rp.choice(['YTD', '1Y', 'Since inception', '6M', 'MTD']) if st != 'selected' else 'Since inception'
        today = w['now_et'].date()
        start = {'YTD': date(today.year, 1, 1), '1Y': today - timedelta(days=365), '6M': today - timedelta(days=182),
                 'MTD': date(today.year, today.month, 1), 'Since inception': date(1900, 1, 1)}[period]
        seg = [p for p in perf if p['d'] >= start] or perf[-2:]
        c0 = 1 + (seg[0]['cum'] - seg[0]['r']) if seg[0]['cum'] - seg[0]['r'] > -1 else 1
        twr = (1 + seg[-1]['cum']) / c0 - 1
        b0 = 1 + seg[0]['bench']
        brt = (1 + seg[-1]['bench']) / b0 - 1 if b0 else 0
        rets = [p['r'] for p in seg]
        peak, mdd, cum = 1.0, 0.0, 1.0
        for r_ in rets:
            cum *= 1 + r_
            peak = max(peak, cum)
            mdd = min(mdd, cum / peak - 1)
        vol = (sum((x - sum(rets) / len(rets)) ** 2 for x in rets) / max(1, len(rets) - 1)) ** 0.5 * math.sqrt(252) if len(rets) > 2 else 0
        flows = sum(p['flow'] for p in seg)
        ser = [(p['d'], ((1 + p['cum']) / c0 - 1) * 100) for p in seg]
        bser = [(p['d'], ((1 + p['bench']) / b0 - 1) * 100) for p in seg]
        svg = self.line_svg(ser, bench=bser if st in ('summary', 'benchmark_panel', 'selected', 'period_menu') else None, area=False, cls='twr')
        months = {}
        for p in perf:
            k = (p['d'].year, p['d'].month)
            months[k] = (1 + months.get(k, 0)) * (1 + p['r']) - 1
        years = sorted({k[0] for k in months}, reverse=True)
        grid = []
        for y in years:
            yr = 1.0
            cells = []
            for mth in range(1, 13):
                v = months.get((y, mth))
                if v is not None:
                    yr *= 1 + v
                cells.append(dict(t=f.pct(v, 1) if v is not None else '', tone=self.tone(v) if v is not None else '',
                                  heat=min(4, int(abs(v) / 0.02) + 1) if v is not None and abs(v) > 0.002 else 0))
            grid.append(dict(year=y, cells=cells, total=f.pct(yr - 1, 1), tone=self.tone(yr - 1)))
        contrib = {}
        for t in w['trades']:
            if t['at'].date() >= start and t['realized']:
                contrib[t['inst']] = contrib.get(t['inst'], 0) + self.S.to_base(t['realized'], t['comm_ccy'])
        for p in w['positions']:
            contrib[p['uid']] = contrib.get(p['uid'], 0) + p['unreal_base']
        top = sorted(contrib.items(), key=lambda kv: -kv[1])
        best = [dict(sym=self.inst[u]['sym'], v=self.pnl(v)) for u, v in top[:5] if v > 0]
        worst = [dict(sym=self.inst[u]['sym'], v=self.pnl(v)) for u, v in reversed(top[-5:]) if v < 0]
        alloc = {}
        for p in w['positions']:
            ins = self.inst[p['uid']]
            key = ins['sector'] if st == 'allocation' else CLASS_LABEL.get(ins['kind'], ins['kind'])
            alloc[key] = alloc.get(key, 0) + abs(p['mv_base'] if ins['kind'] != 'FUT' else p['unreal_base'])
        alloc['Cash'] = alloc.get('Cash', 0) + max(0, w['bal']['cash'])
        tot = sum(alloc.values()) or 1
        al = [dict(idx=i, label=k, pct=f.pct(v / tot, 1, sign=False), width=round(100 * v / tot, 1), value=self.money(v))
              for i, (k, v) in enumerate(sorted(alloc.items(), key=lambda kv: -kv[1]))]
        stats = [dict(key='perf_twr', label=f'Return ({period})', value=f.pct(twr), tone=self.tone(twr)),
                 dict(key='perf_bench', label='Benchmark', value=f.pct(brt), tone=self.tone(brt)),
                 dict(key='perf_excess', label='Excess return', value=f.pct(twr - brt), tone=self.tone(twr - brt)),
                 dict(key='perf_mdd', label='Max drawdown', value=f.pct(mdd), tone=self.tone(mdd)),
                 dict(key='perf_vol', label='Volatility (ann.)', value=f.pct(vol, 1, sign=False), tone=''),
                 dict(key='perf_flows', label='Net deposits', value=self.money(flows, self.base, sign=True), tone='')]
        bench = next(i for i in self.inst.values() if i.get('benchmark'))
        d = dict(stats=stats, chart_svg=svg, period=period, grid=grid, best=best, worst=worst, alloc=al,
                 alloc_mode='Sector' if st == 'allocation' else 'Asset class', bench_name=f"{bench['sym']} ({bench['name']})",
                 periods=['MTD', 'YTD', '6M', '1Y', 'Since inception'],
                 toolbar_tabs=[('summary', 'Summary'), ('monthly', 'Monthly returns'), ('allocation', 'Allocation')])
        if st == 'period_menu':
            d['surface'] = dict(title='Period', menu=[('event', p) for p in d['periods']] + [('edit_calendar', 'Custom…')], foot=[])
        if st == 'benchmark_panel':
            etfs = [i for i in self.inst.values() if i['kind'] == 'ETF'][:6]
            d['surface'] = dict(title='Benchmarks', form=[dict(type='check', key=f'bm_{i}', label=f"{e['sym']} · {e['name']}", on=e.get('benchmark', False)) for i, e in enumerate(etfs)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_apply', 'Apply', True)])
        if st == 'export_dialog':
            d['surface'] = dict(title='Export report', form=[dict(type='select', key='rep_format', label='Format', value='PDF'),
                                                             dict(type='select', key='rep_period', label='Period', value=period),
                                                             dict(type='check', key='rep_bench', label='Include benchmark comparison', on=True),
                                                             dict(type='check', key='rep_trades', label='Include trade summary', on=False)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Export', True)])
        return d

    # ------------------------------------------------------------- transfers
    def p_transfers(self):
        w, f, st = self.w, self.f, self.state
        rows = []
        bank = w['bank']
        for e in reversed(w['ledger']):
            if e['kind'] not in ('Deposit', 'Withdrawal'):
                continue
            age = (w['now'] - e['at']).days
            status = 'Completed' if age > 2 else ('Available' if e['kind'] == 'Deposit' else 'Processing')
            rows.append(dict(id=len(rows), sym=e['kind'], sub=e['desc'], badge='', raw=e, selected=False, flags=[],
                             cells=[self.cell(f.date(self.loc(e['at'])), '', 'mono'), self.cell(e['ref'] or 'ACH'),
                                    self.cell(f"{bank['name']} {bank['mask']}"), self.pnl(e['amt'], e['ccy']),
                                    dict(t=status, tone='', cls='status st-' + ('filled' if status == 'Completed' else 'working'))]))
        pend = None
        if self.rp.chance(0.25) and w['bal']['cash'] > 100:
            amt = round(min(w['bal']['cash'] * 0.3, self.rp.lognorm(2000, 1.0)), 0)
            pend = dict(id=-1, sym='Withdrawal request', sub='Awaiting processing (not yet debited)', badge='', raw=None, selected=False, flags=[],
                        cells=[self.cell(f.date(w['now_local']), '', 'mono'), self.cell('ACH'), self.cell(f"{bank['name']} {bank['mask']}"),
                               self.pnl(-amt, self.base), dict(t='Pending', tone='', cls='status st-presub')])
            rows.insert(0, pend)
            for i, r in enumerate(rows):
                r['id'] = i
        sel = self.select(rows) if st in ('selected', 'cancel_dialog') else None
        avail_w = max(0.0, min(w['bal']['settled'], w['bal']['excess'] if w['margin'] != 'Cash' else w['bal']['settled']))
        d = dict(cols=[('Date', ''), ('Method', ''), ('Bank account', ''), ('Amount', 'num'), ('Status', '')], rows=self.cap(rows),
                 total_rows=len(rows), bank=bank, withdrawable=self.money(avail_w, self.base),
                 toolbar_tabs=[('history', 'History'), ('deposit', 'Deposit'), ('withdraw', 'Withdraw')],
                 transfer_form=dict(kind='deposit' if st in ('deposit', 'confirm_dialog') else 'withdraw' if st == 'withdraw' else None,
                                    amount=f.num(round(self.rs.lognorm(2500, 0.9), -1), 2), method=self.rs.choice(['ACH', 'Wire transfer', 'SEPA', 'Faster Payments'])),
                 empty=None if rows else dict(title='No transfers yet', text='Deposits and withdrawals appear here.', action='Deposit funds'))
        if st == 'bank_panel':
            d['surface'] = dict(title='Bank accounts', entries=[dict(title=f"{bank['name']} · {bank['kind']}", sub=f"{bank['mask']} · {self.base} · Verified", right='Default', tone='')],
                                foot=[('surface_add_bank', 'Add bank', False), ('surface_done', 'Done', True)])
        if st == 'confirm_dialog':
            tf = d['transfer_form']
            d['surface'] = dict(title='Confirm deposit', kv=[('Amount', f"{tf['amount']} {self.base}", ''), ('From', f"{bank['name']} {bank['mask']}", ''),
                                                             ('Method', tf['method'], ''), ('Expected availability', f.date(w['now_local'] + timedelta(days=self.rs.randint(1, 4))), '')],
                                warn='Deposits may be held for up to 4 business days before they can be withdrawn.',
                                foot=[('surface_cancel', 'Back', False), ('surface_confirm', 'Confirm', True)])
        if st == 'cancel_dialog':
            r = pend or sel
            if r:
                d['surface'] = dict(title='Cancel transfer?', intro=f"{r['sym']} of {r['cells'][3]['t']} on {r['cells'][0]['t']}" + ('' if r is pend else ' has already been processed and cannot be cancelled.'),
                                    foot=[('surface_cancel', 'Close', False)] + ([('surface_confirm', 'Cancel request', True)] if r is pend else []))
            else:
                d['surface'] = dict(title='Cancel transfer?', intro='There is nothing to cancel.', foot=[('surface_cancel', 'Close', True)])
        return d

    # ------------------------------------------------------------ statements
    def p_statements(self):
        w, f, st = self.w, self.f, self.state
        rows = []
        today = w['now_et'].date()
        opened = w['opened']
        if st in ('tax', 'format_menu') or (st == 'selected' and self.rs.chance(0.3)):
            us = w['country'] == 'United States'
            for y in range(today.year - 1, max(opened.year, today.year - 4) - 1, -1):
                if y < opened.year:
                    break
                avail = date(y + 1, 2, 15) <= today
                for nm in (['Form 1099-B', 'Form 1099-DIV', 'Form 1099-INT', 'Consolidated 1099'] if us else ['Form 1042-S', 'Annual tax summary', 'Withholding tax report']):
                    rows.append(dict(id=len(rows), sym=f'{nm} — {y}', sub=f"Tax year {y}", badge='', selected=False, flags=[], raw=None,
                                     cells=[self.cell(str(y)), self.cell('PDF'), self.cell(f.date(date(y + 1, 2, 15)) if avail else 'Expected ' + f.date(date(y + 1, 2, 15))),
                                            dict(t='Available' if avail else 'Not yet available', tone='', cls='status st-' + ('filled' if avail else 'inactive'))]))
        else:
            d0 = date(today.year, today.month, 1)
            k = 0
            while d0 > opened and k < 24:
                pe = d0 - timedelta(days=1)
                ps = date(pe.year, pe.month, 1)
                rows.append(dict(id=len(rows), sym='Activity statement — Monthly', sub=f"{f.date(max(ps, opened))} – {f.date(pe)}", badge='', selected=False, flags=[], raw=None,
                                 cells=[self.cell(pe.strftime('%B %Y')), self.cell(self.rp.choice(['PDF', 'PDF · CSV', 'HTML · PDF'])),
                                        self.cell(f.date(pe + timedelta(days=self.rp.randint(1, 3)))), dict(t='Available', tone='', cls='status st-filled')]))
                d0 = ps
                k += 1
            for back in range(1, 4):
                dd = w['dates'][-back] if w['dates'][-back] < today else None
                if dd and dd >= opened:
                    rows.insert(back - 1, dict(id=0, sym='Activity statement — Daily', sub=f.date(dd), badge='', selected=False, flags=[], raw=None,
                                               cells=[self.cell(f.date(dd)), self.cell('PDF'), self.cell(f.date(dd + timedelta(days=1))), dict(t='Available', tone='', cls='status st-filled')]))
            for i, r in enumerate(rows):
                r['id'] = i
        sel = self.select(rows) if st == 'selected' else None
        d = dict(cols=[('Period', ''), ('Format', ''), ('Generated', ''), ('Status', '')], rows=self.cap(rows), total_rows=len(rows),
                 toolbar_tabs=[('activity', 'Statements'), ('tax', 'Tax documents'), ('custom', 'Custom statement')],
                 custom=dict(start=f.date(today - timedelta(days=self.rs.randint(30, 200))), end=f.date(w['dates'][-2] if len(w['dates']) > 1 else today),
                             sections=['Account information', 'Net asset value', 'Mark-to-market performance', 'Realized & unrealized performance',
                                       'Cash report', 'Open positions', 'Trades', 'Dividends', 'Withholding tax', 'Interest', 'Fees']),
                 empty=None if rows else dict(title='No statements yet', text='Your first statement is generated after your first full day.', action='Refresh'))
        if st == 'format_menu':
            d['surface'] = dict(title='Format', menu=[('picture_as_pdf', 'PDF'), ('table_view', 'CSV'), ('html', 'HTML'), ('code', 'XML (Flex query)')], foot=[])
        if st == 'delivery_panel':
            d['surface'] = dict(title='Statement delivery', form=[dict(type='toggle', key='del_daily', label='Daily activity statement by email', on=self.rs.chance(0.3)),
                                                                  dict(type='toggle', key='del_monthly', label='Monthly statement by email', on=True),
                                                                  dict(type='input', key='del_email', label='Email', value=w['holder']['email']),
                                                                  dict(type='select', key='del_format', label='Format', value='PDF')],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_apply', 'Save', True)])
        if st == 'generate_dialog':
            d['surface'] = dict(title='Generate statement', form=[dict(type='select', key='gen_type', label='Statement type', value='Activity'),
                                                                  dict(type='select', key='gen_period', label='Period', value='Year to date'),
                                                                  dict(type='select', key='gen_format', label='Format', value='PDF'),
                                                                  dict(type='select', key='gen_lang', label='Language', value='English')],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Run', True)])
        return d

    # ---------------------------------------------------------------- alerts
    def p_alerts(self):
        w, f, st = self.w, self.f, self.state
        al = w['alerts']
        want = {'active': ('Active',), 'triggered': ('Triggered',), 'inactive': ('Inactive',)}.get(st)
        rows = []
        for a in al:
            if want and a['status'] not in want:
                continue
            if a.get('margin'):
                cond, sym, sub, last = 'Margin cushion <= 10%', 'Margin cushion', 'Account alert', f.pct(w['bal']['cushion'], 1, sign=False)
                ins = None
            else:
                ins = self.inst[a['inst']]
                cond = f"Price {a['op']} {self.px(ins, a['level'])}"
                s = self.sym(ins)
                sym, sub, last = s['sym'], s['sub'], self.quote(ins)['last']
            stc = {'Active': 'working', 'Triggered': 'filled', 'Inactive': 'inactive'}[a['status']]
            rows.append(dict(id=len(rows), sym=sym, sub=sub, badge='', raw=a, selected=False, flags=[],
                             cells=[self.cell(cond), self.num(last), self.cell(a['method']), self.cell(a['tif'] + (' · repeat' if a['repeat'] else '')),
                                    self.cell(f.date(self.loc(a['created']))), self.cell(f.dt(self.loc(a['triggered'])) if a['triggered'] else '—', '', 'mono'),
                                    dict(t=a['status'], tone='', cls='status st-' + stc)]))
        sel = self.select(rows) if st in ('selected', 'alert_menu') else None
        d = dict(cols=[('Condition', ''), ('Last', 'num'), ('Notify', ''), ('Validity', ''), ('Created', ''), ('Triggered', ''), ('Status', '')],
                 rows=self.cap(rows), total_rows=len(rows),
                 toolbar_tabs=[('active', f"Active ({sum(1 for a in al if a['status'] == 'Active')})"),
                               ('triggered', f"Triggered ({sum(1 for a in al if a['status'] == 'Triggered')})"),
                               ('inactive', f"Inactive ({sum(1 for a in al if a['status'] == 'Inactive')})")],
                 empty=None if rows else dict(title={'active': 'No active alerts', 'triggered': 'No alerts have triggered', 'inactive': 'No inactive alerts'}.get(st, 'No alerts'),
                                              text='Create price, volume or margin alerts to get notified.', action='New alert'))
        if st == 'alert_menu':
            d['surface'] = dict(title=sel['sym'] if sel else 'Alert', menu=[('edit', 'Edit'), ('content_copy', 'Duplicate'), ('pause_circle', 'Deactivate'),
                                                                            ('notifications', 'Change notification method'), ('delete', 'Delete')], foot=[])
        if st == 'new_alert_dialog':
            ins = self.focus_inst()
            q = self.quote(ins)
            d['surface'] = dict(title='New alert', form=[dict(type='input', key='na_symbol', label='Symbol', value=ins['sym']),
                                                         dict(type='select', key='na_type', label='Condition type', value=self.rs.choice(['Price', 'Percent change', 'Volume', 'Margin cushion'])),
                                                         dict(type='select', key='na_op', label='Operator', value='>='),
                                                         dict(type='input', key='na_value', label='Value', value=self.px(ins, q['raw_last'] * 1.05)),
                                                         dict(type='select', key='na_method', label='Notify by', value='Mobile push'),
                                                         dict(type='toggle', key='na_repeat', label='Repeat', on=False)],
                                kv=[('Last', q['last'], q['tone'])], foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Create alert', True)])
        if st == 'notification':
            t = next((a for a in sorted(al, key=lambda a: a['triggered'] or datetime.min, reverse=True) if a['triggered']), None)
            if t:
                txt = ('Margin cushion fell below 10%.' if t.get('margin') else f"{self.inst[t['inst']]['sym']} price {t['op']} {self.px(self.inst[t['inst']], t['level'])} — triggered {f.ago(self.loc(t['triggered']))}.")
            else:
                txt = 'No alerts have triggered yet.'
            d['surface'] = dict(title='Alert triggered' if t else 'Alerts', icon='notifications_active', intro=txt, foot=[('surface_done', 'Dismiss', True)])
        return d

    # --------------------------------------------------------------- scanner
    def p_scanner(self):
        w, f, st = self.w, self.f, self.state
        pool = [i for i in self.inst.values() if i['kind'] in ('STK', 'ETF') and len(i['c']) > 5]
        region = self.rp.choice(['US stocks'] + (['Global'] if any(i['ccy'] != 'USD' for i in pool) else []))
        if region == 'US stocks':
            pool = [i for i in pool if i['ccy'] == 'USD']
        min_px = self.rp.choice([1, 2, 5])
        min_vol = self.rp.choice([0, 1e5, 5e5])
        qs = [(i, self.quote(i)) for i in pool]
        qs = [(i, q) for i, q in qs if q['raw_last'] >= min_px and (q['raw_vol'] >= min_vol or not w['today_is_trading'])]
        scan = st if st in ('top_gainers', 'top_losers', 'most_active') else self.rp.choice(['top_gainers', 'top_losers', 'most_active'])
        if scan == 'top_gainers':
            qs.sort(key=lambda x: -x[1]['raw_chg_pct'])
        elif scan == 'top_losers':
            qs.sort(key=lambda x: x[1]['raw_chg_pct'])
        else:
            qs.sort(key=lambda x: -x[1]['raw_vol'] * x[1]['raw_last'])
        rows = []
        for i, (ins, q) in enumerate(qs[:50]):
            s = self.sym(ins)
            rows.append(dict(id=i, uid=ins['uid'], **s, q=q, selected=False,
                             flags=[x for x in ('halted' if ins['halted'] else '', 'held' if any(p['uid'] == ins['uid'] for p in w['positions']) else '') if x],
                             cells=[self.num(str(i + 1)), self.num(q['last']), self.cell(q['chg'], q['tone'], 'num'), self.cell(q['chg_pct'], q['tone'], 'num'),
                                    self.num(q['volume']), self.num(f.compact(ins.get('shares', 0) * q['raw_last']) if ins['kind'] == 'STK' else '—'), self.cell(ins['sector'])]))
        sel = self.select(rows) if st == 'selected' else None
        label = dict(L.SCANNERS)[scan]
        chips = [region, f'Price ≥ {f.num(min_px, 2)}'] + ([f'Volume ≥ {f.compact(min_vol)}'] if min_vol else [])
        d = dict(cols=[('#', 'num'), ('Last', 'num'), ('Change', 'num'), ('Change %', 'num'), ('Volume', 'num'), ('Mkt cap', 'num'), ('Sector', '')],
                 rows=self.cap(rows), total_rows=len(rows), chips=chips, scan_label=label,
                 toolbar_tabs=[('top_gainers', 'Top % gainers'), ('top_losers', 'Top % losers'), ('most_active', 'Most active ($)')],
                 note=None if w['today_is_trading'] else "Markets are closed; results reflect the last session's close.",
                 empty=None if rows else dict(title='No matches', text='Loosen the filters to see results.', action='Edit filters'))
        if st == 'scanner_menu':
            d['surface'] = dict(title='Scanner type', menu=[('trending_up', lab) for _, lab in L.SCANNERS], foot=[])
        if st == 'filter_panel':
            d['surface'] = dict(title='Filters', form=[dict(type='select', key='sf_loc', label='Location', value=region),
                                                       dict(type='input', key='sf_minpx', label='Price above', value=f.num(min_px, 2)),
                                                       dict(type='input', key='sf_vol', label='Volume above', value=f.num(min_vol, 0)),
                                                       dict(type='select', key='sf_mcap', label='Market cap', value=self.rs.choice(['Any', 'Above 300M', 'Above 2B', 'Above 10B'])),
                                                       dict(type='check', key='sf_etf', label='Exclude ETFs', on=self.rs.chance(0.4))],
                                foot=[('surface_reset', 'Reset', False), ('surface_apply', 'Apply', True)])
        if st == 'save_dialog':
            d['surface'] = dict(title='Save scanner', form=[dict(type='input', key='save_name', label='Name', value=f"{label} · {region}"),
                                                            dict(type='toggle', key='save_alert', label='Notify me of new results', on=False)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Save', True)])
        return d

    # ------------------------------------------------------------------ news
    def p_news(self):
        w, f, st = self.w, self.f, self.state
        items = self.news_items()
        chips = []
        if st == 'holdings':
            items = [n for n in items if n['held']]
            chips.append('My holdings')
        if st == 'filtered' and items:
            src = self.rs.choice(items)['source']
            items = [n for n in items if n['source'] == src]
            chips.append(f'Source: {src}')
        sel = self.select(items) if st in ('selected', 'article_panel') else None
        d = dict(news=self.cap(items), total_rows=len(items), chips=chips,
                 sources=sorted({n['source'] for n in self.news_items()}),
                 toolbar_tabs=[('all', 'All news'), ('holdings', 'My holdings'), ('filtered', 'By source')],
                 empty=None if items else dict(title='No news for your holdings' if st == 'holdings' else 'No headlines', text='Check back later or broaden your sources.', action='All news'))
        if st == 'source_menu':
            d['surface'] = dict(title='Sources', form=[dict(type='check', key=f'src_{i}', label=s, on=True) for i, s in enumerate(L.NEWS_SOURCES)],
                                foot=[('surface_reset', 'Select all', False), ('surface_apply', 'Apply', True)])
        if st == 'article_panel':
            n = sel or (items[0] if items else None)
            if n:
                r = R(f"art:{n['head']}")
                more = ' '.join(self.news_text(dict(w['news'][n['id']], seed=r.random()))[1] for _ in range(2))
                d['surface'] = dict(title=n['head'], intro=f"{n['source']} · {n['when']}" + (f" · {n['sym']}" if n['sym'] else ''),
                                    paras=[n['body'], more], foot=[('surface_share', 'Share', False), ('surface_done', 'Close', True)])
        if st == 'notification':
            n = items[0] if items else None
            d['surface'] = dict(title='Breaking news', icon='bolt', intro=(f"{n['sym'] + ': ' if n['sym'] else ''}{n['head']}" if n else 'No new headlines.'),
                                foot=[('surface_done', 'Dismiss', True)])
        return d

    # -------------------------------------------------------------- messages
    def messages(self):
        w, f = self.w, self.f
        if hasattr(self, '_msgs'):
            return self._msgs
        out = []
        r = R(f"msgs:{w['acct_id']}")
        opened_dt = datetime.combine(w['opened'], datetime.min.time()) + timedelta(hours=15)
        out.append(dict(at=opened_dt, topic='Account', title=f"Welcome to {_BRAND}", body=f"Your {w['acct_type'].lower()} account {w['acct_id']} is open. Base currency: {self.base}."))
        out.append(dict(at=opened_dt + timedelta(hours=2), topic='Account', title='Trading permissions approved', body=f"{w['margin']} account permissions are active."))
        for e in w['ledger']:
            if e['kind'] == 'Dividend':
                out.append(dict(at=e['at'], topic='Corporate action', title=f"Dividend paid: {e['desc'].split(' ')[0]}", body=f"{e['desc']}. Credited {self.money(e['amt'], e['ccy'])}."))
            elif e['kind'] in ('Deposit', 'Withdrawal'):
                out.append(dict(at=e['at'] + timedelta(hours=1), topic='Funding', title=f"{e['kind']} {'received' if e['kind'] == 'Deposit' else 'processed'}", body=f"{self.money(abs(e['amt']), e['ccy'])} via {e['ref'] or 'ACH'}."))
            elif e['kind'] == 'Fee':
                out.append(dict(at=e['at'], topic='Billing', title='Market data fees charged', body=f"{e['desc']}: {self.money(-e['amt'], e['ccy'])}."))
        d0 = date(w['opened'].year, w['opened'].month, 1)
        today = w['now_et'].date()
        while True:
            d0 = date(d0.year + (d0.month == 12), d0.month % 12 + 1, 1)
            if d0 > today:
                break
            out.append(dict(at=datetime(d0.year, d0.month, min(3, 28), 11, 0), topic='Statements', title='Monthly statement available', body=f"Your statement for {(d0 - timedelta(days=1)).strftime('%B %Y')} is ready."))
        for lg in w['logins'][:3]:
            if lg['city'] != w['holder']['city']:
                out.append(dict(at=lg['at'], topic='Security', title='New sign-in to your account', body=f"{lg['device']} near {lg['city']} (IP {lg['ip']}). If this wasn't you, change your password."))
        for p in w['positions']:
            ins = self.inst[p['uid']]
            if ins['kind'] == 'OPT' and 0 <= (ins['expiry'] - today).days <= 7:
                out.append(dict(at=w['now'] - timedelta(hours=r.randint(1, 30)), topic='Options', title=f"Expiration notice: {ins['sym']}",
                                body=f"Your position of {f.qty(p['qty'])} expires on {f.date(ins['expiry'])}. In-the-money options may be exercised or assigned."))
        for a in w['alerts']:
            if a['triggered']:
                ttl = 'Margin cushion alert' if a.get('margin') else f"Alert: {self.inst[a['inst']]['sym']} {a['op']} {self.px(self.inst[a['inst']], a['level'])}"
                out.append(dict(at=a['triggered'], topic='Alerts', title=ttl, body='Your alert condition was met.'))
        if w['margin_state'] != 'ok':
            out.append(dict(at=w['now'] - timedelta(minutes=r.randint(3, 120)), topic='Margin', title='Margin warning' if w['margin_state'] == 'warning' else 'Margin deficiency',
                            body=f"Excess liquidity: {self.money(w['bal']['excess'], self.base)}. Reduce positions or deposit funds."))
        out = [m for m in out if m['at'] <= w['now']]
        out.sort(key=lambda m: m['at'], reverse=True)
        out = out[:80]
        for i, m in enumerate(out):
            m.update(id=i, unread=(w['now'] - m['at']).days < 3 and r.chance(0.7), archived=(w['now'] - m['at']).days > 60 and r.chance(0.5),
                     when=f.ago(self.loc(m['at'])), selected=False)
        self._msgs = out
        return out

    def p_messages(self):
        st = self.state
        ms = self.messages()
        if st == 'unread':
            ms = [m for m in ms if m['unread']]
        elif st == 'archived':
            ms = [m for m in ms if m['archived']]
        elif st == 'empty':
            ms = []
        else:
            ms = [m for m in ms if not m['archived']]
        ms = [dict(m) for m in ms]
        sel = self.select(ms) if st in ('selected', 'detail_panel') else None
        d = dict(msgs=self.cap(ms), total_rows=len(ms),
                 toolbar_tabs=[('inbox', 'Inbox'), ('unread', f"Unread ({sum(1 for m in self.messages() if m['unread'])})"), ('archived', 'Archived')],
                 empty=None if ms else dict(title='No messages' if st != 'unread' else "You're all caught up", text='Notices about your account appear here.', action='Refresh'))
        if st == 'detail_panel' and sel:
            d['surface'] = dict(title=sel['title'], intro=f"{sel['topic']} · {self.f.dt(self.loc(sel['at']))}", paras=[sel['body'], 'This is an automated message about a fictional account.'],
                                foot=[('surface_archive', 'Archive', False), ('surface_done', 'Close', True)])
        if st == 'compose_dialog':
            d['surface'] = dict(title='New support ticket', form=[dict(type='select', key='tk_cat', label='Category', value=self.rs.choice(['Trading', 'Funding', 'Market data', 'Tax', 'Technical'])),
                                                                 dict(type='input', key='tk_subject', label='Subject', value=self.rs.choice(['Question about my last statement', 'Order did not fill', 'Withdrawal status', 'Dividend withholding rate'])),
                                                                 dict(type='textarea', key='tk_body', label='Message', value='')],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Submit', True)])
        return d

    # -------------------------------------------------------------- settings
    def p_settings(self):
        w, f, st = self.w, self.f, self.state
        kinds = {self.inst[t['inst']]['kind'] for t in w['trades']}
        exchs = {self.inst[t['inst']]['exch'] for t in w['trades'] if self.inst[t['inst']]['kind'] in ('STK', 'ETF')}
        perms = [('Stocks', 'United States', 'Approved'), ('Options', 'United States', 'Approved (level ' + ('3' if w['margin'] != 'Cash' else '1') + ')' if 'OPT' in kinds or w['persona'] == 'options_trader' else 'Not requested'),
                 ('Futures', 'United States', 'Approved' if 'FUT' in kinds else 'Not requested'),
                 ('Forex', 'Global', 'Approved' if ('CASH' in kinds or w['persona'] in ('global_investor', 'futures_fx')) else 'Not requested'),
                 ('Bonds', 'United States', 'Approved' if 'BOND' in kinds else 'Not requested'),
                 ('Crypto', 'United States', 'Approved' if 'CRYPTO' in kinds else 'Not requested'),
                 ('Margin', '—', 'Approved' if w['margin'] != 'Cash' else 'Not requested')]
        for ex in sorted(exchs - {'NASDAQ', 'NYSE', 'ARCA'}):
            perms.append(('Stocks', ex, 'Approved'))
        if self.rp.chance(0.2):
            perms.append(('Options', 'Europe', 'Pending review'))
        bundles = [('US Equities L1', 4.50), ('US Futures L1', 6.00), ('UK Equities L1', 3.00), ('Europe Equities L1', 6.00), ('Swiss Equities L1', 5.00),
                   ('Japan Equities L1', 4.00), ('Hong Kong Equities L1', 3.00), ('Australia Equities L1', 3.50), ('Canada Equities L1', 2.50), ('US Bonds', 0.0)]
        md = [dict(id=i, name=n, fee=self.money(fee, 'USD') + '/mo' if fee else 'Free', on=n in w['subs'],
                   note='Waived when monthly commissions ≥ 30 USD' if fee else '') for i, (n, fee) in enumerate(bundles)]
        prof = [('Name', w['holder']['name']), ('Username', w['holder']['username']), ('Email', w['holder']['email']), ('Phone', w['holder']['phone']),
                ('Country of residence', w['country']), ('City', w['holder']['city']), ('Account', f"{w['acct_id']} ({w['acct_type']})"),
                ('Paper account', w['paper_id'])]
        prefs = [('Language', self.rp.choice(['English', 'English', 'Deutsch', 'Español', '日本語', 'Français', '中文 (简体)'])),
                 ('Number format', {'us': '1,234.56', 'eu': '1.234,56', 'ch': "1'234.56", 'space': '1 234,56'}[f.num_style]),
                 ('Date format', {'iso': 'YYYY-MM-DD', 'mdy': 'MM/DD/YYYY', 'dmy': 'DD/MM/YYYY', 'compact': 'YYYYMMDD', 'mon': 'Mon D, YYYY'}[f.date_style]),
                 ('Time', '24-hour' if f.h24 else '12-hour'), ('Time zone', w['tz']), ('Price colors', 'Red up / green down' if f.red_up else 'Green up / red down')]
        logins = [dict(id=i, when=f.dt(self.loc(l['at'])), device=l['device'], city=l['city'], ip=l['ip'], ok=l['ok'], selected=False) for i, l in enumerate(w['logins'])]
        toggles = [('set_confirm', 'Confirm orders before transmitting', True), ('set_precaution', 'Precautionary price warnings', self.rp.chance(0.8)),
                   ('set_dark', 'Dark mode', self.rp.chance(0.4)), ('set_push', 'Push notifications for fills', self.rp.chance(0.7)),
                   ('set_email', 'Email trade confirmations', self.rp.chance(0.4))]
        d = dict(profile=prof, prefs=prefs, perms=[dict(id=i, cls=a, region=b, status=c, tone='pos' if c.startswith('Approved') else 'warn' if 'Pending' in c else '', selected=False) for i, (a, b, c) in enumerate(perms)],
                 md=md, logins=logins, toggles=toggles, tfa=w['tfa'], md_total=self.money(sum(fee for n, fee in bundles if n in w['subs']), 'USD'),
                 toolbar_tabs=[('profile', 'Profile & preferences'), ('trading_permissions', 'Trading permissions'), ('market_data', 'Market data')])
        if st == 'selected':
            self.select(d['perms'])
        if st == 'security_panel':
            d['surface'] = dict(title='Security', kv=[('Two-factor authentication', w['tfa'], 'pos'), ('Password last changed', f.date(self.loc(w['logins'][-1]['at']) - timedelta(days=self.rs.randint(20, 400))), '')],
                                entries=[dict(title=l['device'], sub=f"{l['when']} · {l['city']} · {l['ip']}", right='OK' if l['ok'] else 'Failed', tone='' if l['ok'] else 'neg') for l in logins[:6]],
                                entries_title='Recent sign-ins', foot=[('surface_pw', 'Change password', False), ('surface_done', 'Done', True)])
        if st == 'save_dialog':
            d['surface'] = dict(title='Save changes?', intro='Your preference changes will apply to all devices.', foot=[('surface_cancel', 'Discard', False), ('surface_confirm', 'Save', True)])
        if st == 'signout_dialog':
            d['surface'] = dict(title='Log out?', intro=f"You will be signed out of {_BRAND}. Open orders stay active.",
                                form=[dict(type='check', key='so_all', label='Log out of all devices', on=False)],
                                foot=[('surface_cancel', 'Cancel', False), ('surface_confirm', 'Log out', True)])
        return d
