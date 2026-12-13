from __future__ import annotations
import copy,random,base64,mimetypes
from pathlib import Path
from faker import Faker
STATES={'overview': ['default', 'hide_balance', 'selected', 'loading', 'notifications', 'cookie_banner'], 'markets': ['all', 'favorites', 'gainers', 'loading', 'search', 'filters'], 'spot_trading': ['limit', 'market', 'stop_limit', 'partial', 'order_confirm', 'order_menu'], 'futures': ['positions', 'orders', 'isolated', 'partial', 'leverage', 'risk_notice'], 'convert': ['market', 'limit', 'reverse', 'loading', 'quote', 'expired'], 'wallet_overview': ['assets', 'allocation', 'hide_balance', 'loading', 'transfer', 'notifications'], 'spot_wallet': ['all', 'small_balances', 'selected', 'loading', 'deposit', 'withdraw'], 'transaction_history': ['deposits', 'withdrawals', 'transfers', 'loading', 'empty', 'export'], 'p2p': ['buy', 'sell', 'bank_transfer', 'loading', 'merchant', 'filters'], 'earn': ['flexible', 'locked', 'holdings', 'loading', 'subscribe', 'redeem'], 'launchpool': ['upcoming', 'ongoing', 'completed', 'loading', 'project', 'subscribe'], 'square': ['following', 'discover', 'selected', 'partial', 'post_menu', 'notifications'], 'rewards_hub': ['available', 'claimed', 'expired', 'loading', 'voucher', 'cookie_side'], 'campaigns': ['featured', 'trading', 'learning', 'partial', 'campaign', 'notifications'], 'security': ['overview', 'devices', 'activity', 'loading', 'remove_device', 'preferences'], 'api_management': ['keys', 'restrictions', 'selected', 'loading', 'create_key', 'delete_key']}
MODALS={'order_confirm','leverage','risk_notice','quote','transfer','withdraw','export','subscribe','redeem','voucher','remove_device','create_key','delete_key','preferences'}
PANELS={'notifications':'notification','cookie_banner':'cookie_banner','cookie_side':'cookie_side','filters':'panel','order_menu':'menu','merchant':'panel','project':'panel','post_menu':'menu','campaign':'panel','deposit':'panel','search':'suggestions'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 rng=random.Random(sample_index);fake=Faker();fake.seed_instance(sample_index)
 coins=[('BTC','Bitcoin',64000),('ETH','Ethereum',3200),('BNB','BNB',580),('SOL','Solana',145),('XRP','XRP',.61),('ADA','Cardano',.42),('AVAX','Avalanche',28),('LINK','Chainlink',14),('DOT','Polkadot',6),('LTC','Litecoin',78),('ATOM','Cosmos',7),('NEAR','NEAR',4.5),('UNI','Uniswap',8),('AAVE','Aave',120),('ARB','Arbitrum',.75),('OP','Optimism',1.8)]
 rows=[]
 for i,(symbol,name,price) in enumerate(coins):
  amount=round(rng.uniform(.2,8),4);change=round(rng.uniform(-7,9),2)
  rows.append(dict(id=i+1,symbol=symbol,name=name,price=price,change=change,volume=rng.randint(1000000,900000000),amount=amount,value=round(price*amount,2),favorite=i%3==0,apr=round(rng.uniform(.5,7),2)))
 candles=[];previous=64000
 for i in range(64):
  close=round(previous+rng.uniform(-230,230),2);high=round(max(previous,close)+rng.uniform(30,120),2);low=round(min(previous,close)-rng.uniform(30,120),2)
  candles.append(dict(open=previous,close=close,high=high,low=low,volume=rng.randint(10,90)));previous=close
 asks=[dict(price=round(64000+(i+1)*.5,2),amount=round(.04+(i%8)*.012,5),depth=20+i*3) for i in range(22)]
 bids=[dict(price=round(64000-(i+1)*.5,2),amount=round(.03+(i%9)*.014,5),depth=20+i*3) for i in range(22)]
 history=[dict(id=i+1,date=f'2026-11-{30-i%28:02d} 09:{i%60:02d}',kind=['deposits','withdrawals','transfers'][i%3],symbol=rows[i%16]['symbol'],amount=round(.05+i*.007,4),status=['Completed','Processing','Pending'][i%3],reference=f'DEMO-{i+1:06d}') for i in range(64)]
 merchants=[dict(id=i+1,name=fake.user_name(),completion=round(rng.uniform(96,100),2),orders=rng.randint(100,5000),price=round(1+rng.uniform(-.01,.01),4),available=rng.randint(500,20000),method=['Bank transfer','Wise','SEPA'][i%3]) for i in range(30)]
 posts=[dict(id=i+1,name=fake.name(),title=['Market structure notes','Understanding order types','Community research digest','Security checklist','Trading tools explained'][i%5],text=fake.paragraph(nb_sentences=4)) for i in range(28)]
 if assets_dir is None:
  try:
   from social_media.common.media_generator import ASSETS_ROOT
   assets_dir=ASSETS_ROOT
  except ImportError:assets_dir=Path(__file__).resolve().parents[3]/'assets/binance'
 folder=Path(assets_dir);images=sorted(p for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if folder.is_dir() else [];image=None
 if images:
  p=images[sample_index%len(images)];image='data:'+str(mimetypes.guess_type(p)[0] or 'image/jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
 return dict(page=page,state=STATES[page][0],rows=rows,all_rows=rows,candles=candles,asks=asks,bids=bids,history=history,merchants=merchants,posts=posts,total=round(sum(r['value'] for r in rows),2),owner=fake.name(),asset_image=image,progress=43,message='',sample_index=sample_index,popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action')
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS
 if d['page']=='transaction_history' and state in {'deposits','withdrawals','transfers'}:d['history']=[r for r in d['history'] if r['kind']==state]
 if d['page']=='square' and state=='following':d['posts']=d['posts'][::2]
 if state=='favorites':d['rows']=[r for r in d['rows'] if r['favorite']]
 if state=='gainers':d['rows']=sorted([r for r in d['rows'] if r['change']>0],key=lambda r:-r['change'])
 if state=='small_balances':d['rows']=[r for r in d['rows'] if r['value']<100]
 if state=='empty':d['history']=[]
 if state=='bank_transfer':d['merchants']=[m for m in d['merchants'] if m['method']=='Bank transfer']
 if state in {'loading','partial'}:d['message']='Simulated synchronization: partial data is available.'
 if state=='expired':d['message']='This demo quote or promotion has expired. Refresh to continue.'
 return d
