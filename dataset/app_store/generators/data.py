from __future__ import annotations
import base64,copy,hashlib,json,mimetypes,random
from datetime import date,timedelta
from functools import lru_cache
from pathlib import Path
from faker import Faker
PAGES = {'today': ('Today', 'today', 'today', ['featured', 'app_of_the_day', 'game_of_the_day', 'events_featured', 'ad_selected', 'notifications_sheet', 'account_sheet']), 'games': ('Games', 'browse', 'games', ['discover', 'top_free', 'top_paid', 'new_games', 'action_selected', 'preorder_selected', 'notifications_sheet']), 'apps': ('Apps', 'browse', 'apps', ['discover', 'productivity_selected', 'creativity_selected', 'top_apps', 'essential_apps', 'ad_selected', 'account_sheet']), 'arcade': ('Arcade', 'arcade', 'arcade', ['discover', 'new_releases', 'top_arcade', 'category_selected', 'subscribed', 'trial_sheet', 'subscription_sheet']), 'search': ('Search', 'search', 'search', ['discover', 'typing', 'suggestions', 'results', 'ad_selected', 'no_results', 'filter_sheet', 'voice_sheet']), 'product': ('App Details', 'product', 'apps', ['get', 'downloading', 'paused', 'installed', 'update_available', 'preorder', 'screenshots_sheet', 'share_sheet', 'purchase_sheet', 'permissions_sheet']), 'ratings_reviews': ('Ratings & Reviews', 'reviews', 'apps', ['most_helpful', 'most_recent', 'five_stars', 'critical', 'review_selected', 'write_review_sheet', 'review_actions_sheet', 'report_sheet']), 'app_privacy': ('App Privacy', 'privacy', 'apps', ['summary', 'tracking_selected', 'linked_data_selected', 'unlinked_data_selected', 'details_expanded', 'privacy_sheet']), 'editorial_story': ('Behind the App', 'story', 'today', ['story', 'developer_spotlight', 'tips_and_tricks', 'article_scrolled', 'app_selected', 'share_sheet']), 'in_app_event': ('In-App Events', 'events', 'today', ['happening_now', 'coming_soon', 'challenge_selected', 'reminder_set', 'event_details_sheet', 'reminder_sheet']), 'developer': ('Developer', 'developer', 'apps', ['all_apps', 'iphone_apps', 'ipad_apps', 'games_selected', 'app_selected', 'share_sheet']), 'top_charts': ('Top Charts', 'charts', 'apps', ['top_free', 'top_paid', 'apps_selected', 'games_selected', 'category_selected', 'category_sheet', 'country_sheet']), 'collection': ('Apps We Love', 'collection', 'apps', ['editors_choice', 'work_smarter', 'create_something', 'stay_active', 'app_selected', 'share_sheet']), 'account': ('Account', 'account', 'apps', ['overview', 'signed_out', 'family_selected', 'purchase_history', 'redeem_sheet', 'account_settings_sheet', 'signout_sheet']), 'updates': ('App Updates', 'updates', 'apps', ['available', 'updating_all', 'single_update', 'paused', 'updated_recently', 'update_details_sheet', 'notifications_sheet']), 'purchased': ('Your Apps', 'purchased', 'apps', ['all', 'not_on_this_device', 'family_member', 'search_results', 'redownloading', 'hide_app_sheet', 'family_sheet']), 'subscriptions': ('Subscriptions', 'subscriptions', 'apps', ['active', 'expired', 'plan_selected', 'renewal_changed', 'manage_sheet', 'cancel_sheet', 'renew_sheet'])}
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
TODAY=date(2026,11,21)  # Fixed reference date makes seeded datasets reproducible.
@lru_cache(maxsize=256)
def uri(path):
    path=Path(path)
    return 'data:'+(mimetypes.guess_type(path)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(path.read_bytes()).decode()
def generate_data(page,sample_index=0,assets_dir=None):
    if page not in PAGES:raise ValueError(f'Unknown page: {page}')
    seed=int(hashlib.sha256(f'apple:{page}:{sample_index}'.encode()).hexdigest()[:12],16)
    rng=random.Random(seed);fake=Faker('en_US');fake.seed_instance(seed)
    title,layout,tab,states=PAGES[page]
    raw=json.loads((ASSETS/'catalog.json').read_text());apps=[]
    for i,item in enumerate(raw):
        screenshots=[uri(ASSETS/f) for key,f in item['files'].items() if key.startswith('screen_')]
        if assets_dir:
            folder=Path(assets_dir)/item['id']
            overrides=sorted(p for p in folder.glob('*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}) if folder.exists() else []
            if overrides:screenshots=[uri(p) for p in overrides[:6]]
        icon=uri(ASSETS/item['files']['icon'])
        screenshots=screenshots or [icon]
        apps.append(dict(id=item['id'],name=item['name'],developer=item['developer'],genre=item['genre'],game=item['game'],arcade=item['arcade'],icon=icon,screenshots=screenshots,art=screenshots[0],subtitle=rng.choice(['Make every day more creative','Discover your next favorite','A little inspiration, every day','Your next adventure starts here']),rating=round(rng.uniform(4.1,4.9),1),ratings=f'{rng.randint(20,950)}K',age=rng.choice(['4+','9+','12+']),size=f'{rng.randint(90,780)} MB',version=f'{rng.randint(2,12)}.{rng.randint(0,9)}.{rng.randint(1,20)}',price='$6.99' if item['id']=='479516143' else 'GET',iap=not item['arcade'],updated=(TODAY-timedelta(days=rng.randint(1,30))).strftime('%b %d, %Y'),release_notes=fake.random_element(['This update makes everyday tasks feel smoother, improves loading times, and resolves issues reported by our community.','Enjoy refreshed collections, improved accessibility, and a more reliable experience across your devices.','We have refined navigation and fixed several small issues. Thank you for sharing your feedback.']),rank=i+1))
    desired='1098342019' if page=='arcade' else '479516143' if page=='games' else '570060128'
    hero=next((a for a in apps if a['id']==desired),apps[0])
    reviews=[]
    for i in range(32):
        stars=rng.choices([1,2,3,4,5],[4,7,12,27,50])[0]
        subject=fake.random_element(['the new update','offline access','the navigation','the learning tools','the daily reminders','the recent design changes'])
        opener=fake.random_element(['I have been using this for a few weeks.','This is one of the apps I open every morning.','I tried this after a friend recommended it.'])
        opinion=f'I especially appreciate {subject}. It makes the experience easier to enjoy.' if stars>=4 else f'I like the idea, but {subject} could be more reliable on my device.'
        reviews.append(dict(id=f'review_{i:03d}',name=fake.user_name(),title=fake.random_element(['Part of my daily routine','Thoughtful and easy to use','A good start, with room to improve','Enjoying the latest update','A few things I would change']),stars=stars,text=opener+' '+opinion+' '+fake.random_element(['More customization would be welcome.','I am looking forward to seeing what comes next.','Please keep improving accessibility and the settings.']),date=fake.date_between(start_date=date(2026,7,1),end_date=TODAY).strftime('%b %d, %Y'),days=rng.randint(1,120),helpful=rng.randint(1,310),reply=('Thank you for taking the time to share your experience. Our team is listening and working on improvements.' if i%4==0 else '')))
    stories=[]
    headlines=['Small habits. Big possibilities.','Find your next great adventure','Made for a more creative day','A closer look at the apps we love','Play something wonderfully different','Ideas that fit in your pocket','Your weekend, reimagined','The people behind the pixels']
    editorials=[]
    manifest=ASSETS/'editorial.json'
    if manifest.exists():editorials=[uri(ASSETS/x['file']) for x in json.loads(manifest.read_text())]
    for i in range(12):
        a=apps[i%len(apps)]
        stories.append(dict(id=f'story_{i}',eyebrow=['APP OF THE DAY','GAME OF THE DAY','GET INSPIRED','MEET THE DEVELOPER'][i%4],title=headlines[i%len(headlines)],subtitle=fake.sentence(nb_words=9),app=a,art=editorials[i%len(editorials)] if editorials else a['art']))
    font=next(iter(ASSETS.glob('symbols.*')),None)
    paragraphs=[fake.paragraph(nb_sentences=4) for _ in range(10)]
    subscriptions=[dict(id=f'sub_{i}',app=apps[i%len(apps)],plan=rng.choice(['Individual monthly','Annual membership','Family monthly']),price=rng.choice(['$4.99','$9.99','$19.99']),renewal=(TODAY+timedelta(days=7+i*9)).strftime('%b %d, %Y'),active=i<4) for i in range(7)]
    purchases=[dict(id=f'order_{i}',app=apps[i%len(apps)],date=(TODAY-timedelta(days=i*4)).strftime('%b %d, %Y'),order=fake.bothify(text='M#########'),price='Free' if i%3 else '$4.99') for i in range(30)]
    return dict(page=page,title=title,layout=layout,active_tab=tab,states=states,apps=apps,hero=hero,reviews=reviews,stories=stories,paragraphs=paragraphs,subscriptions=subscriptions,purchases=purchases,sample_index=sample_index,profile={'name':fake.name(),'email':fake.email(),'initials':fake.first_name()[0],'family':[fake.name() for _ in range(3)]},date_label=TODAY.strftime('%A, %B %d'),font_uri=uri(font) if font else '',font_format='woff2' if font and font.suffix=='.woff2' else 'truetype',faker_seed=seed)

SHEET_TITLES={'notifications_sheet':'Notifications','account_sheet':'Account','trial_sheet':'Try Apple Arcade','subscription_sheet':'Apple Arcade','filter_sheet':'Filter Results','voice_sheet':'Search by Voice','screenshots_sheet':'Preview','share_sheet':'Share App','purchase_sheet':'Confirm Purchase','permissions_sheet':'App Permissions','write_review_sheet':'Write a Review','review_actions_sheet':'Review Options','report_sheet':'Report a Concern','privacy_sheet':'Privacy Details','event_details_sheet':'Event Details','reminder_sheet':'Event Reminder','category_sheet':'Categories','country_sheet':'Country or Region','redeem_sheet':'Redeem Gift Card or Code','account_settings_sheet':'Account Settings','signout_sheet':'Sign Out?','update_details_sheet':'What’s New','hide_app_sheet':'Hide This App?','family_sheet':'Family Purchases','manage_sheet':'Edit Subscription','cancel_sheet':'Cancel Subscription?','renew_sheet':'Renew Subscription'}
def apply_state(base,state):
    if state not in base['states']:raise ValueError(f"{base['page']}: unknown state {state}")
    d=copy.deepcopy(base);d.update(state=state,popup_visible=state in SHEET_TITLES,popup_title=SHEET_TITLES.get(state,''),query='',status='',filter_label='',sort_label='Most Helpful',selected_app=None,download_progress=46,show_ads=d['page'] in ['today','search','product'],rating_filter=0)
    if d['page']=='games':d['apps']=[a for a in d['apps'] if a['game']]
    elif d['page']=='apps':d['apps']=[a for a in d['apps'] if not a['game']]
    elif d['page']=='arcade':d['apps']=[a for a in d['apps'] if a['arcade']];d['show_ads']=False
    if state in ['app_of_the_day','game_of_the_day']:
        want=state=='game_of_the_day'
        picks=[a for a in d['apps'] if a['game']==want]
        if picks:
            d['hero']=picks[0];d['stories'][0]['app']=picks[0];d['stories'][0]['eyebrow']='GAME OF THE DAY' if want else 'APP OF THE DAY'
    if state in ['essential_apps','new_games','new_releases','iphone_apps','ipad_apps']:
        d['apps']=list(reversed(d['apps']))
    if state=='games_selected':d['apps']=[a for a in d['apps'] if a['game']]
    if state=='apps_selected':d['apps']=[a for a in d['apps'] if not a['game']]
    if state=='top_paid':d['apps']=[a for a in d['apps'] if a['price']!='GET']
    if state in ['top_free','top_apps','top_arcade']:d['apps'].sort(key=lambda a:a['rating'],reverse=True)
    if state in ['productivity_selected','creativity_selected','action_selected','category_selected']:
        desired={'productivity_selected':['Productivity','Education'],'creativity_selected':['Photo & Video','Graphics & Design'],'action_selected':['Games']}.get(state,['Games'])
        d['filter_label']={'productivity_selected':'Productivity','creativity_selected':'Creativity','action_selected':'Action'}.get(state,'Games')
        filtered=[a for a in d['apps'] if a['genre'] in desired]
        if filtered:d['apps']=filtered
    if state in ['app_selected','ad_selected','challenge_selected','review_selected']:d['selected_app']=d['apps'][0]['id'] if d['apps'] else None
    if state in ['typing','suggestions']:d['query']='learn'
    if state in ['results','search_results','ad_selected'] and d['page']=='search':d['query']='language learning';d['apps']=[a for a in d['apps'] if not a['game']]
    if state=='no_results':d['query']='zzq sample app';d['apps']=[]
    if state=='most_recent':d['reviews'].sort(key=lambda x:__import__('datetime').datetime.strptime(x['date'],'%b %d, %Y'),reverse=True);d['sort_label']='Most Recent'
    if state=='five_stars':d['reviews']=[x for x in d['reviews'] if x['stars']==5];d['rating_filter']=5
    if state=='critical':d['reviews']=[x for x in d['reviews'] if x['stars']<=2];d['rating_filter']=2
    if state=='expired':d['subscriptions']=[x for x in d['subscriptions'] if not x['active']]
    elif d['page']=='subscriptions':d['subscriptions']=[x for x in d['subscriptions'] if x['active']]
    if state=='not_on_this_device':d['apps']=d['apps'][::2]
    if state=='family_member':d['profile']['name']='Alex '+d['profile']['name'].split()[-1]
    if state=='search_results' and d['page']=='purchased':d['query']='Duolingo';d['apps']=[a for a in d['apps'] if 'Duolingo' in a['name']]
    if state in ['reminder_set','renewal_changed','subscribed','redownloading']:d['status']={'reminder_set':'Reminder set. We’ll let you know when the event begins.','renewal_changed':'Your subscription preference has been updated.','subscribed':'You have access to Apple Arcade.','redownloading':'Your app is downloading to this device.'}[state]
    return d
