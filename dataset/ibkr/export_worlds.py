"""Write the ground-truth account behind each sample as JSONL (for VQA, grounding
or consistency labels): holder, balances, positions, orders with fills,
executions, cash ledger, alerts and the daily NLV series.

    python -m social_media.ibkr.export_worlds --samples 50 --out worlds.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from social_media.ibkr.generators.world import build_world  # noqa: E402

try:
    from social_media.ibkr.config import DATA_SEED, EDGE_CASE_RATE
except Exception:  # pragma: no cover
    DATA_SEED, EDGE_CASE_RATE = 'ibkr-v1', 0.35


def _j(x):
    if isinstance(x, (datetime, date)):
        return x.isoformat()
    if isinstance(x, set):
        return sorted(x)
    if isinstance(x, float):
        return round(x, 6)
    return str(x)


def world_to_json(w):
    inst = w['inst']
    used = {p['uid'] for p in w['positions']} | {t['inst'] for t in w['trades']} | {o['inst'] for o in w['orders']}
    S = w['seed_world']
    return dict(
        account=dict(id=w['acct_id'], type=w['acct_type'], margin=w['margin'], base=w['base'], persona=w['persona'],
                     opened=w['opened'], holder=w['holder'], country=w['country'], pricing=w['pricing']),
        now_utc=w['now'], timezone=w['tz'], quirks=w['quirks'], margin_state=w['margin_state'],
        balances={k: v for k, v in w['bal'].items()},
        instruments={u: dict(sym=inst[u]['sym'], name=inst[u]['name'], kind=inst[u]['kind'], exch=inst[u]['exch'],
                             ccy=inst[u]['ccy'], mult=inst[u]['mult'], last=S.last_px(inst[u]), prev_close=S.prev_close(inst[u]),
                             delayed=inst[u].get('delayed', False), halted=inst[u].get('halted', False)) for u in sorted(used)},
        positions=w['positions'], orders=w['orders'], executions=w['trades'], ledger=w['ledger'],
        pending_dividends=w['pending_div'], alerts=w['alerts'], watchlists=w['watchlists'],
        nlv_history=[dict(date=p['d'], nlv=p['nlv'], flow=p['flow'], twr=p['cum']) for p in w['perf']],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--samples', type=int, default=20)
    ap.add_argument('--out', type=Path, default=Path('ibkr_worlds.jsonl'))
    a = ap.parse_args()
    with a.out.open('w', encoding='utf-8') as fh:
        for i in range(a.samples):
            rec = dict(sample_index=i, **world_to_json(build_world(i, DATA_SEED, EDGE_CASE_RATE)))
            fh.write(json.dumps(rec, default=_j, ensure_ascii=False) + '\n')
    print(f'wrote {a.samples} worlds to {a.out}')


if __name__ == '__main__':
    main()
