from pathlib import Path
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
import json,random,hashlib,base64,copy,calendar
from faker import Faker
ROOT=Path(__file__).resolve().parents[1]
PAGES=json.loads((ROOT/'page_states.json').read_text())
NOW=datetime(2026,12,6,9,41,tzinfo=ZoneInfo('Asia/Seoul'))
CITIES=[('Seoul','Asia/Seoul'),('London','Europe/London'),('New York','America/New_York'),('Tokyo','Asia/Tokyo'),('Paris','Europe/Paris'),('Sydney','Australia/Sydney'),('Singapore','Asia/Singapore'),('Dubai','Asia/Dubai'),('Los Angeles','America/Los_Angeles'),('Berlin','Europe/Berlin'),('Toronto','America/Toronto'),('Auckland','Pacific/Auckland')]
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 events=[]
 for i in range(90):
  day=i//5;hour=8+i%5*2
  events.append(dict(id=f'event_{i}',title=rng.choice(['Design review','Planning','Research sync','Project update','Study session','Lunch with'])+' · '+f.first_name(),date=(NOW+timedelta(days=day)).strftime('%a, %b %d'),hour=hour,time=f'{hour:02d}:00',end=f'{hour+1:02d}:00',day=day,location=f.company(),owner=f.name(),email=f.email(),description=f.paragraph(nb_sentences=3),color=['blue','green','purple','orange'][i%4]))
 alarms=[dict(id=f'alarm_{i}',time=f'{6+i//4:02d}:{(i%4)*15:02d}',label=rng.choice(['Wake up','Study break','Stretch','Leave for work','Evening walk'])+' · '+f.first_name(),enabled=i%3!=1) for i in range(20)]
 history=[]
 for i in range(100):
  a=rng.randint(1,900);b=rng.randint(1,99);history.append(dict(expression=f'{a} × {b}',result=f'{a*b:,}',date=(NOW-timedelta(days=i//10)).strftime('%b %d'),id=f'calc_{i}'))
 cities=[dict(name=n,time=NOW.astimezone(ZoneInfo(z)).strftime('%H:%M'),date=NOW.astimezone(ZoneInfo(z)).strftime('%a, %b %d'),zone=z) for n,z in CITIES]
 return dict(page=page,title=title,layout=layout,states=states,app=page.split('_')[0],events=events,alarms=alarms,history=history,cities=cities,people=[dict(name=f.name(),email=f.email()) for _ in range(12)],tasks=[dict(title=f.sentence(nb_words=5).rstrip('.'),date=(NOW+timedelta(days=i-4)).strftime('%a, %b %d'),done=i%4==0) for i in range(50)],profile=f.name(),font='data:font/ttf;base64,'+base64.b64encode((ROOT/'assets/symbols.ttf').read_bytes()).decode(),sample_index=sample_index)
def apply_state(base,state,include_ads=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),notification=state=='notification',selected=state=='selected',ads=include_ads and base['layout'] in ['agenda','history','world','tasks'],month=1 if state=='next_month' else 12,year=2027 if state=='next_month' else 2026)
 d['month_rows']=calendar.Calendar(firstweekday=0).monthdayscalendar(d['year'],d['month'])
 d['month_name']=calendar.month_name[d['month']]
 if state=='empty':d['history']=[]
 if state=='completed':d['tasks']=[x for x in d['tasks'] if x['done']]
 if state=='pending':d['tasks']=[x for x in d['tasks'] if not x['done']]
 if state=='no_results':d['events']=[]
 if state=='results':d['events']=d['events'][::7]
 d['expression'],d['result']={'empty':('','0'),'expression':('128 × 24 + 36','3,108'),'negative':('−45 × 12','−540'),'error':('1 ÷ 0','Cannot divide by zero'),'result':('128 × 24','3,072')}.get(state,('sin(30)','0.5') if base['layout']=='scientific' else ('128 × 24','3,072'))
 if base['layout']=='scientific' and state=='radians':d['expression'],d['result']='sin(π ÷ 6)','0.5'
 if base['layout']=='scientific' and state=='inverse':d['expression'],d['result']='sin⁻¹(0.5)','30'
 return d
