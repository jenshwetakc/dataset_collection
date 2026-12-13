"""Market model: instruments, seeded price histories, sessions, option pricing
and per-account number/date formatting.

Everything is deterministic given the RNG. Prices follow a one-factor model
(market factor with volatility regimes and fat tails, plus idiosyncratic noise
and earnings jumps), so stocks co-move with the index the way real ones do.
"""
from __future__ import annotations

import math
import random
import re
from datetime import date, datetime, timedelta

from . import lexicon as L


# ---------------------------------------------------------------------------
# RNG with the distributions used everywhere
# ---------------------------------------------------------------------------
class R(random.Random):
    def wpick(self, weights: dict):
        keys = list(weights)
        return self.choices(keys, weights=[weights[k] for k in keys])[0]

    def chance(self, p: float) -> bool:
        return self.random() < p

    def lognorm(self, median: float, sigma: float, lo: float = 0.0, hi: float = 1e18) -> float:
        return max(lo, min(hi, self.lognormvariate(math.log(max(median, 1e-12)), sigma)))

    def lognorm_int(self, median, sigma, lo=0, hi=10 ** 12) -> int:
        return int(round(self.lognorm(median, sigma, lo, hi)))

    def fat(self) -> float:
        """Unit-variance Student-t(4)-like draw."""
        z = self.gauss(0, 1)
        chi = sum(self.gauss(0, 1) ** 2 for _ in range(4)) / 4
        return max(-6.0, min(6.0, z / math.sqrt(max(chi, 0.05)) / 1.41))

    def zipf_index(self, n: int, s: float = 1.1) -> int:
        w = [1 / (i + 1) ** s for i in range(n)]
        return self.choices(range(n), weights=w)[0]


def initials(name: str) -> str:
    parts = [p for p in re.split(r'[\s\-]+', name) if p]
    if not parts:
        return '?'
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


# ---------------------------------------------------------------------------
# Time zones and sessions (fixed offsets + simple US/EU DST rules)
# ---------------------------------------------------------------------------
def _nth_sunday(y, m, n):
    d = date(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(days=7 * (n - 1))


def _last_sunday(y, m):
    d = date(y, m + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def utc_offset(rule, base, utc: datetime) -> float:
    y = utc.year
    if rule == 'us':
        dst = _nth_sunday(y, 3, 2) <= utc.date() < _nth_sunday(y, 11, 1)
    elif rule == 'eu':
        dst = _last_sunday(y, 3) <= utc.date() < _last_sunday(y, 10)
    else:
        dst = False
    return base + (1 if dst else 0)


def et(utc: datetime) -> datetime:
    return utc + timedelta(hours=utc_offset('us', -5, utc))


def exch_local(exch: str, utc: datetime) -> datetime:
    _, off, rule, *_ = L.EXCHANGES[exch]
    return utc + timedelta(hours=utc_offset(rule, off, utc))


US_HOLIDAYS = {(1, 1), (7, 4), (12, 25), (6, 19)}


def trading_dates(start: date, end: date):
    out, d = [], start
    while d <= end:
        if d.weekday() < 5 and (d.month, d.day) not in US_HOLIDAYS:
            out.append(d)
        d += timedelta(days=1)
    return out


def session_info(exch: str, utc: datetime, master_date: date):
    """-> (status, frac, label). status: pre | open | post | closed. frac: share of
    today's session elapsed (0 = today's bar absent, 1 = complete)."""
    cur, off, rule, o, c, lot, _ = L.EXCHANGES[exch]
    loc = exch_local(exch, utc)
    minute = loc.hour * 60 + loc.minute
    if o == 0 and c >= 1439:  # ~24h markets (FX, futures, crypto)
        e = et(utc)
        if e.weekday() >= 5 or e.date() != master_date:
            return 'closed', 1.0 if e.date() == master_date else 0.0, 'Closed'
        m = e.hour * 60 + e.minute
        if exch in ('CME', 'NYMEX', 'COMEX', 'CBOT') and 1020 <= m < 1080:
            return 'closed', m / 1440, 'Daily break'
        return 'open', max(0.02, m / 1440), 'Open'
    if loc.date() < master_date:
        return 'closed', 0.0, 'Closed'
    if loc.date() > master_date or loc.weekday() >= 5:
        return 'closed', 1.0, 'Closed'
    if minute < o:
        return ('pre' if exch in ('NASDAQ', 'NYSE', 'ARCA') and minute >= 240 else 'closed'), 0.0, \
            ('Pre-market' if exch in ('NASDAQ', 'NYSE', 'ARCA') and minute >= 240 else 'Closed')
    if minute < c:
        return 'open', (minute - o) / (c - o), 'Open'
    if exch in ('NASDAQ', 'NYSE', 'ARCA') and minute < 1200:
        return 'post', 1.0, 'After hours'
    return 'closed', 1.0, 'Closed'


def risk_free(d: date) -> float:
    """Smooth, plausible short rate path 2022-2027."""
    t = d.year + (d.timetuple().tm_yday / 365.0)
    if t < 2022.2:
        return 0.002
    if t < 2023.6:
        return 0.002 + (t - 2022.2) / 1.4 * 0.051
    if t < 2024.7:
        return 0.053
    return max(0.028, 0.053 - (t - 2024.7) * 0.011)


# ---------------------------------------------------------------------------
# Formatting (per-account locale)
# ---------------------------------------------------------------------------
class Fmt:
    def __init__(self, rng: R, now_local: datetime, region: str, country: str):
        eu = country in ('Germany', 'Netherlands', 'France', 'Spain', 'Türkiye')
        self.num_style = rng.choices(['us', 'eu', 'ch', 'space'], weights=[80, 12, 3, 5] if not eu else [45, 40, 2, 13])[0]
        if country == 'Switzerland':
            self.num_style = rng.choice(['ch', 'us'])
        self.date_style = rng.choices(['iso', 'mdy', 'dmy', 'compact', 'mon'], weights=[25, 25, 20, 10, 20])[0]
        self.h24 = rng.chance(0.55)
        self.neg_parens = rng.chance(0.15)
        self.red_up = region == 'east_asian' and rng.chance(0.6)
        self.now = now_local

    def num(self, x, dp=2, sign=False):
        if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
            return '—'
        neg = x < 0 and round(abs(x), dp) > 0
        s = f'{abs(x):,.{dp}f}'
        if self.num_style == 'eu':
            s = s.replace(',', '§').replace('.', ',').replace('§', '.')
        elif self.num_style == 'ch':
            s = s.replace(',', "'")
        elif self.num_style == 'space':
            s = s.replace(',', ' ').replace('.', ',')
        if neg:
            return f'({s})' if (self.neg_parens and not sign) else '-' + s
        return ('+' + s) if (sign and round(x, dp) != 0) else s

    def pct(self, x, dp=2, sign=True):
        return self.num(x * 100, dp, sign) + '%'

    def qty(self, q):
        if abs(q - round(q)) < 1e-9:
            return self.num(round(q), 0)
        dp = 4 if abs(q) < 10 else 2
        return self.num(q, dp)

    def compact(self, x):
        a = abs(x)
        for div, suf in ((1e12, 'T'), (1e9, 'B'), (1e6, 'M'), (1e3, 'K')):
            if a >= div:
                return self.num(x / div, 2 if a / div < 100 else 1) + suf
        return self.num(x, 0)

    def date(self, d, year=True):
        if d is None:
            return ''
        if isinstance(d, datetime):
            d = d.date()
        s = self.date_style
        if s == 'iso':
            return d.isoformat()
        if s == 'compact':
            return d.strftime('%Y%m%d')
        if s == 'mdy':
            return f'{d.month:02d}/{d.day:02d}/{d.year}' if year else f'{d.month:02d}/{d.day:02d}'
        if s == 'dmy':
            return f'{d.day:02d}/{d.month:02d}/{d.year}' if year else f'{d.day:02d}/{d.month:02d}'
        return f'{d.strftime("%b")} {d.day}, {d.year}' if year else f'{d.strftime("%b")} {d.day}'

    def time(self, t, sec=False):
        if self.h24:
            return f'{t.hour:02d}:{t.minute:02d}' + (f':{t.second:02d}' if sec else '')
        h = t.hour % 12 or 12
        return f'{h}:{t.minute:02d}' + (f':{t.second:02d}' if sec else '') + (' AM' if t.hour < 12 else ' PM')

    def dt(self, t, sec=False):
        return f'{self.date(t)} {self.time(t, sec)}'

    def ago(self, t):
        s = (self.now - t).total_seconds()
        if s < 60:
            return 'Just now'
        if s < 3600:
            return f'{int(s // 60)}m ago'
        if s < 86400:
            return f'{int(s // 3600)}h ago'
        if s < 7 * 86400:
            return f'{int(s // 86400)}d ago'
        return self.date(t)

    def tone(self, x):
        if x is None or abs(x) < 1e-12:
            return 'flat'
        up = x > 0
        return 'up' if up else 'down'


# ---------------------------------------------------------------------------
# Ticks and symbols
# ---------------------------------------------------------------------------
def tick_for(inst, px):
    k, ex = inst['kind'], inst['exch']
    if k == 'FUT':
        return inst['tick']
    if k == 'CASH':
        return 0.001 if 'JPY' in inst['sym'] else 0.00005
    if k == 'CRYPTO':
        return 0.01 if px > 10 else 0.0001
    if k == 'BOND':
        return 0.001
    if k == 'OPT':
        return 0.01 if px < 3 else 0.05
    if ex == 'TSE':
        return 1.0 if px < 3000 else 5.0 if px < 30000 else 10.0
    if ex == 'SEHK':
        return 0.01 if px < 10 else 0.05 if px < 100 else 0.1 if px < 500 else 0.2
    if ex in ('XETRA', 'SBF', 'AEB', 'SWX', 'ASX'):
        return 0.001 if px < 10 else 0.01 if px < 500 else 0.05
    return 0.01 if px >= 1 else 0.0001


def dp_for(tick):
    s = f'{tick:.6f}'.rstrip('0')
    return max(0, len(s.split('.')[1]) if '.' in s else 0)


def round_tick(px, tick):
    return round(round(px / tick) * tick, 8)


def make_ticker(rng: R, name: str, exch_home: str, used: set):
    if exch_home == 'TSE':
        while True:
            t = str(rng.randint(1300, 9990))
            if t not in used:
                return t
    if exch_home == 'SEHK':
        while True:
            t = str(rng.randint(1, 3999))
            if t not in used:
                return t
    words = [w for w in re.split(r'[\s&\-]+', name) if w and w[0].isalpha()]
    letters = ''.join(w[0] for w in words).upper()
    cons = re.sub(r'[AEIOU\s&\-]', '', words[0][1:].upper()) if words else ''
    n = {'LSE': 4, 'ASX': 3, 'XETRA': 3, 'SWX': 4, 'TSX': 3}.get(exch_home, rng.choice([2, 3, 3, 4, 4]))
    for attempt in range(40):
        base = (words[0][0].upper() + cons + letters[1:] + 'XQZ')
        if attempt:
            base = words[0][0].upper() + ''.join(rng.choice('ABCDEFGHIKLMNOPRSTUVWY') for _ in range(5))
        t = re.sub(r'[^A-Z]', '', base)[:n]
        if len(t) >= 2 and t not in used:
            return t
    return 'X' + str(rng.randint(100, 999))


# ---------------------------------------------------------------------------
# Black-Scholes
# ---------------------------------------------------------------------------
def _ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _npdf(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def bs(S, K, T, r, q, iv, right):
    """-> price, delta, gamma, theta (per day), vega (per 1 vol pt)."""
    if T <= 1e-6 or iv <= 0:
        intr = max(0.0, S - K) if right == 'C' else max(0.0, K - S)
        d = (1.0 if S > K else 0.0) if right == 'C' else (-1.0 if S < K else 0.0)
        return intr, d, 0.0, 0.0, 0.0
    st = iv * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * iv * iv) * T) / st
    d2 = d1 - st
    if right == 'C':
        p = S * math.exp(-q * T) * _ncdf(d1) - K * math.exp(-r * T) * _ncdf(d2)
        delta = math.exp(-q * T) * _ncdf(d1)
        theta = (-S * math.exp(-q * T) * _npdf(d1) * iv / (2 * math.sqrt(T)) - r * K * math.exp(-r * T) * _ncdf(d2)
                 + q * S * math.exp(-q * T) * _ncdf(d1))
    else:
        p = K * math.exp(-r * T) * _ncdf(-d2) - S * math.exp(-q * T) * _ncdf(-d1)
        delta = -math.exp(-q * T) * _ncdf(-d1)
        theta = (-S * math.exp(-q * T) * _npdf(d1) * iv / (2 * math.sqrt(T)) + r * K * math.exp(-r * T) * _ncdf(-d2)
                 - q * S * math.exp(-q * T) * _ncdf(-d1))
    gamma = math.exp(-q * T) * _npdf(d1) / (S * st)
    vega = S * math.exp(-q * T) * _npdf(d1) * math.sqrt(T) / 100
    return max(p, 0.0), delta, gamma, theta / 365, vega


def iv_at(inst, K, S, T):
    """Skewed, term-structured implied vol."""
    atm = inst['iv']
    m = math.log(K / S)
    skew = -0.35 if inst['kind'] != 'CRYPTO' else -0.1
    term = 1 + 0.12 * math.exp(-T * 6) * inst.get('event_vol', 1.0)
    return max(0.05, atm * term * (1 + skew * m + 1.8 * m * m))


def strike_step(S):
    return 0.5 if S < 25 else 1.0 if S < 60 else 2.5 if S < 200 else 5.0 if S < 600 else 10.0 if S < 2000 else 50.0


def third_friday(y, m):
    d = date(y, m, 1)
    d += timedelta(days=(4 - d.weekday()) % 7)
    return d + timedelta(days=14)


def expiries_after(d: date, n_weekly=6, months=12):
    out = set()
    f = d + timedelta(days=(4 - d.weekday()) % 7)
    for i in range(n_weekly):
        out.add(f + timedelta(days=7 * i))
    y, m = d.year, d.month
    for i in range(months + 1):
        mm = (m - 1 + i) % 12 + 1
        yy = y + (m - 1 + i) // 12
        tf = third_friday(yy, mm)
        if tf >= d:
            out.add(tf)
    out.add(third_friday(d.year + 1, 1))
    out.add(third_friday(d.year + 2, 1))
    hol = {(1, 1), (7, 4), (12, 25), (6, 19)}
    out = {x - timedelta(days=1) if (x.month, x.day) in hol else x for x in out}
    return sorted(x for x in out if x >= d)


def opt_symbol(und_sym, exp: date, K, right):
    ks = (f'{K:.1f}'.rstrip('0').rstrip('.'))
    return f"{und_sym} {exp.strftime('%b%d').upper()}'{exp.strftime('%y')} {ks} {'C' if right == 'C' else 'P'}"


def occ_symbol(und_sym, exp: date, K, right):
    return f"{und_sym:<6}{exp.strftime('%y%m%d')}{right}{int(round(K * 1000)):08d}"
