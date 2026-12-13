from __future__ import annotations
import copy,random,math
from pathlib import Path
from faker import Faker
STATES = {'projects': ['all', 'stories', 'visualizations', 'selected', 'empty', 'project_menu'], 'template_gallery': ['all', 'change_over_time', 'hierarchy', 'searched', 'template_details', 'cookie_side'], 'visualization_editor': ['bar', 'line', 'area', 'donut', 'selected', 'settings_panel'], 'data_grid': ['wide', 'long', 'cell_selected', 'missing_values', 'read_only', 'column_menu'], 'column_bindings': ['labels_values', 'color_group', 'size_field', 'unbound', 'invalid_type', 'binding_picker'], 'data_import': ['upload', 'paste', 'google_sheet', 'linked', 'import_error', 'replace_confirm'], 'bar_chart_race': ['start', 'playing', 'paused', 'end', 'selected', 'playback_settings'], 'scatter_plot': ['all', 'filtered', 'bubble_size', 'log_scale', 'selected', 'point_popup'], 'projection_map': ['regions', 'points', 'zoomed', 'selected', 'legend', 'region_panel'], 'hierarchy_editor': ['treemap', 'sunburst', 'packed', 'drilled', 'selected', 'node_popup'], 'network_editor': ['network', 'sankey', 'filtered', 'selected', 'labels', 'node_panel'], 'story_editor': ['slide_one', 'slide_two', 'basic_slide', 'annotated', 'reordered', 'add_slide'], 'story_present': ['cover', 'chart_slide', 'comparison', 'mobile', 'full_bleed', 'cookie_banner'], 'publish_embed': ['draft', 'published', 'responsive', 'fixed_size', 'password', 'publish_dialog'], 'export_download': ['image', 'svg', 'html', 'video', 'exporting', 'download_ready'], 'accessibility': ['description', 'table_alternative', 'keyboard', 'contrast', 'missing_description', 'help_panel'], 'team_workspace': ['members', 'projects', 'invited', 'selected', 'notification', 'invite_dialog'], 'account_settings': ['profile', 'branding', 'notifications', 'privacy', 'saved', 'delete_dialog']}
MODALS = {'replace_confirm', 'publish_dialog', 'invite_dialog', 'delete_dialog', 'add_slide'}
PANELS = {'project_menu': 'menu', 'template_details': 'panel', 'cookie_side': 'cookie_side', 'settings_panel': 'panel', 'column_menu': 'menu', 'binding_picker': 'panel', 'playback_settings': 'panel', 'point_popup': 'tooltip', 'region_panel': 'panel', 'node_popup': 'tooltip', 'node_panel': 'panel', 'cookie_banner': 'cookie_banner', 'download_ready': 'notification', 'help_panel': 'panel', 'notification': 'notification'}
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None
PALETTE=['#e65d88','#3488ab','#efb843','#735fb3','#5aab92','#e6864d']
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 fake=Faker();fake.seed_instance(620+sample_index);rng=random.Random(620+sample_index)
 rows=[]
 for i in range(54):
  start=rng.randint(18,75);values=[min(98.5,round(start*(1+j*rng.uniform(.03,.14)),1)) for j in range(8)]
  rows.append(dict(id=i,name=fake.city(),region=['Europe','Asia','Americas','Africa','Oceania','Middle East'][i%6],values=values,value=values[-1],x=rng.randint(12,95),y=rng.randint(12,95),size=rng.randint(5,18),color=PALETTE[i%6],owner=fake.name(),title=fake.catch_phrase(),date=f'2026-11-{28-i%28:02d}'))
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'flourish'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index,owner=fake.name(),workspace=fake.company(),rows=rows,years=list(range(2019,2027)),asset_image=image,palette=PALETTE)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS
 d['kind']={'bar':'bar','line':'line','area':'area','donut':'donut','treemap':'treemap','sunburst':'donut','packed':'bubble','sankey':'sankey'}.get(state,{'scatter_plot':'scatter','projection_map':'map','hierarchy_editor':'treemap','network_editor':'network','bar_chart_race':'race','story_present':'line','story_editor':'line'}.get(d['page'],'bar'))
 d['year_index']=0 if state=='start' else 7 if state=='end' else 4 if state=='paused' else 2 if state=='playing' else 7
 if state=='empty':d['rows']=[]
 if state in {'filtered','change_over_time'}:d['rows']=d['rows'][:18]
 if state in {'color_group','hierarchy'}:d['rows']=d['rows'][::2]
 if state=='missing_values':d['rows'][2]['values'][3]=None
 if state=='log_scale':
  for r in d['rows']:r['x']=round(math.log10(r['x'])/2*95,2)
 if state=='reordered':d['rows'][0],d['rows'][1]=d['rows'][1],d['rows'][0]
 d['selected_id']=2 if state in {'selected','cell_selected','annotated','point_popup','region_panel','node_popup','node_panel'} else None
 d['chart_rows']=d['rows'][:12]
 d['race_rows']=sorted(d['rows'][:12],key=lambda r:r['values'][d['year_index']] or 0,reverse=True)
 d['max_value']=max([max(v for v in r['values'] if v is not None) for r in d['rows']] or [1])
 if state=='drilled':d['chart_rows']=[r for r in d['rows'] if r['region']==d['rows'][0]['region']][:9]
 d['treemap_rects']=[];items=d['chart_rows'][:9];total=sum(r['value'] for r in items) or 1;y=10
 for start in range(0,len(items),3):
  group=items[start:start+3];subtotal=sum(r['value'] for r in group);height=subtotal/total*400;x=10
  for r in group:
   width=r['value']/subtotal*700;d['treemap_rects'].append(dict(row=r,x=x,y=y,width=width-3,height=height-3));x+=width
  y+=height
 d['total_value']=sum(r['value'] for r in d['chart_rows']) or 1
 d['pie_segments']=[];offset=0
 for r in d['chart_rows'][:6]:
  total=sum(x['value'] for x in d['chart_rows'][:6]) or 1;portion=r['value']/total*100;d['pie_segments'].append(dict(color=r['color'],portion=portion,offset=-offset));offset+=portion
 d['title']='Cities in transition: renewable energy adoption'
 d['subtitle']='Fictional city sample · share of electricity from renewables (%) · 2019–2026'
 d['template_names']=['Line, bar, pie','Bar chart race','Projection map','Scatter','Hierarchy','Sankey','Network','Cards','Survey','Data explorer','Timeline','Parliament','Pictogram','Slope chart','Heatmap','Radar','Chord diagram','Table']
 if state=='searched':d['template_names']=['Bar chart race','Line, bar, pie','Slope chart']
 if state=='hierarchy':d['template_names']=['Hierarchy','Treemap','Sunburst','Packed circles']
 d['message']={'import_error':'Import failed: the data file has inconsistent column counts.','invalid_type':'Numeric values expected. Column B contains text.','unbound':'Select at least one value column to show this chart.','missing_description':'Add a text description before publishing.','exporting':'Preparing your export. Keep this page open.','saved':'Your settings have been saved.','notification':'Your teammate joined the workspace.','linked':'Google Sheet linked. Manual cell editing is disabled.'}.get(state,'All changes saved')
 return d
