"""Invariant checks and distribution report for the synthetic brokerage worlds.

    python -m social_media.ibkr.validate_world --samples 200
"""
from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from social_media.ibkr.generators.world import build_world  # noqa: E402

try:
    from social_media.ibkr.config import DATA_SEED, EDGE_CASE_RATE
except Exception:  # pragma: no cover
    DATA_SEED, EDGE_CASE_RATE = 'ibkr-v1', 0.35


def check(w):
    errs = []
    S = w['seed_world']
    inst = w['inst']
    # 1. positions = net of executions
    net = collections.defaultdict(float)
    for tr in w['trades']:
        if inst[tr['inst']]['kind'] == 'CASH':
            continue
        net[tr['inst']] += tr['qty'] * (1 if tr['side'] == 'BUY' else -1)
    pos = {p['uid']: p['qty'] for p in w['positions']}
    for u in set(net) | set(pos):
        if abs(net.get(u, 0) - pos.get(u, 0)) > 1e-6:
            errs.append(f'position mismatch {u}: trades {net.get(u)} vs pos {pos.get(u)}')
    # 2. cash = ledger + trade cash flows
    cash = collections.defaultdict(float)
    for e in w['ledger']:
        cash[e['ccy']] += e['amt']
    for tr in w['trades']:
        ins = inst[tr['inst']]
        if ins['kind'] == 'CASH':
            a, b = ins['pair']
            q = tr['qty'] * (1 if tr['side'] == 'BUY' else -1)
            cash[a] += q
            cash[b] -= q * tr['px']
            cash['USD'] -= tr['comm']
        elif ins['kind'] == 'FUT':
            cash[ins['ccy']] += tr['realized']
        elif not tr.get('transfer'):
            cash[ins['ccy']] += tr['proceeds'] - tr['comm']
    for k in set(cash) | set(w['cash']):
        if abs(cash.get(k, 0) - w['cash'].get(k, 0)) > 0.05 + 1e-7 * abs(cash.get(k, 0)):
            errs.append(f'cash mismatch {k}: {cash.get(k)} vs {w["cash"].get(k)}')
    # 3. NLV reconciles
    b = w['bal']
    parts = b['cash'] + b['long_stk'] - b['short_stk'] + b['opt_mv'] + b['bond_mv'] + b['crypto_mv'] + b['fut_pnl'] + b['div_accr'] + b['int_accr']
    if abs(parts - b['nlv']) > 0.01 + 1e-9 * abs(b['nlv']):
        errs.append('nlv components do not add up')
    if abs(sum(p['daily_base'] for p in w['positions']) - b['daily']) > 0.01:
        errs.append('daily pnl total mismatch')
    # 4. cash accounts
    if w['margin'] == 'Cash':
        for k, v in w['cash'].items():
            if v < -0.5:
                errs.append(f'cash account negative {k} {v:.2f}')
        if any(p['qty'] < 0 and inst[p['uid']]['kind'] != 'OPT' for p in w['positions']):
            errs.append('cash account holds a short')
    # 5. orders
    tmap = {t['uid']: t for t in w['trades']}
    for o in w['orders']:
        ins = inst[o['inst']]
        fq = sum(tmap[u]['qty'] for u in o['fills'])
        if abs(fq - o['filled']) > 1e-9:
            errs.append(f"order {o['id']} filled {o['filled']} != fills {fq}")
        if o['status'] == 'Filled' and abs(o['filled'] - o['qty']) > 1e-9:
            errs.append(f"order {o['id']} Filled but {o['filled']}/{o['qty']}")
        for u in o['fills']:
            t = tmap[u]
            if t['at'] > w['now']:
                errs.append('fill after now')
            if o['lmt'] is not None and o['otype'] in ('LMT', 'STP LMT'):
                if (o['side'] == 'BUY' and t['px'] > o['lmt'] + 1e-9) or (o['side'] == 'SELL' and t['px'] < o['lmt'] - 1e-9):
                    errs.append(f"order {o['id']} fill {t['px']} violates limit {o['lmt']}")
        if o['status'] in ('Working', 'Partially filled') and o['lmt'] is not None and o['otype'] == 'LMT' and ins['kind'] != 'OPT':
            last = S.last_px(ins)
            if (o['side'] == 'BUY' and o['lmt'] > last * 1.0005 + 1e-9) or (o['side'] == 'SELL' and o['lmt'] < last * 0.9995 - 1e-9):
                errs.append(f"working {o['side']} LMT {o['id']} @{o['lmt']} marketable vs last {last} ({o['tif']})")
    # 6. executions inside the day's range (past days)
    for tr in w['trades']:
        ins = inst[tr['inst']]
        if ins['kind'] in ('OPT', 'CASH') or tr.get('transfer') or tr['venue'] in ('EXPIRY', 'EXERCISE', 'ASSIGNMENT'):
            continue
        t = tr['t']
        if t < len(ins['l']) and not (ins['l'][t] * 0.995 <= tr['px'] <= ins['h'][t] * 1.005):
            errs.append(f"{ins['sym']} fill {tr['px']} outside day range {ins['l'][t]}-{ins['h'][t]}")
    # 7. alerts
    for a in w['alerts']:
        if a.get('margin') or not a['triggered']:
            continue
        ins = inst[a['inst']]
        if not any((h >= a['level'] if a['op'] == '>=' else lo <= a['level']) for h, lo in zip(ins['h'], ins['l'])):
            errs.append('triggered alert never crossed')
    # 8. time order
    if any(t['at'] > w['now'] for t in w['trades']):
        errs.append('trade after now')
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--samples', type=int, default=100)
    a = ap.parse_args()
    dist = collections.defaultdict(collections.Counter)
    n_err = 0
    for i in range(a.samples):
        w = build_world(i, DATA_SEED, EDGE_CASE_RATE)
        e = check(w)
        if e:
            n_err += 1
            print(f'sample {i}: {len(e)} problems, e.g. {e[:3]}')
        b = w['bal']
        dist['persona'][w['persona']] += 1
        dist['margin'][w['margin']] += 1
        dist['base'][w['base']] += 1
        dist['margin_state'][w['margin_state']] += 1
        dist['positions'][min(len(w['positions']) // 10 * 10, 100)] += 1
        dist['orders today'][min(len(w['orders']) // 5 * 5, 40)] += 1
        dist['nlv'][next(k for k in ['<1k', '<10k', '<100k', '<1M', '<10M', '10M+'] if b['nlv'] < {'<1k': 1e3, '<10k': 1e4, '<100k': 1e5, '<1M': 1e6, '<10M': 1e7, '10M+': 1e30}[k])] += 1
        st = w['sess'][next(u for u, x in w['inst'].items() if x['exch'] in ('NASDAQ', 'NYSE', 'ARCA'))]['label']
        dist['US session'][st] += 1
        for q in w['quirks']:
            dist['quirks'][q] += 1
        for o in w['orders']:
            dist['order status'][o['status']] += 1
            dist['order type'][o['otype']] += 1
        for p in w['positions']:
            dist['asset class'][w['inst'][p['uid']]['kind']] += 1
    print(f'\n{a.samples} worlds, {n_err} with invariant violations\n')
    for k, c in dist.items():
        tot = sum(c.values())
        print(f'{k:>14}: ' + ', '.join(f'{kk}={v} ({v / tot:.0%})' for kk, v in sorted(c.items(), key=lambda kv: -kv[1])))
    return 1 if n_err else 0


if __name__ == '__main__':
    sys.exit(main())
