from __future__ import annotations
import copy,random,statistics
from pathlib import Path
from faker import Faker
STATES = {'home': ['recent', 'local', 'selected', 'empty', 'create_workflow', 'cookie_banner'], 'workflow_editor': ['configured', 'executed', 'running', 'error', 'selected', 'node_menu'], 'data_cleaning': ['raw', 'missing_values', 'imputed', 'filtered', 'selected', 'reset_dialog'], 'database_workflow': ['connected', 'query', 'joined', 'timeout', 'selected', 'connection_dialog'], 'model_training': ['split', 'training', 'scored', 'tuned', 'selected', 'model_details'], 'loop_workflow': ['configured', 'running', 'iteration_selected', 'completed', 'error', 'loop_settings'], 'node_repository': ['grid', 'list', 'tree', 'searched', 'selected', 'node_details'], 'node_configuration': ['reader', 'row_filter', 'column_filter', 'groupby', 'validation_error', 'advanced_panel'], 'output_table': ['data', 'row_selected', 'column_selected', 'filtered', 'missing', 'cell_details'], 'column_statistics': ['summary', 'numeric', 'categorical', 'missing', 'selected', 'statistics_help'], 'python_script': ['editor', 'executed', 'syntax_error', 'console', 'selected', 'environment_panel'], 'component_dashboard': ['overview', 'filtered', 'brush_selected', 'table_view', 'notification', 'cookie_side'], 'execution_log': ['all', 'warnings', 'errors', 'running', 'selected', 'clear_log_dialog'], 'flow_variables': ['all', 'strings', 'numbers', 'bound', 'selected', 'edit_variable'], 'component_layout': ['two_columns', 'stacked', 'tabs', 'selected', 'mobile', 'layout_help'], 'hub_browser': ['workflows', 'components', 'spaces', 'searched', 'selected', 'import_dialog'], 'extensions': ['available', 'installed', 'updates', 'searched', 'installing', 'license_dialog'], 'preferences': ['appearance', 'execution', 'python', 'network', 'saved', 'reset_preferences'], 'workflow_explorer': ['folders', 'list', 'selected', 'search', 'empty', 'rename_dialog'], 'deployment': ['configure', 'credentials', 'schedule', 'running', 'failed', 'deploy_dialog']}
MODALS = {'connection_dialog', 'license_dialog', 'edit_variable', 'reset_preferences', 'reset_dialog', 'import_dialog', 'rename_dialog', 'clear_log_dialog', 'create_workflow', 'deploy_dialog'}
PANELS = {'cookie_banner': 'cookie_banner', 'cookie_side': 'cookie_side', 'node_menu': 'menu', 'model_details': 'panel', 'loop_settings': 'panel', 'node_details': 'panel', 'advanced_panel': 'panel', 'cell_details': 'tooltip', 'statistics_help': 'panel', 'environment_panel': 'panel', 'notification': 'notification', 'layout_help': 'panel'}
FLOWS = {'workflow_editor': ['CSV Reader', 'Column Filter', 'Missing Value', 'Normalizer', 'GroupBy', 'Bar Chart', 'Table View', 'CSV Writer'], 'data_cleaning': ['CSV Reader', 'Row Filter', 'Missing Value', 'String Manipulation', 'Duplicate Row Filter', 'Column Rename', 'Statistics', 'CSV Writer'], 'database_workflow': ['DB Connector', 'DB Table Selector', 'DB Query Reader', 'CSV Reader', 'Joiner', 'GroupBy', 'DB Writer', 'Table View'], 'model_training': ['CSV Reader', 'Missing Value', 'Partitioning', 'Random Forest Learner', 'Random Forest Predictor', 'Scorer', 'ROC Curve', 'Model Writer'], 'loop_workflow': ['Table Creator', 'Chunk Loop Start', 'Row Filter', 'GroupBy', 'Math Formula', 'Loop End', 'Table View', 'CSV Writer']}
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None
NODE_NAMES=['CSV Reader','Excel Reader','DB Connector','Row Filter','Column Filter','Missing Value','Joiner','GroupBy','Sorter','Normalizer','Partitioning','Random Forest Learner','Random Forest Predictor','Scorer','Python Script','Bar Chart','Scatter Plot','Table View','String Manipulation','Math Formula','Loop Start','Loop End','CSV Writer','Color Manager']
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 fake=Faker();fake.seed_instance(910+sample_index);rng=random.Random(910+sample_index);rows=[]
 for i in range(64):
  units=rng.randint(2,45);price=rng.randint(15,180);cost=round(units*price*rng.uniform(.38,.76),2)
  rows.append(dict(id=i,name=fake.name(),company=fake.company(),city=fake.city(),region=['North','South','East','West'][i%4],category=['Hardware','Office','Services','Software'][i%4],units=units,price=price,revenue=units*price,cost=cost,margin=round(units*price-cost,2),missing=i%11==0,score=round(rng.uniform(.12,.96),3),date=f'2026-11-{28-i%28:02d}',workflow=fake.catch_phrase()))
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'knime'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index,owner=fake.name(),workspace=fake.company(),rows=rows,asset_image=image)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS;d['selected_id']=2 if state in {'selected','row_selected','brush_selected','iteration_selected','cell_details','node_menu'} else None
 if state=='empty':d['rows']=[]
 if state=='filtered':d['rows']=[r for r in d['rows'] if r['region']=='North']
 if state in {'search','searched'}:d['rows']=d['rows'][:18]
 if state=='strings':d['rows']=d['rows'][:12]
 names=FLOWS.get(d['page'],FLOWS['workflow_editor']);d['nodes']=[]
 icons=['description','filter_alt','healing','functions','group_work','bar_chart','table_chart','save']
 colors=['#f5d541','#f1c564','#e69c70','#b6a7d4','#9abeda','#8ec8b5','#83bfdd','#e6be8e']
 for i,name in enumerate(names):
  status='executed' if state in {'executed','completed','imputed','joined','scored','connected'} or i<2 else 'configured'
  if state in {'raw','missing_values','split'} and i>2:status='not configured'
  if state in {'running','training'} and i==3:status='running'
  if state in {'error','timeout'} and i==3:status='error'
  if state=='configured' and i>3:status='not configured'
  d['nodes'].append(dict(id=i,name=name,icon=icons[i],color=colors[i],x=30+(i%4)*190,y=45+(i//4)*195,status=status))
 d['edges']=[(i,i+1) for i in range(len(names)-1)]
 if d['page']=='model_training':d['edges']=[(0,1),(1,2),(2,3),(2,4),(3,4),(4,5),(4,6),(3,7)]
 if d['page']=='database_workflow':d['edges']=[(0,1),(1,2),(2,4),(3,4),(4,5),(5,6),(5,7)]
 d['repository']=NODE_NAMES if state!='searched' else [n for n in NODE_NAMES if 'Filter' in n]
 d['display_rows']=[r for r in d['rows'] if r['missing']] if state in {'missing','missing_values'} else d['rows']
 d['missing_visible']=state in {'raw','missing','missing_values'}
 d['columns']=[dict(name=n,type=t) for n,t in [('Customer','String'),('Region','String'),('Category','String'),('Units','Integer'),('Unit price','Double'),('Revenue','Double'),('Cost','Double'),('Margin','Double'),('Score','Double')]]
 d['totals']={k:round(sum(r[k] for r in d['rows']),2) for k in ['units','revenue','cost','margin']}
 d['groups']=[dict(name=c,total=sum(r['revenue'] for r in d['rows'] if r['category']==c),color=colors[i]) for i,c in enumerate(['Hardware','Office','Services','Software'])];d['group_max']=max([g['total'] for g in d['groups']] or [1]) or 1
 d['stats']=[dict(name=k,minimum=min([r[k] for r in d['rows']] or [0]),maximum=max([r[k] for r in d['rows']] or [0]),mean=round(statistics.mean([r[k] for r in d['rows']] or [0]),2)) for k in ['units','price','revenue','cost','margin','score']]
 d['logs']=[dict(id=i,level='ERROR' if i%13==0 else 'WARN' if i%7==0 else 'INFO',node=names[i%8],time=f'09:{i//60:02d}:{i%60:02d}',message='Missing values detected' if i%7==0 else 'Node output materialized successfully') for i in range(90)]
 if state=='warnings':d['logs']=[x for x in d['logs'] if x['level']=='WARN']
 if state=='errors':d['logs']=[x for x in d['logs'] if x['level']=='ERROR']
 d['extensions']=['KNIME Python Integration','KNIME JavaScript Views','KNIME Database Extension','KNIME Textprocessing','KNIME Deep Learning','KNIME Reporting','KNIME Statistics','KNIME File Handling','KNIME Excel Support','KNIME Image Processing','KNIME JSON Processing','KNIME REST Client','KNIME Geospatial Analytics','KNIME H2O Machine Learning','KNIME Web Analytics','KNIME Cloud Connectors']
 if state=='searched' and d['page']=='extensions':d['extensions']=['KNIME Python Integration','KNIME Python Scripting']
 d['message']={'error':'Execution failed at node 4: incompatible input column type.','timeout':'Database connection timed out. Check the connection settings.','validation_error':'A required column or path is missing.','syntax_error':'Python execution failed: SyntaxError on line 6.','failed':'Deployment failed: sample credentials have expired.','saved':'Preferences saved.','notification':'Workflow completed. Output tables are ready.','installing':'Installing selected extensions: 62% complete.'}.get(state,'All changes saved')
 d['script']='import knime.scripting.io as knio\nimport pandas as pd\n\ndf = knio.input_tables[0].to_pandas()\ndf["margin"] = df["revenue"] - df["cost"]\nknio.output_tables[0] = knio.Table.from_pandas(df)'
 if state=='syntax_error':d['script']=d['script'].replace('knio.output_tables[0] =','knio.output_tables[0] = =')
 d['script']=d['script'].replace(chr(92)+'n',chr(10))
 return d
