from __future__ import annotations
import base64,copy,mimetypes,random
from pathlib import Path
STATES={'home': ['recent', 'favorites', 'selected', 'empty', 'workspace_menu', 'notification', 'cookie_corner'], 'document': ['reading', 'editing', 'selected', 'outline', 'slash_menu', 'share_panel', 'export_dialog'], 'database_table': ['all', 'filtered', 'sorted', 'selected', 'property_menu', 'filter_panel', 'side_peek'], 'database_board': ['status', 'priority', 'assignee', 'selected', 'card_menu', 'side_peek', 'new_card_dialog'], 'database_calendar': ['month', 'week', 'selected', 'agenda', 'event_panel', 'new_event_dialog', 'notification'], 'database_timeline': ['month', 'quarter', 'selected', 'dependencies', 'timeline_menu', 'date_panel', 'export_dialog'], 'database_gallery': ['large', 'compact', 'selected', 'filtered', 'card_menu', 'center_peek', 'cover_panel'], 'database_list': ['all', 'grouped', 'selected', 'completed', 'sort_menu', 'side_peek', 'notification'], 'task_detail': ['overview', 'comments', 'selected', 'completed', 'assignee_panel', 'date_panel', 'delete_dialog'], 'wiki': ['overview', 'verified', 'selected', 'team', 'page_menu', 'verification_panel', 'share_panel'], 'meeting_notes': ['agenda', 'minutes', 'selected', 'action_items', 'slash_menu', 'attendees_panel', 'notification'], 'search': ['all', 'pages', 'selected', 'no_results', 'filters_panel', 'side_peek', 'notification'], 'inbox': ['all', 'unread', 'selected', 'archived', 'notification_panel', 'preferences_panel', 'empty'], 'templates': ['featured', 'projects', 'selected', 'saved', 'preview_panel', 'duplicate_dialog', 'cookie_banner'], 'teamspaces': ['all', 'joined', 'selected', 'private', 'teamspace_menu', 'join_dialog', 'create_dialog'], 'members': ['members', 'guests', 'selected', 'pending', 'member_menu', 'invite_dialog', 'remove_dialog'], 'settings': ['profile', 'workspace', 'notifications', 'selected', 'connections_panel', 'save_dialog', 'signout_dialog'], 'trash': ['all', 'searched', 'selected', 'empty', 'page_menu', 'restore_dialog', 'delete_dialog'], 'forms': ['builder', 'preview', 'selected', 'responses', 'field_menu', 'publish_panel', 'confirmation_dialog'], 'ai_chat': ['welcome', 'conversation', 'selected', 'summary', 'model_menu', 'history_panel', 'feedback_dialog']}
MODALS={'export_dialog','new_card_dialog','new_event_dialog','center_peek','delete_dialog','duplicate_dialog','join_dialog','create_dialog','invite_dialog','remove_dialog','save_dialog','signout_dialog','restore_dialog','confirmation_dialog','feedback_dialog'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 if assets_dir is None:
  from social_media.common.media_generator import ASSETS_ROOT
  root=Path(ASSETS_ROOT)/'notion'
 else:
  root=Path(assets_dir).expanduser()
  if not root.is_dir():raise ValueError(f'Assets directory does not exist: {root}')
 files=sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if root.is_dir() else []
 def image(i):
  if not files:return None
  p=files[(i+sample_index)%len(files)];return f'data:{mimetypes.guess_type(p.name)[0]};base64,'+base64.b64encode(p.read_bytes()).decode()
 titles=['Research plan','Accessibility review','Navigation redesign','Component library','Search improvements','Onboarding checklist','Release notes','Interview synthesis','Content guidelines','Mobile layout audit','Experiment brief','Documentation refresh','Sprint retrospective','Performance review','Design tokens','Localization plan','Customer insights','Quality checklist','Project milestones','Team handbook','Weekly planning','Risk register','Launch checklist','Usability findings','Prototype feedback','Metrics dashboard','Integration notes','Support playbook','Knowledge base','Testing strategy','Roadmap alignment','Release readiness','Stakeholder review','Feature discovery','Archive cleanup','Next quarter planning']
 people=['Alex Morgan','Jamie Rivera','Sam Chen','Taylor Lee','Jordan Park','Riley Singh']
 rng=random.Random(sample_index+29)
 rows=[dict(id=i,title=title,name=people[i%6],initials=''.join(w[0] for w in people[i%6].split()),status=['Not started','In progress','In review','Done'][i%4],priority=['High','Medium','Low'][i%3],date=f'Nov {18+i%12}, 2026',day=18+i%12,team=['Product','Design','Engineering','Operations'][i%4],progress=rng.randrange(15,96),selected=False,image=image(i),comments=i%7+1) for i,title in enumerate(titles)]
 return dict(page=page,state=STATES[page][0],sample_index=sample_index,rows=rows,asset_image=image(0),popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',query='',notification=None,workspace='Northstar Studio')
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 d['popup_mode']='modal' if state in MODALS else 'cookie' if state.startswith('cookie_') else 'notification' if state=='notification' else 'peek' if state=='side_peek' else 'menu' if state.endswith('_menu') else 'panel' if state.endswith('_panel') else None
 d['popup_visible']=state in MODALS
 if state in {'empty','no_results'}:d['rows']=[]
 if state=='selected':d['rows'][1]['selected']=True
 if state in {'filtered','favorites','saved','joined','guests','pending','unread','verified'}:d['rows']=d['rows'][:12]
 if state in {'completed','archived'}:
  d['rows']=[x for x in d['rows'] if x['status']=='Done']
 if state=='filtered':d['rows']=[x for x in d['rows'] if x['status']=='In progress']
 if state=='sorted':d['rows']=sorted(d['rows'],key=lambda x:x['title'])
 if state=='searched':d['query']='review';d['rows']=[x for x in d['rows'] if 'review' in x['title'].lower()]
 if state=='no_results':d['query']='no matching page'
 if state=='notification':d['notification']='Your workspace changes have been saved.'
 return d
