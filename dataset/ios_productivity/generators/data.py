from pathlib import Path
from datetime import datetime,timedelta
import json,random,hashlib,copy
from faker import Faker
from .icons import ICONS
ROOT=Path(__file__).resolve().parents[1];PAGES=json.loads((ROOT/'page_states.json').read_text());REF=datetime(2026,12,6,9,41)
ACTION_TYPES=[('calendar','Get Upcoming Events','Calendar','Next 3 events'),('location','Get Current Location','Location','Current location'),('cloud','Get Current Weather','Weather','Current Location'),('branch','If','Scripting','Weather Condition contains Rain'),('message','Text','Text','Remember an umbrella'),('speaker','Speak Text','Speech','Text'),('branch','Otherwise','Scripting',''),('message','Text','Text','Have a good morning'),('branch','End If','Scripting',''),('repeat','Repeat with Each','Scripting','Calendar Events'),('document','Get Details of Calendar Events','Calendar','Title'),('message','Add to Variable','Variables','Briefing'),('repeat','End Repeat','Scripting',''),('document','Combine Text','Text','Briefing with New Lines'),('bell','Show Notification','Notifications','Combined Text'),('speaker','Speak Text','Speech','Combined Text')]
def generate_data(page,sample_index=0):
 title,layout,states=PAGES[page];seed=int(hashlib.sha256(f'ios-productivity:{page}:{sample_index}'.encode()).hexdigest()[:12],16);f=Faker('en_US');f.seed_instance(seed);rng=random.Random(seed)
 memos=[]
 for i in range(84):
  secs=1230 if i==0 else rng.randint(90,1600);stamp=REF-timedelta(hours=i*5);wave=[rng.randint(5,95) for _ in range(160)]
  memos.append(dict(id=f'memo_{i}',title=rng.choice(['Planning session','Field notes','Interview','Lecture','Song idea','Voice journal'])+' · '+f.city(),date=stamp.strftime('%b %d, %Y'),seconds=secs,duration=f'{secs//60:02d}:{secs%60:02d}',favorite=i%6==0,deleted=i%11==0 and i>0,folder=i%7,wave=wave,transcript=[dict(time=f'{j//2:02d}:{j%2*30:02d}',text=f.paragraph(nb_sentences=3)) for j in range(35)]))
 transactions=[]
 for i in range(100):
  cents=rng.randint(250,25999);stamp=REF-timedelta(hours=i*8)
  transactions.append(dict(id=f'tx_{i}',merchant=f.company(),category=['Food & Drink','Travel','Shopping','Services'][i%4],symbol=['bag','plane','bag','gear'][i%4],cents=cents,amount=f'${cents/100:,.2f}',date=stamp.strftime('%b %d, %Y'),time=stamp.strftime('%I:%M %p'),pending=i%9==0,refund=i%17==0 and i>0,city=f.city(),address=f.street_address()))
 cards=[dict(id=f'card_{i}',title=t,issuer='Aster Bank' if i<2 else 'North Transit',last4=n,style=c,balance=b) for i,(t,n,c,b) in enumerate([('Everyday Debit','4821','ocean','$2,184.30'),('Travel Credit','7394','plum','$1,420.00'),('Metro Transit','1906','mint','$24.50')])]
 passes=[dict(id=f'pass_{i}',title=rng.choice(['North Air','City Museum','Harbor Cinema','Morning Café','Weekend Festival']),type=['Boarding pass','Event ticket','Loyalty card'][i%3],color=['ocean','plum','mint','amber'][i%4],date=(REF+timedelta(days=i-3)).strftime('%b %d, %Y'),expired=i%5==0,points=120+i*45) for i in range(24)]
 shortcuts=[dict(id=f'shortcut_{i}',title=rng.choice(['Morning briefing','Log a thought','Plan my day','Travel checklist','Quick note','Focus session','Share location','Reading queue','Meeting prep','Evening journal'])+(' '+str(i//10+1) if i>=10 else ''),color=['ocean','plum','mint','amber','rose','slate'][i%6],symbol=['calendar','mic','document','plane','edit','clock','location','document','group','star'][i%10],count=rng.randint(3,18),favorite=i%5==0,description=f.sentence(nb_words=12)) for i in range(60)]
 actions=[dict(id=f'action_{i}',symbol=a,title=b,category=c,value=d) for i,(a,b,c,d) in enumerate(ACTION_TYPES)]
 automations=[dict(id=f'automation_{i}',name=['At 7:00 AM','When I arrive at Work','When Notes is opened','When battery falls below 20%','When connected to Home Wi-Fi','When charging starts'][i%6],description=shortcuts[i]['title'],enabled=i%4!=0,symbol=['clock','location','grid','battery','wifi','bolt'][i%6]) for i in range(30)]
 return dict(page=page,title=title,layout=layout,app=page.split('_')[0],states=states,memos=[x for x in memos if not x['deleted']],all_memos=memos,hero_memo=memos[0],transactions=transactions,hero_tx=transactions[1],cards=cards,passes=passes,shortcuts=shortcuts,hero_shortcut=shortcuts[0],actions=actions,action_catalog=[dict(id=f'catalog_{i}',symbol=a,title=b,category=c,value='') for i,(a,b,c) in enumerate([('calendar','Get Upcoming Events','Calendar'),('calendar','Find Calendar Events','Calendar'),('calendar','Add New Event','Calendar'),('location','Get Current Location','Location'),('location','Get Travel Time','Maps'),('cloud','Get Current Weather','Weather'),('cloud','Get Weather Forecast','Weather'),('document','Get Text from Input','Text'),('document','Combine Text','Text'),('document','Split Text','Text'),('document','Match Text','Text'),('document','Replace Text','Text'),('document','Show Result','Scripting'),('document','Ask for Input','Scripting'),('branch','If','Scripting'),('repeat','Repeat','Scripting'),('repeat','Repeat with Each','Scripting'),('clock','Wait','Scripting'),('photo','Find Photos','Photos'),('photo','Select Photos','Photos'),('photo','Resize Image','Images'),('photo','Crop Image','Images'),('photo','Convert Image','Images'),('folder','Get File from Folder','Files'),('folder','Save File','Files'),('folder','Get Contents of Folder','Files'),('mic','Record Audio','Media'),('speaker','Play Sound','Media'),('speaker','Speak Text','Speech'),('mail','Send Email','Mail'),('message','Send Message','Messages'),('phone','Call','Phone'),('video','FaceTime','FaceTime'),('link','Open URLs','Web'),('link','Get Contents of URL','Web'),('link','Get URLs from Input','Web'),('bell','Show Notification','Notifications'),('gear','Set Focus','Device'),('gear','Set Brightness','Device'),('battery','Get Battery Level','Device'),('wifi','Set Wi-Fi','Device'),('bolt','Run Shortcut','Shortcuts'),('document','Set Variable','Variables'),('document','Add to Variable','Variables')])],automations=automations,folders=[dict(name=n,count=10+i*3,symbol='folder') for i,n in enumerate(['Work','Personal','Research','Interviews','Music ideas','Travel','Archive'])],icons=ICONS,profile=f.name(),sample_index=sample_index,offers=[dict(title='A little extra for your next visit',subtitle='Fictional café loyalty offer · 2× points'),dict(title='Explore a weekend away',subtitle='Fictional issuer travel offer')])
def apply_state(base,state,include_offers=True):
 if state not in base['states']:raise ValueError(state)
 d=copy.deepcopy(base);d.update(state=state,popup_visible=state.endswith('_dialog'),selected=state in ['selected','selected_action'],notification=state=='notification',offers_visible=include_offers and base['layout'] in ['wallet_home','wallet_passes','shortcuts_gallery'],query='',active_tab='automation' if base['layout'] in ['shortcuts_automation','shortcuts_trigger'] else 'gallery' if base['layout'] in ['shortcuts_gallery','shortcuts_detail'] else 'shortcuts',title_bar=base['title'])
 if base['layout']=='memos_deleted':d['memos']=[x for x in d['all_memos'] if x['deleted']]
 if state=='favorites':d['memos']=[x for x in d['memos'] if x['favorite']];d['shortcuts']=[x for x in d['shortcuts'] if x['favorite']]
 if state in ['empty','unavailable']:d['memos']=[];d['folders']=[];d['automations']=[]
 if state=='empty':d['shortcuts']=[]
 if state=='search_results':d['query']='Planning';d['memos']=[dict(x,title='Planning · '+x['title']) for x in d['memos'][::5]];d['shortcuts']=d['shortcuts'][::5];d['transactions']=d['transactions'][::7]
 if state=='reordered':d['folders'].reverse();d['cards'].reverse();d['actions'][0],d['actions'][1]=d['actions'][1],d['actions'][0]
 if state=='pending':d['transactions']=[x for x in d['transactions'] if x['pending']]
 if state=='refunds':d['transactions']=[x for x in d['transactions'] if x['refund']]
 if base['layout'] in ['wallet_home','wallet_passes'] and state!='expired':d['passes']=[x for x in d['passes'] if not x['expired']]
 if state=='expired':d['passes']=[x for x in d['passes'] if x['expired']]
 if state=='loyalty':d['passes']=[x for x in d['passes'] if x['type']=='Loyalty card']
 if state=='recovered':d['memos']=d['memos'][2:]
 if state=='custom_folder':d['memos']=[x for x in d['memos'] if x['folder']==1]
 if state=='disabled':d['automations']=[dict(x,enabled=False) for x in d['automations']]
 if state=='selected_text':d['query']='Planning'
 d['weekly_spend']=[sum(t['cents'] for t in base['transactions'] if not t['refund'] and (REF.date()-datetime.strptime(t['date'],'%b %d, %Y').date()).days==age) for age in range(6,-1,-1)]
 if base['layout']=='shortcuts_gallery' and state=='search_results':d['shortcuts']=[x for x in base['shortcuts'] if 'Morning' in x['title']];d['query']='Morning'
 d['weekly_total']=f"${sum(d['weekly_spend'])/100:,.2f}"
 return d
