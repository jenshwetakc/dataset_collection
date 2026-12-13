from __future__ import annotations
import copy,random,statistics
from pathlib import Path
from faker import Faker
STATES = {'home': ['recent', 'bookmarks', 'selected', 'empty', 'partial', 'new_menu'], 'collection_browser': ['all', 'pinned', 'selected', 'searched', 'loading', 'move_dialog'], 'dashboard_view': ['overview', 'filtered', 'selected', 'partial', 'refreshing', 'filter_popover'], 'dashboard_edit': ['layout', 'add_question', 'text_card', 'selected', 'unsaved', 'save_dialog'], 'question_builder': ['data', 'filtered', 'summarized', 'custom_column', 'running', 'filter_editor'], 'join_editor': ['left_join', 'inner_join', 'multiple_keys', 'invalid_key', 'partial', 'join_picker'], 'sql_editor': ['query', 'parameterized', 'results', 'running', 'error', 'snippet_panel'], 'question_results': ['table', 'bar', 'line', 'selected', 'partial', 'drill_menu'], 'visualization_settings': ['display', 'axes', 'colors', 'labels', 'table_columns', 'chart_panel'], 'data_browser': ['databases', 'tables', 'models', 'selected', 'syncing', 'database_picker'], 'model_editor': ['definition', 'metadata', 'calculated', 'selected', 'persisting', 'model_save'], 'metric_detail': ['definition', 'trend', 'breakout', 'selected', 'loading', 'metric_editor'], 'search': ['all', 'dashboards', 'questions', 'searched', 'empty', 'search_filters'], 'document_editor': ['document', 'editing', 'question_embed', 'selected', 'rendering', 'insert_menu'], 'subscriptions': ['email', 'slack', 'scheduled', 'paused', 'sending', 'subscription_dialog'], 'alerts': ['all', 'threshold', 'no_results', 'selected', 'loading', 'alert_dialog'], 'admin_databases': ['connections', 'details', 'sync', 'failed', 'partial', 'add_database'], 'admin_people': ['people', 'groups', 'invited', 'selected', 'loading', 'invite_person'], 'admin_permissions': ['data', 'collections', 'restricted', 'selected', 'unsaved', 'permission_dialog'], 'admin_data_model': ['tables', 'fields', 'semantic_types', 'visibility', 'scanning', 'field_dialog'], 'query_activity': ['all', 'running', 'slow', 'failed', 'selected', 'cancel_query'], 'embedding': ['public_link', 'static', 'interactive', 'parameters', 'partial', 'embed_dialog'], 'trash': ['all', 'questions', 'dashboards', 'selected', 'empty', 'restore_dialog'], 'table_detail': ['rows', 'metadata', 'filtered', 'selected', 'loading', 'column_details']}
MODALS = {'cancel_query', 'model_save', 'add_database', 'move_dialog', 'alert_dialog', 'save_dialog', 'embed_dialog', 'permission_dialog', 'restore_dialog', 'field_dialog', 'subscription_dialog', 'invite_person'}
PANELS = {'new_menu': 'menu', 'filter_popover': 'panel', 'filter_editor': 'panel', 'join_picker': 'panel', 'snippet_panel': 'panel', 'drill_menu': 'menu', 'chart_panel': 'panel', 'database_picker': 'panel', 'column_details': 'panel', 'metric_editor': 'panel', 'search_filters': 'panel', 'insert_menu': 'menu'}
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None

def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 fake=Faker();fake.seed_instance(2210+sample_index);rng=random.Random(2210+sample_index)
 products=[dict(id=i+1,name=f'{["Alpine","Slate","Studio","Arc","Orbit","Cedar"][i%6]} {["Desk Lamp","Travel Bag","Notebook","Laptop Stand"][i%4]}',category=['Home','Travel','Office','Electronics'][i%4],price_cents=rng.randint(1500,22000)) for i in range(24)]
 people=[dict(id=i+1,name=fake.name(),email=f'customer{i+1}@example.test',city=fake.city(),state=['CA','NY','TX','WA'][i%4]) for i in range(32)]
 rows=[]
 for i in range(96):
  product=products[(i*5+i//7)%24];person=people[(i*7+i//4)%32];qty=rng.randint(1,5);gross=product['price_cents']*qty;discount=round(gross*.05) if i%5==0 else 0;status=['Shipped','Completed','Processing','Cancelled'][rng.randrange(4)];total=0 if status=='Cancelled' else gross-discount
  rows.append(dict(id=i+1001,product_id=product['id'],customer_id=person['id'],product=product['name'],customer=person['name'],state=person['state'],category=product['category'],quantity=qty,subtotal_cents=gross,discount_cents=discount,total_cents=total,total=total/100,status=status,day=i%28+1,date=f'2026-11-{i%28+1:02d}',owner=fake.name(),title=fake.catch_phrase()))
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'metabase'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index,owner=fake.name(),workspace=fake.company(),rows=rows,products=products,people=people,asset_image=image)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS;d['selected_id']=1003 if state=='selected' else None
 if state=='empty':d['rows']=[]
 if state=='filtered':d['rows']=[r for r in d['rows'] if r['state']=='CA']
 if state=='parameterized':d['rows']=[r for r in d['rows'] if r['state']=='CA']
 if state=='searched':d['rows']=d['rows'][:18]
 d['total_cents']=sum(r['total_cents'] for r in d['rows']);d['revenue']=d['total_cents']/100;d['average_order']=round(d['revenue']/max(1,len(d['rows'])),2);d['customer_count']=len({r['customer_id'] for r in d['rows']})
 d['groups']=[dict(name=c,total_cents=sum(r['total_cents'] for r in d['rows'] if r['category']==c),color=['#509ee3','#88bf4d','#a989c5','#ef8c8c'][i]) for i,c in enumerate(['Home','Travel','Office','Electronics'])]
 d['group_max']=max([g['total_cents'] for g in d['groups']] or [1]) or 1
 d['daily']=[dict(day=n,total_cents=sum(r['total_cents'] for r in d['rows'] if r['day']==n)) for n in range(1,29)];d['daily_max']=max([g['total_cents'] for g in d['daily']] or [1]) or 1
 d['loading']=state in {'loading','partial','refreshing','running','rendering','syncing','scanning','persisting','sending'};d['partial']=state=='partial'
 d['progress']=38 if state=='partial' else 62
 d['sql']='SELECT category, SUM(total) AS revenue\nFROM orders\nGROUP BY category\nORDER BY revenue DESC'
 if state=='parameterized':d['sql']='SELECT * FROM orders WHERE state = {{state}}'
 if state=='error':d['sql']='SELECT missing_column FROM orders'
 d['message']={'error':'Column missing_column does not exist.','invalid_key':'Select compatible join keys before visualizing.','failed':'Operation failed. Check the source connection or query log.','unsaved':'You have unsaved changes.'}.get(state,'')
 if state=='parameterized':
  d['sql']='SELECT category, SUM(total) AS revenue FROM orders WHERE state = {{state}} GROUP BY category'
 d['embed_code']='<iframe src="https://metabase-demo.local/embed/dashboard/demo" width="100%" height="600"></iframe>'
 if state=='interactive':d['embed_code']='<metabase-dashboard dashboard-id="demo" with-title="true"></metabase-dashboard>'
 d['sql']=d['sql'].replace(chr(92)+'n',chr(10))
 return d
