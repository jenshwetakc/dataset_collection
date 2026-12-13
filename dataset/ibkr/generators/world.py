"""Seeded world model for the synthetic brokerage account.

``build_world(sample_index)`` simulates one fictional account holder from the
day the account was funded until "now": deposits, trades, dividends,
withholding tax, interest, fees, option expiries and today's orders against
an intraday price path. Every screen is a view of that one world, so:

- positions are the net of every execution; average cost includes commissions;
- realized P&L comes from closing executions; unrealized P&L = value - cost;
- daily P&L = value now - value at the prior close - net cost of today's fills;
- cash per currency is the sum of the ledger; NLV = cash + positions +
  futures P&L + accruals, converted with the same FX rates the FX quotes show;
- every fill sits inside its order's limit/stop logic and the day's range;
- working orders are not marketable at the current price; triggered alerts
  really crossed their level; the NLV history is the same valuation run daily.
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from functools import lru_cache

from . import lexicon as L
from .market import (R, Fmt, bs, dp_for, et, exch_local, expiries_after, initials, iv_at, make_ticker,
                     occ_symbol, opt_symbol, risk_free, round_tick, session_info, strike_step, tick_for,
                     trading_dates, utc_offset)

DEFAULT_SEED = 'ibkr-v1'
QUIRKS = ['tiny_account', 'whale', 'margin_stress', 'many_positions', 'fresh_account', 'big_move_day', 'halted',
          'delayed_data', 'long_names', 'unicode_name', 'penny_stocks', 'expiring_options', 'busy_day',
          'many_currencies']
UNICODE_NAMES = [('李', '娜'), ('محمد', 'العلي'), ('Ольга', 'Смирнова'), ('佐藤', '美咲'), ('Nguyễn Thị', 'Hương'),
                 ('김', '민준'), ('Þórunn', 'Guðmundsdóttir')]
LONG_NAMES = [('Maximilian-Alexander', 'von Hohenberg-Schwarzenfeld'), ('Venkatanarasimharajuvaripeta', 'Rao'),
              ('Anna-Katharina', 'Papadopoulou-Montgomery'), ('Oluwadamilare', 'Adebayo-Ogunlesi')]
PERSONAS = {  # trades/day, today's orders, options?, leverage cap
    'passive': dict(lam=0.035, orders=0.4, lev=1.0),
    'stock_picker': dict(lam=0.12, orders=1.3, lev=1.2),
    'active_trader': dict(lam=1.1, orders=6.0, lev=1.6),
    'options_trader': dict(lam=0.5, orders=3.0, lev=1.3),
    'global_investor': dict(lam=0.18, orders=1.5, lev=1.2),
    'futures_fx': dict(lam=0.6, orders=3.5, lev=1.5),
}
TZ_LABEL = {'US': ('ET', 'us', -5), 'TSX': ('ET', 'us', -5), 'LSE': ('GMT', 'eu', 0), 'XETRA': ('CET', 'eu', 1),
            'SWX': ('CET', 'eu', 1), 'TSE': ('JST', None, 9), 'SEHK': ('HKT', None, 8), 'ASX': ('AEST', None, 10)}
CCY_RATE_FACTOR = {'USD': 1.0, 'EUR': 0.72, 'GBP': 0.95, 'CHF': 0.2, 'JPY': 0.05, 'CAD': 0.85, 'AUD': 0.9, 'HKD': 0.85}
WHT = {'United States': 0.15, 'Switzerland': 0.35, 'Germany': 0.26375, 'France': 0.25, 'Netherlands': 0.15,
       'Japan': 0.15315, 'Hong Kong': 0.0, 'United Kingdom': 0.0, 'Australia': 0.3, 'Canada': 0.25}
MIN_COMM = {'GBP': 3.0, 'EUR': 3.0, 'CHF': 10.0, 'JPY': 80.0, 'HKD': 18.0, 'AUD': 5.0, 'CAD': 1.0, 'USD': 1.0}


# ---------------------------------------------------------------------------
# price histories
# ---------------------------------------------------------------------------
def _market_factor(rng, n, quirks):
    m, regime = [], 1.0
    for t in range(n):
        if rng.chance(0.015):
            regime = rng.choice([0.6, 0.8, 1.0, 1.0, 1.3, 1.8, 2.4])
        m.append(0.00035 + 0.0095 * regime * rng.fat())
    if 'margin_stress' in quirks and n > 12:
        for t in range(n - 8, n - 1):
            m[t] = -abs(m[t]) - 0.012
    if 'big_move_day' in quirks:
        m[-1] = rng.choice([-1, 1]) * rng.uniform(0.03, 0.06)
    return m


def _gen_bars(rng, inst, mf, n_bars, today_frac, sess_minutes, open_utc):
    """Fill o/h/l/c/v for n_bars days; the last bar is built from an intraday path
    when today_frac > 0."""
    beta, vol = inst['beta'], inst['vol']
    s_d = vol / math.sqrt(252)
    idio = math.sqrt(max(s_d ** 2 - (beta * 0.0105) ** 2, (0.25 * s_d) ** 2))
    p = inst['p0']
    o, h, l, c, v = [], [], [], [], []
    avgv = inst.get('avg_vol', 0)
    eo = inst.get('earn_off')
    n = n_bars
    has_today = today_frac > 0
    for t in range(n):
        if has_today and t == n - 1:
            break
        r = beta * mf[t] + idio * rng.fat()
        if eo is not None and (t + eo) % 63 == 0:
            r += rng.gauss(0, 3.5 * idio)
        op = p * math.exp(rng.gauss(0, 0.25 * s_d))
        cl = p * math.exp(r)
        hi = max(op, cl) * math.exp(abs(rng.gauss(0, 0.45 * s_d)))
        lo = min(op, cl) * math.exp(-abs(rng.gauss(0, 0.45 * s_d)))
        o.append(op); h.append(hi); l.append(lo); c.append(cl)
        v.append(int(avgv * rng.lognorm(1, 0.35) * (1 + 3 * abs(r) / max(s_d, 1e-6))) if avgv else 0)
        p = cl
    intraday = []
    if has_today:
        t = n - 1
        r_target = beta * mf[t] + idio * rng.fat()
        steps = sess_minutes if sess_minutes <= 600 else sess_minutes // 5
        step_min = sess_minutes / steps
        op = p * math.exp(rng.gauss(0, 0.3 * s_d))
        # Brownian bridge from open to the drawn close
        k_now = max(1, int(round(steps * today_frac)))
        sig = s_d / math.sqrt(steps)
        walk, x = [0.0], 0.0
        for _ in range(steps):
            x += rng.gauss(0, sig) * (1.6 if rng.chance(0.02) else 1.0)
            walk.append(x)
        target = r_target - math.log(op / p)
        path = [op * math.exp(walk[i] - (walk[-1] - target) * i / steps) for i in range(steps + 1)]
        u_shape = [1.8 if i < steps * 0.08 else 1.5 if i > steps * 0.9 else 0.8 for i in range(steps + 1)]
        tot = 0
        for i in range(k_now + 1):
            at = open_utc + timedelta(minutes=i * step_min)
            size = int(avgv / steps * u_shape[i] * rng.lognorm(1, 0.6)) if avgv else 0
            tot += size
            intraday.append((at, path[i], size))
        seg = [q for _, q, _ in intraday]
        o.append(seg[0]); h.append(max(seg)); l.append(min(seg)); c.append(seg[-1]); v.append(tot)
    inst.update(o=o, h=h, l=l, c=c, v=v, intraday=intraday)


def _sim_ccy_series(rng, n, today_frac, ccys):
    """USD value of each currency per day (+ intraday last). HKD is pegged."""
    out = {'USD': [1.0] * n}
    vols = {'EUR': 0.075, 'GBP': 0.08, 'JPY': 0.1, 'CHF': 0.07, 'AUD': 0.1, 'CAD': 0.06, 'HKD': 0.004}
    for k in ccys:
        if k == 'USD':
            continue
        p = L.FX_START[k] * rng.uniform(0.9, 1.1)
        s = vols[k] / math.sqrt(252)
        ser = []
        for t in range(n):
            p *= math.exp(rng.gauss(0, s) + 0.004 * math.log(L.FX_START[k] / p))
            if k == 'HKD':
                p = min(max(p, 1 / 7.85), 1 / 7.75)
            ser.append(p)
        out[k] = ser
    return out


# ---------------------------------------------------------------------------
# the world
# ---------------------------------------------------------------------------
@lru_cache(maxsize=24)
def build_world(sample_index: int, seed: str = DEFAULT_SEED, edge_rate: float = 0.35):
    return _World(sample_index, seed, edge_rate).w


class _World:
    def __init__(self, idx, seed, edge_rate):
        self.rng = rng = R(f'{seed}:{idx}')
        q = set()
        if rng.chance(edge_rate):
            q = set(rng.sample(QUIRKS, rng.choice([1, 1, 2, 3])))
        if 'tiny_account' in q and 'whale' in q:
            q.discard('whale')
        self.q = q
        self._setup_holder()
        self._setup_time()
        self._setup_universe()
        self._simulate()
        self._today()
        self._mark()
        self._extras()
        self.w = self._export()

    # ------------------------------------------------------------------ holder
    def _setup_holder(self):
        rng, q = self.rng, self.q
        region = rng.wpick(L.REGION_WEIGHTS)
        country, ccy, home, phone, cities = rng.choice(L.REGION_HOME[region])
        firsts, lasts = L.NAMES[region]
        first, last = rng.choice(firsts), rng.choice(lasts)
        if 'unicode_name' in q:
            first, last = rng.choice(UNICODE_NAMES)
        if 'long_names' in q:
            first, last = rng.choice(LONG_NAMES)
        name = f'{first} {last}' if not (rng.chance(0.03)) else first
        persona = rng.wpick({'passive': 26, 'stock_picker': 26, 'active_trader': 14, 'options_trader': 14,
                             'global_investor': 12, 'futures_fx': 8})
        if 'expiring_options' in q:
            persona = 'options_trader'
        if 'many_currencies' in q:
            persona = 'global_investor'
        acct_type = rng.wpick({'Individual': 55, 'Joint': 12, 'IRA': 10 if country == 'United States' else 0,
                               'Roth IRA': 6 if country == 'United States' else 0, 'Trust': 4, 'Corporate': 5,
                               'Family Office': 2, 'SIPP-style pension': 3 if ccy == 'GBP' else 0})
        margin = rng.wpick({'Cash': 22, 'Margin': 63, 'Portfolio Margin': 15})
        if acct_type in ('IRA', 'Roth IRA', 'SIPP-style pension'):
            margin = rng.choice(['Cash', 'Margin'])
        if persona in ('futures_fx',) or 'margin_stress' in q:
            margin = 'Portfolio Margin' if 'margin_stress' in q else rng.choice(['Margin', 'Portfolio Margin'])
        if persona == 'passive' and rng.chance(0.5):
            margin = 'Cash'
        base = ccy if rng.chance(0.75) else 'USD'
        self.region, self.country, self.home, self.home_ccy, self.base = region, country, home, ccy, base
        self.persona, self.acct_type, self.margin = persona, acct_type, margin
        mail_user = ''.join(ch for ch in (first[0] + last).lower() if ch.isascii() and ch.isalnum()) or 'trader'
        if not mail_user.isascii() or len(mail_user) < 3:
            mail_user = f'trader{rng.randint(10, 99)}'
        self.holder = dict(name=name, first=first, last=last, initials=initials(name), city=rng.choice(cities),
                           country=country, email=f'{mail_user}{rng.choice(["", "", str(rng.randint(1, 99))])}@{rng.choice(L.EMAIL_DOMAINS)}',
                           phone=f'{phone} ••• ••{rng.randint(10, 99)}', username=(mail_user[:8] + str(rng.randint(100, 999))),
                           region=region)
        self.acct_id = f"U{rng.randint(1000000, 19999999)}"
        self.paper_id = f"DU{rng.randint(1000000, 9999999)}"
        self.pricing = rng.choice(['Tiered', 'Tiered', 'Fixed'])

    # -------------------------------------------------------------------- time
    def _setup_time(self):
        rng, q = self.rng, self.q
        day = date(2024, 2, 1) + timedelta(days=rng.randint(0, 1030))
        cat = rng.wpick({'rth': 52, 'pre': 9, 'post': 9, 'night': 12, 'weekend': 18})
        if cat == 'weekend':
            day += timedelta(days=(5 - day.weekday()) % 7 + rng.choice([0, 1]))
            et_min = rng.randint(7 * 60, 23 * 60)
        else:
            while day.weekday() >= 5 or (day.month, day.day) in {(1, 1), (7, 4), (12, 25), (6, 19)}:
                day += timedelta(days=1)
            et_min = {'rth': rng.randint(9 * 60 + 31, 15 * 60 + 59), 'pre': rng.randint(4 * 60, 9 * 60 + 29),
                      'post': rng.randint(16 * 60, 19 * 60 + 59), 'night': rng.randint(20 * 60, 23 * 60 + 50)}[cat]
        if 'busy_day' in q or 'big_move_day' in q or 'halted' in q or 'expiring_options' in q:
            while day.weekday() >= 5:
                day += timedelta(days=1)
            et_min = rng.randint(10 * 60, 15 * 60 + 50)
            if 'expiring_options' in q:
                day += timedelta(days=(4 - day.weekday()) % 7)
        et_local = datetime(day.year, day.month, day.day, et_min // 60, et_min % 60, rng.randint(0, 59))
        utc = et_local - timedelta(hours=utc_offset('us', -5, et_local))
        self.now = utc
        self.now_et = et(utc)
        lab, rule, off = TZ_LABEL[self.home]
        self.tz_label = lab
        self.tz_off = utc_offset(rule, off, utc)
        self.now_local = utc + timedelta(hours=self.tz_off)
        self.fmt = Fmt(rng, self.now_local, self.region, self.country)
        # account age (days) and simulation window
        age = rng.lognorm_int(420, 1.1, 2, 4000)
        if 'fresh_account' in q:
            age = rng.randint(0, 5)
        self.opened = (self.now_et - timedelta(days=age)).date()
        self.sim_start = max(self.opened, (self.now_et - timedelta(days=760)).date())
        warm = date(self.sim_start.year - 1, self.sim_start.month, 1)
        self.dates = trading_dates(warm, self.now_et.date())
        self.master = self.now_et.date()
        self.today_is_trading = bool(self.dates) and self.dates[-1] == self.master
        self.sim_i0 = next(i for i, d in enumerate(self.dates) if d >= self.sim_start) if self.dates[-1] >= self.sim_start else len(self.dates) - 1

    def loc(self, t_utc):
        return t_utc + timedelta(hours=self.tz_off)

    # ---------------------------------------------------------------- universe
    def _new_inst(self, **kw):
        rng = self.rng
        kw.setdefault('conid', rng.randint(10_000_000, 790_000_000))
        kw.setdefault('mult', 1)
        kw.setdefault('div_yield', 0.0)
        kw.setdefault('beta', 1.0)
        kw.setdefault('halted', False)
        kw.setdefault('avg_vol', 0 if kw['kind'] == 'CASH' else rng.lognorm(2e5, 1.0))
        kw['uid'] = f"{kw['kind']}:{kw['sym']}:{kw['exch']}"
        self.inst[kw['uid']] = kw
        return kw

    def _setup_universe(self):
        rng, q, per = self.rng, self.q, self.persona
        self.inst = {}
        n = len(self.dates)
        mf = _market_factor(rng, n, q)
        self.mf = mf
        used = set()
        # exchanges in play
        home_ex = L.HOME_EXCH[self.home]
        ex_w = {'NASDAQ': 30, 'NYSE': 28}
        for e in home_ex:
            ex_w[e] = ex_w.get(e, 0) + 25
        if per == 'global_investor' or 'many_currencies' in q:
            for e in ['LSE', 'XETRA', 'SBF', 'SWX', 'TSE', 'SEHK', 'ASX', 'TSX', 'AEB']:
                ex_w[e] = ex_w.get(e, 0) + (12 if 'many_currencies' in q else 7)
        n_stk = {'passive': 45, 'stock_picker': 70, 'active_trader': 95, 'options_trader': 65,
                 'global_investor': 85, 'futures_fx': 45}[per] + rng.randint(-10, 20)
        if 'many_positions' in q:
            n_stk = 240
        sector_names = list(L.SECTORS)
        names_used = set()
        for i in range(n_stk):
            ex = rng.wpick(ex_w)
            sec = rng.choice(sector_names)
            words, b_mu, v_mu, dy_mu, pe_mu = L.SECTORS[sec]
            hk = next((k for k, v in L.HOME_EXCH.items() if ex in v), 'US')
            for _ in range(20):
                root = rng.choice(L.ROOTS)
                nm = f"{root} {rng.choice(words)} {rng.choice(L.SUFFIX[hk])}".strip()
                if nm not in names_used:
                    break
            names_used.add(nm)
            if 'long_names' in q and rng.chance(0.2):
                nm = nm.replace(' ', ' International ', 1) + ' (Class A Ordinary Shares, Non-Voting)'
            sym = make_ticker(rng, nm, hk, used)
            used.add(sym)
            ccy = L.EXCHANGES[ex][0]
            med = {'US': 60, 'TSE': 2500, 'SEHK': 30, 'LSE': 9, 'XETRA': 55, 'SWX': 90, 'ASX': 14, 'TSX': 35}[hk]
            p0 = rng.lognorm(med, 1.0, med / 80, med * 25)
            vol = rng.lognorm(v_mu, 0.3, 0.12, 1.6)
            if ('penny_stocks' in q and rng.chance(0.15)) or (hk == 'US' and rng.chance(0.04)):
                p0, vol = rng.uniform(0.15, 4.5), rng.uniform(0.7, 1.8)
            usd = L.FX_START[ccy]
            mcap_usd = rng.lognorm(12e9, 1.6, 4e7, 3.2e12)
            shares = mcap_usd / usd / p0
            pe = rng.lognorm(pe_mu, 0.45, 4, 400) if pe_mu > 0 and rng.chance(0.88) else -1
            dy = rng.lognorm(dy_mu, 0.45, 0.002, 0.11) if dy_mu > 0 and rng.chance(0.72) else 0.0
            div_m = ({'US': rng.choice([(3, 6, 9, 12), (2, 5, 8, 11), (1, 4, 7, 10)]), 'TSE': (3, 9), 'LSE': (5, 10),
                      'SEHK': (5, 9), 'ASX': (2, 8)}.get(hk, (rng.randint(4, 6),)))
            self._new_inst(kind='STK', sym=sym, name=nm, exch=ex, ccy=ccy, sector=sec, p0=p0, vol=vol,
                           beta=max(-0.2, rng.gauss(b_mu, 0.25)), div_yield=dy, div_months=div_m,
                           div_dom=rng.randint(5, 24), shares=shares, avg_vol=shares * rng.lognorm(0.008, 0.6, 0.0005, 0.08),
                           pe0=pe, earn_off=rng.randint(0, 62), iv=vol * rng.uniform(0.9, 1.25),
                           lot=L.EXCHANGES[ex][5] if hk != 'SEHK' else rng.choice([100, 200, 500, 1000, 2000]),
                           country={'US': 'United States', 'LSE': 'United Kingdom', 'XETRA': 'Germany',
                                    'SWX': 'Switzerland', 'TSE': 'Japan', 'SEHK': 'Hong Kong', 'ASX': 'Australia',
                                    'TSX': 'Canada'}[hk] if ex not in ('SBF', 'AEB') else ('France' if ex == 'SBF' else 'Netherlands'))
        # ETFs
        themes = [L.ETF_THEMES[0]] + rng.sample(L.ETF_THEMES[1:], rng.randint(8, 13))
        for j, (theme, cls, beta, vol, dy) in enumerate(themes):
            iss = rng.choice(L.ETF_ISSUERS)
            nm = f'{iss} {theme} ETF'
            sym = make_ticker(rng, iss + ' ' + theme, 'US', used)
            used.add(sym)
            p0 = rng.lognorm(80, 0.8, 8, 600)
            self._new_inst(kind='ETF', sym=sym, name=nm, exch='ARCA', ccy='USD', sector=cls, p0=p0,
                           vol=max(0.005, vol * rng.uniform(0.9, 1.1)), beta=beta, div_yield=dy,
                           div_months=(tuple(range(1, 13)) if cls == 'Fixed income' else (3, 6, 9, 12)),
                           div_dom=rng.randint(3, 20), shares=rng.lognorm(2e8, 1.2), avg_vol=rng.lognorm(4e6, 1.2),
                           pe0=-1, earn_off=None, iv=max(0.05, vol * 1.1), lot=1, country='United States',
                           benchmark=(j == 0))
        # FX
        ccys = {'USD', self.base, self.home_ccy} | {x['ccy'] for x in self.inst.values()}
        if per in ('global_investor', 'futures_fx'):
            ccys |= set(rng.sample(['EUR', 'GBP', 'JPY', 'CHF', 'AUD', 'CAD'], 3))
        self.ccy_series = _sim_ccy_series(rng, n, 0, sorted(ccys | {'EUR', 'JPY', 'GBP'}))
        for pair in L.FX_PAIRS:
            a, b = pair.split('.')
            if a in self.ccy_series and b in self.ccy_series:
                self._new_inst(kind='CASH', sym=pair, name=f'{a}/{b}', exch='IDEALPRO', ccy=b, sector='FX', p0=1,
                               vol=0.08, beta=0, pe0=-1, earn_off=None, iv=0.08, lot=1, country='', pair=(a, b))
        # futures
        if per == 'futures_fx' or rng.chance(0.12):
            roots = rng.sample(L.FUTURES, rng.randint(3, 6) if per == 'futures_fx' else rng.randint(1, 2))
            for root, nm, ex, mult, px, vol, beta, mm in roots:
                months = 'HMUZ' if root in ('MEI', 'MTX', 'ZN', 'M6E') else 'FGHJKMNQUVXZ'
                exps = []
                d = self.master
                for k in range(18):
                    mm_ = (d.month - 1 + k) % 12 + 1
                    yy = d.year + (d.month - 1 + k) // 12
                    if L.FUT_MONTHS[mm_ - 1] in months:
                        exps.append(date(yy, mm_, 1) + timedelta(days=(4 - date(yy, mm_, 1).weekday()) % 7 + 14))
                exps = [e for e in exps if e > self.master + timedelta(days=3)][:2]
                base_p0 = px * rng.uniform(0.75, 1.15)
                for k, e in enumerate(exps):
                    sym = f"{root}{L.FUT_MONTHS[e.month - 1]}{str(e.year)[-1]}"
                    tick = {'MEI': 0.25, 'MTX': 0.25, 'CL': 0.01, 'MCL': 0.01, 'GC': 0.1, 'MGC': 0.1, 'ZN': 0.015625,
                            'NG': 0.001, 'M6E': 0.0001}[root]
                    self._new_inst(kind='FUT', sym=sym, root=root, name=f"{nm} {e.strftime('%b').upper()}'{e.strftime('%y')}",
                                   exch=ex, ccy='USD', sector='Futures', p0=base_p0 * (1 + 0.004 * k), vol=vol, beta=beta,
                                   mult=mult, tick=tick, maint=mm * (1.0 + 0.05 * k), expiry=e, pe0=-1, earn_off=None,
                                   iv=vol, lot=1, country='', fut_root_seed=f'{root}')
        # crypto
        if rng.chance(0.18) or per == 'active_trader' and rng.chance(0.3):
            for sym, nm, px, vol in rng.sample(L.CRYPTO, rng.randint(1, 3)):
                self._new_inst(kind='CRYPTO', sym=sym, name=nm, exch='PAXOS', ccy='USD', sector='Crypto',
                               p0=px * rng.uniform(0.5, 1.2), vol=vol, beta=1.5, pe0=-1, earn_off=None, iv=vol, lot=1,
                               country='')
        # bonds
        if per in ('passive', 'global_investor') and rng.chance(0.45):
            for _ in range(rng.randint(2, 5)):
                iss = rng.choice(L.BOND_ISSUERS)
                cpn = round(rng.choice([0.125, 0.25]) * rng.randint(4, 24), 3)
                mat = self.master + timedelta(days=rng.randint(200, 365 * 28))
                sym = f"{iss} {cpn:.3f} {mat.strftime('%m/%d/%y')}"
                self._new_inst(kind='BOND', sym=sym, name=('US Treasury Note' if iss == 'US-T' else f'{iss} Sr Notes'),
                               exch='BOND', ccy='USD', sector='Treasury' if iss == 'US-T' else 'Corporate',
                               p0=rng.uniform(88, 104), vol=0.035 + 0.002 * (mat.year - self.master.year), beta=-0.05,
                               mult=10, coupon=cpn, maturity=mat, pe0=-1, earn_off=None, iv=0.05, lot=1,
                               country='United States', cusip=f"{rng.randint(91, 99)}{rng.randint(1000, 9999)}{''.join(rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(2))}{rng.randint(0, 9)}")
        # sessions + bars
        self.sess = {}
        fut_front = {}
        for uid, ins in self.inst.items():
            ex = ins['exch']
            if self.today_is_trading:
                st, frac, lab = session_info(ex, self.now, self.master)
            else:
                st, frac, lab = 'closed', 0.0, 'Closed'
                if ins['kind'] == 'CRYPTO':
                    st, lab = 'open', 'Open'
            cur, off, rule, o, c, lot, bundle = L.EXCHANGES[ex]
            sess_min = (c - o) if c - o < 1400 else 1440
            day = self.master
            if sess_min >= 1440:
                open_utc = datetime(day.year, day.month, day.day) - timedelta(hours=utc_offset('us', -5, self.now))
            else:
                loc_mid = datetime(day.year, day.month, day.day)
                open_utc = loc_mid + timedelta(minutes=o) - timedelta(hours=utc_offset(rule, off, self.now))
            if ins['kind'] in ('ETF',) or ins['kind'] == 'STK' and ins['exch'] in ('NASDAQ', 'NYSE', 'ARCA'):
                pass
            self.sess[uid] = dict(status=st, frac=frac, label=lab, minutes=sess_min, open_utc=open_utc)
            sub = R(f'{rng.random()}')
            if ins['kind'] == 'CASH':
                a, b = ins['pair']
                ser_a, ser_b = self.ccy_series[a], self.ccy_series[b]
                closes = [ser_a[t] / ser_b[t] for t in range(n)]
                o_, h_, l_, c_, v_ = [], [], [], [], []
                prev = closes[0]
                for t in range(n):
                    cl = closes[t]
                    hi = max(prev, cl) * math.exp(abs(sub.gauss(0, 0.002)))
                    lo = min(prev, cl) * math.exp(-abs(sub.gauss(0, 0.002)))
                    o_.append(prev); h_.append(hi); l_.append(lo); c_.append(cl); v_.append(0)
                    prev = cl
                intraday = []
                if frac > 0 and self.today_is_trading:
                    k = max(2, int(288 * frac))
                    p = o_[-1]
                    pts = []
                    for i in range(k + 1):
                        pts.append(p + (c_[-1] - o_[-1]) * i / k + sub.gauss(0, 0.0006) * p)
                    pts[-1] = c_[-1]
                    intraday = [(open_utc + timedelta(minutes=5 * i), pts[i], 0) for i in range(k + 1)]
                    h_[-1] = max(h_[-1], max(pts)); l_[-1] = min(l_[-1], min(pts))
                ins.update(o=o_, h=h_, l=l_, c=c_, v=v_, intraday=intraday)
                if not intraday and self.today_is_trading and frac == 0:
                    for arr in ('o', 'h', 'l', 'c', 'v'):
                        ins[arr] = ins[arr][:-1]
                continue
            n_bars = n if (not self.today_is_trading or frac > 0) else n - 1
            front = fut_front.get(ins.get('root')) if ins['kind'] == 'FUT' else None
            if front is not None:
                k_ = ins['p0'] / front['p0']
                ins.update(o=[x * k_ for x in front['o']], h=[x * k_ for x in front['h']], l=[x * k_ for x in front['l']],
                           c=[x * k_ for x in front['c']], v=[int(x * 0.12) for x in front['v']],
                           intraday=[(a, p * k_, int(s_ * 0.12)) for a, p, s_ in front['intraday']])
                continue
            _gen_bars(sub, ins, mf, n_bars, frac if self.today_is_trading else 0.0, sess_min, open_utc)
            if ins['kind'] == 'FUT':
                fut_front[ins['root']] = ins
        # halted symbol
        self.halted_uid = None
        if 'halted' in self.q:
            cands = [u for u, i in self.inst.items() if i['kind'] == 'STK' and self.sess[u]['frac'] > 0.2
                     and self.sess[u]['status'] == 'open' and len(i['intraday']) > 10]
            if cands:
                u = rng.choice(cands)
                ins = self.inst[u]
                cut = rng.randint(len(ins['intraday']) // 3, len(ins['intraday']) - 2)
                ins['intraday'] = ins['intraday'][:cut]
                seg = [p for _, p, _ in ins['intraday']]
                ins['h'][-1], ins['l'][-1], ins['c'][-1] = max(seg), min(seg), seg[-1]
                ins['v'][-1] = sum(s for _, _, s in ins['intraday'])
                ins['halted'] = True
                ins['halt_at'] = ins['intraday'][-1][0]
                self.halted_uid = u
        # round to ticks
        for ins in self.inst.values():
            for arr in ('o', 'h', 'l', 'c'):
                ins[arr] = [round_tick(x, tick_for(ins, x)) for x in ins[arr]]
            ins['intraday'] = [(a, round_tick(p, tick_for(ins, p)), s) for a, p, s in ins['intraday']]
            if ins['c']:
                ins['h'][-1] = max(ins['h'][-1], ins['c'][-1], ins['o'][-1])
                ins['l'][-1] = min(ins['l'][-1], ins['c'][-1], ins['o'][-1])
        # market data subscriptions (drives "delayed" quotes)
        bundles = {L.EXCHANGES[i['exch']][6] for i in self.inst.values() if L.EXCHANGES[i['exch']][6]}
        subs = set()
        if 'delayed_data' not in self.q and not ('tiny_account' in self.q):
            for b in bundles:
                if b.startswith('US Equities') or rng.chance(0.55):
                    subs.add(b)
        self.subs = subs

    # helpers --------------------------------------------------------------
    def nb(self, ins):
        return len(ins['c'])

    def fx(self, ccy, t=None):
        """USD value of 1 unit of ccy at day index t (None = now)."""
        ser = self.ccy_series.get(ccy)
        if ser is None:
            return L.FX_START.get(ccy, 1.0)
        if t is None:
            return ser[-1] if self.today_is_trading else ser[-1]
        return ser[min(t, len(ser) - 1)]

    def to_base(self, amt, ccy, t=None):
        return amt * self.fx(ccy, t) / self.fx(self.base, t)

    def close_at(self, ins, t):
        if ins['kind'] == 'OPT':
            return self.opt_px(ins, t)
        return ins['c'][min(t, self.nb(ins) - 1)]

    def opt_px(self, ins, t=None, S=None):
        und = self.inst[ins['und']]
        if t is None:
            d = self.now_et
            S = S if S is not None else self.last_px(und)
        else:
            d0 = self.dates[min(t, len(self.dates) - 1)]
            d = datetime(d0.year, d0.month, d0.day, 16, 0)
            S = S if S is not None else self.close_at(und, t)
        exp_dt = datetime(ins['expiry'].year, ins['expiry'].month, ins['expiry'].day, 16, 0)
        T = max(0.0, (exp_dt - d).total_seconds() / (365 * 86400))
        iv = iv_at(und, ins['strike'], S, max(T, 1 / 365))
        p = bs(S, ins['strike'], T, risk_free(d.date()), und['div_yield'], iv, ins['right'])[0]
        return round(p, 2)

    def last_px(self, ins):
        if ins['kind'] == 'OPT':
            return self.opt_px(ins)
        if ins.get('_delayed_px') is not None:
            return ins['_delayed_px']
        return ins['c'][-1]

    def prev_close(self, ins):
        if ins['kind'] == 'OPT':
            und = self.inst[ins['und']]
            n = self.nb(und)
            t = n - 2 if self._has_today(und) else n - 1
            return self.opt_px(ins, t)
        n = self.nb(ins)
        return ins['c'][n - 2] if self._has_today(ins) and n >= 2 else ins['c'][n - 1]

    def _has_today(self, ins):
        if ins['kind'] == 'OPT':
            return self._has_today(self.inst[ins['und']])
        return self.today_is_trading and self.nb(ins) == len(self.dates)

    def opt_inst(self, und, expiry, K, right):
        sym = opt_symbol(und['sym'], expiry, K, right)
        uid = f'OPT:{sym}'
        if uid not in self.inst:
            self.inst[uid] = dict(uid=uid, kind='OPT', sym=sym, occ=occ_symbol(und['sym'], expiry, K, right),
                                  name=f"{und['sym']} {expiry.strftime('%b %d')} '{expiry.strftime('%y')} {K:g} {'Call' if right == 'C' else 'Put'}",
                                  exch='SMART', ccy=und['ccy'], und=und['uid'], expiry=expiry, strike=K, right=right,
                                  mult=100, conid=self.rng.randint(500_000_000, 790_000_000), sector=und['sector'],
                                  div_yield=0, beta=und['beta'], halted=False, lot=1, country=und.get('country', ''))
            self.sess[uid] = self.sess[und['uid']]
        return self.inst[uid]

    # -------------------------------------------------------------- commissions
    def commission(self, ins, qty, px, side):
        q, val = abs(qty), abs(qty) * px * ins['mult']
        k, ccy = ins['kind'], ins['ccy']
        if k in ('STK', 'ETF') and ccy == 'USD':
            if self.pricing == 'Fixed':
                c = min(max(1.0, 0.005 * q), 0.01 * val)
            else:
                c = min(max(0.35, 0.0035 * q), 0.01 * val) + 0.0003 * q + 0.00013 * val * 0.01
            if side == 'SELL':
                c += 0.0000278 * val + min(8.3, 0.000166 * q)
            return round(c, 2)
        if k in ('STK', 'ETF'):
            return round(max(MIN_COMM.get(ccy, 1.0), 0.0005 * val if ccy != 'JPY' else 0.0008 * val), 2 if ccy != 'JPY' else 0)
        if k == 'OPT':
            return round(max(1.0, 0.65 * q) + 0.02 * q, 2)
        if k == 'FUT':
            return round((0.62 if ins['root'].startswith('M') else 2.25) * q, 2)
        if k == 'CASH':
            return round(max(2.0, 0.00002 * val * self.fx(ccy) / self.fx('USD')), 2)
        if k == 'CRYPTO':
            return round(max(1.75, 0.0018 * val), 2)
        if k == 'BOND':
            return round(max(5.0, 0.0002 * q * 1000), 2)
        return 1.0

    # ---------------------------------------------------------------- execution
    def _exec(self, t, at_utc, ins, side, qty, px, code_extra='', venue=None, order_id=None, comm=None, transfer=False):
        rng = self.rng
        sgn = 1 if side == 'BUY' else -1
        qd = sgn * qty
        mult = ins['mult']
        if ins['kind'] == 'BOND':
            mult = 10
        ccy = ins['ccy']
        if ins['kind'] == 'CASH':
            a, b = ins['pair']
            c = self.commission(ins, qty, px, side) if comm is None else comm
            self.cash[a] = self.cash.get(a, 0) + qd
            self.cash[b] = self.cash.get(b, 0) - qd * px
            self.cash['USD'] = self.cash.get('USD', 0) - c
            tr = dict(uid=f'T{len(self.trades) + 1:05d}', at=at_utc, t=t, inst=ins['uid'], side=side, qty=qty, px=px,
                      proceeds=-qd * px, comm=c, comm_ccy='USD', realized=0.0, code='', venue=venue or 'IDEALPRO',
                      order_id=order_id, exec_id=self._exec_id())
            self.trades.append(tr)
            return tr
        c = 0.0 if transfer else (self.commission(ins, qty, px, side) if comm is None else comm)
        p = self.pos.get(ins['uid'])
        if p is None:
            p = self.pos[ins['uid']] = dict(qty=0.0, cost=0.0, opened=at_utc)
        realized = 0.0
        remaining = qd
        codes = []
        if p['qty'] != 0 and (p['qty'] > 0) != (qd > 0):
            close_q = min(abs(qd), abs(p['qty']))
            s = 1 if p['qty'] > 0 else -1
            avg = p['cost'] / p['qty']
            share_c = c * close_q / abs(qd)
            realized = s * close_q * (px * mult - avg) - share_c
            p['cost'] -= s * close_q * avg
            p['qty'] -= s * close_q
            remaining = qd + s * close_q
            codes.append('C')
            if abs(p['qty']) < 1e-9:
                p['qty'], p['cost'] = 0.0, 0.0
        if abs(remaining) > 1e-12:
            share_o = c * abs(remaining) / abs(qd)
            if p['qty'] == 0:
                p['opened'] = at_utc
            p['qty'] += remaining
            p['cost'] += remaining * px * mult + share_o
            codes.append('O')
        if ins['kind'] == 'FUT':
            # opening commission sits in cost (so in unrealized P&L); closing share is in realized
            self.cash[ccy] = self.cash.get(ccy, 0) + realized
        elif not transfer:
            self.cash[ccy] = self.cash.get(ccy, 0) - qd * px * mult - c
        if abs(p['qty']) < 1e-12:
            del self.pos[ins['uid']]
        tr = dict(uid=f'T{len(self.trades) + 1:05d}', at=at_utc, t=t, inst=ins['uid'], side=side, qty=qty, px=px,
                  proceeds=-qd * px * mult, comm=c, comm_ccy=ccy, realized=round(realized, 2),
                  code=';'.join(codes) + (';' + code_extra if code_extra else ''), venue=venue or self._venue(ins),
                  order_id=order_id, exec_id=self._exec_id(), transfer=transfer)
        self.trades.append(tr)
        self.realized_total[ins['uid']] = self.realized_total.get(ins['uid'], 0) + realized
        return tr

    def _exec_id(self):
        r = self.rng
        return f"{r.randint(0, 0xffffffff):08x}.{r.randint(0, 0xffff):04x}.01.01"

    def _venue(self, ins):
        r, k, ex = self.rng, ins['kind'], ins['exch']
        if k in ('STK', 'ETF') and ins['ccy'] == 'USD':
            return r.choice(L.US_VENUES)
        if k == 'OPT':
            return r.choice(L.OPT_VENUES)
        if k in ('STK', 'ETF'):
            return r.choice(L.EXCH_VENUES.get(ex, [ex]))
        return ex

    def _ledger(self, at, kind, ccy, amt, desc, ref=None):
        self.cash[ccy] = self.cash.get(ccy, 0) + amt
        self.ledger.append(dict(at=at, kind=kind, ccy=ccy, amt=round(amt, 2), desc=desc, ref=ref))

    # --------------------------------------------------------------- valuation
    def nlv_at(self, t=None):
        tot = 0.0
        for k, v in self.cash.items():
            tot += self.to_base(v, k, t)
        for uid, p in self.pos.items():
            ins = self.inst[uid]
            px = self.close_at(ins, t) if t is not None else self.last_px(ins)
            mult = 10 if ins['kind'] == 'BOND' else ins['mult']
            if ins['kind'] == 'FUT':
                tot += self.to_base(p['qty'] * px * mult - p['cost'], ins['ccy'], t)
            else:
                tot += self.to_base(p['qty'] * px * mult, ins['ccy'], t)
        for a in self.pending_div:
            tot += self.to_base(a['net'], a['ccy'], t)
        return tot

    def gpv_at(self, t=None):
        g = 0.0
        for uid, p in self.pos.items():
            ins = self.inst[uid]
            if ins['kind'] == 'FUT':
                continue
            px = self.close_at(ins, t) if t is not None else self.last_px(ins)
            mult = 10 if ins['kind'] == 'BOND' else ins['mult']
            g += abs(self.to_base(p['qty'] * px * mult, ins['ccy'], t))
        return g

    # -------------------------------------------------------------- simulation
    def _rand_time(self, ins, t, first=False):
        d = self.dates[t]
        cur, off, rule, o, c, *_ = L.EXCHANGES[ins['exch']]
        if c - o >= 1400:
            o, c = 9 * 60 + 30, 16 * 60
            off, rule = -5, 'us'
        m = o if first else self.rng.randint(o + 1, c - 1)
        loc = datetime(d.year, d.month, d.day, m // 60, m % 60, self.rng.randint(0, 59))
        return loc - timedelta(hours=utc_offset(rule, off, loc))

    def _fill_px(self, ins, t, side):
        if ins['kind'] == 'OPT':
            mid = self.opt_px(ins, t)
            spr = max(0.01, round(mid * 0.03, 2))
            return max(0.01, round(mid + (spr / 2 if side == 'BUY' else -spr / 2), 2))
        lo, hi = ins['l'][t], ins['h'][t]
        u = self.rng.betavariate(2, 2)
        return round_tick(lo + (hi - lo) * u, tick_for(ins, lo))

    def _size(self, ins, t, weight, nlv):
        px = self.close_at(ins, t)
        mult = 10 if ins['kind'] == 'BOND' else ins['mult']
        unit = self.to_base(px * mult, ins['ccy'], t)
        if unit <= 0:
            return 0
        q = weight * nlv / unit
        lot = ins.get('lot', 1) or 1
        if ins['kind'] == 'CRYPTO':
            return round(q, 4) if q > 0.0001 else 0
        if ins['kind'] in ('STK', 'ETF') and ins['ccy'] == 'USD' and q < 1 and self.rng.chance(0.6):
            return round(q, 4) if q >= 0.01 else 0
        q = int(q // lot) * lot
        return q

    def _can_afford(self, ins, t, qty, px):
        mult = 10 if ins['kind'] == 'BOND' else ins['mult']
        cost = self.to_base(qty * px * mult, ins['ccy'], t)
        nlv = self.nlv_at(t)
        if nlv <= 0:
            return False
        if self.margin == 'Cash' or ins['kind'] in ('CRYPTO', 'OPT'):
            return self.cash.get(ins['ccy'], 0) >= qty * px * mult * 1.01 + 5 or (
                ins['ccy'] != self.base and self.margin == 'Cash' and self._convert_for(ins, t, qty * px * mult * 1.02))
        cap = self.lev_cap
        return self.gpv_at(t) + cost <= cap * nlv

    def _convert_for(self, ins, t, need):
        """Cash accounts must convert currency before buying a foreign stock."""
        ccy = ins['ccy']
        have = self.cash.get(ccy, 0)
        short = need - have
        base_cash = self.cash.get(self.base, 0)
        if short <= 0:
            return True
        cost_base = self.to_base(short, ccy, t) * 1.01
        if base_cash < cost_base + 10:
            return False
        pair = next((i for i in self.inst.values() if i['kind'] == 'CASH' and set(i['pair']) == {ccy, self.base}), None)
        if pair is None:
            return False
        a, b = pair['pair']
        px = pair['c'][t]
        amount = round(short * 1.01, -2) + 100
        at = self._rand_time(ins, t, first=True)
        if a == ccy:
            self._exec(t, at, pair, 'BUY', amount, px)
        else:
            self._exec(t, at, pair, 'SELL', round(amount / px, -2) + 100, px)
        return self.cash.get(ccy, 0) >= need

    def _simulate(self):
        rng, q, per = self.rng, self.q, self.persona
        self.cash, self.pos, self.trades, self.ledger = {self.base: 0.0}, {}, [], []
        self.realized_total, self.pending_div = {}, []
        self.nlv_hist, self.flow_hist = [], []
        self.lev_cap = {'Cash': 1.0, 'Margin': PERSONAS[per]['lev'], 'Portfolio Margin': PERSONAS[per]['lev'] * 1.4}[self.margin]
        if 'margin_stress' in q:
            self.lev_cap = 3.2
        dep = rng.lognorm(45000, 1.25, 2000, 4e7)
        if 'tiny_account' in q:
            dep = rng.uniform(150, 1500)
        if 'whale' in q:
            dep = rng.uniform(4e6, 6e7)
        dep = round(dep, -2 if dep > 5000 else 0)
        self.initial_dep = dep
        stocks = [i for i in self.inst.values() if i['kind'] == 'STK' and len(i['c']) > 0]
        etfs = [i for i in self.inst.values() if i['kind'] == 'ETF']
        us_optionable = [i for i in stocks + etfs if i['ccy'] == 'USD' and i['c'][-1] > 5]
        futs = [i for i in self.inst.values() if i['kind'] == 'FUT']
        cryptos = [i for i in self.inst.values() if i['kind'] == 'CRYPTO']
        bonds = [i for i in self.inst.values() if i['kind'] == 'BOND']
        home_stocks = [s for s in stocks if s['ccy'] == self.base] or stocks
        self.focus_pool = home_stocks
        # stock favourites: Zipf preference so a few names get traded repeatedly
        rng.shuffle(stocks)
        lam = PERSONAS[per]['lam'] * (2.5 if 'many_positions' in q else 1.0)
        last_t = len(self.dates) - (2 if self.today_is_trading else 1)
        month_seen = None
        month_comm = 0.0
        sub_fee = round(sum({'US Equities L1': 4.5, 'UK Equities L1': 3.0, 'Europe Equities L1': 6.0,
                             'Swiss Equities L1': 5.0, 'Japan Equities L1': 4.0, 'Hong Kong Equities L1': 3.0,
                             'Australia Equities L1': 3.5, 'Canada Equities L1': 2.5, 'US Futures L1': 6.0,
                             'US Bonds': 0.0}.get(b, 3) for b in self.subs), 2)
        int_accr = {}
        tr_ptr = 0
        if self.sim_i0 > last_t:
            self.sim_i0 = max(0, last_t)
            self.opened = min(self.opened, self.dates[self.sim_i0])
        for t in range(self.sim_i0, last_t + 1):
            d = self.dates[t]
            at_open = datetime(d.year, d.month, d.day, 14, 0)
            flow = 0.0
            if t == self.sim_i0:
                self._ledger(at_open, 'Deposit', self.base, dep, 'Initial deposit', ref=rng.choice(['ACH', 'Wire']))
                flow += dep
                if self.opened < self.sim_start:  # older account: positions carried in
                    for ins in rng.sample(home_stocks + etfs, min(len(home_stocks + etfs), rng.randint(2, 8))):
                        qty = self._size(ins, t, rng.uniform(0.04, 0.15), dep * 1.2)
                        if qty and self.margin != 'Cash' or (qty and ins['ccy'] == self.base):
                            cb = round_tick(ins['c'][t] * rng.uniform(0.55, 1.05), tick_for(ins, ins['c'][t]))
                            self._exec(t, at_open, ins, 'BUY', qty, cb, code_extra='TR', transfer=True,
                                       venue='TRANSFER')
                            flow += self.to_base(qty * ins['c'][t] * ins['mult'], ins['ccy'], t)
            # month start: interest + fees posted for previous month
            if month_seen != (d.year, d.month):
                if month_seen is not None:
                    for k, v in list(int_accr.items()):
                        if abs(v) >= 0.01:
                            self._ledger(at_open, 'Interest', k, v, f"{'Debit' if v < 0 else 'Credit'} interest for {date(*month_seen, 1).strftime('%b %Y')}")
                    int_accr = {}
                    fee_b = round(sub_fee * self.fx('USD', t) / self.fx(self.base, t), 2)
                    if sub_fee and month_comm < 30 and self.cash.get(self.base, 0) > fee_b:
                        self._ledger(at_open, 'Fee', self.base, -fee_b, f"Market data fees for {date(*month_seen, 1).strftime('%b %Y')}")
                    if per == 'passive' and t > self.sim_i0 and rng.chance(0.6):
                        amt = round(dep * rng.uniform(0.02, 0.08), -1 if dep > 2000 else 0)
                        self._ledger(at_open, 'Deposit', self.base, amt, 'Recurring deposit', ref='ACH')
                        flow += amt
                month_seen, month_comm = (d.year, d.month), 0.0
            # interest accrual (daily)
            nlv_base = None
            for k, v in self.cash.items():
                rf = risk_free(d) * CCY_RATE_FACTOR.get(k, 0.8)
                if v < 0 and self.margin != 'Cash':
                    int_accr[k] = int_accr.get(k, 0) + v * (rf + 0.015) / 360
                elif v > 0:
                    if nlv_base is None:
                        nlv_base = self.nlv_at(t)
                    if nlv_base > 100000:
                        excess = max(0.0, v - 10000 / self.fx(k, t) * self.fx('USD', t))
                        int_accr[k] = int_accr.get(k, 0) + excess * max(0, rf - 0.005) / 360
            # random deposits / withdrawals
            if t > self.sim_i0 and rng.chance(0.006):
                amt = round(dep * rng.uniform(0.05, 0.5), -2 if dep > 5000 else 0)
                self._ledger(at_open, 'Deposit', self.base, amt, 'Deposit', ref=rng.choice(['ACH', 'Wire', 'ACH']))
                flow += amt
            if t > self.sim_i0 + 20 and rng.chance(0.003) and self.cash.get(self.base, 0) > 500:
                amt = round(self.cash[self.base] * rng.uniform(0.05, 0.3), -1)
                if amt > 0:
                    self._ledger(at_open, 'Withdrawal', self.base, -amt, 'Withdrawal', ref=rng.choice(['ACH', 'Wire']))
                    flow -= amt
            # dividends (ex-date) and payments
            for uid, p in list(self.pos.items()):
                ins = self.inst[uid]
                if ins['kind'] not in ('STK', 'ETF') or not ins['div_yield'] or d.month not in ins['div_months']:
                    continue
                prev = self.dates[t - 1] if t else d
                exd = date(d.year, d.month, min(ins['div_dom'], 28))
                if prev < exd <= d:
                    dps = round(ins['c'][t] * ins['div_yield'] / len(ins['div_months']), 4 if ins['c'][t] < 5 else 2)
                    if dps <= 0:
                        continue
                    gross = p['qty'] * dps
                    wht = 0.0
                    if p['qty'] > 0 and ins.get('country') != self.country and ins.get('country'):
                        wht = gross * WHT.get(ins['country'], 0.15)
                    pay = d + timedelta(days=rng.randint(7, 25))
                    self.pending_div.append(dict(uid=uid, ex=d, pay=pay, dps=dps, qty=p['qty'], gross=round(gross, 2),
                                                 wht=round(wht, 2), net=round(gross - wht, 2), ccy=ins['ccy']))
            for a in list(self.pending_div):
                if a['pay'] <= d:
                    ins = self.inst[a['uid']]
                    at = datetime(d.year, d.month, d.day, 12, 0)
                    lab = 'Payment in lieu of dividend' if a['qty'] < 0 else 'Cash dividend'
                    self._ledger(at, 'Dividend', a['ccy'], a['gross'], f"{ins['sym']} {lab} {a['dps']} per share", ref=a['uid'])
                    if a['wht']:
                        self._ledger(at, 'Withholding tax', a['ccy'], -a['wht'], f"{ins['sym']} cash dividend - {ins.get('country', '')} tax", ref=a['uid'])
                    self.pending_div.remove(a)
            # option / futures expiry
            for uid, p in list(self.pos.items()):
                ins = self.inst[uid]
                if ins['kind'] == 'OPT' and ins['expiry'] <= d:
                    und = self.inst[ins['und']]
                    S = self.close_at(und, t)
                    intr = max(0.0, S - ins['strike']) if ins['right'] == 'C' else max(0.0, ins['strike'] - S)
                    side = 'SELL' if p['qty'] > 0 else 'BUY'
                    at = datetime(d.year, d.month, d.day, 21, 30)
                    n_sh = abs(p['qty']) * 100
                    held_und = self.pos.get(und['uid'], {}).get('qty', 0)
                    if intr > 0 and p['qty'] < 0 and ((ins['right'] == 'C' and held_und >= n_sh) or
                                                      (ins['right'] == 'P' and self.margin != 'Cash')):
                        self._exec(t, at, ins, 'BUY', abs(p['qty']), 0.0, code_extra='A', comm=0.0, venue='ASSIGNMENT')
                        self._exec(t, at, und, 'SELL' if ins['right'] == 'C' else 'BUY', n_sh, ins['strike'],
                                   code_extra='A', comm=0.0, venue='ASSIGNMENT')
                        continue
                    self._exec(t, at, ins, side, abs(p['qty']), round(intr, 2),
                               code_extra=('Ep' if intr == 0 else ('Ex' if p['qty'] > 0 else 'A')), comm=0.0,
                               venue='EXPIRY' if intr == 0 else 'EXERCISE')
            # trades
            n_tr = 0
            x = rng.random()
            acc = math.exp(-lam)
            cum = acc
            while x > cum and n_tr < 12:
                n_tr += 1
                acc *= lam / n_tr
                cum += acc
            for _ in range(n_tr):
                nlv = self.nlv_at(t)
                if nlv < 50:
                    break
                acts = {'buy_new': 4, 'add': 2, 'trim': 1.5 if self.pos else 0, 'close': 1.5 if self.pos else 0}
                if per == 'passive':
                    acts.update(buy_new=2, add=3, trim=0.3 if self.pos else 0, close=0.2 if self.pos else 0,
                                bond=1 if bonds else 0)
                if per == 'active_trader':
                    acts.update(short=1 if self.margin != 'Cash' else 0, crypto=0.5 if cryptos else 0)
                if per == 'options_trader' and t > last_t - 260:
                    acts.update(opt=6, opt_close=2)
                if per in ('global_investor',):
                    acts.update(fx=0.6)
                if per == 'futures_fx':
                    acts.update(fut=5 if futs and t > last_t - 60 else 0, fx=3, buy_new=1)
                if 'many_currencies' in q:
                    acts.update(fx=3)
                act = rng.wpick(acts)
                at = None
                try:
                    if act in ('buy_new', 'add', 'short'):
                        if act == 'add' and self.pos:
                            cands = [self.inst[u] for u, p in self.pos.items() if self.inst[u]['kind'] in ('STK', 'ETF') and p['qty'] > 0]
                            if not cands:
                                continue
                            ins = rng.choice(cands)
                        else:
                            pool = etfs if (per == 'passive' and rng.chance(0.75)) else stocks
                            if not pool:
                                continue
                            ins = pool[rng.zipf_index(len(pool), 0.8)]
                            if ins['uid'] in self.pos and act == 'short':
                                continue
                        if self.nb(ins) <= t:
                            continue
                        w = rng.lognorm({'passive': 0.15, 'stock_picker': 0.06, 'active_trader': 0.08,
                                         'options_trader': 0.05, 'global_investor': 0.06, 'futures_fx': 0.05}[per], 0.5, 0.005, 0.6)
                        qty = self._size(ins, t, w, nlv)
                        if not qty:
                            continue
                        side = 'SELL' if act == 'short' else 'BUY'
                        px = self._fill_px(ins, t, side)
                        if side == 'BUY' and not self._can_afford(ins, t, qty, px):
                            continue
                        self._exec(t, self._rand_time(ins, t), ins, side, qty, px)
                    elif act in ('trim', 'close'):
                        cands = [u for u in self.pos if self.inst[u]['kind'] in ('STK', 'ETF', 'CRYPTO', 'BOND')]
                        if not cands:
                            continue
                        ins = self.inst[rng.choice(cands)]
                        p = self.pos[ins['uid']]
                        if self.nb(ins) <= t:
                            continue
                        qty = abs(p['qty'])
                        if act == 'trim':
                            lot = ins.get('lot', 1) or 1
                            qty = (int(qty * rng.uniform(0.2, 0.6) // lot) * lot) if qty >= 2 * lot else qty
                            if qty <= 0:
                                continue
                        side = 'SELL' if p['qty'] > 0 else 'BUY'
                        self._exec(t, self._rand_time(ins, t), ins, side, qty, self._fill_px(ins, t, side))
                    elif act == 'bond' and bonds:
                        ins = rng.choice(bonds)
                        qty = max(1, int(nlv * rng.uniform(0.03, 0.12) / 1000))
                        px = self._fill_px(ins, t, 'BUY')
                        if self._can_afford(ins, t, qty, px):
                            self._exec(t, self._rand_time(ins, t), ins, 'BUY', qty, px)
                    elif act == 'crypto' and cryptos:
                        ins = rng.choice(cryptos)
                        p = self.pos.get(ins['uid'])
                        if p and rng.chance(0.4):
                            self._exec(t, self._rand_time(ins, t), ins, 'SELL', p['qty'], self._fill_px(ins, t, 'SELL'))
                        else:
                            qty = self._size(ins, t, rng.uniform(0.01, 0.06), nlv)
                            px = self._fill_px(ins, t, 'BUY')
                            if qty and self._can_afford(ins, t, qty, px):
                                self._exec(t, self._rand_time(ins, t), ins, 'BUY', qty, px)
                    elif act == 'fx':
                        others = [k for k in self.ccy_series if k != self.base]
                        if not others:
                            continue
                        k = rng.choice(others)
                        pair = next((i for i in self.inst.values() if i['kind'] == 'CASH' and set(i['pair']) == {k, self.base}), None)
                        if not pair:
                            continue
                        a, b = pair['pair']
                        amt_base = nlv * rng.uniform(0.04, 0.25)
                        amt_a = round(amt_base / self.to_base(1, a, t), -3) or 1000
                        side = rng.choice(['BUY', 'SELL'])
                        held_k = self.cash.get(k, 0)
                        if held_k > 1000 and rng.chance(0.5):  # convert back
                            side = 'SELL' if a == k else 'BUY'
                            amt_a = math.floor(min(amt_a, held_k if a == k else held_k / pair['c'][t]) / 100) * 100
                        else:
                            side = 'BUY' if a == k else 'SELL'
                        if self.margin == 'Cash':
                            need_base = self.to_base(amt_a, a, t)
                            if side == ('BUY' if a == k else 'SELL') and self.cash.get(self.base, 0) < need_base * 1.02:
                                continue
                        if amt_a <= 0:
                            continue
                        self._exec(t, self._rand_time(pair, t), pair, side, amt_a, self._fill_px(pair, t, side))
                    elif act == 'fut' and futs:
                        ins = rng.choice([f for f in futs if self.nb(f) > t])
                        p = self.pos.get(ins['uid'])
                        if p and rng.chance(0.45):
                            side = 'SELL' if p['qty'] > 0 else 'BUY'
                            self._exec(t, self._rand_time(ins, t), ins, side, abs(p['qty']), self._fill_px(ins, t, side))
                        else:
                            n_c = max(1, int(nlv * rng.uniform(0.05, 0.4) / ins['maint'] / 3))
                            n_c = min(n_c, 40)
                            if ins['maint'] * n_c > 0.45 * nlv:
                                continue
                            side = rng.choice(['BUY', 'BUY', 'SELL'])
                            if self.gpv_at(t) / max(nlv, 1) > self.lev_cap:
                                continue
                            self._exec(t, self._rand_time(ins, t), ins, side, n_c, self._fill_px(ins, t, side))
                    elif act == 'opt' and us_optionable:
                        und = rng.choice(us_optionable[:30])
                        if self.nb(und) <= t:
                            continue
                        S = und['c'][t]
                        exps = [e for e in expiries_after(d + timedelta(days=7), 6, 3) if (e - d).days <= 70]
                        if not exps:
                            continue
                        exp = rng.choice(exps)
                        step = strike_step(S)
                        strat = rng.wpick({'long_call': 3, 'long_put': 2, 'short_put': 2 if self.margin != 'Cash' else 0,
                                           'covered_call': 3 if self.pos.get(und['uid'], {}).get('qty', 0) >= 100 else 0})
                        off = rng.randint(0, 4) * step
                        if strat == 'long_call':
                            K, right, side = math.ceil(S / step) * step + off, 'C', 'BUY'
                        elif strat == 'long_put':
                            K, right, side = math.floor(S / step) * step - off, 'P', 'BUY'
                        elif strat == 'short_put':
                            K, right, side = math.floor(S / step) * step - off - step, 'P', 'SELL'
                        else:
                            K, right, side = math.ceil(S / step) * step + off + step, 'C', 'SELL'
                        if K <= 0:
                            continue
                        oi = self.opt_inst(und, exp, round(K, 2), right)
                        if oi['uid'] in self.pos:
                            continue
                        px = self._fill_px(oi, t, side)
                        if px < 0.05:
                            continue
                        n_c = max(1, int(nlv * rng.uniform(0.005, 0.03) / (px * 100)))
                        if strat == 'covered_call':
                            n_c = int(self.pos[und['uid']]['qty'] // 100)
                        if strat == 'short_put':
                            n_c = max(1, min(n_c, int(nlv * 0.25 / (K * 100))))
                            if K * 100 * n_c > nlv * 0.6:
                                continue
                        if side == 'BUY' and (px * 100 * n_c > 0.25 * nlv or (self.margin == 'Cash' and self.cash.get('USD', 0) < px * 100 * n_c + 5)):
                            continue
                        if n_c < 1:
                            continue
                        self._exec(t, self._rand_time(und, t), oi, side, n_c, px)
                    elif act == 'opt_close':
                        cands = [u for u in self.pos if self.inst[u]['kind'] == 'OPT' and self.inst[u]['expiry'] > d]
                        if not cands:
                            continue
                        oi = self.inst[rng.choice(cands)]
                        p = self.pos[oi['uid']]
                        side = 'SELL' if p['qty'] > 0 else 'BUY'
                        if side == 'BUY' and self.margin == 'Cash' and self.cash.get(oi['ccy'], 0) < self.opt_px(oi, t) * 100 * abs(p['qty']) * 1.05 + 5:
                            continue
                        self._exec(t, self._rand_time(self.inst[oi['und']], t), oi, side, abs(p['qty']),
                                   max(0.01, self._fill_px(oi, t, side)))
                except (IndexError, ZeroDivisionError):
                    continue
            month_comm += sum(tr['comm'] for tr in self.trades[tr_ptr:])
            tr_ptr = len(self.trades)
            self.nlv_hist.append((t, self.nlv_at(t)))
            self.flow_hist.append(flow)
        self.int_accr = int_accr
        self.month_comm = month_comm
        self.sub_fee = sub_fee

    # ------------------------------------------------------------------- today
    def _today(self):
        rng, q, per = self.rng, self.q, self.persona
        self.orders = []
        self.today_trades_from = len(self.trades)
        oid = [rng.randint(100, 2000)]

        def new_id():
            oid[0] += rng.randint(1, 9)
            return oid[0]

        lam = PERSONAS[per]['orders'] * (4 if 'busy_day' in q else 1)
        if self.dates[-1] < self.sim_start or not self.pos and not self.trades and 'fresh_account' in q:
            lam = rng.choice([0, 0, 1]) * 0.5
        n_orders = min(60, int(rng.lognorm(lam, 0.6)) if lam > 0 else 0) if rng.chance(0.85) else 0
        held = [self.inst[u] for u in self.pos if self.inst[u]['kind'] in ('STK', 'ETF', 'FUT', 'CRYPTO', 'OPT')]
        pool_new = [i for i in self.inst.values() if i['kind'] in ('STK', 'ETF') and i['ccy'] in self.cash]
        pool_new = pool_new or [i for i in self.inst.values() if i['kind'] in ('STK', 'ETF')]
        if per == 'futures_fx':
            pool_new += [i for i in self.inst.values() if i['kind'] == 'FUT']
        nlv = self.nlv_at(None)
        t_last = len(self.dates) - 1
        # GTC orders resting from earlier days
        n_gtc = rng.choice([0, 0, 0, 1, 1, 2, 3]) if nlv > 1000 else 0
        for _ in range(n_gtc):
            ins = rng.choice(held or pool_new)
            if ins['kind'] == 'OPT':
                continue
            back = rng.randint(1, 25)
            t0 = max(0, self.nb(ins) - 1 - back)
            side = 'SELL' if (ins['uid'] in self.pos and self.pos[ins['uid']]['qty'] > 0 and rng.chance(0.6)) else 'BUY'
            if self.margin == 'Cash' and side == 'SELL' and ins['uid'] not in self.pos:
                side = 'BUY'
            lows, highs = ins['l'][t0:], ins['h'][t0:]
            tick = tick_for(ins, ins['c'][-1])
            if side == 'BUY':
                lim = round_tick(min(lows) * rng.uniform(0.85, 0.985), tick)
            else:
                lim = round_tick(max(highs) * rng.uniform(1.015, 1.2), tick)
            qty = self._size(ins, t_last, rng.uniform(0.02, 0.08), nlv) or ins.get('lot', 1)
            if side == 'SELL' and ins['uid'] in self.pos:
                qty = min(qty, abs(self.pos[ins['uid']]['qty']))
            d0 = self.dates[t0]
            sub = self._rand_time(ins, t0) if ins['kind'] != 'OPT' else datetime(d0.year, d0.month, d0.day, 15)
            self.orders.append(dict(id=new_id(), inst=ins['uid'], side=side, qty=qty, filled=0, otype='LMT', lmt=lim,
                                    aux=None, tif='GTC', status='Working', submitted=sub, events=[], fills=[],
                                    outside_rth=rng.chance(0.3), parent=None, oca=None, reason=''))
        if not self.today_is_trading:
            n_orders = min(n_orders, rng.choice([0, 0, 1, 2]))
        for k in range(n_orders):
            use_held = held and rng.chance(0.55)
            ins = rng.choice(held) if use_held else rng.choice(pool_new)
            if ins['kind'] == 'OPT':
                und = self.inst[ins['und']]
            else:
                und = ins
            path = und['intraday']
            st = self.sess[und['uid']]
            is_open_day = self.today_is_trading and path
            # submission time
            if is_open_day:
                i_sub = rng.randint(0, max(0, len(path) - 2))
                sub_at = path[i_sub][0] + timedelta(seconds=rng.randint(0, 59))
            else:
                i_sub = None
                sub_at = self.now - timedelta(minutes=rng.randint(1, 600))
            px_ref = (path[i_sub][1] if i_sub is not None else self.last_px(und))
            if ins['kind'] == 'OPT':
                px_ref = self.opt_px(ins, None, S=px_ref)
            tick = tick_for(ins, max(px_ref, 0.01))
            held_q = self.pos.get(ins['uid'], {}).get('qty', 0)
            if held_q > 0 and rng.chance(0.6):
                side = 'SELL'
            elif held_q < 0 and rng.chance(0.6):
                side = 'BUY'
            else:
                side = 'BUY' if rng.chance(0.75) else ('SELL' if self.margin != 'Cash' and ins['kind'] != 'OPT' else 'BUY')
            if ins['kind'] == 'OPT' and side == 'SELL' and held_q <= 0 and self.margin == 'Cash':
                side = 'BUY'
            if side == 'SELL' and held_q > 0:
                lot = ins.get('lot', 1) or 1
                qty = held_q if rng.chance(0.4) else max(lot, int(held_q * rng.uniform(0.2, 0.7) // lot) * lot)
                qty = min(qty, held_q)
            else:
                qty = self._size(ins, t_last, rng.lognorm(0.05, 0.6, 0.004, 0.5), nlv) if ins['kind'] != 'OPT' else rng.randint(1, 10)
                if ins['kind'] == 'FUT':
                    qty = rng.randint(1, 6)
                if not qty:
                    qty = ins.get('lot', 1) or 1
            otype = rng.wpick({'LMT': 52, 'MKT': 14, 'STP': 9, 'STP LMT': 5, 'TRAIL': 4, 'MOC': 3, 'MIDPRICE': 4, 'REL': 2})
            if ins['kind'] == 'OPT':
                otype = 'LMT'
            bracket = otype == 'LMT' and side == 'BUY' and rng.chance(0.12) and ins['kind'] in ('STK', 'ETF', 'FUT')
            tif = rng.wpick({'DAY': 70, 'GTC': 22, 'IOC': 3, 'OPG': 1}) if otype not in ('MOC',) else 'DAY'
            o = dict(id=new_id(), inst=ins['uid'], side=side, qty=qty, filled=0, otype=otype, lmt=None, aux=None, tif=tif,
                     status='Working', submitted=sub_at, events=[('Submitted', sub_at)], fills=[],
                     outside_rth=rng.chance(0.25), parent=None, oca=None, reason='')
            spread = max(tick, round_tick(px_ref * (0.0004 if ins['kind'] != 'OPT' else 0.04), tick))
            sgn = 1 if side == 'BUY' else -1
            dev = abs(rng.gauss(0, 0.006 if ins['kind'] != 'OPT' else 0.08))
            if otype in ('LMT', 'MIDPRICE', 'REL'):
                marketable = rng.chance(0.3)
                lim = px_ref * (1 + sgn * dev * 0.3) if marketable else px_ref * (1 - sgn * dev)
                o['lmt'] = round_tick(lim, tick) if otype == 'LMT' else (round_tick(lim, tick) if rng.chance(0.5) else None)
            elif otype in ('STP', 'STP LMT'):
                o['aux'] = round_tick(px_ref * (1 + sgn * (dev + 0.003)), tick)
                if otype == 'STP LMT':
                    o['lmt'] = round_tick(o['aux'] * (1 + sgn * 0.004), tick)
            elif otype == 'TRAIL':
                o['aux'] = round_tick(max(tick, px_ref * rng.choice([0.01, 0.02, 0.03, 0.05])), tick)
                o['trail_pct'] = None
            # reject / inactive cases
            rej = None
            if otype == 'MKT' and st['status'] != 'open':
                rej = L.REJECT_REASONS[3]
            elif side == 'BUY' and ins['kind'] != 'FUT':
                cost_base = self.to_base(qty * px_ref * (100 if ins['kind'] == 'OPT' else (10 if ins['kind'] == 'BOND' else 1)), ins['ccy'])
                if cost_base > (nlv * self.lev_cap - self.gpv_at(None)) and rng.chance(0.6):
                    rej = L.REJECT_REASONS[0]
            if rej is None and side == 'BUY' and (self.margin == 'Cash' or ins['kind'] in ('CRYPTO', 'OPT')):
                m_ = 100 if ins['kind'] == 'OPT' else (10 if ins['kind'] == 'BOND' else 1)
                if qty * px_ref * m_ * 1.02 + 5 > self.cash.get(ins['ccy'], 0):
                    rej = L.REJECT_REASONS[0]
            if ins.get('halted'):
                rej = L.REJECT_REASONS[7]
            if rej is None and rng.chance(0.03):
                rej = rng.choice([L.REJECT_REASONS[1], L.REJECT_REASONS[4].format(n=rng.choice([500, 1000, 5000]))])
            if rej:
                o['status'], o['reason'] = 'Rejected', rej
                o['events'].append(('Rejected', sub_at + timedelta(seconds=1)))
                self.orders.append(o)
                continue
            if not is_open_day:
                o['status'] = 'Pre-submitted' if otype != 'MKT' else 'Working'
                self.orders.append(o)
                continue
            # walk the path after submission
            fill_i, fill_px = None, None
            trail_ref = px_ref
            for i in range(i_sub + 1, len(path)):
                p = path[i][1]
                if ins['kind'] == 'OPT':
                    p = self.opt_px(ins, None, S=p)
                ask, bid = p + spread / 2, p - spread / 2
                if otype == 'MKT':
                    fill_i, fill_px = i, (ask if side == 'BUY' else bid)
                    break
                if otype in ('LMT', 'MIDPRICE', 'REL'):
                    lim = o['lmt'] if o['lmt'] is not None else px_ref * (1 + sgn * 0.002)
                    if (side == 'BUY' and ask <= lim) or (side == 'SELL' and bid >= lim):
                        fill_i = i
                        fill_px = min(lim, ask) if side == 'BUY' else max(lim, bid)
                        if otype in ('MIDPRICE', 'REL'):
                            fill_px = p
                        break
                if otype in ('STP', 'STP LMT'):
                    trig = (side == 'BUY' and p >= o['aux']) or (side == 'SELL' and p <= o['aux'])
                    if trig:
                        if otype == 'STP':
                            fill_i, fill_px = i, (ask if side == 'BUY' else bid)
                            break
                        if (side == 'BUY' and ask <= o['lmt']) or (side == 'SELL' and bid >= o['lmt']):
                            fill_i, fill_px = i, (min(o['lmt'], ask) if side == 'BUY' else max(o['lmt'], bid))
                            break
                if otype == 'TRAIL':
                    if side == 'SELL':
                        trail_ref = max(trail_ref, p)
                        if p <= trail_ref - o['aux']:
                            fill_i, fill_px = i, bid
                            break
                    else:
                        trail_ref = min(trail_ref, p)
                        if p >= trail_ref + o['aux']:
                            fill_i, fill_px = i, ask
                            break
            if otype == 'TRAIL':
                o['trail_stop'] = round_tick(trail_ref - o['aux'] if side == 'SELL' else trail_ref + o['aux'], tick)
            if otype == 'MOC':
                if st['frac'] >= 1:
                    fill_i, fill_px = len(path) - 1, path[-1][1]
                else:
                    fill_i = None
            if tif == 'IOC' and (fill_i is None or fill_i > i_sub + 1):
                o['status'] = 'Cancelled'
                o['reason'] = 'IOC order not immediately fillable'
                o['events'].append(('Cancelled', sub_at + timedelta(seconds=1)))
                self.orders.append(o)
                continue
            # user cancels some unfilled orders
            if fill_i is None:
                if rng.chance(0.22) and len(path) - i_sub > 3:
                    ci = rng.randint(i_sub + 1, len(path) - 1)
                    o['status'] = 'Cancelled'
                    o['events'].append(('Cancelled', path[ci][0] + timedelta(seconds=rng.randint(0, 59))))
                elif otype == 'MOC':
                    o['status'] = 'Working'
                self._attach_children(o, ins, bracket, tick, new_id, filled=False, cancelled=o['status'] == 'Cancelled')
                self.orders.append(o)
                continue
            if rng.chance(0.15) and len(path) - fill_i > 3 and otype not in ('MKT',) and st['frac'] < 1 and fill_i > i_sub:
                if rng.chance(0.5):  # user cancelled before the fill
                    ci = rng.randint(i_sub + 1, fill_i)
                    o['status'] = 'Cancelled'
                    o['events'].append(('Cancelled', path[ci - 1][0] + timedelta(seconds=30)))
                    self.orders.append(o)
                    continue
            fill_px = round_tick(max(fill_px, tick), tick)
            # executions (1-4 partial prints); some orders stay partially filled
            n_ex = 1 if qty < 50 or rng.chance(0.5) else rng.randint(2, 4)
            partial = otype in ('LMT', 'REL') and qty >= 10 and rng.chance(0.12)
            if partial and o['lmt'] is not None:
                lp = path[-1][1] if ins['kind'] != 'OPT' else self.opt_px(ins, None, S=path[-1][1])
                if (side == 'SELL' and lp > o['lmt']) or (side == 'BUY' and lp < o['lmt']):
                    partial = False
            lot = ins.get('lot', 1) or 1
            remaining = qty
            fill_total = qty if not partial else max(lot, int(qty * rng.uniform(0.2, 0.8) // lot) * lot)
            if isinstance(qty, float) and qty != int(qty):
                n_ex, fill_total, partial = 1, qty, False
            fill_total = min(fill_total, qty)
            pieces = []
            left = fill_total
            for j in range(n_ex):
                if j == n_ex - 1:
                    piece = left
                else:
                    piece = max(lot, int(left * rng.uniform(0.2, 0.6) // lot) * lot)
                    piece = min(piece, left - lot) if left - lot >= lot else left
                if piece <= 0:
                    continue
                pieces.append(piece)
                left -= piece
                if left <= 0:
                    break
            ti = fill_i
            o['events'].append(('Filled' if not partial else 'Partially filled', path[min(ti, len(path) - 1)][0]))
            for j, piece in enumerate(pieces):
                ti = min(len(path) - 1, fill_i + j * rng.randint(0, 2))
                at = path[ti][0] + timedelta(seconds=rng.randint(0, 59))
                if at > self.now:
                    at = self.now - timedelta(seconds=rng.randint(1, 30))
                px = fill_px
                if otype in ('MKT', 'STP', 'TRAIL', 'MIDPRICE', 'REL') and j:
                    pj = path[ti][1] if ins['kind'] != 'OPT' else self.opt_px(ins, None, S=path[ti][1])
                    px = round_tick(pj + (spread / 2 if side == 'BUY' else -spread / 2), tick)
                    if o['lmt'] is not None:
                        px = min(px, o['lmt']) if side == 'BUY' else max(px, o['lmt'])
                if side == 'SELL' and self.margin == 'Cash' and ins['kind'] != 'CASH':
                    have = self.pos.get(ins['uid'], {}).get('qty', 0)
                    piece = min(piece, have)
                    if piece <= 0:
                        break
                tr = self._exec(t_last, at, ins, side, piece, px, order_id=o['id'])
                o['fills'].append(tr['uid'])
                o['filled'] += piece
            if o['filled'] <= 0:
                o['status'] = 'Cancelled'
            elif o['filled'] >= qty - 1e-9:
                o['status'] = 'Filled'
            else:
                o['status'] = 'Partially filled' if rng.chance(0.7) else 'Cancelled'
            o['avg_fill'] = (sum(self.trades_by_uid(u)['px'] * self.trades_by_uid(u)['qty'] for u in o['fills'])
                             / max(1e-9, sum(self.trades_by_uid(u)['qty'] for u in o['fills']))) if o['fills'] else None
            self._attach_children(o, ins, bracket, tick, new_id, filled=o['status'] == 'Filled')
            self.orders.append(o)
        self.orders.sort(key=lambda o: o['submitted'], reverse=True)

    def trades_by_uid(self, u):
        if not hasattr(self, '_tmap') or len(self._tmap) != len(self.trades):
            self._tmap = {t['uid']: t for t in self.trades}
        return self._tmap[u]

    def _attach_children(self, o, ins, bracket, tick, new_id, filled, cancelled=False):
        if not bracket or o['lmt'] is None:
            return
        rng = self.rng
        tp = round_tick(o['lmt'] * rng.uniform(1.03, 1.12), tick)
        sl = round_tick(o['lmt'] * rng.uniform(0.9, 0.97), tick)
        grp = f"OCA_{o['id']}"
        o['oca'] = grp
        last = self.last_px(ins)
        for kind, px in (('LMT', tp), ('STP', sl)):
            st = ('Working' if filled else 'Cancelled' if cancelled else 'Inactive')
            if filled and ((kind == 'LMT' and last >= px) or (kind == 'STP' and last <= px)):
                px = round_tick(last * (1.02 if kind == 'LMT' else 0.98), tick)
            ch = dict(id=new_id(), inst=ins['uid'], side='SELL', qty=o['qty'] if not o['filled'] else o['filled'],
                      filled=0, otype=kind, lmt=px if kind == 'LMT' else None, aux=px if kind == 'STP' else None,
                      tif='GTC', status=st, submitted=o['submitted'], events=[('Submitted', o['submitted'])], fills=[],
                      outside_rth=False, parent=o['id'], oca=grp, reason='' if filled else ('Parent order cancelled' if cancelled else L.INACTIVE_REASONS[0]))
            self.orders.append(ch)

    # ------------------------------------------------------------- mark to mkt
    def _mark(self):
        rng = self.rng
        f = self.fmt
        # delayed quotes: instruments without a subscription show the price 15 minutes ago
        for uid, ins in self.inst.items():
            if ins['kind'] in ('STK', 'ETF', 'FUT', 'BOND'):
                b = L.EXCHANGES[ins['exch']][6]
                ins['delayed'] = bool(b) and b not in self.subs
            elif ins['kind'] == 'OPT':
                ins['delayed'] = 'US Equities L1' not in self.subs
            else:
                ins['delayed'] = False
        self.positions = []
        today_fills = self.trades[self.today_trades_from:]
        for uid, p in self.pos.items():
            ins = self.inst[uid]
            last = self.last_px(ins)
            prev = self.prev_close(ins)
            mult = 10 if ins['kind'] == 'BOND' else ins['mult']
            mv = p['qty'] * last * mult
            unreal = mv - p['cost']
            fills = [tr for tr in today_fills if tr['inst'] == uid]
            q_today = sum(tr['qty'] * (1 if tr['side'] == 'BUY' else -1) for tr in fills)
            q_prev = p['qty'] - q_today
            spent = sum(tr['qty'] * (1 if tr['side'] == 'BUY' else -1) * tr['px'] * mult for tr in fills)
            daily = mv - q_prev * prev * mult - spent if self._has_today(ins) or fills else 0.0
            if not self._has_today(ins) and not fills:
                daily = 0.0
            self.positions.append(dict(uid=uid, qty=p['qty'], cost=p['cost'], avg=p['cost'] / p['qty'] / mult,
                                       last=last, prev=prev, mv=mv, unreal=unreal, daily=daily, opened=p['opened'],
                                       realized=self.realized_total.get(uid, 0.0), ccy=ins['ccy'],
                                       mv_base=self.to_base(mv, ins['ccy']), unreal_base=self.to_base(unreal, ins['ccy']),
                                       daily_base=self.to_base(daily, ins['ccy'])))
        nlv_now = self.nlv_at(None)
        # balances
        cash_base = sum(self.to_base(v, k) for k, v in self.cash.items())
        long_stk = sum(p['mv_base'] for p in self.positions if self.inst[p['uid']]['kind'] in ('STK', 'ETF') and p['qty'] > 0)
        short_stk = sum(-p['mv_base'] for p in self.positions if self.inst[p['uid']]['kind'] in ('STK', 'ETF') and p['qty'] < 0)
        opt_mv = sum(p['mv_base'] for p in self.positions if self.inst[p['uid']]['kind'] == 'OPT')
        bond_mv = sum(p['mv_base'] for p in self.positions if self.inst[p['uid']]['kind'] == 'BOND')
        crypto_mv = sum(p['mv_base'] for p in self.positions if self.inst[p['uid']]['kind'] == 'CRYPTO')
        fut_pnl = sum(p['unreal_base'] for p in self.positions if self.inst[p['uid']]['kind'] == 'FUT')
        div_accr = sum(self.to_base(a['net'], a['ccy']) for a in self.pending_div)
        int_accr = sum(self.to_base(v, k) for k, v in self.int_accr.items())
        nlv = cash_base + long_stk - short_stk + opt_mv + bond_mv + crypto_mv + fut_pnl + div_accr + int_accr
        assert abs(nlv - (nlv_now + int_accr)) < 1e-6 * max(1, abs(nlv)) + 0.01
        # margin requirements (Reg T style; portfolio margin scales them down)
        im = mm = 0.0
        held_qty = {p['uid']: p['qty'] for p in self.positions}
        for p in self.positions:
            ins = self.inst[p['uid']]
            mvb = abs(p['mv_base'])
            k = ins['kind']
            if self.margin == 'Cash':
                continue
            if k in ('STK', 'ETF'):
                if p['qty'] > 0:
                    m_rate = 1.0 if p['last'] < 2.5 else (0.5 if ins['vol'] > 0.7 else 0.25)
                    i_rate = max(0.5, m_rate)
                else:
                    m_rate, i_rate = 0.3, 0.5
                im += mvb * i_rate
                mm += mvb * m_rate
            elif k == 'OPT' and p['qty'] < 0:
                und = self.inst[ins['und']]
                S = self.last_px(und)
                cov = ins['right'] == 'C' and held_qty.get(und['uid'], 0) >= -p['qty'] * 100
                if cov:
                    continue
                otm = max(0.0, (ins['strike'] - S) if ins['right'] == 'C' else (S - ins['strike']))
                req = (max(0.2 * S - otm, 0.1 * (S if ins['right'] == 'C' else ins['strike'])) + p['last']) * 100 * abs(p['qty'])
                im += self.to_base(req, ins['ccy'])
                mm += self.to_base(req, ins['ccy'])
            elif k == 'FUT':
                mm += self.to_base(ins['maint'] * abs(p['qty']), 'USD')
                im += self.to_base(ins['maint'] * 1.25 * abs(p['qty']), 'USD')
            elif k == 'BOND':
                r = 0.02 if 'US-T' in ins['sym'] else 0.15
                im += mvb * r
                mm += mvb * r
            elif k == 'CRYPTO':
                im += mvb
                mm += mvb
        if self.margin == 'Portfolio Margin':
            im *= 0.55
            mm *= 0.5
        elv = cash_base + long_stk - short_stk + bond_mv + (crypto_mv if self.margin == 'Cash' else 0) + fut_pnl + div_accr + int_accr
        if self.margin == 'Cash':
            elv = nlv
            im = mm = 0.0
        # settled cash (T+1 for stocks after 28 May 2024, T+2 before; options T+1; FX T+2)
        unsettled = {}
        for tr in self.trades[-400:]:
            ins = self.inst[tr['inst']]
            dd = 2 if ins['kind'] == 'CASH' or (ins['kind'] in ('STK', 'ETF') and tr['at'].date() < date(2024, 5, 28)) else 1
            if ins['kind'] in ('FUT', 'CRYPTO'):
                dd = 0
            sd = tr['at'].date()
            k_ = 0
            while k_ < dd:
                sd += timedelta(days=1)
                if sd.weekday() < 5:
                    k_ += 1
            tr['settle'] = sd
            if sd > self.master and ins['kind'] != 'CASH':
                unsettled[tr['comm_ccy']] = unsettled.get(tr['comm_ccy'], 0) + tr['proceeds'] - tr['comm']
        settled = {k: v - unsettled.get(k, 0) for k, v in self.cash.items()}
        settled_base = sum(self.to_base(v, k) for k, v in settled.items())
        avail = elv - im
        excess = elv - mm
        if self.margin == 'Cash':
            bp = max(0.0, settled_base)
            avail = max(0.0, settled_base)
            excess = nlv
        else:
            bp = max(0.0, avail) * (4 if nlv >= 25000 and self.margin != 'Portfolio Margin' else 6.67 if self.margin == 'Portfolio Margin' else 2)
        gpv = self.gpv_at(None)
        sma = max(0.0, elv - 0.5 * long_stk + 0.15 * nlv) if self.margin != 'Cash' else 0.0
        daily_total = sum(p['daily_base'] for p in self.positions)
        unreal_total = sum(p['unreal_base'] for p in self.positions)
        realized_today = sum(self.to_base(tr['realized'], tr['comm_ccy']) for tr in today_fills)
        prev_nlv = self.nlv_hist[-1][1] if self.nlv_hist else nlv
        self.bal = dict(nlv=nlv, cash=cash_base, long_stk=long_stk, short_stk=short_stk, opt_mv=opt_mv, bond_mv=bond_mv,
                        crypto_mv=crypto_mv, fut_pnl=fut_pnl, div_accr=div_accr, int_accr=int_accr, elv=elv, im=im,
                        mm=mm, avail=avail, excess=excess, bp=bp, gpv=gpv, sma=sma,
                        cushion=(excess / nlv if nlv > 0 else 0.0), leverage=(gpv / nlv if nlv > 0 else 0.0),
                        daily=daily_total, unreal=unreal_total, realized_today=realized_today, settled=settled_base,
                        settled_by_ccy=settled, prev_nlv=prev_nlv, lookahead_mm=mm * rng.uniform(1.0, 1.08),
                        cash_by_ccy=dict(self.cash), accrued_by_ccy=dict(self.int_accr))
        self.margin_state = ('call' if self.margin != 'Cash' and excess < 0 else
                             'warning' if self.margin != 'Cash' and nlv > 0 and excess / nlv < 0.1 and gpv > 0 else 'ok')

    # ------------------------------------------------------------------ extras
    def _extras(self):
        rng, f = self.rng, self.fmt
        n = len(self.dates)
        # performance series (TWR)
        perf = []
        prev = None
        cum = 1.0
        bench = next(i for i in self.inst.values() if i.get('benchmark'))
        for (t, v), flow in zip(self.nlv_hist, self.flow_hist):
            if prev is None or prev <= 0:
                r = 0.0
            else:
                r = (v - self.to_base(0, self.base) - flow) / prev - 1
                r = max(-0.95, min(r, 3.0))
            cum *= (1 + r)
            perf.append(dict(t=t, d=self.dates[t], nlv=v, flow=flow, r=r, cum=cum - 1,
                             bench=bench['c'][t] / bench['c'][self.sim_i0] - 1 if self.sim_i0 < len(bench['c']) else 0))
            prev = v
        self.perf = perf
        # watchlists
        held_syms = [p['uid'] for p in self.positions if self.inst[p['uid']]['kind'] in ('STK', 'ETF', 'CRYPTO', 'FUT')]
        tradables = [u for u, i in self.inst.items() if i['kind'] in ('STK', 'ETF', 'FUT', 'CRYPTO', 'CASH')]
        n_wl = rng.choice([1, 1, 2, 2, 3, 4, 6])
        names = ['Watchlist'] + rng.sample(L.WATCHLIST_NAMES[1:], n_wl - 1)
        self.watchlists = []
        for i, nm in enumerate(names):
            size = rng.lognorm_int(12, 0.6, 1, 60)
            items = (held_syms[:size // 2] if i == 0 else []) + rng.sample(tradables, min(len(tradables), size))
            seen, out = set(), []
            for u in items:
                if u not in seen:
                    seen.add(u)
                    out.append(u)
            self.watchlists.append(dict(name=nm, uids=out[:size]))
        # alerts
        self.alerts = []
        for k in range(rng.choice([0, 0, 1, 2, 3, 5, 8, 12])):
            u = rng.choice(held_syms + tradables[:30]) if (held_syms or tradables) else None
            if not u:
                break
            ins = self.inst[u]
            nb = self.nb(ins)
            back = rng.randint(1, min(40, nb - 1))
            t0 = nb - 1 - back
            created = self._rand_time(ins, t0) if ins['kind'] != 'CASH' else datetime.combine(self.dates[t0], datetime.min.time()) + timedelta(hours=15)
            ref = ins['c'][t0]
            above = rng.chance(0.5)
            hit = rng.chance(0.4)
            seg_hi, seg_lo = max(ins['h'][t0 + 1:]), min(ins['l'][t0 + 1:])
            tick = tick_for(ins, ref)
            if hit:
                lvl = round_tick(ref + (seg_hi - ref) * rng.uniform(0.3, 0.9) if above else ref - (ref - seg_lo) * rng.uniform(0.3, 0.9), tick)
                tt = next((j for j in range(t0 + 1, nb) if (ins['h'][j] >= lvl if above else ins['l'][j] <= lvl)), None)
                if tt is None:
                    hit = False
            if not hit:
                lvl = round_tick(seg_hi * rng.uniform(1.01, 1.15) if above else seg_lo * rng.uniform(0.85, 0.99), tick)
                tt = None
            trig_at = None
            if tt is not None:
                trig_at = self._rand_time(ins, tt) if ins['kind'] != 'CASH' else datetime.combine(self.dates[tt], datetime.min.time()) + timedelta(hours=15)
                if trig_at > self.now:
                    trig_at = self.now - timedelta(minutes=rng.randint(1, 50))
            self.alerts.append(dict(id=k + 1, inst=u, op='>=' if above else '<=', level=lvl, created=created,
                                    triggered=trig_at, status='Triggered' if trig_at else ('Active' if rng.chance(0.9) else 'Inactive'),
                                    method=rng.choice(['Mobile push', 'Email', 'Mobile push + email', 'In-app']),
                                    repeat=rng.chance(0.2), tif=rng.choice(['GTC', 'GTC', 'Today'])))
        if self.margin_state != 'ok':
            self.alerts.append(dict(id=len(self.alerts) + 1, inst=None, op='<=', level=0.10, created=self.now - timedelta(days=30),
                                    triggered=self.now - timedelta(minutes=rng.randint(5, 200)), status='Triggered',
                                    method='Mobile push + email', repeat=True, tif='GTC', margin=True))
        # news
        self.news = []
        focus = [self.inst[u] for u in held_syms if self.inst[u]['kind'] == 'STK'][:12] + \
                rng.sample([i for i in self.inst.values() if i['kind'] == 'STK'], min(10, sum(1 for i in self.inst.values() if i['kind'] == 'STK')))
        for ins in focus:
            nb = self.nb(ins)
            for _ in range(rng.choice([1, 1, 2, 3])):
                back = min(nb - 2, int(rng.lognorm(2, 1.2, 0, 40)))
                t = nb - 1 - back
                r = ins['c'][t] / ins['c'][t - 1] - 1
                at = self._rand_time(ins, t)
                if at > self.now:
                    at = self.now - timedelta(minutes=rng.randint(2, 90))
                tpl = rng.choice(L.NEWS_UP if r > 0.02 else L.NEWS_DOWN if r < -0.02 else L.NEWS_FLAT)
                self.news.append(dict(at=at, inst=ins['uid'], ret=r, tpl=tpl, source=rng.choice(L.NEWS_SOURCES),
                                      seed=rng.random()))
        for _ in range(rng.randint(3, 8)):
            back = int(rng.lognorm(1, 1.2, 0, 20))
            t = n - 1 - min(back, n - 1)
            d = self.dates[t]
            at = datetime(d.year, d.month, d.day, rng.randint(11, 21), rng.randint(0, 59))
            if at > self.now:
                at = self.now - timedelta(minutes=rng.randint(5, 300))
            self.news.append(dict(at=at, inst=None, ret=0, tpl=rng.choice(L.NEWS_MACRO), source=rng.choice(L.NEWS_SOURCES),
                                  seed=rng.random()))
        self.news.sort(key=lambda x: x['at'], reverse=True)
        # logins
        self.logins = []
        tt = self.now
        for k in range(rng.randint(4, 10)):
            tt -= timedelta(hours=rng.lognorm(20, 1.0, 0.2, 400))
            self.logins.append(dict(at=tt, device=rng.choice(L.LOGIN_DEVICES), city=self.holder['city'] if rng.chance(0.8) else rng.choice(L.LOGIN_CITIES),
                                    ip=f'{rng.randint(23, 213)}.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}',
                                    ok=rng.chance(0.95)))
        self.bank = dict(name=rng.choice(L.BANK_NAMES), mask=f'•••• {rng.randint(1000, 9999)}',
                         kind=rng.choice(['Checking', 'Savings', 'Current']))
        self.tfa = rng.choice(['Mobile authenticator app', 'Security key', 'SMS code', 'Digital security card'])

    # ------------------------------------------------------------------ export
    def _export(self):
        return dict(seed_world=self, holder=self.holder, acct_id=self.acct_id, paper_id=self.paper_id,
                    acct_type=self.acct_type, margin=self.margin, persona=self.persona, base=self.base,
                    country=self.country, region=self.region, home=self.home, now=self.now, now_et=self.now_et,
                    now_local=self.now_local, tz=self.tz_label, fmt=self.fmt, quirks=self.q, opened=self.opened,
                    dates=self.dates, inst=self.inst, sess=self.sess, cash=self.cash, positions=self.positions,
                    trades=self.trades, ledger=self.ledger, orders=self.orders, bal=self.bal,
                    margin_state=self.margin_state, perf=self.perf, watchlists=self.watchlists, alerts=self.alerts,
                    news=self.news, logins=self.logins, bank=self.bank, tfa=self.tfa, subs=self.subs,
                    pending_div=self.pending_div, pricing=self.pricing, today_trades_from=self.today_trades_from,
                    halted_uid=self.halted_uid, today_is_trading=self.today_is_trading,
                    initial_dep=self.initial_dep, sub_fee=self.sub_fee)
