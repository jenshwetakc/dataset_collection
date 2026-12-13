from __future__ import annotations
import base64,copy,mimetypes,random
from pathlib import Path
STATES={'classes': ['active', 'selected', 'archived', 'empty', 'join_dialog', 'class_menu'], 'stream': ['announcements', 'expanded', 'selected', 'scheduled', 'compose_panel', 'notification'], 'classwork': ['all_topics', 'selected', 'expanded', 'drafts', 'create_menu', 'topic_dialog'], 'assignment': ['assigned', 'selected', 'missing', 'turned_in', 'attachment_panel', 'turn_in_dialog'], 'create_assignment': ['editing', 'selected', 'scheduled', 'validation_error', 'schedule_panel', 'discard_dialog'], 'student_work': ['turned_in', 'assigned', 'missing', 'selected', 'return_dialog', 'private_comment'], 'people': ['students', 'teachers', 'selected', 'invited', 'invite_dialog', 'person_menu'], 'grades': ['overview', 'selected', 'missing', 'returned', 'grade_menu', 'export_dialog'], 'calendar': ['month', 'week', 'selected', 'agenda', 'event_panel', 'notification'], 'todo': ['assigned', 'missing', 'done', 'selected', 'filter_panel', 'notification'], 'materials': ['resources', 'selected', 'expanded', 'empty', 'resource_panel', 'share_dialog'], 'rubric': ['view', 'editing', 'selected', 'scoring', 'criterion_panel', 'delete_dialog'], 'settings': ['class_details', 'grading', 'notifications', 'selected', 'permissions_panel', 'save_dialog'], 'notifications': ['all', 'unread', 'selected', 'empty', 'notification_panel', 'cookie_corner'], 'question': ['instructions', 'responses', 'selected', 'closed', 'response_panel', 'submit_dialog'], 'coursework_review': ['document', 'comments', 'selected', 'rubric', 'comment_panel', 'return_dialog']}
MODALS={'join_dialog','topic_dialog','turn_in_dialog','discard_dialog','return_dialog','invite_dialog','export_dialog','share_dialog','delete_dialog','save_dialog','submit_dialog'}
def generate_data(page,sample_index=0,assets_dir=None):
 if page not in STATES:raise ValueError(f'Unknown page: {page}')
 if assets_dir is None:
  from social_media.common.media_generator import ASSETS_ROOT
  assets_dir=Path(ASSETS_ROOT)/'classroom'
 root=Path(assets_dir).expanduser()
 files=sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if root.is_dir() else []
 image=None
 if files:
  p=files[sample_index%len(files)];image=f'data:{mimetypes.guess_type(p.name)[0]};base64,'+base64.b64encode(p.read_bytes()).decode()
 rng=random.Random(sample_index)
 topics=['Ecosystems and biodiversity','Energy transformations','Scientific investigation','Climate and weather','Forces and motion','Cells and living systems','Earth and space','Waves and sound']
 people=['Alex Morgan','Sam Rivera','Jamie Chen','Taylor Singh','Jordan Park','Casey Williams','Avery Kim','Riley Patel','Quinn Lee','Dakota Brown','Morgan Lewis','Charlie Wilson','Robin Davis','Skyler Thomas','Emery Martin','Harper Clark','Blake Young','Reese Allen']
 rows=[{'id':i,'title':topics[i%len(topics)]+(' • Extension' if i>=8 else ''),'name':people[i%len(people)],'initials':''.join(w[0] for w in people[i%len(people)].split()),'score':rng.randrange(65,100),'due':f'Nov {17+i%12}, 11:59 PM','status':['Assigned','Turned in','Missing','Returned'][i%4],'comments':i%7+1} for i in range(18)]
 courses=[{'name':n,'section':s,'teacher':a,'color':c,'id':i} for i,(n,s,a,c) in enumerate([('Biology','Year 10 • Section A','Dr. Jordan Lee','#196b5b'),('World History','Year 10 • Section B','Morgan Reed','#295c87'),('Mathematics','Algebra II','Taylor Brooks','#765086'),('English Literature','Year 10','Sam Ellis','#8a4f26'),('Computer Science','Programming foundations','Jamie Scott','#395695'),('Visual Arts','Studio 2','Alex Morgan','#7b4260'),('Chemistry','Laboratory group 3','Casey Lin','#48653c'),('Geography','Human environments','Jordan Park','#5d5b86'),('Physics','Mechanics','Robin Davis','#87552b')])]
 return dict(page=page,state=STATES[page][0],sample_index=sample_index,rows=rows,courses=courses,asset_image=image,popup_mode=None,popup_visible=False,keyboard_visible=False,pointer_target='main_action',notification=None)
def apply_state(base,state):
 if state not in STATES[base['page']]:raise ValueError(state)
 d=copy.deepcopy(base);d['state']=state
 d['popup_mode']='modal' if state in MODALS else 'menu' if state.endswith('_menu') else 'cookie' if state=='cookie_corner' else 'notification' if state=='notification' else 'panel' if state.endswith('_panel') or state=='private_comment' else None
 d['popup_visible']=state in MODALS
 if state=='empty':d['rows']=[];d['courses']=[]
 if state in {'missing','assigned','turned_in','returned'} and base['page'] in {'todo','student_work'}:
  target={'missing':'Missing','assigned':'Assigned','turned_in':'Turned in','returned':'Returned'}[state];d['rows']=[r for r in d['rows'] if r['status']==target]
 if state=='done' and base['page']=='todo':d['rows']=[r for r in d['rows'] if r['status'] in {'Returned','Turned in'}]
 if state=='unread':d['rows']=d['rows'][:7]
 if state=='notification':d['notification']='Changes saved. Your class is up to date.'
 return d
