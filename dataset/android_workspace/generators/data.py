from pathlib import Path
from datetime import datetime,timedelta
from functools import lru_cache
import json,hashlib,random,base64,mimetypes,copy
from faker import Faker
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'page_states.json').read_text())
REF=datetime(2026,12,6,9,41)
CATEGORIES=[('wifi','Network & internet','Mobile, Wi-Fi, hotspot'),('devices','Connected devices','Bluetooth, pairing'),('apps','Apps','Permissions, defaults'),('notifications','Notifications','History, conversations'),('battery_full','Battery','Usage, Battery Saver'),('storage','Storage','Internal storage'),('volume_up','Sound & vibration','Volume, Do Not Disturb'),('brightness_6','Display & touch','Brightness, theme, timeout'),('wallpaper','Wallpaper & style','Home screen, lock screen'),('accessibility_new','Accessibility','Display, interaction, audio'),('security','Security & privacy','App security, privacy dashboard'),('pin_drop','Location','Location access'),('account_circle','Passwords & accounts','Accounts, autofill'),('digital_wellbeing','Digital Wellbeing','Screen time, focus'),('settings','System','Languages, gestures, backup'),('mobile','About phone','Device information')]
@lru_cache(maxsize=8)
def uri(path):
 p=Path(path);return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'workspace:{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 photos=[uri(p) for p in sorted((ROOT/'assets').glob('*.jpg'))];all_files=[]
 for i in range(108):
  ext,symbol,kind=[('pdf','picture_as_pdf','Document'),('jpg','image','Image'),('mp4','screen_record','Recording'),('mp3','audio_file','Audio'),('zip','folder_zip','Archive'),('txt','description','Text')][i%6];size=rng.randint(100,96000);stamp=REF-timedelta(hours=i*3)
  all_files.append(dict(id=f'file_{i}',name=('screen-recording-'+stamp.strftime('%Y%m%d-%H%M%S') if ext=='mp4' else f.slug()+'_'+str(i))+'.'+ext,ext=ext,symbol=symbol,kind=kind,size=size,size_text=f'{size/1024:.1f} MB',date=stamp.strftime('%b %d, %Y'),image=photos[(i//6)%len(photos)] if ext=='jpg' else '',starred=i%9==0,safe=i%17==0 and i>0,trashed=i%13==0 and i>0,duration_seconds=40+i*13,duration=f'{(40+i*13)//60:02d}:{(40+i*13)%60:02d}',title=f.sentence(nb_words=4).rstrip('.')))
 apps=[dict(id=f'app_{i}',name=name,symbol=symbol,size=f'{rng.randint(30,900)} MB',usage=f'{rng.randint(1,9)}%',disabled=i%7==0,last_used=f'{i+1} hours ago') for i,(name,symbol) in enumerate([('Files','folder'),('Notes','note'),('Calendar','calendar_month'),('Messages','chat'),('Clock','alarm'),('Maps','map'),('Camera','photo_camera'),('Browser','language'),('Music','music_note'),('Mail','mail'),('Gallery','photo_library'),('Calculator','calculate'),('Weather','cloud'),('Reader','menu_book'),('Recorder','mic'),('Travel','luggage'),('Finance','account_balance'),('Study','school'),('Fitness','fitness_center'),('Contacts','contacts'),('Tasks','task_alt'),('Drive','cloud_upload'),('Scanner','document_scanner'),('Shopping','shopping_bag')])]
 notices=[dict(id=f'notice_{i}',app=apps[i%len(apps)]['name'],symbol=apps[i%len(apps)]['symbol'],title=f.sentence(nb_words=5).rstrip('.'),body=f.sentence(nb_words=12),time=f'{i+1} min') for i in range(24)]
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,all_files=all_files,files=[x for x in all_files if not x['safe'] and not x['trashed']],apps=apps,notices=notices,categories=[dict(symbol=a,title=b,subtitle=c) for a,b,c in CATEGORIES],networks=[dict(name=f.company()+' Wi-Fi',secured=i%4!=0,strength=['Strong','Good','Fair'][i%3]) for i in range(15)],contacts=[dict(name=f.name(),initial=f.first_name()[0]) for _ in range(12)],folders=[dict(name=n,count=rng.randint(4,70)) for n in ['Download','Documents','Pictures','Movies','Music','Recordings','DCIM','Bluetooth','Projects','Archive','Screenshots','Ringtones']],profile=f.name(),device_name=f.first_name()+"’s phone",font=uri(ROOT/'assets/symbols.ttf'),sample_index=sample_index)
def apply_state(base,state,include_ads=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),selected=state=='selected',notification=state=='notification',query='',ads=include_ads and base['layout'] in ['browse','recents','search','clean'],active_nav='clean' if base['layout']=='clean' else 'browse')
 if base['app']=='recorder':d['files']=[x for x in d['files'] if x['kind']=='Recording']
 if state in ['images','image']:d['files']=[x for x in d['files'] if x['ext']=='jpg']
 if state=='videos':d['files']=[x for x in d['files'] if x['ext']=='mp4']
 if state in ['documents','document']:d['files']=[x for x in d['files'] if x['ext']=='pdf']
 if state in ['recordings','recording'] and base['app']=='files':d['files']=[x for x in d['files'] if x['ext']=='mp4']
 if state=='audio':d['files']=[x for x in d['files'] if x['ext']=='mp3']
 if state=='sort_duration':d['files'].sort(key=lambda x:x['duration_seconds'],reverse=True)
 if state=='sort_name':d['files'].sort(key=lambda x:x['name'])
 if state=='starred':d['files']=[x for x in d['files'] if x['starred']]
 if base['layout']=='trash':d['files']=[x for x in d['all_files'] if x['trashed'] and not x['safe']]
 if base['layout']=='safe':d['files']=[x for x in d['all_files'] if x['safe'] and not x['trashed']]
 if state=='restored':d['files']=d['files'][3:]
 if state in ['empty','no_results']:d['files']=[]
 if state in ['results','search_results']:
  d['query']='notes';d['files']=[dict(x,name='notes_'+x['name']) for x in d['files'][::4]];d['apps']=[x for x in d['apps'] if x['name']=='Notes'];d['categories']=[x for x in d['categories'] if x['title'] in ['Apps','Notifications']]
 if state=='no_results':d['query']='zzq';d['apps']=[];d['categories']=[]
 if state=='recent':d['apps']=d['apps'][:6]
 if state=='disabled' and base['layout']=='apps':d['apps']=[x for x in d['apps'] if x['disabled']]
 if state=='large_files':d['files']=[x for x in d['files'] if x['size']>50000]
 if state=='duplicates':d['files']=[dict(x,id=x['id']+'_'+str(j)) for x in d['files'][:6] for j in [0,1]]
 d['hero']=next((x for x in d['files']),base['files'][0])
 if base['layout']=='review':d['hero']=next(x for x in d['files'] if x['duration_seconds']>=150)
 return d
