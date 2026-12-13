from __future__ import annotations
import copy,random,statistics
from pathlib import Path
from faker import Faker
STATES = {'workspace_home': ['recent', 'owned', 'shared', 'selected', 'empty', 'notebook_menu'], 'notebook_editor': ['editing', 'selected_cell', 'running', 'error', 'collapsed', 'cell_menu'], 'chart_cell': ['bar', 'line', 'scatter', 'selected', 'color_settings', 'chart_menu'], 'data_table': ['data', 'filtered', 'sorted', 'selected', 'missing', 'column_menu'], 'sql_cell': ['query', 'running', 'results', 'syntax_error', 'parameterized', 'connection_picker'], 'file_attachments': ['files', 'selected', 'csv_preview', 'uploading', 'failed', 'replace_file'], 'database_connections': ['all', 'connected', 'schema', 'failed', 'read_only', 'new_connection'], 'inputs_explorer': ['select', 'range', 'checkboxes', 'search', 'filtered', 'input_menu'], 'dependency_minimap': ['all', 'focused', 'upstream', 'downstream', 'circular_error', 'dependency_help'], 'markdown_article': ['article', 'editing', 'code_block', 'table', 'selected', 'cookie_banner'], 'dashboard_view': ['overview', 'filtered', 'selected', 'table_view', 'notification', 'ad_notification'], 'notebook_search': ['all', 'notebooks', 'people', 'searched', 'empty', 'search_filters'], 'collections': ['grid', 'list', 'opened', 'selected', 'empty', 'create_collection'], 'team_members': ['members', 'viewers', 'invited', 'selected', 'activity', 'invite_member'], 'notebook_history': ['all', 'named', 'selected', 'comparison', 'restored', 'restore_version'], 'publish_settings': ['private', 'public', 'unlisted', 'selected_cells', 'password', 'publish_dialog'], 'embed_export': ['iframe', 'runtime', 'react', 'selected_cells', 'image', 'export_dialog'], 'schedule_runs': ['all', 'running', 'success', 'failed', 'paused', 'schedule_dialog'], 'ai_assistant': ['welcome', 'conversation', 'code_suggestion', 'error', 'selected', 'assistant_settings'], 'account_settings': ['profile', 'workspace', 'notifications', 'security', 'saved', 'delete_dialog']}
EXTRA_STATES = {'program_cells': ['javascript', 'typescript', 'expression', 'html', 'markdown', 'program_error'], 'notebook_imports': ['named', 'aliased', 'version_locked', 'overridden', 'missing_export', 'import_picker'], 'sharing_access': ['private', 'public', 'unlisted', 'team_edit', 'specific_people', 'share_dialog'], 'comments_threads': ['collapsed', 'expanded', 'reply', 'mentioned', 'locked', 'comment_menu'], 'collection_browser': ['contents', 'nested', 'ordered', 'selected', 'related', 'collection_settings'], 'tinker_recovery': ['viewing', 'tinker', 'temporary_changes', 'offline', 'reconnected', 'fork_dialog']}
STATES.update(EXTRA_STATES)
MODALS = {'schedule_dialog', 'publish_dialog', 'create_collection', 'restore_version', 'invite_member', 'new_connection', 'delete_dialog', 'export_dialog', 'replace_file'}
PANELS = {'notebook_menu': 'menu', 'cell_menu': 'menu', 'chart_menu': 'menu', 'column_menu': 'menu', 'connection_picker': 'panel', 'input_menu': 'menu', 'dependency_help': 'panel', 'cookie_banner': 'cookie_banner', 'notification': 'notification', 'ad_notification': 'ad_notification', 'search_filters': 'panel', 'assistant_settings': 'panel'}
MODALS.update({'share_dialog','fork_dialog'})
PANELS.update({'import_picker':'panel','comment_menu':'menu','collection_settings':'panel'})
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None

def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 fake=Faker();fake.seed_instance(1840+sample_index);rng=random.Random(1840+sample_index);rows=[]
 for i in range(84):
  rides=rng.randint(140,2100);fare=rng.randint(150,350)/100
  rows.append(dict(id=i,route=['Harbor','Civic','Garden','University'][i%4],day=i%7+1,district=['North','Central','South'][i%3],rides=rides,delay=round(rng.uniform(0,18),1),fare=fare,revenue=round(rides*fare,2),name=fake.name(),city=fake.city(),title=fake.catch_phrase(),date=f'2026-11-{28-i%28:02d}',missing=i%17==0))
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'observable'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index,owner=fake.name(),workspace=fake.company(),rows=rows,asset_image=image)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS
 d['selected_id']=2 if state in {'selected','selected_cell','selected_cells','focused','upstream','downstream'} else None
 if state=='empty':d['rows']=[]
 if state=='filtered':d['rows']=[r for r in d['rows'] if r['district']=='Central']
 if state in {'searched','search'}:d['rows']=d['rows'][:18]
 if d['page']=='inputs_explorer' and state=='range':d['rows']=[r for r in d['rows'] if r['delay']<=9]
 if d['page']=='inputs_explorer' and state=='checkboxes':d['rows']=[r for r in d['rows'] if r['route'] in ['Harbor','Civic']]
 if d['page']=='inputs_explorer' and state=='search':d['rows']=[r for r in base['rows'] if r['district']=='Central']
 if state=='parameterized':d['rows']=[r for r in d['rows'] if r['district']=='Central']
 if state=='sorted':d['rows']=sorted(d['rows'],key=lambda r:r['rides'],reverse=True)
 d['view_rows']=[r for r in d['rows'] if r['missing']] if state=='missing' else d['rows']
 d['total_rides']=sum(r['rides'] for r in d['rows']);d['total_revenue']=round(sum(r['revenue'] for r in d['rows']),2);d['mean_delay']=round(statistics.mean([r['delay'] for r in d['rows']] or [0]),2)
 d['groups']=[dict(name=route,total=sum(r['rides'] for r in d['rows'] if r['route']==route),color=['#4269d0','#efb118','#ff725c','#6cc5b0'][i]) for i,route in enumerate(['Harbor','Civic','Garden','University'])];d['group_max']=max([g['total'] for g in d['groups']] or [1]) or 1
 d['daily']=[dict(day=day,total=sum(r['rides'] for r in d['rows'] if r['day']==day)) for day in range(1,8)];d['daily_max']=max([g['total'] for g in d['daily']] or [1]) or 1
 d['code']='Plot.plot({\n  y: {grid: true, label: "Rides"},\n  marks: [Plot.barY(summary, {x: "route", y: "rides", fill: "route"})]\n})'
 if state=='error':d['code']='Plot.barY(missingSummary, {x: "route", y: "rides"})'
 d['sql']='SELECT route, SUM(rides) AS rides\nFROM transit\nGROUP BY route\nORDER BY rides DESC'
 if state=='syntax_error':d['sql']='SELECT route, SUM(rides) AS rides\nFORM transit GROUP BY route'
 if state=='parameterized':d['sql']="SELECT * FROM transit WHERE district = $district"
 d['cells']=[dict(id=i,name=name,kind=kind,icon=icon) for i,(name,kind,icon) in enumerate([('intro','Markdown','notes'),('transit','FileAttachment','attach_file'),('district','Input','tune'),('filtered','JavaScript','code'),('summary','SQL','storage'),('chart','Chart','bar_chart'),('details','Data table','table_chart'),('caption','Markdown','notes')])]
 d['files']=['transit.csv','route_lookup.csv','districts.json','readme.md','notebook-thumbnail.png','service_calendar.xlsx','metadata.json','fare_zones.csv','daily_totals.csv','sources.txt','weekend.csv','accessibility-notes.md']
 d['input_code']='viewof district = Inputs.select(["All districts", "North", "Central", "South"])'
 if state=='range':d['input_code']='viewof maxDelay = Inputs.range([0, 18], {value: 9, step: 1})'
 if state=='checkboxes':d['input_code']='viewof routes = Inputs.checkbox(["Harbor", "Civic", "Garden", "University"], {value: ["Harbor", "Civic"]})'
 if state=='search':d['input_code']='viewof search = Inputs.search(transit, {query: "Central"})'
 d['graph_nodes']=[dict(c,x=35+(c['id']%4)*215,y=55+(c['id']//4)*215) for c in d['cells']]
 d['edges']=[(1,3),(2,3),(3,4),(4,5),(3,6),(5,7),(0,7)]
 if state=='circular_error':d['edges'].append((5,4))
 d['embed_code']='<iframe width="100%" height="480" title="Transit chart" src="https://observable-demo.local/embed/transit-week?cells=chart"></iframe>'
 if state=='runtime':d['embed_code']='import {Runtime, Inspector} from "@observablehq/runtime";\n// Synthetic module path; replace with your notebook export.\nimport define from "./transit-week.js";\nnew Runtime().module(define, Inspector.into(document.body));'
 if state=='react':d['embed_code']='// Synthetic React integration example\nuseEffect(() => {\n  const runtime = new Runtime();\n  runtime.module(define, Inspector.into(ref.current));\n  return () => runtime.dispose();\n}, []);'
 d['embed_code']=d['embed_code'].replace(chr(92)+'n',chr(10))
 d['message']={'error':'ReferenceError: missingSummary is not defined.','syntax_error':'SQL parser error near FORM. Expected FROM.','failed':'Operation failed. Inspect the synthetic log and retry.','circular_error':'Circular dependency: chart → summary → chart.','saved':'Settings saved.','uploading':'Uploading transit.csv: 62% complete.','running':'Evaluating cells. Downstream outputs are pending.','notification':'Notebook changes saved and collaborators notified.','restored':'The selected notebook version was restored.'}.get(state,'All changes saved')
 if d['page']=='ai_assistant' and state=='error':d['message']='Synthetic assistant request failed. No external request was sent.'
 d['new_program']={'javascript':'const totalRides = d3.sum(transit, d => d.rides);\ndisplay(totalRides);','typescript':'const totalRides: number = d3.sum(transit, d => d.rides);\ndisplay(totalRides);','expression':'d3.sum(transit, d => d.rides)','html':'<h2>Transit report</h2>\n<p>Current ride total: ${totalRides}</p>','markdown':'## Transit report\nThe current view contains ${totalRides} generated rides.','program_error':'const totalRides = d3.sum(missingTransit, d => d.rides);\ndisplay(totalRides);'}.get(state,'const totalRides = d3.sum(transit, d => d.rides);\ndisplay(totalRides);')
 d['import_code']='import {chart} from "@demo/transit-chart"'
 if state=='aliased':d['import_code']='import {chart as transitChart} from "@demo/transit-chart"'
 if state=='version_locked':d['import_code']='import {chart} from "@demo/transit-chart@42"'
 if state=='overridden':d['import_code']='import {chart} with {transit as data} from "@demo/transit-chart"'
 if state=='missing_export':d['import_code']='import {missingCell} from "@demo/transit-chart"'
 d['comments']=[dict(id=r['id'],name=r['name'],text=['Can we compare weekday demand by route?','The dataset is synthetic; please keep that note visible.','The Central filter now matches the chart and the table.','Could we add an accessible description?'][r['id']%4],date=r['date']) for r in d['rows'][:18]]
 d['extra_notice']={'temporary_changes':'Making temporary changes. Fork to keep a copy.','offline':'Unable to save changes. Edits are held locally in this simulated state.','reconnected':'Connection restored. Changes saved.','program_error':'ReferenceError: missingTransit is not defined.','missing_export':'The requested notebook does not export missingCell.'}.get(state,'')
 d['code']=d['code'].replace(chr(92)+'n',chr(10));d['sql']=d['sql'].replace(chr(92)+'n',chr(10))
 return d
