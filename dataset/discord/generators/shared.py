from __future__ import annotations
import base64,copy,mimetypes,random
from pathlib import Path
STATES={'friends': ['online', 'all', 'pending', 'blocked', 'selected', 'add_friend_dialog', 'notification'], 'direct_messages': ['conversation', 'unread', 'selected', 'typing', 'message_menu', 'emoji_panel', 'notification'], 'group_dm': ['conversation', 'media', 'pinned', 'selected', 'members_panel', 'rename_dialog', 'leave_dialog'], 'server_home': ['welcome', 'guide', 'channels', 'selected', 'invite_dialog', 'rules_panel', 'notification'], 'text_channel': ['conversation', 'unread', 'selected', 'mentions', 'message_menu', 'pins_panel', 'notification'], 'forum': ['recent', 'popular', 'following', 'selected', 'tags_panel', 'create_post_dialog', 'notification'], 'forum_post': ['discussion', 'answered', 'selected', 'media', 'reply_panel', 'post_menu', 'delete_dialog'], 'threads': ['active', 'archived', 'joined', 'selected', 'thread_panel', 'create_thread_dialog', 'notification'], 'voice_channel': ['connected', 'muted', 'video', 'selected', 'members_panel', 'screen_panel', 'disconnect_dialog'], 'stage': ['listening', 'speaking', 'hand_raised', 'selected', 'stage_members_panel', 'stage_menu', 'leave_dialog'], 'events': ['upcoming', 'interested', 'past', 'selected', 'event_panel', 'create_event_dialog', 'notification'], 'discover': ['featured', 'gaming', 'education', 'selected', 'server_preview', 'join_dialog', 'cookie_banner'], 'quests': ['available', 'in_progress', 'completed', 'selected', 'quest_panel', 'claim_dialog', 'notification'], 'nitro': ['overview', 'monthly', 'annual', 'selected', 'gift_dialog', 'billing_panel', 'cookie_corner'], 'shop': ['featured', 'avatar_effects', 'profile_effects', 'selected', 'item_preview', 'purchase_dialog', 'notification'], 'notifications': ['all', 'mentions', 'unread', 'selected', 'notification_panel', 'preferences_panel', 'empty'], 'search': ['all', 'messages', 'media', 'selected', 'filters_panel', 'no_results', 'notification'], 'members': ['all', 'online', 'moderators', 'selected', 'member_panel', 'role_menu', 'remove_dialog'], 'server_settings': ['overview', 'roles', 'moderation', 'selected', 'permissions_panel', 'save_dialog', 'delete_server_dialog'], 'user_settings': ['account', 'appearance', 'notifications', 'selected', 'devices_panel', 'save_dialog', 'signout_dialog']}
MODALS={'add_friend_dialog','rename_dialog','leave_dialog','invite_dialog','create_post_dialog','delete_dialog','create_thread_dialog','disconnect_dialog','create_event_dialog','join_dialog','claim_dialog','gift_dialog','purchase_dialog','remove_dialog','save_dialog','delete_server_dialog','signout_dialog'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 if assets_dir is None:
  from social_media.common.media_generator import ASSETS_ROOT
  root=Path(ASSETS_ROOT)/'discord'
 else:
  root=Path(assets_dir).expanduser()
  if not root.is_dir():raise ValueError(f'Assets directory does not exist: {root}')
 files=sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if root.is_dir() else []
 def image(i):
  if not files:return None
  p=files[(i+sample_index)%len(files)];return f'data:{mimetypes.guess_type(p.name)[0]};base64,'+base64.b64encode(p.read_bytes()).decode()
 people=['Alex','Jamie','Sam','Taylor','Jordan','Riley','Casey','Avery']
 topics=['Weekend build showcase','New member introductions','Community game night','Art challenge','Study room check-in','Keyboard setup','Project feedback','Favorite soundtracks','Co-op team finder','Learning resources','Photography walk','Weekly questions','Server suggestions','Music listening party','Design discussion','Coding workshop','Creative writing circle','Accessibility tips','Book club notes','Strategy exchange','Community highlights','Help with a prototype','Travel snapshots','Recommended podcasts','Movie discussion','Open source meetup','Drawing practice','Workspace inspiration','Language exchange','Puzzle corner','Science reading group','Event planning','Mini project ideas','Feedback roundup','Daily wins','Next month preview']
 texts=['I shared the latest version and a few notes about what changed. Feedback is welcome, especially on the smaller details.','Thanks for the suggestions! I tried the new approach and added a short explanation so others can follow along.','Does anyone want to join the discussion later? We can compare examples, answer questions, and collect useful links.','Here is a quick summary of the ideas so far. Let us keep the conversation helpful and make room for different perspectives.','I found a resource that explains this clearly. The examples helped me understand the trade-offs and plan the next step.','Small update: the first draft is ready. I would appreciate a second pair of eyes before posting the final version.']
 rng=random.Random(91+sample_index)
 rows=[dict(id=i,title=title,name=people[i%8],handle=people[i%8].lower()+'.demo',initials=people[i%8][0],text=texts[(i+sample_index)%6],time=f'{10+i//6:02d}:{i%6*10:02d}',date=f'Nov {18+i%10}, 2026',status=['Online','Idle','Do not disturb','Offline'][i%4],category=['Gaming','Creative','Learning','Community'][i%4],progress=rng.randrange(15,91),selected=False,image=image(i),comments=i%9+2,unread=i%4==0,role='Moderator' if i%7==0 else 'Member') for i,title in enumerate(topics)]
 if page in {'friends','members'}:
  for row in rows:
   row['name']+=(' '+str(row['id']//8+1) if row['id']>=8 else '');row['handle']=row['handle']+str(row['id']//8+1)
 if page=='direct_messages':
  for row in rows:row['name']='Alex' if row['id']%3==0 else 'Jamie';row['handle']=row['name'].lower()+'.demo';row['initials']=row['name'][0]
 return dict(page=page,state=STATES[page][0],sample_index=sample_index,rows=rows,asset_image=image(0),popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',query='',notification=None,server='Northstar Hangout')
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 d['popup_mode']='modal' if state in MODALS else 'cookie' if state.startswith('cookie_') else 'notification' if state=='notification' else 'menu' if state.endswith('_menu') else 'panel' if state.endswith('_panel') or state in {'server_preview','item_preview'} else None
 d['popup_visible']=state in MODALS
 if state in {'empty','no_results'}:d['rows']=[]
 if state=='selected':d['rows'][1]['selected']=True
 if state=='unread':d['rows']=[x for x in d['rows'] if x['unread']]
 if state=='online':d['rows']=[x for x in d['rows'] if x['status']=='Online']
 if state=='moderators':d['rows']=[x for x in d['rows'] if x['role']=='Moderator']
 if state in {'pending','blocked','following','joined','interested','completed','in_progress'}:d['rows']=d['rows'][:12]
 if state in {'gaming','education'}:d['rows']=[x for x in d['rows'] if x['category']==('Gaming' if state=='gaming' else 'Learning')]
 if state=='popular':d['rows']=sorted(d['rows'],key=lambda x:-x['comments'])
 if state=='completed':
  for x in d['rows']:x['progress']=100
 if state=='no_results':d['query']='no matching result'
 if state=='notification':d['notification']='Your demo changes were saved. No real server was modified.'
 return d
