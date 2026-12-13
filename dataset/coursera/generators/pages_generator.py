"""Deterministic fictional online learning scenarios."""
import base64,copy
from pathlib import Path
from functools import lru_cache
TITLES=['Python: From First Script to Real Projects','The Complete Web Development Workshop','Practical Data Analysis with SQL','User Experience Design Fundamentals','Machine Learning Through Hands-on Projects','Excel for Everyday Business Decisions','Photography: Light, Composition and Story','Project Management Essentials','Build Accessible React Interfaces','Digital Marketing Strategy in Practice','Cloud Architecture Foundations','Speak Confidently: Presentation Skills','Modern JavaScript Patterns','A Practical Guide to Product Management','Illustration and Visual Thinking','Cybersecurity Fundamentals','Financial Modeling for Beginners','Build Better Habits for Learning','Advanced Python Automation','Design Systems from Scratch','Introduction to Generative AI','Business Writing that Works','Mobile App Design Studio','Statistics for Curious Minds']
NAMES=['Maya Rivers','Alex Chen','Nora Fields','Theo Brooks','Lina Park','Amir Costa','Emma Lane','Ravi Morgan']
@lru_cache(maxsize=1)
def font_uri():return 'data:font/woff2;base64,'+base64.b64encode((Path(__file__).resolve().parents[1]/'assets/material-symbols-rounded.woff2').read_bytes()).decode()
@lru_cache(maxsize=64)
def artwork(i):
 colors=['#5022c3','#1e6055','#263d71','#9b3b54','#5a3c73','#825b16'];c=colors[i%6]
 svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360"><rect width="640" height="360" fill="'+c+'"/><circle cx="540" cy="40" r="160" fill="#ffffff" opacity=".1"/><rect x="44" y="53" width="360" height="240" rx="15" fill="#171b25"/><path d="M75 95h95M75 135h220M75 175h145M75 215h195M75 255h90" stroke="#c8adff" stroke-width="12"/><circle cx="487" cy="231" r="73" fill="#e3d6ff"/><path d="m468 194 49 37-49 37Z" fill="'+c+'"/></svg>'
 return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
CONFIG={
'home':('Learn without limits','recommended goals trending','cookie_banner goal_dialog notifications_drawer'),
'search':('Explore courses and programs','relevance highest_rated selected','filters_dialog search_popover cookie_dialog'),
'browse':('Browse by subject','data_science business technology','filters_dialog skill_dialog account_popover'),
'course':('Python for practical problem solving','overview modules reviews','enroll_dialog preview_dialog share_dialog'),
'specialization':('Applied data skills specialization','overview courses outcomes','enroll_dialog aid_dialog share_dialog'),
'degrees':('Discover online degrees','masters bachelors selected','degree_dialog request_info_dialog filters_dialog'),
'my_learning':('My learning','in_progress completed selected','deadline_dialog reminder_dialog unenroll_dialog'),
'player':('Functions and reusable code','playing paused transcript','speed_popover captions_popover note_dialog'),
'reading':('Reading: designing clear functions','article highlights completed','highlight_popover translate_popover report_dialog'),
'quiz':('Practice quiz: functions','ready selected feedback','submit_dialog exit_dialog deadline_dialog'),
'assignment':('Peer-graded project','instructions draft submitted','upload_dialog submit_dialog rubric_dialog'),
'lab':('Programming lab','notebook console results','launch_dialog reset_dialog files_drawer'),
'grades':('Grades and progress','all passed needs_attention','grade_dialog deadline_dialog appeal_dialog'),
'notes':('Your notes','all bookmarked selected','note_dialog export_dialog delete_dialog'),
'discussions':('Discussion forums','recent unanswered selected','post_dialog reply_dialog report_dialog'),
'certificates':('Accomplishments','certificates badges selected','certificate_dialog share_dialog name_dialog'),
'career':('Career resources','roles skills saved','career_dialog resume_dialog goal_dialog'),
'payments':('Purchases and subscriptions','active receipts cancelled','payment_dialog receipt_dialog cancel_dialog'),
'settings':('Account settings','profile notifications privacy','password_dialog profile_dialog delete_dialog'),
'help':('Learner Help Center','topics article contact','contact_dialog cookie_dialog feedback_dialog'),
}
PAGE_STATES={p:(v[1]+' scrolled '+v[2]).split() for p,v in CONFIG.items()}
POPUPS={s for v in CONFIG.values() for s in v[2].split()}
def generate_data(sample_index=0,page='home',media_dir=None):
 if page not in CONFIG:raise ValueError(page)
 people=[dict(name=n,initials=''.join(x[0] for x in n.split())) for n in NAMES]
 pool=sorted(p for p in (Path(media_dir)/'udemy').glob('*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}) if media_dir else []
 print(media_dir)
 def img(i):
  if not pool:return artwork(i+sample_index)
  p=pool[(i+sample_index)%len(pool)];return 'data:image/'+('jpeg' if p.suffix.lower() in {'.jpg','.jpeg'} else p.suffix[1:])+';base64,'+base64.b64encode(p.read_bytes()).decode()
 courses=[dict(id=i,title=TITLES[(i+sample_index)%len(TITLES)],partner=['Northbridge University','Open Skills Institute','Harbor School of Business','Cedar Technical Academy'][i%4],image=img(i),rating=round(4.5+i%5*.1,1),reviews=1240+i*137,progress=(i*13+24)%100,hours=12+i*2) for i in range(24)]
 return apply_state(dict(page=page,title=CONFIG[page][0],font_uri=font_uri(),people=people,profile=people[0],courses=courses,sample=sample_index),PAGE_STATES[page][0])
def apply_state(data,state):
 if state not in PAGE_STATES[data['page']]:raise ValueError(state)
 d=copy.deepcopy(data);i=PAGE_STATES[d['page']].index(state)
 if state=='highest_rated':d['courses']=sorted(d['courses'],key=lambda c:c['rating'],reverse=True)
 if state=='completed':d['courses']=[dict(c,progress=100) for c in d['courses'][:8]]
 d.update(state=state,state_index=min(i,2),labels=[x.replace('_',' ').title() for x in PAGE_STATES[d['page']][:3]],popup_visible=state in POPUPS,popup_title=state.rsplit('_',1)[0].replace('_',' ').title(),scroll_percent=45 if state=='scrolled' else 0,notification_visible=state in ['selected','feedback','submitted','scrolled'])
 return d
def reference_theme(mode='light'):
 dark=mode=='dark'
 return dict(mode=mode,semantic={'background':'#191d27' if dark else '#ffffff','on_background':'#f2f5fc' if dark else '#1f2430','surface':'#252b38' if dark else '#ffffff','on_surface':'#f2f5fc' if dark else '#1f2430','surface_variant':'#333d50' if dark else '#f0f5ff','on_surface_variant':'#d7e2f5' if dark else '#465369','primary':'#a5c6ff' if dark else '#0056d2','on_primary':'#102343' if dark else '#ffffff','border':'#67748b' if dark else '#c5cedb','icon':'#f2f5fc' if dark else '#1f2430','error':'#ffa5ad' if dark else '#a3152a'})
