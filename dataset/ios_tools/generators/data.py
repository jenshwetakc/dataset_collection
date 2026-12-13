"""Seeded fictional content. Never acquires camera, files, or real accounts."""
from pathlib import Path
from datetime import datetime,timedelta
import json,random,hashlib,base64,mimetypes,copy
from functools import lru_cache
from faker import Faker
from .icons import ICONS
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'page_states.json').read_text())
@lru_cache(maxsize=8)
def uri(p):
 return 'data:'+mimetypes.guess_type(p)[0]+';base64,'+base64.b64encode(Path(p).read_bytes()).decode()
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker();f.seed_instance(seed);r=random.Random(seed)
 photos=[uri(p) for p in sorted((ROOT/'assets').glob('*.jpg'))];ref=datetime(2026,12,6,9,41)
 records=[]
 for i in range(96):
  ext=['pdf','jpg','pages','xlsx','zip','m4a'][i%6]
  records.append(dict(id=i,title=r.choice(['Field report','Project brief','Research notes','Design review','Travel plan','Meeting summary'])+' — '+f.city(),name=f'{f.word()}_{i+1:03d}.{ext}',ext=ext,subtitle=f.sentence(nb_words=10),body=[f.paragraph(nb_sentences=4) for _ in range(12)],person=f.name(),date=(ref-timedelta(hours=i*3)).strftime('%b %d, %H:%M'),size=f'{r.randint(1,80)}.{r.randint(0,9)} MB',bytes=r.randint(100,99999),image=photos[i%len(photos)],tag=['work','personal','research','travel'][i%4],selected=False,progress=25+i%65))
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,records=records,hero=records[0],icons=ICONS,photos=photos,camera_house=uri(ROOT/'assets/house.jpg'),camera_coffee=uri(ROOT/'assets/coffee.jpg'),sample_index=sample_index,paragraphs=records[0]['body'],folders=[dict(name=n,count=r.randint(8,240)) for n in ['iCloud Drive','On My iPhone','Downloads','Research','Personal','Work','Scans','Archive','Recently Deleted']],measurements=[dict(name=f'{f.word().title()} {i+1}',length=round(r.uniform(12,210),1),area=round(r.uniform(.3,4),2),date=(ref-timedelta(days=i)).strftime('%b %d'),image=photos[i%len(photos)]) for i in range(48)])
def apply_state(base,state,include_promotions=False):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),notification=state=='notification',selected=state in ['selected','page_selected'],query='Research' if state=='search_results' else '',promotions=include_promotions,grid=state in ['grid','gallery'],filter=state,zoom=6.5 if state=='zoomed' else 2.0,angle=0 if state in ['level','reference_set'] else -7)
 if state=='empty':d['records']=[];d['measurements']=[];d['folders']=[]
 if state=='search_results':d['records']=[x for x in d['records'] if 'Research' in x['title']]
 if state in ['work','multiple','excluded']:d['records']=[x for x in d['records'] if (x['tag']!='work' if state=='excluded' else x['tag'] in (['work','research'] if state=='multiple' else ['work']))]
 if state=='sorted_size':d['records'].sort(key=lambda x:x['bytes'],reverse=True)
 if state=='search_results' and base['app']=='measure':d['measurements']=d['measurements'][::4]
 if state=='restored':d['records']=d['records'][3:]
 for x in d['records']:x['selected']=d['selected'] and x['id']%3==0
 return d
