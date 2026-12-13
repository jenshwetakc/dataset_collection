from __future__ import annotations
import copy,base64,mimetypes,random
from pathlib import Path
from datetime import date,timedelta
from faker import Faker
STATES={'feed': ['following', 'club_filter', 'selected', 'loading', 'cookie_banner', 'notifications'], 'activity_detail': ['overview', 'kudos', 'selected', 'partial', 'share', 'privacy'], 'activity_analysis': ['pace', 'elevation', 'heart_rate', 'loading', 'lap_selected', 'tooltip'], 'my_activities': ['all', 'runs', 'selected', 'empty', 'loading', 'delete'], 'athlete_profile': ['overview', 'stats', 'following', 'loading', 'edit', 'notifications'], 'training_log': ['distance', 'time', 'elevation', 'loading', 'selected', 'filters'], 'training_calendar': ['month', 'week', 'selected', 'loading', 'event', 'filters'], 'routes': ['saved', 'recommended', 'selected', 'loading', 'share', 'delete'], 'route_builder': ['running', 'cycling', 'waypoint', 'partial', 'save', 'discard'], 'segment_explore': ['running', 'cycling', 'selected', 'partial', 'filters', 'tooltip'], 'segment_detail': ['overview', 'leaderboard', 'my_results', 'loading', 'starred', 'share'], 'clubs': ['discover', 'joined', 'selected', 'loading', 'join', 'notifications'], 'club_detail': ['feed', 'leaderboard', 'events', 'loading', 'event', 'share'], 'challenges': ['discover', 'joined', 'completed', 'loading', 'join', 'cookie_side'], 'gear': ['shoes', 'bikes', 'retired', 'loading', 'add', 'delete'], 'upload_activity': ['file', 'device', 'processing', 'partial', 'manual', 'error'], 'edit_activity': ['details', 'sport', 'selected', 'saving', 'privacy', 'discard'], 'settings': ['profile', 'display', 'privacy', 'loading', 'cookie_preferences', 'notifications']}
MODALS={'delete','discard','save','manual','add','join','event','privacy','edit','share','cookie_preferences'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES: raise ValueError(page)
 rng=random.Random(sample_index);fake=Faker();fake.seed_instance(sample_index)
 rows=[]
 for i in range(56):
  km=round(rng.uniform(3,18),2);secs=round(km*rng.randint(285,405));pace=round(secs/km)
  rows.append(dict(id=i+1,name=fake.name(),title=['Morning river run','Lunch loop','Sunset trail miles','Weekend long run','Recovery around the park','Hill repeat session','Easy waterfront miles'][i%7],sport='Run',km=km,seconds=secs,duration=f'{secs//3600}:{secs%3600//60:02d}:{secs%60:02d}',pace=f'{pace//60}:{pace%60:02d}',elevation=rng.randint(12,340),kudos=rng.randint(3,92),day=(date(2026,11,30)-timedelta(days=i)).isoformat(),club=['River Runners','Summit Collective','City Miles'][i%3]))
 a=rows[0];splits=[];remaining=a['km'];elapsed=0
 while remaining>.00001:
  km=round(min(1,remaining),2);remaining=round(remaining-km,2);sec=round(a['seconds']*km/a['km']) if remaining else a['seconds']-elapsed;elapsed+=sec;pace=round(sec/km)
  splits.append(dict(km=km,seconds=sec,duration=f'{sec//60}:{sec%60:02d}',pace=f'{pace//60}:{pace%60:02d}'))
 segment_rows=[]
 for row in rows:
  z=dict(row);z['km']=2.4;z['seconds']=round(row['seconds']/row['km']*2.4);pace=round(z['seconds']/2.4);z['duration']=f"{z['seconds']//60}:{z['seconds']%60:02d}";z['pace']=f'{pace//60}:{pace%60:02d}';segment_rows.append(z)
 image=None
 if assets_dir is None:
  try:
   from social_media.common.media_generator import ASSETS_ROOT
   assets_dir=ASSETS_ROOT
  except ImportError: assets_dir=Path(__file__).resolve().parents[3]/'assets'
 directory=Path(assets_dir)
 images=sorted(p for p in directory.rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if directory.is_dir() else []
 if images:
  p=images[sample_index%len(images)];image='data:'+str(mimetypes.guess_type(p)[0] or 'image/jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
 return dict(page=page,state=STATES[page][0],rows=rows,splits=splits,segment_rows=segment_rows,owner=rows[0]['name'],activity=rows[0],asset_image=image,selected_id=3,sample_index=sample_index,popup_visible=False,popup_mode=None,keyboard_visible=False,pointer_target='main_action',view_note='',message='',progress=46,total_km=round(sum(r['km'] for r in rows[:7]),2))
def apply_state(base,state):
 if state not in STATES[base['page']]: raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state;d['popup_visible']=state in MODALS;d['popup_mode']='modal' if state in MODALS else state if state in {'cookie_banner','cookie_side','notifications','filters','tooltip'} else None
 notes={'following':'Activities from people you follow','club_filter':'River Runners club activities','selected':'Selected item highlighted','kudos':'Athletes who gave kudos','pace':'Pace analysis','elevation':'Elevation gain view','heart_rate':'Heart rate analysis · synthetic sample','lap_selected':'Lap 3 selected for comparison','runs':'Running activity filter','stats':'Athlete statistics summary','following':'Following athletes','distance':'Weekly distance totals','time':'Weekly moving time totals','month':'Monthly training view','week':'Current week training view','recommended':'Recommended routes for running','waypoint':'Waypoint added to itinerary','cycling':'Cycling route preferences','running':'Running route preferences','starred':'Segment added to starred list','shoes':'Running shoes','bikes':'Bicycle equipment','retired':'Retired equipment','file':'Upload activity files','device':'Connect a recording device','details':'Activity details editor','sport':'Workout selected as run type','profile':'Profile preferences','display':'Distance and display preferences','completed':'Completed challenge collection','joined':'Joined community collection','lap_selected':'Selected lap performance','all':'All recorded activities'}
 d['view_note']=notes.get(state,'')
 if state=='club_filter':d['rows']=[r for r in d['rows'] if r['club']=='River Runners']
 if state=='empty':d['rows']=[]
 if state in {'loading','partial','processing','saving'}:d['message']='Simulated synchronization: some content is still loading.'
 if state=='error':d['message']='File could not be read. Choose a FIT, GPX or TCX file and try again.'
 return d
