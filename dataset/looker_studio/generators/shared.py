from __future__ import annotations
import copy,random
from pathlib import Path
from faker import Faker
STATES = {'reports': ['recent', 'owned', 'shared', 'selected', 'empty', 'create_menu', 'cookie_banner'], 'data_sources': ['all', 'owned', 'selected', 'credentials', 'refresh', 'delete_source', 'notification'], 'gallery': ['featured', 'marketing', 'sales', 'community', 'selected', 'template_preview', 'cookie_side'], 'report_view': ['overview', 'date_range', 'filtered', 'comparison', 'selected', 'share', 'advertisement'], 'report_edit': ['canvas', 'selected_chart', 'selected_scorecard', 'grid', 'multi_select', 'insert_menu', 'notification'], 'chart_setup': ['table', 'bar', 'time_series', 'pie', 'selected', 'metric_picker', 'filter_picker'], 'chart_style': ['default', 'colors', 'labels', 'axis', 'conditional', 'color_picker', 'notification'], 'report_filters': ['all', 'include', 'exclude', 'selected', 'empty', 'filter_editor', 'delete_filter'], 'theme_layout': ['default', 'dark', 'custom', 'landscape', 'portrait', 'theme_panel', 'notification'], 'report_pages': ['all', 'selected', 'hidden', 'navigation', 'reordered', 'rename_page', 'delete_page'], 'connectors': ['all', 'google', 'partner', 'searched', 'empty', 'connector_details', 'cookie_side'], 'bigquery': ['projects', 'datasets', 'tables', 'custom_query', 'query_error', 'authorize', 'notification'], 'google_sheets': ['spreadsheets', 'worksheet', 'range', 'header_options', 'selected', 'authorize', 'notification'], 'source_schema': ['all', 'dimensions', 'metrics', 'searched', 'selected', 'field_menu', 'credentials'], 'calculated_field': ['draft', 'valid', 'syntax_error', 'case_expression', 'aggregation', 'function_help', 'discard'], 'blend_data': ['left_join', 'inner_join', 'full_join', 'missing_key', 'selected', 'join_config', 'discard'], 'extract_data': ['configured', 'fields', 'filtered', 'refreshing', 'failed', 'schedule_panel', 'notification'], 'sharing': ['people', 'link', 'restricted', 'public', 'selected', 'invite', 'notification'], 'schedule_delivery': ['weekly', 'daily', 'monthly', 'custom', 'paused', 'schedule_dialog', 'notification'], 'version_history': ['all', 'named', 'selected', 'current', 'older', 'restore_version', 'notification']}
MODALS = {'discard', 'authorize', 'schedule_dialog', 'share', 'template_preview', 'delete_page', 'restore_version', 'credentials', 'delete_filter', 'rename_page', 'delete_source', 'invite'}
PANELS = {'create_menu': 'menu', 'insert_menu': 'menu', 'metric_picker': 'panel', 'filter_picker': 'panel', 'color_picker': 'panel', 'filter_editor': 'panel', 'theme_panel': 'panel', 'connector_details': 'panel', 'field_menu': 'menu', 'function_help': 'panel', 'join_config': 'panel', 'schedule_panel': 'panel', 'date_range': 'calendar', 'notification': 'notification', 'cookie_banner': 'cookie_banner', 'cookie_side': 'cookie_side'}
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None

def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES: raise ValueError(f'Unknown page: {page}')
 fake=Faker();fake.seed_instance(sample_index+101);rng=random.Random(sample_index+101)
 channels=['Organic Search','Direct','Paid Search','Referral','Organic Social','Email','Display','Paid Social']
 rows=[]
 for i in range(64):
  sessions=rng.randint(420,9200);conversions=round(sessions*rng.uniform(.018,.085));revenue=conversions*rng.randint(35,165)
  rows.append(dict(id=i,title=f'{channels[i%8]} · {fake.city()}',channel=channels[i%8],campaign=f'{fake.color_name()} / {fake.word().title()} {i+1}',sessions=sessions,users=round(sessions*.78),conversions=conversions,revenue=revenue,rate=round(conversions/sessions*100,2),owner=fake.name(),date=f'2026-11-{28-i%28:02d}'))
 fields=[dict(name=n,type=t,kind=k) for n,t,k in [('Date','Date','dimension'),('Campaign','Text','dimension'),('Country','Text','dimension'),('City','Text','dimension'),('Device category','Text','dimension'),('Source / Medium','Text','dimension'),('Channel','Text','dimension'),('Sessions','Number','metric'),('Total users','Number','metric'),('Conversions','Number','metric'),('Revenue','Currency','metric'),('Conversion rate','Percent','metric')]]
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'looker_studio'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(available_states=STATES[page],nav=list(STATES),page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',rows=rows,fields=fields,sample_index=sample_index,owner=fake.name(),workspace=fake.company(),asset_image=image,totals={k:sum(r[k] for r in rows) for k in ['sessions','users','conversions','revenue']})
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS
 if state=='empty':d['rows']=[]
 if state=='filtered':d['rows']=[r for r in d['rows'] if r['channel']=='Organic Search']
 if state=='searched':d['rows']=[r for r in d['rows'] if 'Search' in r['channel']]
 d['visible_fields']=[f for f in d['fields'] if state not in {'dimensions','metrics','searched'} or (state=='dimensions' and f['kind']=='dimension') or (state=='metrics' and f['kind']=='metric') or (state=='searched' and 'Sessions' in f['name'])]
 d['state_settings']={'View':state.replace('_',' ').title(),'Selection':'Multiple components' if state=='multi_select' else 'Single component' if 'selected' in state else 'No component','Chart display':'Pie' if state=='pie' else 'Bar' if state=='bar' else 'Time series' if state=='time_series' else 'Table','Navigation':'Hidden page' if state=='hidden' else 'Tabs' if state=='navigation' else 'Left navigation','Data access':'Public link' if state=='public' else 'Restricted','Comparison':'Previous period' if state=='comparison' else 'None'}
 d['chart_type']={'bar':'Bar chart','pie':'Pie chart','time_series':'Time series','table':'Table'}.get(state,'Table')
 d['connectors']=['BigQuery','Google Sheets','Google Analytics','Google Ads','Search Console','YouTube Analytics','Cloud SQL','File Upload','Extract Data','Search Ads 360','Display & Video 360','Campaign Manager 360'] if state!='partner' else ['Synthetic CRM connector','Synthetic warehouse connector','Synthetic social connector']
 if state=='searched':d['connectors']=['BigQuery']
 d['formula']="CASE WHEN Channel = 'Paid Search' THEN 'Paid' ELSE 'Organic / Other' END" if state=='case_expression' else 'SUM(Revenue)' if state=='aggregation' else 'SUM(Conversions) / SUM(Sessions' if state=='syntax_error' else 'SUM(Conversions) / SUM(Sessions)'
 d['state_message']={'syntax_error':'Invalid formula: expected a closing parenthesis.','query_error':'Query validation failed: missing_column was not found.','missing_key':'Join configuration incomplete: select the Campaign field in table 2.','failed':'Data extraction failed. Check source credentials before retrying.','valid':'Formula validated. Field is ready to save.','refreshing':'Refreshing extract. Previous data remains available.','public':'Anyone with the link can view this report.','paused':'Scheduled delivery is paused.'}.get(state,'All changes saved. Report data is up to date.')
 d['totals']={k:sum(r[k] for r in d['rows']) for k in ['sessions','users','conversions','revenue']}
 return d
