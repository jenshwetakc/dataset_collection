from pathlib import Path
from datetime import datetime,timedelta
import json,hashlib,random,base64,copy
from faker import Faker
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'page_states.json').read_text())
REF=datetime(2026,12,6,9,41)
TYPES=[('pdf','picture_as_pdf','Document'),('zip','folder_zip','Archive'),('mp3','audio_file','Audio'),('jpg','image','Image'),('apk','android','Application'),('mp4','video_file','Video')]
TILES=[('wifi','Internet'),('bluetooth','Bluetooth'),('flashlight_on','Flashlight'),('do_not_disturb_on','Do Not Disturb'),('alarm','Alarm'),('airplanemode_active','Airplane mode'),('screen_rotation','Auto-rotate'),('battery_saver','Battery Saver'),('cast','Cast'),('qr_code_scanner','QR scanner'),('hotspot','Hotspot'),('location_on','Location'),('screen_record','Screen record'),('dark_mode','Dark theme'),('mic_off','Microphone access'),('camera_alt','Camera access')]
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'platform:{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 files=[]
 for i in range(96):
  ext,symbol,kind=TYPES[i%6];size=rng.randint(120,95000)
  files.append(dict(id=f'file_{i}',name=f.slug()+'_'+str(i)+'.'+ext,ext=ext,symbol=symbol,kind=kind,size=size,size_text=f'{size/1024:.1f} MB',date=(REF-timedelta(hours=i*3)).strftime('%b %d, %Y'),source='downloads.example.test',progress=10+i%8*10))
 notices=[dict(id=f'notice_{i}',app=['Messages','Calendar','Downloads','Mail','System'][i%5],symbol=['chat','event','download','mail','settings'][i%5],title=f.name() if i%5==0 else f.sentence(nb_words=5).rstrip('.'),body=f.sentence(nb_words=14),time=f'{i+1} min',sender=f.first_name()) for i in range(36)]
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,files=files,notices=notices,tiles=[dict(symbol=a,label=b,on=i in [0,1,4,6,14,15]) for i,(a,b) in enumerate(TILES)],contacts=[dict(name=f.name(),initial=f.first_name()[0]) for _ in range(12)],networks=[dict(name=f.company()+' Wi-Fi',strength=['Strong','Good','Fair'][i%3],secure=i%4!=0) for i in range(12)],package=dict(name='Trail Notes',package_id='test.example.trailnotes',version='2.4.0',old_version='2.3.1',size='24.8 MB',source='Files',filename='trail-notes-2.4.0.apk',developer=f.company()),profile=f.name(),sample_index=sample_index,font='data:font/ttf;base64,'+base64.b64encode((ROOT/'assets/symbols.ttf').read_bytes()).decode())
def apply_state(base,state,include_ads=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),selected=state in ['selected','selected_contact','source_selected'],ads=include_ads and base['layout'] in ['files','file_grid','search','storage'],query='',notification=state=='notification')
 if state in ['empty','no_results']:d['files']=[];d['notices']=[]
 if state=='sort_size':d['files'].sort(key=lambda x:x['size'],reverse=True)
 if state=='sort_name':d['files'].sort(key=lambda x:x['name'])
 if state=='images':d['files']=[x for x in d['files'] if x['ext']=='jpg']
 if state in ['documents','type_filter']:d['files']=[x for x in d['files'] if x['ext']=='pdf']
 if state in ['results','no_results','type_filter']:d['query']='report';d['files']=[dict(x,name='report_'+x['name']) for x in d['files'][:18]]
 if state=='large_files':d['files']=[x for x in d['files'] if x['size']>50000]
 if state=='duplicates':d['files']=d['files'][:12]
 if state=='reordered':d['tiles']=list(reversed(d['tiles']))
 if state=='removed':d['tiles']=d['tiles'][1:]
 if state=='added':d['tiles'].append(dict(symbol='bedtime',label='Bedtime mode',on=False))
 if state=='airplane':
  for tile in d['tiles']:tile['on']=tile['label']=='Airplane mode'
 if state=='wifi_off':d['tiles'][0]['on']=False
 if state=='restored':d['files']=d['files'][3:]
 if state=='silent':d['notices']=[x for x in d['notices'] if x['app'] in ['Downloads','System']]
 if state=='conversation':d['notices']=[x for x in d['notices'] if x['app']=='Messages']
 if state=='renamed':d['files'][0]['name']='renamed-report.pdf'
 return d
