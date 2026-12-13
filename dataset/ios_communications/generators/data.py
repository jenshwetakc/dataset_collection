from pathlib import Path
from datetime import datetime,timedelta
from functools import lru_cache
import json,base64,mimetypes,random,hashlib,copy,itertools
from faker import Faker
from .icons import ICONS
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'page_states.json').read_text())
REF=datetime(2026,12,6,9,41)
@lru_cache(maxsize=10)
def uri(path):
 p=Path(path);return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'ios-comms:{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 photos=[uri(p) for p in sorted((ROOT/'assets').glob('*.jpg')) if not p.stem.startswith('portrait')];portraits=[uri(p) for p in sorted((ROOT/'assets').glob('portrait*.jpg'))]
 people=[]
 for i in range(144):
  first,last=f.first_name(),f.last_name();people.append(dict(id=f'person_{i}',first=first,last=last,name=first+' '+last,initials=first[0]+last[0],phone=f'+1 (202) 555-{100+i%100:04d}',email=f'{first.lower()}.{last.lower()}{i}@example.test',company=f.company(),address=f.street_address()+', '+f.city(),birthday=f.date_of_birth(minimum_age=20,maximum_age=70).strftime('%B %d'),notes=f.paragraph(nb_sentences=3),color=['slate','rose','ocean','plum','mint'][i%5],favorite=i%7==0,portrait=portraits[i%len(portraits)] if portraits else ''))
 people.sort(key=lambda p:(p['last'],p['first']));groups=[dict(letter=k,people=list(g)) for k,g in itertools.groupby(people,key=lambda p:p['last'][0])]
 calls=[dict(id=f'call_{i}',person=people[i%len(people)],missed=i%4==0,outgoing=i%3==0,voicemail=i%6==0,unknown=i%11==0,time=(REF-timedelta(minutes=i*47)).strftime('%I:%M %p') if i<10 else (REF-timedelta(days=i//10)).strftime('%b %d'),duration=f'{rng.randint(0,9)}:{rng.randint(10,59):02d}',transcript=f.paragraph(nb_sentences=3)) for i in range(96)]
 threads=[dict(id=f'thread_{i}',person=people[i],snippet=f.sentence(nb_words=12),time=calls[i]['time'],unread=i%4==0,pinned=i<3,group=i%8==0,muted=i%9==0,promo=i in [12,27,44,60]) for i in range(72)]
 messages=[dict(id=f'message_{i}',text=f.sentence(nb_words=rng.randint(6,20)),sent=i%3==0,time=(REF-timedelta(minutes=96-i)).strftime('%I:%M %p'),photo=photos[i%len(photos)] if i%19==7 else '',reaction=i%17==6) for i in range(96)]
 messages[-1]['sent']=True
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,people=people,groups=groups,calls=calls,threads=threads,messages=messages,photos=photos,hero=people[0],profile=people[1],icons=ICONS,sample_index=sample_index)
def apply_state(base,state,include_promotions=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),selected=state in ['selected','participant_selected','selected_contact'],notification=state=='notification',query='',promotions=include_promotions and base['layout'] in ['inbox','thread','filters'],phone_layout='unified' if base['layout']=='calls' else 'classic',nav_key=base['layout'])
 if state=='missed':d['calls']=[x for x in d['calls'] if x['missed']]
 if state=='voicemails':d['calls']=[x for x in d['calls'] if x['voicemail']]
 if state=='unknown':d['calls']=[x for x in d['calls'] if x['unknown']]
 if state in ['empty','no_results']:d['people']=[];d['groups']=[];d['calls']=[];d['threads']=[];d['photos']=[]
 if state=='search_results':
  d['query']=d['hero']['last'];d['people']=[x for x in d['people'] if x['last']==d['hero']['last']];d['calls']=[x for x in d['calls'] if x['person']['last']==d['hero']['last']]
 if d['promotions']:
  for i,t in enumerate(d['threads']):
   if t['promo']:
    t['person']=dict(t['person'],name=['North Café','Bright Trips','Studio Desk','Morning Market'][i%4],first='Business',initials='B',color='ocean');t['snippet']='Promotional message from a fictional business. Reply STOP to opt out.'
 if state=='unread':d['threads']=[x for x in d['threads'] if x['unread']]
 if state=='pinned':d['threads']=[x for x in d['threads'] if x['pinned']]
 if state=='reordered':d['people']=list(reversed(d['people']))
 if state=='recovered':d['threads']=d['threads'][3:]
 if state=='merged':d['people']=d['people'][1:]
 if state in ['promotions','transactions']:d['threads']=[x for x in d['threads'] if x['promo']]
 if state=='unknown_senders':d['threads']=d['threads'][8::4]
 if state=='audio':d['calls']=[x for x in d['calls'] if x['outgoing']]
 if base['layout']=='contacts':d['groups']=[dict(letter=k,people=list(g)) for k,g in itertools.groupby(d['people'],key=lambda p:p['last'][0])]
 return d
