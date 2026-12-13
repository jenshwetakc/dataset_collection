"""Deterministic offline work-management scenes."""
import base64,copy
from functools import lru_cache
from pathlib import Path
CONFIG={
'boards':('Your boards','recent starred selected','create_board_dialog workspace_popover cookie_banner'),
'workspace':('Studio Workspace','overview highlights selected','invite_dialog workspace_dialog notifications_drawer'),
'board':('Product launch board','all_cards selected dragging','card_dialog filters_popover board_menu_drawer'),
'card_detail':('Prepare the launch checklist','details checklist activity','members_popover labels_popover dates_dialog'),
'inbox':('Inbox','new saved selected','capture_dialog move_dialog notifications_drawer'),
'planner':('Planner','week today scheduled','schedule_dialog calendar_connect_dialog card_dialog'),
'calendar':('Calendar view','month week selected','dates_dialog card_dialog filters_popover'),
'table':('Workspace table','all overdue selected','filters_popover fields_popover card_dialog'),
'dashboard':('Board dashboard','overview workload completed','chart_dialog export_dialog filters_popover'),
'timeline':('Project timeline','month quarter selected','dates_dialog milestone_dialog filters_popover'),
'templates':('Templates','featured marketing engineering','template_dialog create_board_dialog cookie_dialog'),
'search':('Search workspace','all cards boards','search_popover filters_popover card_dialog'),
'members':('Workspace members','members guests pending','invite_dialog role_popover remove_dialog'),
'activity':('Workspace activity','all comments selected','activity_drawer filters_popover card_dialog'),
'automation':('Automation','rules scheduled logs','rule_dialog trigger_popover automation_log_dialog'),
'powerups':('Power-Ups','featured enabled categories','powerup_dialog permissions_dialog remove_dialog'),
'settings':('Workspace settings','general permissions notifications','workspace_dialog visibility_popover delete_dialog'),
'billing':('Billing','plan invoices selected','upgrade_dialog payment_dialog invoice_dialog'),
'notifications':('Notifications','all unread mentions','notifications_drawer notification_settings_dialog account_popover'),
'help':('Trello help','topics article contact','contact_dialog feedback_dialog cookie_banner'),
}
PAGE_STATES={p:(v[1]+' scrolled '+v[2]).split() for p,v in CONFIG.items()}
POPUPS={s for v in CONFIG.values() for s in v[2].split()}
NAMES=['Maya Rivers','Alex Chen','Nora Fields','Theo Brooks','Lina Park','Amir Costa','Emma Lane','Ravi Morgan']
TASKS=['Prepare the launch checklist','Review onboarding screens','Write the release announcement','Audit keyboard navigation','Update the product screenshots','Plan the customer interviews','Draft the rollout timeline','Review the design handoff','Triage customer feedback','Test the billing workflow','Document API changes','Refine the project brief','Schedule the team demo','Check localization strings','Prepare support documentation','Validate mobile layouts','Review analytics events','Publish the internal update','Create a testing checklist','Archive the previous release','Follow up on user research','Improve empty states','Review error messages','Confirm launch owners']
BOARDS=['Product launch','Design studio','Engineering sprint','Customer research','Content calendar','Team operations','Quarterly planning','Website refresh','Partner projects','Personal focus','Release checklist','Knowledge base']
LISTS=['Backlog','Ready to start','In progress','In review','Ready to ship','Done']
@lru_cache
def font_uri():return 'data:font/woff2;base64,'+base64.b64encode((Path(__file__).resolve().parents[1]/'assets/material-symbols-rounded.woff2').read_bytes()).decode()
@lru_cache
def art(i):
 colors=['#146b8b','#5b439c','#27766a','#95613d','#8b426f','#355e96'];c=colors[i%6]
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260"><rect width="640" height="260" fill="{c}"/><circle cx="{90+i%4*140}" cy="60" r="100" fill="#ffffff" opacity=".13"/><path d="M0 230L170 90 330 220 490 70 640 210V260H0Z" fill="#ffffff" opacity=".18"/><path d="M0 250Q260 170 640 240" stroke="#ffffff" stroke-width="12" fill="none" opacity=".12"/></svg>'
 return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
def generate_data(sample_index=0,page='boards',media_dir=None):
 if page not in CONFIG:raise ValueError(page)
 people=[dict(name=n,initials=''.join(w[0] for w in n.split())) for n in NAMES]
 pool=sorted(p for p in (Path(media_dir)/'random_selected_images').glob('*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}) if media_dir else []
 def image(i):
  if not pool:return art(i+sample_index)
  p=pool[(i+sample_index)%len(pool)];return 'data:image/'+('jpeg' if p.suffix.lower() in {'.jpg','.jpeg'} else p.suffix[1:])+';base64,'+base64.b64encode(p.read_bytes()).decode()
 cards=[dict(id=i,title=TASKS[(i+sample_index)%24],label=['Design','Engineering','Research','Content','Priority','Operations'][i%6],person=people[i%8],due='Nov '+str(18+i%12),comments=i%7,checks=(i%4)+1,total=5,cover=image(i)) for i in range(48)]
 boards=[dict(id=i,title=t,image=image(i),cards=24+i*7,members=3+i%6) for i,t in enumerate(BOARDS)]
 return apply_state(dict(page=page,title=CONFIG[page][0],font_uri=font_uri(),people=people,profile=people[0],cards=cards,boards=boards,lists=LISTS,sample=sample_index),PAGE_STATES[page][0])
def apply_state(data,state):
 if state not in PAGE_STATES[data['page']]:raise ValueError(state)
 d=copy.deepcopy(data);i=PAGE_STATES[d['page']].index(state)
 d.update(state=state,state_index=i if i<3 else 0,labels=[v.replace('_',' ').title() for v in PAGE_STATES[d['page']][:3]],popup_visible=state in POPUPS,popup_title=state.rsplit('_',1)[0].replace('_',' ').title(),scroll_percent=42 if state=='scrolled' else 0,notification_visible=state in ['selected','scheduled','unread','scrolled'],pointer_x=82 if state in POPUPS else 46 if state=='dragging' else 35 if state=='selected' else 77,pointer_y=76 if state in POPUPS else 66 if state=='dragging' else 70 if state=='selected' else 61)
 return d
def reference_theme(mode='light'):
 dark=mode=='dark'
 return dict(mode=mode,semantic={'background':'#1d2125' if dark else '#ffffff','on_background':'#e1e7ee' if dark else '#172b4d','surface':'#282e33' if dark else '#ffffff','on_surface':'#e1e7ee' if dark else '#172b4d','surface_variant':'#343d46' if dark else '#f1f2f4','on_surface_variant':'#bac7d5' if dark else '#44546f','primary':'#9fc5ff' if dark else '#0c66e4','on_primary':'#10284d' if dark else '#ffffff','border':'#66788a' if dark else '#c5cdd7','icon':'#e1e7ee' if dark else '#172b4d','error':'#ffa0a0' if dark else '#ae2a19'})
