from __future__ import annotations
import base64,copy,mimetypes,random
from pathlib import Path
STATES={'activity': ['all', 'unread', 'mentions', 'selected', 'filter_panel', 'notification', 'cookie_corner'], 'chat': ['conversation', 'unread', 'selected', 'typing', 'message_menu', 'emoji_panel', 'notification'], 'group_chat': ['conversation', 'shared', 'selected', 'mentions', 'people_panel', 'rename_dialog', 'notification'], 'channels': ['combined', 'favorites', 'selected', 'unread', 'channel_menu', 'create_channel', 'join_dialog'], 'channel_posts': ['posts', 'announcement', 'selected', 'replies', 'compose_panel', 'post_menu', 'notification'], 'shared_files': ['all', 'recent', 'selected', 'links', 'file_menu', 'share_panel', 'upload_dialog'], 'calendar': ['week', 'month', 'agenda', 'selected', 'event_panel', 'new_meeting', 'notification'], 'meeting_details': ['overview', 'attendees', 'selected', 'recurring', 'options_panel', 'cancel_dialog', 'notification'], 'meeting_prejoin': ['camera_on', 'camera_off', 'muted', 'selected', 'devices_panel', 'background_panel', 'permission_dialog'], 'meeting_live': ['gallery', 'speaker', 'selected', 'hand_raised', 'participants_panel', 'chat_panel', 'leave_dialog'], 'calls': ['history', 'missed', 'voicemail', 'selected', 'dial_panel', 'call_menu', 'delete_dialog'], 'contacts': ['people', 'favorites', 'selected', 'offline', 'contact_panel', 'new_contact', 'remove_dialog'], 'search': ['all', 'messages', 'files', 'selected', 'filters_panel', 'no_results', 'notification'], 'manage_team': ['members', 'guests', 'pending', 'selected', 'member_menu', 'invite_dialog', 'remove_dialog'], 'planner': ['board', 'my_tasks', 'completed', 'selected', 'task_panel', 'filter_panel', 'new_task'], 'apps': ['featured', 'productivity', 'installed', 'selected', 'app_panel', 'install_dialog', 'cookie_banner'], 'settings': ['general', 'privacy', 'notifications', 'selected', 'devices_panel', 'save_dialog', 'signout_dialog'], 'notifications': ['all', 'unread', 'selected', 'empty', 'preferences_panel', 'notification_panel', 'notification'], 'meeting_recap': ['summary', 'transcript', 'recording', 'selected', 'chapters_panel', 'share_panel', 'export_dialog'], 'file_preview': ['document', 'comments', 'selected', 'editing', 'version_panel', 'share_panel', 'export_dialog']}
MODALS={'rename_dialog','join_dialog','upload_dialog','cancel_dialog','permission_dialog','leave_dialog','delete_dialog','remove_dialog','invite_dialog','install_dialog','save_dialog','signout_dialog','export_dialog','new_meeting','new_contact','new_task','create_channel'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 if assets_dir is None:
  from social_media.common.media_generator import ASSETS_ROOT
  root=Path(ASSETS_ROOT)/'microsoft_teams'
 else:
  root=Path(assets_dir).expanduser()
  if not root.is_dir():raise ValueError(f'Assets directory does not exist: {root}')
 files=sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if root.is_dir() else []
 def image(i):
  if not files:return None
  p=files[(i+sample_index)%len(files)];return f'data:{mimetypes.guess_type(p.name)[0]};base64,'+base64.b64encode(p.read_bytes()).decode()
 people=['Alex Morgan','Jamie Rivera','Sam Chen','Taylor Lee','Jordan Park','Riley Singh','Casey Brooks','Avery Kim']
 topics=['Launch readiness','Accessibility review','Design feedback','Weekly product sync','Research findings','Release checklist','Customer insights','Planning workshop','Roadmap priorities','Quality update','Documentation review','Navigation redesign','Team retrospective','Content guidelines','Prototype walkthrough','Sprint planning','Metrics review','Support handoff','Partner update','Operations brief','Mobile layout review','Engineering sync','Risk review','Integration notes','Learning session','Budget overview','Hiring update','Campaign planning','Policy review','Project milestones','Stakeholder briefing','Next quarter planning','Account migration','Localization review','Security checklist','Team celebration']
 texts=['I added the latest notes and linked the supporting examples. Please review the open questions before our next discussion.','The updated draft is ready. I have highlighted the changes and the decisions that still need an owner.','Thanks for the feedback. I will check the compact layout and add the results to the review document.','Can we confirm the timeline and responsibilities? I have listed the dependencies and proposed next steps.','We reviewed the evidence and agreed on the next iteration. The summary includes the main decisions and follow-up actions.','Please take a look at the attached worksheet. The examples cover the scenarios we discussed during the team sync.']
 rng=random.Random(71+sample_index)
 rows=[dict(id=i,title=title,name=people[i%8],initials=''.join(w[0] for w in people[i%8].split()),text=texts[(i+sample_index)%6],time=f'{9+i//6:02d}:{i%6*10:02d}',date=f'Nov {18+i%10}, 2026',day=18+i%10,status=['Available','Busy','Do not disturb','Away'][i%4],team=['Product','Design','Engineering','Operations'][i%4],progress=rng.randrange(10,96),selected=False,image=image(i),comments=i%7+1,unread=i%4==0,task_status=['To do','In progress','In review','Done'][i%4]) for i,title in enumerate(topics)]
 if page=='chat':
  for row in rows:
   row['name']='Alex Morgan' if row['id']%5==0 else 'Jamie Rivera';row['initials']='AM' if row['id']%5==0 else 'JR'
 for row in rows:
  if row['task_status']=='Done':row['progress']=100
 return dict(page=page,state=STATES[page][0],sample_index=sample_index,rows=rows,asset_image=image(0),popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',query='',notification=None,workspace='Northstar Studio')
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 d['popup_mode']='modal' if state in MODALS else 'cookie' if state.startswith('cookie_') else 'notification' if state=='notification' else 'menu' if state.endswith('_menu') else 'panel' if state.endswith('_panel') else None
 d['popup_visible']=state in MODALS
 if state in {'empty','no_results'}:d['rows']=[]
 if state=='selected':d['rows'][1]['selected']=True
 if state in {'unread','favorites','mentions','recent','guests','pending','productivity','installed','my_tasks','missed','voicemail'}:d['rows']=d['rows'][:12]
 if state=='my_tasks':d['rows']=[x for x in d['rows'] if x['name']=='Alex Morgan']
 if state=='completed':d['rows']=[x for x in d['rows'] if x['task_status']=='Done']
 if state=='offline':
  for row in d['rows']:row['status']='Offline'
 if state=='no_results':d['query']='no matching result'
 if state=='notification':d['notification']='Your changes have been saved in this demo workspace.'
 return d
