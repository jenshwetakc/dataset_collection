from pathlib import Path
from datetime import datetime,timedelta
from functools import lru_cache
import json,random,hashlib,copy,base64,mimetypes,calendar
from faker import Faker
from .icons import ICONS
ROOT=Path(__file__).resolve().parents[1];PAGES=json.loads((ROOT/'page_states.json').read_text());REF=datetime(2026,12,6,9,41)
SETTINGS=[('wifi','Wi-Fi','Demo Office'),('bluetooth','Bluetooth','On'),('phone','Cellular','Personal'),('bolt','Personal Hotspot','Off'),('battery','Battery','64%'),('gear','General','Software Update, Storage'),('person','Accessibility','Display, Interaction'),('camera','Camera','Formats and controls'),('screen','Display & Brightness','Appearance, text size'),('bell','Notifications','Sounds, badges'),('speaker','Sounds & Haptics','Ringtone, alerts'),('moon','Focus','Do Not Disturb'),('clock','Screen Time','Activity and limits'),('shield','Privacy & Security','Permissions, safety'),('lock','Face ID & Passcode','Device security'),('grid','Apps','Installed applications')]
@lru_cache(maxsize=8)
def uri(path):
 p=Path(path);return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'ios-organizer:{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 photos=[uri(p) for p in sorted((ROOT/'assets').glob('*.jpg'))]
 tasks=[]
 for i in range(100):
  day=i%14-3;due=REF+timedelta(days=day)
  tasks.append(dict(id=f'task_{i}',title=rng.choice(['Review','Prepare','Send','Plan','Update','Check'])+' '+f.sentence(nb_words=5).rstrip('.').lower(),notes=f.sentence(nb_words=12),day=day,date=due.strftime('%b %d, %Y'),time=f'{9+i%8:02d}:00',done=i%5==0,flagged=i%7==0,priority=rng.randint(0,3),section=['Planning','In Progress','Review','Done'][i%4],subtasks=[f.sentence(nb_words=4).rstrip('.') for _ in range(3)]))
 notes=[]
 for i in range(80):
  locked=i%13==0 and i>0
  notes.append(dict(id=f'note_{i}',title=rng.choice(['Project notes','Reading journal','Trip planning','Meeting notes','Ideas','Weekly review'])+' · '+f.city(),body=[f.paragraph(nb_sentences=4) for _ in range(15)],snippet=f.sentence(nb_words=12),date=(REF-timedelta(hours=i*7)).strftime('%b %d, %Y'),pinned=i%9==0,locked=locked,tags=[] if locked else ['work','research','personal','travel'][i%4:i%4+1],image='' if locked or i%3 else photos[i%4],folder=i%8))
 people=[dict(id=f'person_{i}',name=f.name(),initials=f.first_name()[0]+f.last_name()[0],place=rng.choice(['Home','Work','Demo Park','City Center']),status='Now' if i%3 else f'{i+1} min ago',x=15+(i*19)%70,y=20+(i*13)%55,sharing=i%5!=0) for i in range(24)]
 devices=[dict(id=f'device_{i}',name=n,symbol=s,battery=b,online=i%4!=2,place=['Home','Work','Demo Park'][i%3],x=22+i*9%60,y=25+i*11%50) for i,(n,s,b) in enumerate([(f.first_name()+"’s iPhone",'device',64),('Personal MacBook','laptop',82),('iPad','screen',32),('Apple Watch','watch',71),('AirPods','headphones',54),('Work iPhone','device',24),('Travel iPad','screen',90),('Family MacBook','laptop',48)])]
 items=[dict(id=f'item_{i}',name=n,symbol=s,place=['Home','Work','Demo Park'][i%3],x=18+i*13%65,y=22+i*9%50) for i,(n,s) in enumerate([('Keys','tag'),('Backpack','bag'),('Travel case','bag'),('Bike','compass'),('Camera bag','camera'),('Wallet','wallet'),('Luggage','plane'),('Headphones','headphones')])]
 apps=[dict(name=n,symbol=s,minutes=v,storage=st) for n,s,v,st in [('Notes','note',45,1830),('Messages','message',32,5240),('Safari','link',28,1290),('Photos','photo',22,14700),('Music','speaker',18,6500),('Maps','location',15,2100),('Mail','mail',14,970),('Calendar','calendar',12,340),('Reminders','check',11,220),('FaceTime','video',10,430),('Files','folder',9,2870),('Voice Memos','mic',6,740)]]
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,tasks=tasks,notes=notes,all_notes=notes,hero_note=notes[0],locked_note=next(n for n in notes if n['locked']),hero_task=tasks[1],people=people,devices=devices,items=items,hero_device=devices[0],hero_person=people[1],photos=photos,apps=apps,settings=[dict(symbol=s,title=t,subtitle=v) for s,t,v in SETTINGS],networks=[dict(name=f.company()+' Wi-Fi',secured=i%4!=0) for i in range(14)],folders=[dict(name=n,count=sum(x['folder']==i for x in notes)) for i,n in enumerate(['Notes','Work','Research','Personal','Travel','Archive','Shared','Recently Deleted'])],profile=f.name(),email='demo.account@example.test',icons=ICONS,sample_index=sample_index,reference=REF.strftime('%B %d, %Y'))
def apply_state(base,state,include_promotions=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),selected=state in ['selected','section_selected'],notification=state=='notification',query='',promotions=include_promotions and base['layout'] in ['notes_list','notes_editor','reminders_home'],map_visible=base['app']=='findmy' and base['layout'] not in ['findmy_nearby','findmy_lost'],map_pins=state not in ['no_location','empty'],active_findmy='people' if base['layout']=='findmy_people' else 'items' if base['layout'] in ['findmy_items','findmy_nearby'] else 'me' if base['layout']=='findmy_me' else 'devices')
 if base['layout']=='reminders_completed':d['tasks']=[t for t in d['tasks'] if t['done']]
 elif base['layout']=='reminders_today':d['tasks']=[t for t in d['tasks'] if t['day']<=0 and (t['done'] if state=='completed' else not t['done'])]
 elif base['layout']=='reminders_scheduled':d['tasks']=[t for t in d['tasks'] if t['day']>=0 and (state=='completed_visible' or not t['done'])]
 elif base['app']=='reminders' and state!='completed_visible':d['tasks']=[t for t in d['tasks'] if not t['done']]
 if state=='overdue':d['tasks']=[t for t in d['tasks'] if t['day']<0]
 if state=='priority_sort':d['tasks'].sort(key=lambda x:x['priority'],reverse=True)
 if state=='next_week':d['tasks']=[t for t in d['tasks'] if t['day']>=7]
 if state in ['search_results','no_results']:d['query']='Research'
 if state=='search_results':d['notes']=[n for n in d['notes'] if 'research' in n['tags']];d['tasks']=d['tasks'][::5];d['settings']=[x for x in d['settings'] if x['title'] in ['Privacy & Security','Apps']]
 if state=='no_results':d['settings']=[]
 if state=='pinned':d['notes']=[n for n in d['notes'] if n['pinned']]
 if state in ['work','multiple','excluded','smart_folder'] and base['layout']=='notes_tags':
  d['notes']=[n for n in d['notes'] if 'work' not in n['tags']] if state=='excluded' else [n for n in d['notes'] if 'work' in n['tags'] or (state=='multiple' and 'research' in n['tags'])]
 if state=='empty':d['tasks']=[];d['notes']=[];d['folders']=[];d['items']=[]
 if state=='restored':d['tasks']=d['tasks'][2:]
 d['groups']=[dict(name=s,tasks=[t for t in d['tasks'] if t['section']==s]) for s in ['Planning','In Progress','Review','Done']]
 d['calendar_cells']=[day for week in calendar.Calendar(firstweekday=0).monthdayscalendar(2026,12) for day in week]
 d['battery_levels']=([95,89,80,72,64,55,46,38,29,22,17,12] if state=='low_battery' else [40,39,37,35,34,32,35,40,46,52,58,64] if state=='charging' else [95,92,89,86,82,79,76,73,70,68,66,64])
 d['hourly_screen_minutes']=[0,0,0,0,0,0,8,12,15,20,18,12,17,19,15,14,10,18,16,12,8,5,3,0]
 d['weekly_screen_minutes']=[185,210,166,241,198,232,222]
 d['weekly_average_minutes']=round(sum(d['weekly_screen_minutes'])/7)
 d['weekly_average']=f"{d['weekly_average_minutes']//60}h {d['weekly_average_minutes']%60}m"
 d['total_screen_minutes']=sum(a['minutes'] for a in d['apps']);d['screen_total']=f"{d['total_screen_minutes']//60}h {d['total_screen_minutes']%60}m"
 return d
