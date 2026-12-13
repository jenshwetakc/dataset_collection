from __future__ import annotations
import base64,copy,hashlib,json,mimetypes,random
from datetime import datetime,timedelta
from functools import lru_cache
from pathlib import Path
from faker import Faker
PAGES = {'phone_home': ('Phone', 'phone', 'calls', ['all_calls', 'missed_calls', 'favorites', 'contact_selected', 'search_active', 'notifications_sheet']), 'phone_keypad': ('Keypad', 'phone', 'keypad', ['empty', 'number_entered', 'matching_contacts', 'sim_selected', 'add_contact_sheet', 'call_confirmation_sheet']), 'phone_history': ('Call history', 'phone', 'history', ['all', 'missed', 'incoming', 'outgoing', 'entry_expanded', 'delete_history_sheet', 'block_sheet']), 'phone_contact': ('Contact', 'phone', 'contact', ['overview', 'favorite', 'call_history', 'number_selected', 'edit_contact_sheet', 'block_sheet']), 'phone_contacts': ('Contacts', 'phone', 'contacts', ['all_contacts', 'search_results', 'favorites_only', 'selected_contacts', 'new_contact_sheet', 'permission_sheet']), 'phone_incoming': ('Incoming call', 'phone', 'incoming', ['known_caller', 'unknown_caller', 'suspected_spam', 'call_waiting', 'screening', 'quick_reply_sheet']), 'phone_active_call': ('Call', 'phone', 'active_call', ['connected', 'muted', 'speaker_on', 'on_hold', 'keypad_visible', 'add_call_sheet', 'call_ended']), 'phone_voicemail': ('Voicemail', 'phone', 'voicemail', ['unread', 'all', 'expanded', 'playing', 'transcript', 'delete_voicemail_sheet', 'voicemail_settings_sheet']), 'phone_call_screen': ('Call Screen', 'phone', 'call_screen', ['screening', 'transcript', 'spam_detected', 'caller_verified', 'answer_ready', 'screen_settings_sheet']), 'phone_settings': ('Settings', 'phone', 'settings', ['general', 'caller_id_spam', 'sounds', 'accessibility', 'calling_accounts', 'settings_sheet']), 'phone_blocked': ('Blocked numbers', 'phone', 'blocked', ['list', 'unknown_enabled', 'number_selected', 'add_number_sheet', 'unblock_sheet', 'empty']), 'messages_inbox': ('Messages', 'messages', 'inbox', ['all', 'unread', 'selected_threads', 'search_active', 'notification_received', 'account_sheet', 'notifications_sheet']), 'messages_conversation': ('Conversation', 'messages', 'conversation', ['rcs_chat', 'sms_chat', 'typing', 'sending', 'send_failed', 'message_selected', 'reaction_sheet', 'schedule_sheet']), 'messages_group': ('Weekend plans', 'messages', 'group', ['rcs_group', 'mms_group', 'participant_selected', 'muted', 'media_selected', 'group_details_sheet', 'leave_group_sheet']), 'messages_new_chat': ('New conversation', 'messages', 'new_chat', ['recipient_empty', 'recipient_typed', 'recipient_selected', 'multiple_recipients', 'group_name', 'contact_permission_sheet']), 'messages_search': ('Search messages', 'messages', 'search', ['suggested', 'query_results', 'photos', 'links', 'unread_filter', 'no_results']), 'messages_media': ('Images and files', 'messages', 'media', ['photos', 'videos', 'files', 'selected_media', 'image_viewer_sheet', 'attachment_sheet']), 'messages_archived': ('Archived', 'messages', 'archive', ['list', 'selected_threads', 'search_results', 'unarchived', 'delete_thread_sheet', 'empty']), 'messages_spam': ('Spam & blocked', 'messages', 'spam', ['list', 'spam_selected', 'business_spam', 'unblocked', 'report_spam_sheet', 'unblock_sheet', 'empty']), 'messages_business': ('Business messages', 'messages', 'business', ['offers', 'carousel_selected', 'order_update', 'quick_reply_selected', 'unsubscribed', 'business_details_sheet', 'unsubscribe_sheet']), 'messages_details': ('Conversation details', 'messages', 'details', ['overview', 'notifications_muted', 'media_shared', 'number_selected', 'block_sheet', 'delete_thread_sheet']), 'messages_rcs_settings': ('RCS chats', 'messages', 'rcs_settings', ['connected', 'connecting', 'not_supported', 'read_receipts_off', 'typing_indicators_off', 'rcs_disabled', 'resend_options_sheet'])}
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets'
REFERENCE=datetime(2026,11,24,9,41)
@lru_cache(maxsize=128)
def uri(path):
    p=Path(path);return 'data:'+(mimetypes.guess_type(p)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode()
SHEET_TITLES={'notifications_sheet':'Notifications','add_contact_sheet':'Create contact','call_confirmation_sheet':'Choose a SIM','delete_history_sheet':'Delete call history?','block_sheet':'Block number?','edit_contact_sheet':'Edit contact','new_contact_sheet':'Create contact','permission_sheet':'Allow contact access','quick_reply_sheet':'Respond with a message','add_call_sheet':'Add a call','delete_voicemail_sheet':'Delete voicemail?','voicemail_settings_sheet':'Voicemail settings','screen_settings_sheet':'Call Screen settings','settings_sheet':'Call preferences','add_number_sheet':'Add a number','unblock_sheet':'Unblock number?','account_sheet':'Google Messages','reaction_sheet':'Message actions','schedule_sheet':'Schedule send','group_details_sheet':'Group details','leave_group_sheet':'Leave this conversation?','contact_permission_sheet':'Contact permissions','image_viewer_sheet':'Photo','attachment_sheet':'Attach media','delete_thread_sheet':'Delete conversation?','report_spam_sheet':'Report spam?','business_details_sheet':'Business details','unsubscribe_sheet':'Unsubscribe from promotions?','resend_options_sheet':'Resend messages'}
def generate_data(page,sample_index=0,assets_dir=None):
    if page not in PAGES:raise ValueError(page)
    seed=int(hashlib.sha256(f'android-communications:{page}:{sample_index}'.encode()).hexdigest()[:12],16)
    fake=Faker('en_US');fake.seed_instance(seed);rng=random.Random(seed)
    title,app,layout,states=PAGES[page]
    photos=[uri(p) for p in sorted(ASSETS.glob('*.webp'))]
    if assets_dir:
        paths=sorted(p for p in Path(assets_dir).rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})[:12]
        if paths:photos=[uri(p) for p in paths]
    contacts=[]
    for i in range(72):
        name=fake.name();contacts.append(dict(id=f'contact_{i:03d}',name=name,initials=''.join(x[0] for x in name.split()[:2]),number=f'+1 (415) 555-{100+i:04d}',email=fake.email(),company=fake.company(),favorite=i<9,color=['#DDE9FF','#D9EAD3','#F7D9E4','#E8DFF5','#FFE2C4'][i%5],index=i))
    contacts.sort(key=lambda c:c['name']);peer=contacts[sample_index%len(contacts)]
    calls=[]
    for i in range(86):
        c=contacts[rng.randrange(len(contacts))];kind=rng.choice(['incoming','outgoing','missed'])
        calls.append(dict(id=f'call_{i:03d}',contact=c,kind=kind,date=(REFERENCE-timedelta(minutes=i*47)).strftime('%b %d, %I:%M %p'),duration=f'{rng.randint(0,12)} min {rng.randint(0,59)} sec',sim='Personal' if i%3 else 'Work',spam=i%17==0,count=rng.choice([1,1,1,2,3]),day='Today' if i<12 else 'Yesterday' if i<28 else 'Earlier'))
    snippets=['Can we meet a little earlier?','Thanks, I received the photos.','I will call you when I arrive.','That sounds good to me.','Are we still on for tomorrow?','Could you send the address again?','See you at the usual place.','I have a quick update for you.']
    threads=[]
    for i,c in enumerate(contacts[:64]):
        threads.append(dict(id=f'thread_{i:03d}',contact=c,preview=fake.random_element(snippets),time=(REFERENCE-timedelta(minutes=i*32)).strftime('%I:%M %p'),unread=i%4==0,unread_count=rng.randint(1,4),archived=i%5==0,spam=i%13==0,pinned=i<2,business=i in [8,19,32],draft=i==4))
    messages=[]
    openings=['I am on my way.','Let’s catch up after work.','I found a place we could try.','Thanks for checking.','The plan looks great.','I will send you the details.','This is the photo I mentioned.','We can decide in the morning.']
    for i in range(64):
        text=fake.random_element(openings)+' '+fake.random_element(['I should be there in about fifteen minutes.','Let me know what works best for you.','There is no rush, reply whenever you can.','I will keep you posted.','Does that sound okay?'])
        messages.append(dict(id=f'message_{i:03d}',outgoing=i%3!=0,text=text,time=(REFERENCE-timedelta(minutes=(64-i)*18)).strftime('%I:%M %p'),date='Today' if i>40 else 'Yesterday' if i>18 else 'Sunday',photo=photos[i%len(photos)] if photos and i%13==0 else None,voice=i%17==0 and i!=0,delivery='Read' if i<62 else 'Delivered',reaction='❤️' if i%11==0 else '',sender=contacts[i%5]['name'].split()[0]))
    voicemails=[dict(id=f'vm_{i:03d}',contact=contacts[i%len(contacts)],date=(REFERENCE-timedelta(hours=i*4)).strftime('%b %d, %I:%M %p'),duration=f'0:{rng.randint(14,58)}',unread=i%3==0,transcript=f'Hi, this is {contacts[i%len(contacts)]["name"].split()[0]}. '+fake.random_element(['I’m calling about our plans for tomorrow. Please give me a call when you have a moment.','Just checking that you received my message. There is no rush, speak to you soon.','I have a quick update about our appointment. Please call me back when convenient.'])) for i in range(32)]
    brands=[fake.company() for _ in range(5)]
    offers=[dict(id=f'offer_{i}',company=brands[0],title=fake.random_element(['A little treat for your next visit','Your weekend offer is ready','A thank-you from our team','Something new to discover']),body=f'Enjoy {rng.choice([10,15,20])}% off selected items this week. Terms apply.',code=fake.bothify('SAVE##'),photo=photos[i%len(photos)] if photos else None) for i in range(8)]
    screen_turns=[{'speaker':'Call Assist','text':'Please say your name and why you are calling.'},{'speaker':peer['name'].split()[0],'text':f"Hi, this is {peer['name']}. I am calling about our appointment."},{'speaker':'Call Assist','text':'Could you share a little more information?'},{'speaker':peer['name'].split()[0],'text':fake.random_element(['The location has changed. I wanted to make sure they have the new address.','I need to move our meeting to later in the afternoon.','I am checking whether tomorrow morning still works.'])},{'speaker':'Call Assist','text':'Thank you. Please wait while I check whether they can take your call.'},{'speaker':peer['name'].split()[0],'text':'Of course, there is no rush.'},{'speaker':'Call Assist','text':'Would you like to leave a brief message?'},{'speaker':peer['name'].split()[0],'text':'Please ask them to call me back when convenient. Thank you.'}]
    font=next(iter(ASSETS.glob('symbols.*')),None)
    return dict(page=page,title=title,app=app,layout=layout,states=states,contacts=contacts,peer=peer,calls=calls,threads=threads,messages=messages,voicemails=voicemails,photos=photos,offers=offers,screen_turns=screen_turns,profile={'name':fake.name(),'email':fake.email()},sample_index=sample_index,font_uri=uri(font) if font else '',font_format='woff2' if font and font.suffix=='.woff2' else 'truetype',seed=seed)

def apply_state(base,state):
    if state not in base['states']:raise ValueError(f"{base['page']}: {state}")
    d=copy.deepcopy(base);d.update(state=state,popup_visible=state in SHEET_TITLES,popup_title=SHEET_TITLES.get(state,''),query='',selected=state in ['selected_threads','selected_contacts','message_selected','media_selected','selected_media','contact_selected','number_selected','participant_selected','carousel_selected'],channel='RCS',encrypted=True,status='',dialed='',rcs_status='Connected',show_composer=d['layout'] in ['conversation','group','business'])
    if state in ['missed','missed_calls']:d['calls']=[c for c in d['calls'] if c['kind']=='missed']
    elif state in ['incoming','outgoing']:d['calls']=[c for c in d['calls'] if c['kind']==state]
    if state in ['favorites','favorites_only']:d['contacts']=[c for c in d['contacts'] if c['favorite']]
    if state in ['search_active','search_results','recipient_typed']:d['query']=d['peer']['name'].split()[0]
    if state=='search_results' and d['layout']=='contacts':d['contacts']=[c for c in d['contacts'] if d['query'].lower() in c['name'].lower()]
    if state in ['search_active','recipient_typed']:
        q=d['query'].lower()
        if d['layout'] in ['calls','contacts','new_chat']:d['contacts']=[c for c in d['contacts'] if q in c['name'].lower()]
        d['calls']=[c for c in d['calls'] if q in c['contact']['name'].lower()]
        d['threads']=[t for t in d['threads'] if q in t['contact']['name'].lower()]
    if state in ['sending','send_failed']:
        item=copy.deepcopy(d['messages'][-1]);item.update(id='pending_message',outgoing=True,photo=None,voice=False,reaction='',text='I will be there soon.',delivery='Sending' if state=='sending' else 'Not sent')
        d['messages'].append(item)
    if state=='unread':
        d['threads']=[t for t in d['threads'] if t['unread']];d['voicemails']=[v for v in d['voicemails'] if v['unread']]
    if state in ['number_entered','matching_contacts','sim_selected','call_confirmation_sheet']:d['dialed']=d['peer']['number'] if state!='number_entered' else '+1 415 555 0124'
    if state=='empty':d['contacts']=[];d['threads']=[]
    if state=='no_results':d['query']='zzq unusual phrase';d['threads']=[];d['messages']=[]
    if d['layout']=='archive':d['threads']=[t for t in d['threads'] if t['archived']]
    if d['layout']=='spam':d['threads']=[t for t in d['threads'] if t['spam'] or (state=='business_spam' and t['business'])]
    if state=='sms_chat':d['channel']='SMS';d['encrypted']=False;d['messages']=[dict(m,photo=None,voice=False,reaction='') for m in d['messages']]
    if state=='mms_group':d['channel']='MMS';d['encrypted']=False
    if d['layout']=='business':d['encrypted']=False
    if state in ['connecting','not_supported','rcs_disabled']:d['rcs_status']={'connecting':'Connecting…','not_supported':'Not supported','rcs_disabled':'RCS chats turned off'}[state]
    if state in ['unarchived','unblocked','notification_received','unsubscribed']:
        d['status']={'unarchived':'Conversation moved to your inbox.','unblocked':'The sender has been unblocked.','notification_received':d['peer']['name']+': '+d['threads'][0]['preview'],'unsubscribed':'You have unsubscribed from promotional messages.'}[state]
    return d
