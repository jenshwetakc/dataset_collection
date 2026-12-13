from __future__ import annotations
import copy,random,statistics
from pathlib import Path
from faker import Faker
STATES = {'source_editor': ['editing', 'selection', 'find', 'unsaved', 'diagnostics', 'completion_menu'], 'data_viewer': ['data', 'filtered', 'sorted', 'selected', 'missing', 'cell_details'], 'console': ['ready', 'executing', 'output', 'warning', 'error', 'restart_dialog'], 'debugger': ['breakpoint', 'step_over', 'local_environment', 'traceback', 'watch', 'stop_debugging'], 'plots': ['scatter', 'histogram', 'boxplot', 'selected', 'zoomed', 'export_plot'], 'quarto_source': ['source', 'chunk_running', 'rendered', 'render_error', 'outline', 'render_options'], 'quarto_visual': ['document', 'table_selected', 'citation', 'equation', 'callout', 'insert_menu'], 'shiny_viewer': ['overview', 'filtered', 'selected', 'table', 'running', 'cookie_side'], 'environment': ['global', 'expanded', 'filtered', 'selected', 'empty', 'remove_objects'], 'history': ['all', 'searched', 'selected', 'sent_to_console', 'empty', 'history_menu'], 'connections': ['disconnected', 'connected', 'schema', 'table', 'query', 'new_connection'], 'packages': ['installed', 'searched', 'updates', 'selected', 'installing', 'install_packages'], 'git_changes': ['modified', 'staged', 'selected', 'untracked', 'conflict', 'commit_dialog'], 'git_diff': ['unified', 'split', 'staged', 'selected_hunk', 'conflict', 'discard_dialog'], 'terminal': ['shell', 'running', 'completed', 'error', 'search', 'terminal_menu'], 'background_jobs': ['all', 'running', 'completed', 'failed', 'selected', 'launch_job'], 'project_files': ['files', 'folder', 'selected', 'searched', 'uploading', 'new_folder'], 'new_project': ['directory', 'existing', 'git', 'quarto', 'renv', 'create_dialog'], 'build_tests': ['build', 'check', 'passed', 'failed', 'coverage', 'build_options'], 'preferences': ['general', 'appearance', 'pane_layout', 'python', 'saved', 'reset_options']}
MODALS = {'remove_objects', 'stop_debugging', 'discard_dialog', 'commit_dialog', 'export_plot', 'new_folder', 'launch_job', 'create_dialog', 'reset_options', 'install_packages', 'restart_dialog', 'new_connection'}
PANELS = {'completion_menu': 'menu', 'cell_details': 'tooltip', 'render_options': 'menu', 'insert_menu': 'menu', 'cookie_side': 'cookie_side', 'history_menu': 'menu', 'terminal_menu': 'menu', 'build_options': 'panel'}
try:
 from social_media.common.media_generator import ASSETS_ROOT,get_random_image
except ImportError:
 ASSETS_ROOT=Path(__file__).resolve().parents[3]/'assets'
 get_random_image=None

def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(page)
 fake=Faker();fake.seed_instance(1450+sample_index);rng=random.Random(1450+sample_index);rows=[]
 for i in range(72):
  traffic=rng.randint(8,95);pm25=round(5+traffic*.32+rng.uniform(-3,4),1)
  rows.append(dict(id=i,station=f'{fake.city()} {i+1}',region=['Coastal','Urban','Rural','Highland'][i%4],month=i%12+1,temp=round(rng.uniform(7,31),1),rain=round(rng.uniform(4,180),1),traffic=traffic,pm25=pm25,missing=i%13==0,owner=fake.name(),title=fake.catch_phrase(),date=f'2026-11-{28-i%28:02d}'))
 asset_root=Path(assets_dir) if assets_dir else ASSETS_ROOT/'rstudio'
 image=get_random_image(asset_root) if get_random_image and asset_root.exists() else None
 return dict(page=page,state=STATES[page][0],popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',sample_index=sample_index,owner=fake.name(),workspace=fake.company(),rows=rows,asset_image=image)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_mode']='modal' if state in MODALS else PANELS.get(state);d['popup_visible']=state in MODALS;d['selected_id']=2 if state in {'selected','selection','selected_hunk','cell_details'} else None
 if state=='empty':d['rows']=[]
 if state=='filtered':d['rows']=[r for r in d['rows'] if r['region']=='Urban']
 if state in {'searched','search'}:d['rows']=d['rows'][:18]
 if state=='sorted':d['rows']=sorted(d['rows'],key=lambda r:r['pm25'],reverse=True)
 d['view_rows']=[r for r in d['rows'] if r['missing']] if state=='missing' else d['rows']
 d['mean_pm25']=round(statistics.mean([r['pm25'] for r in d['rows']] or [0]),2)
 d['groups']=[dict(name=region,mean=round(statistics.mean([r['pm25'] for r in d['rows'] if r['region']==region] or [0]),2),color=['#3c8dbc','#53a795','#c98255','#8e78ad'][i]) for i,region in enumerate(['Coastal','Urban','Rural','Highland'])]
 d['histogram']=[sum(1 for r in d['rows'] if low<=r['pm25']<low+5) for low in range(0,40,5)];d['hist_max']=max(d['histogram'] or [1]) or 1
 d['code']=['library(tidyverse)','library(ggplot2)','', '# Import and inspect observations','observations <- read_csv("data/stations.csv")','glimpse(observations)','', '# Summarize the current sample','regional_summary <- observations |>','  group_by(region) |>','  summarise(mean_pm25 = mean(pm25, na.rm = TRUE),','            n = n(), .groups = "drop")','', '# Plot traffic and air measurements','ggplot(observations, aes(traffic, pm25, color = region)) +','  geom_point(alpha = 0.75, size = 2) +','  theme_minimal() +','  labs(title = "Synthetic station observations",','       x = "Traffic index", y = "PM2.5 sample value")','', 'View(observations)','print(regional_summary)']
 if state=='diagnostics':d['code'][5]='glimpse(observation) # object name does not match'
 if state in {'breakpoint','step_over','local_environment','traceback','watch','stop_debugging'}:d['code']=['summarize_region <- function(data, region_name) {','  subset <- data[data$region == region_name, ]','  browser()','  result <- mean(subset$pm25, na.rm = TRUE)','  return(result)','}','summarize_region(observations, "Urban")']
 d['qmd']=['---','title: "Station observation report"','author: "Demo analyst"','format: html','---','','## Overview','This report uses fictional station observations.','','```{r}','#| label: fig-stations','#| echo: true','library(ggplot2)','ggplot(observations, aes(traffic, pm25)) +','  geom_point() + theme_minimal()','```','','## Regional summary','The tables and plots describe the synthetic sample only.']
 d['packages']=['base','dplyr','ggplot2','readr','tidyr','purrr','tibble','stringr','lubridate','quarto','rmarkdown','shiny','bslib','DBI','RSQLite','testthat','renv','reticulate','plotly','broom','knitr','yaml','jsonlite','sf']
 if state=='searched' and d['page']=='packages':d['packages']=['ggplot2','plotly','broom']
 d['files']=['analysis.R','report.qmd','app.R','stations.Rproj','README.md','DESCRIPTION','NAMESPACE','renv.lock','data','R','tests','figures','_quarto.yml','scripts','outputs','notebooks','LICENSE','metadata.json','models','logs']
 if state=='folder':d['files']=['stations.csv','station_dictionary.csv','regional_lookup.csv','README.md']
 d['git_files']=[dict(id=i,name=name,status='A' if state=='untracked' else 'UU' if state=='conflict' and i==0 else 'M',staged=state=='staged' or i==0) for i,name in enumerate(['analysis.R','report.qmd','R/summarize.R','tests/test-summary.R','README.md','data/stations.csv','renv.lock','app.R'])]
 d['boxes']=[]
 for group in d['groups']:
  values=sorted(r['pm25'] for r in d['rows'] if r['region']==group['name']) or [0,0]
  if len(values)<2:values=values*2
  qs=statistics.quantiles(values,n=4,method='inclusive');d['boxes'].append(dict(name=group['name'],minimum=min(values),maximum=max(values),q1=qs[0],median=qs[1],q3=qs[2]))
 d['commands']=['library(tidyverse)','observations <- read_csv("data/stations.csv")','View(observations)','group_by(observations, region)','mean(observations$pm25)','source("analysis.R")','quarto::quarto_render("report.qmd")']
 d['history_commands']=(d['commands']*12)
 if state=='searched' and d['page']=='history':d['history_commands']=[c for c in d['history_commands'] if 'group_by' in c]
 d['diff_lines']=['@@ -7,6 +7,7 @@','# Summarize the current sample','- mean_pm25 <- mean(observations$pm25)','+ mean_pm25 <- mean(observations$pm25, na.rm = TRUE)','+ stopifnot(is.numeric(mean_pm25))','','# Plot station measurements','- geom_point()','+ geom_point(alpha = 0.75, size = 2)']*5
 if state=='conflict':d['diff_lines']=['<<<<<<< HEAD','mean_pm25 <- mean(observations$pm25)','=======','mean_pm25 <- mean(observations$pm25, na.rm = TRUE)','>>>>>>> analysis-cleanup']*8
 if state=='searched' and d['page']=='project_files':d['files']=[f for f in d['files'] if 'report' in f]
 d['message']={'error':'Error: object observation was not found.','warning':'Warning: synthetic demonstration message.','render_error':'Render failed: object observations was not found.','failed':'Job failed. Inspect the synthetic execution log.','saved':'Options saved.','installing':'Installing selected packages: 62% complete.','uploading':'Uploading station_metadata.csv: 62% complete.','executing':'R session is busy.','running':'Task is running.'}.get(state,'All changes saved')
 return d
