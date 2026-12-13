from __future__ import annotations
import base64,copy,hashlib,json,mimetypes,random
from datetime import datetime,timedelta
from functools import lru_cache
from pathlib import Path
from faker import Faker
PAGES = {'camera_photo': ('Camera', 'camera', 'viewfinder', ['ready', 'focus_locked', 'zoom_2x', 'flash_on', 'timer_countdown', 'front_camera', 'quick_settings_sheet', 'permission_sheet']), 'camera_video': ('Video', 'camera', 'viewfinder', ['ready', 'recording', 'paused', 'stabilization_on', 'resolution_selected', 'video_settings_sheet', 'microphone_sheet']), 'camera_portrait': ('Portrait', 'camera', 'viewfinder', ['ready', 'face_focus', 'blur_adjusted', 'front_camera', 'exposure_adjusted', 'portrait_settings_sheet']), 'camera_night': ('Night Sight', 'camera', 'viewfinder', ['ready', 'low_light', 'capturing', 'astrophotography', 'timer_selected', 'night_settings_sheet']), 'camera_panorama': ('Panorama', 'camera', 'viewfinder', ['ready', 'capturing', 'alignment_warning', 'completed', 'panorama_help_sheet']), 'camera_settings': ('Camera settings', 'camera', 'settings', ['general', 'advanced', 'composition', 'video', 'storage_saver', 'settings_reset_sheet']), 'camera_review': ('Review capture', 'camera', 'review', ['photo', 'video', 'favorite', 'details_open', 'share_sheet', 'delete_sheet']), 'gallery_photos': ('Photos', 'gallery', 'timeline', ['all', 'selected_items', 'month_view', 'favorites_filter', 'backup_pending', 'notifications_sheet', 'account_sheet']), 'gallery_collections': ('Collections', 'gallery', 'collections', ['overview', 'albums', 'on_device', 'favorites', 'folder_selected', 'create_album_sheet']), 'gallery_album': ('Album', 'gallery', 'album', ['overview', 'selected_items', 'shared', 'sort_recent', 'cover_changed', 'album_options_sheet', 'rename_album_sheet']), 'gallery_viewer': ('Photo', 'gallery', 'viewer', ['photo', 'favorite', 'video', 'details_open', 'motion_photo', 'share_sheet', 'delete_sheet']), 'gallery_editor': ('Edit photo', 'gallery', 'editor', ['suggestions', 'crop', 'rotate', 'brightness', 'contrast', 'filter_selected', 'markup', 'save_sheet', 'discard_sheet']), 'gallery_search': ('Search', 'gallery', 'search', ['suggested', 'query_results', 'places', 'documents', 'selected_result', 'no_results']), 'gallery_memories': ('Memories', 'gallery', 'memories', ['highlights', 'story_open', 'story_paused', 'favorite_memory', 'share_sheet', 'hide_memory_sheet']), 'gallery_shared': ('Sharing', 'gallery', 'shared', ['shared_albums', 'album_open', 'activity', 'partner_selected', 'invite_sheet', 'sharing_options_sheet']), 'gallery_archive': ('Archive', 'gallery', 'archive', ['all', 'selected_items', 'search_results', 'unarchived', 'unarchive_sheet']), 'gallery_trash': ('Trash', 'gallery', 'trash', ['all', 'selected_items', 'restored', 'empty', 'restore_sheet', 'delete_forever_sheet']), 'gallery_locked': ('Locked Folder', 'gallery', 'locked', ['locked', 'unlocked', 'selected_items', 'empty', 'unlock_sheet', 'move_out_sheet']), 'gallery_backup': ('Backup', 'gallery', 'backup', ['complete', 'uploading', 'paused', 'wifi_only', 'account_storage_full', 'backup_settings_sheet']), 'gallery_storage': ('Manage storage', 'gallery', 'storage', ['overview', 'large_files', 'blurry_photos', 'screenshots', 'plan_selected', 'upgrade_sheet']), 'gallery_prints': ('Print store', 'gallery', 'prints', ['overview', 'prints_selected', 'photo_book', 'size_selected', 'cart_ready', 'order_sheet']), 'gallery_create': ('Create', 'gallery', 'create', ['overview', 'collage', 'highlight_video', 'animation', 'selected_photos', 'create_sheet'])}
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets';REFERENCE=datetime(2026,12,6,9,41)
@lru_cache(maxsize=192)
def uri(path):
 p=Path(path);return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
SHEETS={'quick_settings_sheet':'Photo settings','permission_sheet':'Camera access','video_settings_sheet':'Video settings','microphone_sheet':'Microphone access','portrait_settings_sheet':'Portrait settings','night_settings_sheet':'Night Sight settings','panorama_help_sheet':'Take a panorama','settings_reset_sheet':'Reset camera settings?','share_sheet':'Share','delete_sheet':'Move to trash?','notifications_sheet':'Notifications','account_sheet':'Google Photos','create_album_sheet':'Create album','album_options_sheet':'Album options','rename_album_sheet':'Rename album','save_sheet':'Save your edits','discard_sheet':'Discard changes?','hide_memory_sheet':'Hide this memory?','invite_sheet':'Invite people','sharing_options_sheet':'Sharing options','unarchive_sheet':'Unarchive photos?','restore_sheet':'Restore photos?','delete_forever_sheet':'Delete permanently?','unlock_sheet':'Unlock folder','move_out_sheet':'Move out of Locked Folder?','backup_settings_sheet':'Backup settings','upgrade_sheet':'Choose a storage plan','order_sheet':'Review print order','create_sheet':'Create with selected photos'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in PAGES:raise ValueError(page)
 seed=int(hashlib.sha256(f'android-camera-gallery:{page}:{sample_index}'.encode()).hexdigest()[:12],16)
 fake=Faker('en_US');fake.seed_instance(seed);rng=random.Random(seed)
 title,app,layout,states=PAGES[page]
 paths=sorted(p for p in ASSETS.glob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})
 if assets_dir:
  custom=sorted(p for p in Path(assets_dir).rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})[:48]
  if custom:paths=custom
 if not paths:raise FileNotFoundError('No bundled imagery or ASSETS_DIR images are available')
 sources=[uri(p) for p in paths]
 people=[{'id':f'person_{i}','name':fake.name(),'initials':fake.first_name()[0],'email':fake.email()} for i in range(8)]
 photos=[]
 for i in range(168):
  stamp=REFERENCE-timedelta(hours=i*5+sample_index)
  photos.append(dict(id=f'photo_{i:04d}',source=sources[i%len(sources)],subject=paths[i%len(paths)].stem,title=fake.sentence(nb_words=4).rstrip('.'),filename=f'PXL_{stamp.strftime("%Y%m%d_%H%M%S")}_{i:03d}.jpg',date=stamp.strftime('%A, %B %d'),short_date=stamp.strftime('%b %d, %Y'),time=stamp.strftime('%I:%M %p'),place=fake.city(),favorite=i%9==0,archived=i%11==0 and i>0,trashed=i%13==0 and i>0,locked=i%17==0 and i>0,video=i%10==0 and i>0,duration=f'{rng.randint(0,2)}:{rng.randint(10,59):02d}',size=f'{rng.uniform(1,18):.1f} MB',caption=fake.sentence(nb_words=10),retention=rng.randint(3,59),owner=people[i%len(people)]['name']))
 library=[p for p in photos if not p['locked'] and not p['trashed']]
 albums=[dict(id=f'album_{i}',title=rng.choice(['Weekend in','A little of','Exploring','Moments from'])+' '+fake.city(),count=rng.randint(20,210),cover=sources[(i*2)%len(sources)],shared=i%3==0,owner=people[i%len(people)]['name']) for i in range(22)]
 memories=[dict(id=f'memory_{i}',title=rng.choice(['A day to remember','A little adventure','Small moments','Out and about','Looking back']),subtitle=fake.sentence(nb_words=7),cover=sources[(i*3)%len(sources)],year=2026-i%5) for i in range(12)]
 font=next(iter(ASSETS.glob('symbols.*')),None)
 return dict(page=page,title=title,app=app,layout=layout,states=states,all_photos=photos,photos=library,hero=library[sample_index%len(library)],albums=albums,memories=memories,people=people,profile={'name':fake.name(),'email':fake.email(),'initials':fake.first_name()[0]},sample_index=sample_index,reference_date=REFERENCE.strftime('%B %d, %Y'),font_uri=uri(font) if font else '',font_format='woff2' if font and font.suffix=='.woff2' else 'truetype',print_promos=[{'title':'Make your favorite moments tangible','subtitle':'Explore photo prints and photo books.','cta':'Explore prints'},{'title':'A little more room for your memories','subtitle':'Compare storage options for your account.','cta':'View plans'}])
def apply_state(base,state):
 if state not in base['states']:raise ValueError(f"{base['page']}: {state}")
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state in SHEETS,popup_title=SHEETS.get(state,''),selected=state in ['selected_items','selected_photos'],query='',status='',camera_mode='Photo',zoom='1x',flash=state=='flash_on',timer=state in ['timer_countdown','timer_selected'],favorite=state in ['favorite','favorite_memory'],active_tab='photos',edit_value=65)
 if d['app']=='camera':
  d['camera_mode']={'camera_video':'Video','camera_portrait':'Portrait','camera_night':'Night Sight','camera_panorama':'Panorama'}.get(d['page'],'Photo')
 if d['layout'] in ['collections','album','shared','archive','trash','locked','backup','storage','prints']:d['active_tab']='collections'
 if d['layout']=='search':d['active_tab']='search'
 if d['layout']=='create':d['active_tab']='create'
 if d['layout']=='timeline':d['photos']=[p for p in d['photos'] if not p['archived']]
 if state in ['favorites_filter','favorites']:d['photos']=[p for p in d['photos'] if p['favorite']]
 if state=='month_view':d['photos']=d['photos'][::2]
 if d['layout']=='album':d['photos']=d['photos'][:60]
 if state=='sort_recent':d['photos']=list(reversed(d['photos']))
 if d['layout']=='archive':d['photos']=[p for p in d['photos'] if p['archived']]
 if d['layout']=='trash':d['photos']=[p for p in d['all_photos'] if p['trashed'] and not p['locked']]
 if d['layout']=='locked':d['photos']=[p for p in d['all_photos'] if p['locked'] and not p['trashed']]
 if state=='empty':d['photos']=[]
 if state in ['query_results','search_results']:d['query']='weekend';d['photos']=d['photos'][::4]
 if state=='places':d['query']=d['hero']['place'];d['photos']=d['photos'][::5]
 if state=='documents':d['photos']=[]  # No fake landscape photos labeled as documents.
 if state=='no_results':d['query']='zzq unheard phrase';d['photos']=[]
 if state=='zoom_2x':d['zoom']='2x'
 if state in ['restored','unarchived','backup_pending','backup_complete']:
  d['status']={'restored':'Photos restored to your library.','unarchived':'Photos moved out of Archive.','backup_pending':'Waiting for Wi-Fi to back up your photos.','backup_complete':'Your photos are backed up.'}[state]
 if state=='cover_changed':d['albums'][0]['cover']=d['hero']['source']
 if state=='contrast':d['edit_value']=78
 if state=='brightness':d['edit_value']=68
 if state=='front_camera':d['hero']['source']=d['photos'][4]['source']
 groups=[]
 for photo in d['photos']:
  if not groups or groups[-1]['label']!=photo['date']:groups.append({'label':photo['date'],'photos':[]})
  groups[-1]['photos'].append(photo)
 d['groups']=groups
 return d
