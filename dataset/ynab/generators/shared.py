from __future__ import annotations
import base64,copy,mimetypes,random
from pathlib import Path
STATES={'pricing': ['annual', 'monthly', 'comparison', 'faq_expanded', 'cookie_banner', 'currency_panel'], 'features': ['overview', 'targets', 'sharing', 'selected', 'feature_panel', 'notification'], 'free_trial': ['intro', 'email_entered', 'selected', 'validation_error', 'terms_dialog', 'reminder_panel'], 'pricing_faq': ['all', 'searched', 'expanded', 'no_results', 'support_panel', 'cookie_corner'], 'gift': ['annual', 'recipient', 'selected', 'validation_error', 'gift_preview', 'confirmation_dialog'], 'college': ['overview', 'enrollment', 'selected', 'submitted', 'upload_panel', 'verification_dialog'], 'onboarding': ['welcome', 'accounts', 'categories', 'selected', 'account_dialog', 'tour_panel'], 'plan': ['overview', 'selected', 'underfunded', 'overspent', 'move_money', 'category_menu'], 'accounts': ['all', 'selected', 'unlinked', 'connection_error', 'add_account', 'reconcile_dialog'], 'register': ['all', 'selected', 'uncleared', 'searched', 'transaction_panel', 'delete_dialog'], 'targets': ['overview', 'selected', 'monthly', 'completed', 'target_panel', 'snooze_dialog'], 'reflect': ['breakdown', 'trends', 'net_worth', 'selected', 'report_filters', 'export_dialog'], 'subscription': ['annual', 'monthly', 'trial', 'payment_failed', 'billing_panel', 'cancel_dialog'], 'together': ['overview', 'selected', 'pending', 'empty', 'invite_dialog', 'member_menu'], 'settings': ['profile', 'preferences', 'notifications', 'selected', 'privacy_panel', 'save_dialog'], 'help': ['topics', 'searched', 'article', 'no_results', 'chat_panel', 'feedback_dialog']}
PUBLIC={'features', 'gift', 'free_trial', 'pricing_faq', 'pricing', 'college'}
MODALS={'terms_dialog','confirmation_dialog','verification_dialog','account_dialog','reconcile_dialog','delete_dialog','snooze_dialog','export_dialog','cancel_dialog','invite_dialog','save_dialog','feedback_dialog'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 if assets_dir is None:
  from social_media.common.media_generator import ASSETS_ROOT
  root=Path(ASSETS_ROOT)/'ynab'
 else:
  root=Path(assets_dir).expanduser()
  if not root.is_dir():raise ValueError(f'Assets directory does not exist: {root}')
 files=sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if root.is_dir() else []
 image=None
 if files:
  p=files[sample_index%len(files)];image=f'data:{mimetypes.guess_type(p.name)[0]};base64,'+base64.b64encode(p.read_bytes()).decode()
 names=['Rent','Groceries','Electricity','Internet','Transit','Phone','Insurance','Dining out','Coffee','Household','Clothing','Health','Emergency fund','Travel','Gifts','Learning','Home maintenance','Annual subscriptions','Car repairs','Pet care','Weekend activities','New laptop','Moving costs','Next month']
 rng=random.Random(sample_index+41)
 rows=[]
 for i,name in enumerate(names):
  assigned=[1450,480,95,45,70,35,120,90,25,60,45,80,250,180,50,35,75,110,95,40,60,90,100,200][i]
  spent=round(assigned*(.2+(i%5)*.13),2)
  rows.append(dict(id=i,name=name,assigned=assigned,activity=-spent,available=round(assigned-spent,2),target=assigned+40,progress=min(100,int(assigned/(assigned+40)*100)),payee=['Green Market','City Transit','Corner Cafe','Utility Company','Bookshop','Local Pharmacy'][i%6],amount=round(rng.uniform(8,110),2),date=f'2026-11-{17-i%17:02d}',cleared=i%3!=0,selected=False))
 accounts=[dict(id=i,name=n,kind=k,balance=b) for i,(n,k,b) in enumerate([('Everyday Checking','Checking',3840.25),('Rainy Day Savings','Savings',8260.00),('Everyday Card','Credit card',-650.80),('Travel Savings','Savings',1450.00),('Cash Wallet','Cash',85.00),('Home Loan','Loan',-132000.00)])]
 return dict(faqs=[{'q': 'Can I try before subscribing?', 'a': 'The direct YNAB signup offers a 34-day trial without entering a credit card. This simulation does not create an account.'}, {'q': 'How are the plans billed?', 'a': 'The annual example is $109 USD per year; the monthly example is $14.99 USD per month, before applicable tax. Prices were checked on November 17, 2026.'}, {'q': 'Can I plan with my household?', 'a': 'Subscription sharing supports a group of up to six people in total. Each person can maintain their own plan.'}, {'q': 'What happens when the trial ends?', 'a': 'For a trial started directly with YNAB, continuing requires choosing a subscription. App-store terms can differ.'}, {'q': 'Is there a college option?', 'a': 'The official site describes an extended student trial with enrollment verification. Demo uploads here are not sent anywhere.'}, {'q': 'Which account connections are available?', 'a': 'Availability depends on institution and region. Manual entry and file import are alternative workflows.'}, {'q': 'Can I choose another currency?', 'a': 'A plan can use a chosen currency. This fixture displays USD and does not calculate exchange rates.'}, {'q': 'Can I change my plan?', 'a': 'The synthetic subscription screen shows monthly, annual and cancellation states without changing a real subscription.'}, {'q': 'Where can I learn the method?', 'a': 'Explore the guide and workshop examples in this pack, or visit the official YNAB help resources.'}, {'q': 'What data is used in this demo?', 'a': 'All balances, transactions, names and payment placeholders are fictional; no live accounts are connected.'}, {'q': 'Can I import a file?', 'a': 'The import scenario demonstrates file selection and review. It does not upload or parse a bank statement.'}, {'q': 'How do I get help?', 'a': 'The help page includes search, article and conversation states for screenshot diversity.'}],page=page,state=STATES[page][0],sample_index=sample_index,rows=rows,accounts=accounts,asset_image=image,public=page in PUBLIC,popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',query='',notification=None,annual_price='109',monthly_price='14.99',annual_monthly='9.08')
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 d['popup_mode']='modal' if state in MODALS else 'cookie' if state.startswith('cookie_') else 'notification' if state=='notification' else 'menu' if state.endswith('_menu') else 'panel' if state.endswith('_panel') or state in {'gift_preview','move_money','add_account','report_filters'} else None
 d['popup_visible']=state in MODALS
 if state=='empty':d['accounts']=[]
 if state=='selected':d['rows'][1]['selected']=True
 if state=='underfunded':d['rows']=[x for x in d['rows'] if x['assigned']<x['target']][:12]
 if state=='overspent':
  d['rows']=d['rows'][:4]
  for x in d['rows']:x['activity']=-(x['assigned']+25);x['available']=-25
 if state=='uncleared':d['rows']=[x for x in d['rows'] if not x['cleared']]
 if state=='searched':d['query']='target';d['rows']=[x for x in d['rows'] if x['id']%3==0]
 if state=='no_results':d['query']='no matching resource';d['rows']=[]
 if state=='completed':
  for x in d['rows']:x['assigned']=x['target'];x['progress']=100
 if state=='notification':d['notification']='Your changes were saved to this demo plan.'
 return d
