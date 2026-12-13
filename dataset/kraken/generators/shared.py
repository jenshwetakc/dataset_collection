from __future__ import annotations
import copy,random
from faker import Faker
from ..media import load_image
STATES={'portfolio': ['overview', 'allocation', 'hidden', 'loading', 'notifications', 'cookie_banner'], 'explore': ['all', 'watchlist', 'gainers', 'loading', 'search', 'filters'], 'asset_detail': ['overview', 'one_week', 'transactions', 'partial', 'alert', 'buy'], 'instant_trade': ['buy', 'sell', 'convert', 'loading', 'review', 'quote_expired'], 'recurring_orders': ['active', 'paused', 'failed', 'loading', 'edit_schedule', 'cancel_schedule'], 'pro_trade': ['limit', 'market', 'stop_loss', 'partial', 'order_review', 'order_menu'], 'pro_layouts': ['advanced', 'classic', 'multi_chart', 'partial', 'widgets', 'save_layout'], 'pro_orders': ['open', 'closed', 'trades', 'loading', 'selected', 'cancel_order'], 'futures': ['positions', 'open_orders', 'isolated', 'partial', 'margin', 'risk_notice'], 'funding': ['balances', 'cash', 'crypto', 'loading', 'transfer', 'funding_methods'], 'deposit': ['cash', 'crypto', 'network', 'loading', 'address', 'deposit_notice'], 'withdraw': ['cash', 'crypto', 'address_selected', 'loading', 'review', 'new_address'], 'ledger': ['all', 'deposits', 'withdrawals', 'loading', 'empty', 'export'], 'earn': ['overview', 'eligible', 'allocated', 'loading', 'allocate', 'unallocate'], 'price_alerts': ['active', 'triggered', 'disabled', 'loading', 'create_alert', 'delete_alert'], 'security': ['overview', 'devices', 'sessions', 'loading', 'remove_device', 'two_factor'], 'account_settings': ['profile', 'preferences', 'notifications', 'loading', 'currency', 'close_account'], 'learn': ['discover', 'guides', 'saved', 'partial', 'article', 'cookie_side'], 'promotions': ['featured', 'education', 'expired', 'partial', 'offer', 'notifications'], 'fees': ['spot', 'futures', 'volume', 'loading', 'tier_details', 'currency']}
PRO_PAGES={'pro_trade','pro_layouts','pro_orders','futures','price_alerts','fees'}
MODALS={'buy','review','edit_schedule','cancel_schedule','order_review','save_layout','cancel_order','margin','risk_notice','transfer','deposit_notice','new_address','export','allocate','unallocate','create_alert','delete_alert','remove_device','two_factor','currency','close_account'}
PANELS={'notifications':'notification','cookie_banner':'cookie_banner','cookie_side':'cookie_side','search':'search','filters':'panel','alert':'panel','order_menu':'menu','widgets':'panel','funding_methods':'panel','address':'panel','article':'drawer','offer':'drawer','tier_details':'panel'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 rng=random.Random(119+sample_index);fake=Faker();fake.seed_instance(119+sample_index)
 coins=[('BTC','Bitcoin',72000),('ETH','Ethereum',2900),('SOL','Solana',135),('XRP','XRP',.62),('ADA','Cardano',.47),('DOT','Polkadot',6.8),('AVAX','Avalanche',31),('LINK','Chainlink',15),('LTC','Litecoin',82),('ATOM','Cosmos',8),('DOGE','Dogecoin',.16),('ALGO','Algorand',.18),('UNI','Uniswap',9),('AAVE','Aave',112),('NEAR','NEAR',5),('USDC','USD Coin',1),('USDT','Tether',1),('DAI','Dai',1),('XLM','Stellar',.12),('ETC','Ethereum Classic',27)]
 rows=[]
 for i,(symbol,name,price) in enumerate(coins):
  qty=round(rng.uniform(.1,6),4);change=round(rng.uniform(-6,8),2)
  rows.append(dict(id=i+1,symbol=symbol,name=name,price=price,amount=qty,value=round(qty*price,2),change=change,volume=rng.randint(500000,90000000),favorite=i%4==0,eligible=i%3==0))
 candles=[];previous=72000
 for i in range(72):
  close=round(previous+rng.uniform(-170,170),2) if i<71 else 72000
  candles.append(dict(open=previous,close=close,high=round(max(previous,close)+rng.uniform(20,100),2),low=round(min(previous,close)-rng.uniform(20,100),2),volume=rng.randint(20,90)));previous=close
 asks=[dict(price=round(72000+(i+1)*.5,2),amount=round(.02+i*.003,5),depth=15+i*4) for i in range(20)]
 bids=[dict(price=round(72000-(i+1)*.5,2),amount=round(.03+i*.002,5),depth=20+i*3) for i in range(20)]
 records=[dict(id=i+1,date=f'2026-11-{30-i%28:02d} 10:{i%60:02d}',type=['Deposit','Withdrawal','Trade','Reward'][i%4],symbol=rows[i%20]['symbol'],amount=round(.1+i*.012,4),status=['Completed','Pending','Completed','Failed'][i%4],reference=f'K-DEMO-{i+1:06d}') for i in range(80)]
 schedules=[dict(id=i+1,symbol=rows[i%20]['symbol'],amount=50+i*10,frequency=['Weekly','Monthly','Daily'][i%3],status=['Active','Paused','Failed'][i%3],next=f'2026-12-{7+i%20:02d}') for i in range(24)]
 people=[dict(id=i+1,name=fake.name(),title=['Understanding market orders','Protecting your account','Reading a candlestick chart','A guide to recurring purchases','How deposits work','Exploring portfolio allocation'][i%6],text=fake.paragraph(nb_sentences=5)) for i in range(30)]
 return dict(page=page,state=STATES[page][0],is_pro=page in PRO_PAGES,rows=rows,all_rows=rows,records=records,schedules=schedules,people=people,candles=candles,asks=asks,bids=bids,total=round(sum(r['value'] for r in rows),2),owner=fake.name(),asset_image=load_image(assets_dir,sample_index),progress=47,message='',popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 # Buy is a normal instant-trade state, but a modal on asset detail.
 modal=state in MODALS and not (d['page']=='instant_trade' and state=='buy')
 d['popup_mode']='modal' if modal else PANELS.get(state);d['popup_visible']=modal
 if d['page']=='pro_orders' and state in {'open','closed','trades'}:d['records']=[r for r in d['records'] if (r['status']=='Pending' if state=='open' else r['type']=='Trade' if state=='trades' else r['status'] in {'Completed','Failed'})]
 if d['page']=='funding' and state=='crypto':d['rows']=[r for r in d['rows'] if r['symbol'] not in {'USDT','USDC','DAI'}]
 d['pointer_target']={'portfolio':'buy_assets','explore':'explore_filters','asset_detail':'asset_buy','instant_trade':'instant_review','recurring_orders':'recurring_create','pro_trade':'pro_order_entry_submit','pro_layouts':'save_workspace','pro_orders':'orders_cancel_all','funding':'funding_deposit','withdraw':'withdraw_review','security':'security_review','price_alerts':'create_alert'}.get(d['page'],'main_action') if state!='selected' else 'main_action'
 if state=='watchlist':d['rows']=[r for r in d['rows'] if r['favorite']]
 if state=='gainers':d['rows']=sorted([r for r in d['rows'] if r['change']>0],key=lambda r:-r['change'])
 if d['page']=='funding' and state=='cash':d['rows']=[dict(id=101,symbol='USD',name='US Dollar',price=1,amount=2500,value=2500,change=0,volume=0,favorite=False,eligible=False),dict(id=102,symbol='EUR',name='Euro',price=1.08,amount=1000,value=1080,change=0,volume=0,favorite=False,eligible=False)]
 if d['page']=='ledger' and state in {'deposits','withdrawals'}:d['records']=[r for r in d['records'] if r['type']==('Deposit' if state=='deposits' else 'Withdrawal')]
 if state=='empty':d['records']=[]
 if d['page']=='recurring_orders' and state in {'active','paused','failed'}:d['schedules']=[r for r in d['schedules'] if r['status'].lower()==state]
 if d['page']=='earn' and state=='eligible':d['rows']=[r for r in d['rows'] if r['eligible']]
 if d['page']=='learn' and state=='saved':d['people']=d['people'][::3]
 if d['page']=='learn' and state=='guides':d['people']=[p for p in d['people'] if 'guide' in p['title'].lower() or 'How' in p['title']]
 if state in {'loading','partial'}:d['message']='Simulated synchronization: some widgets are still rendering.'
 if state=='quote_expired':d['message']='The demo quote expired. Request a new preview.'
 return d
