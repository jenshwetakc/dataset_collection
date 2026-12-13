from __future__ import annotations
import base64, copy, html, random
from pathlib import Path
PAGES = {'games': ('Games for every mood', 'store', ['for_you', 'top_charts', 'premium', 'new_releases', 'category_selected', 'notifications_open', 'cookie_dialog']), 'apps': ('Apps that make life easier', 'store', ['for_you', 'productivity', 'social', 'recommended', 'category_selected', 'notifications_open', 'cookie_dialog']), 'books': ('Discover your next read', 'books', ['ebooks', 'audiobooks', 'bestsellers', 'genres', 'book_selected', 'sample_dialog', 'purchase_dialog']), 'kids': ('Teacher-approved favorites', 'store', ['featured', 'ages_5_and_under', 'ages_6_to_8', 'ages_9_to_12', 'family_selected', 'parental_dialog', 'cookie_dialog']), 'search': ('Search Google Play', 'search', ['suggestions', 'results', 'games_filter', 'apps_filter', 'no_results', 'voice_dialog', 'notifications_open']), 'charts': ('Top charts', 'ranking', ['top_free', 'top_paid', 'top_grossing', 'games_chart', 'apps_chart', 'country_dialog', 'category_selected']), 'categories': ('Explore categories', 'categories', ['all_categories', 'action', 'puzzle', 'productivity', 'education', 'category_selected', 'notifications_open']), 'app_detail': ('Explore this app', 'detail', ['overview', 'installed', 'installing', 'update_available', 'screenshots_open', 'permissions_dialog', 'share_dialog']), 'game_detail': ('Your next adventure', 'detail', ['overview', 'pre_register', 'installing', 'installed', 'screenshots_open', 'purchase_dialog', 'share_dialog']), 'reviews': ('Ratings and reviews', 'reviews', ['all_reviews', 'five_star', 'critical', 'most_recent', 'review_selected', 'write_review', 'report_dialog']), 'installations': ('Manage apps and device', 'manage', ['overview', 'updates_available', 'updating', 'installed', 'not_installed', 'uninstall_dialog', 'permissions_dialog']), 'library': ('Your library', 'library', ['apps', 'games', 'books', 'recently_added', 'selected_items', 'remove_dialog', 'notifications_open']), 'wishlist': ('Wishlist', 'library', ['all_items', 'games', 'apps', 'books', 'price_drop', 'remove_dialog', 'share_dialog']), 'offers': ('Offers for you', 'offers', ['featured', 'games', 'apps', 'books', 'coupon_selected', 'redeem_dialog', 'purchase_dialog']), 'play_pass': ('Hundreds of games. One pass.', 'subscription', ['overview', 'games', 'apps', 'family', 'trial_selected', 'subscribe_dialog', 'cancel_dialog']), 'play_points': ('Play Points', 'points', ['earn', 'use', 'perks', 'history', 'gold_level', 'redeem_dialog', 'points_dialog']), 'payments': ('Payments and subscriptions', 'payments', ['payment_methods', 'subscriptions', 'budget', 'purchase_history', 'method_selected', 'payment_dialog', 'cancel_dialog']), 'account': ('Your Google Play account', 'account', ['overview', 'profile', 'devices', 'preferences', 'account_selected', 'switch_account', 'signout_dialog']), 'settings': ('Settings', 'settings', ['general', 'network', 'authentication', 'family', 'about', 'parental_dialog', 'preferences_dialog']), 'editorial': ('Stories worth playing', 'editorial', ['featured', 'indie_spotlight', 'offline_games', 'editors_choice', 'article_open', 'share_dialog', 'notifications_open'])}
POPUPS = {"notifications_open", "cookie_dialog", "sample_dialog", "purchase_dialog", "parental_dialog", "voice_dialog", "country_dialog", "screenshots_open", "permissions_dialog", "share_dialog", "write_review", "report_dialog", "uninstall_dialog", "remove_dialog", "redeem_dialog", "subscribe_dialog", "cancel_dialog", "points_dialog", "payment_dialog", "switch_account", "signout_dialog", "preferences_dialog"}
NAMES = ["Orbit Quest", "Focus Garden", "Skyline Racer", "Daily Notes", "Pocket Studio", "Puzzle Valley", "Trail Maps", "Moon Reader", "Pixel Arena", "Calm Moments", "Cloud Drive", "Word Journey", "Fit Routine", "City Builder", "Photo Lab", "Music Wave", "Ocean Explorer", "Budget Buddy", "Language Path", "Chess Club", "Weather Now", "Recipe Table", "Star Defender", "Task Flow"]
COLORS = ["#15685b", "#3858a0", "#8241a6", "#ae4e25", "#397335", "#a33368"]
def svg_uri(text, color, wide=False):
    w,h=(640,320) if wide else (128,128)
    label=html.escape(text[:32] if wide else text[:1])
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="100%" height="100%" rx="24" fill="{color}"/><circle cx="{w*.8}" cy="{h*.2}" r="{h*.5}" fill="white" opacity=".09"/><text x="50%" y="55%" text-anchor="middle" dominant-baseline="middle" font-family="Arial" font-size="{32 if wide else 64}" fill="white">{label}</text></svg>'
    return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()

from faker import Faker
import hashlib, json, mimetypes
from functools import lru_cache
ASSET_ROOT = Path(__file__).resolve().parents[1] / "assets"
@lru_cache(maxsize=256)
def asset_uri(path):
    path=Path(path)
    return 'data:'+ (mimetypes.guess_type(path)[0] or 'image/webp')+';base64,'+base64.b64encode(path.read_bytes()).decode()

def generate_data(page, sample_index=0, assets_dir=None):
    title,layout,states=PAGES[page]
    seed=int(hashlib.sha256(f'{page}:{sample_index}'.encode()).hexdigest()[:12],16)
    rng=random.Random(seed); fake=Faker('en_US');fake.seed_instance(seed)
    catalog=json.loads((ASSET_ROOT/'catalog.json').read_text())
    custom={}
    if assets_dir:
        # Match overrides to package folders; never reuse an unrelated image as an app screenshot.
        directory=Path(assets_dir)
        for item in catalog:
            folder=directory/item['package']
            if folder.exists():custom[item['package']]=sorted(p for p in folder.rglob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})
    apps=[]
    for i,item in enumerate(catalog):
        screens=[asset_uri(ASSET_ROOT/v) for k,v in item['files'].items() if k.startswith('screen_')]
        if custom.get(item['package']):screens=[asset_uri(p) for p in custom[item['package']][:6]]
        if not screens:screens=[asset_uri(ASSET_ROOT/item['files']['icon'])]
        apps.append(dict(id=item['package'].replace('.','_'),package=item['package'],name=item['name'],developer=item['developer'],category=item['category'],rating=round(rng.uniform(4.0,4.9),1),size=f'{rng.randint(20,380)} MB',downloads=rng.choice(['10M+','100M+','1B+']),price='$6.99' if item['name']=='Minecraft' else 'Free',icon=asset_uri(ASSET_ROOT/item['files']['icon']),banner=screens[0],screenshots=screens,saved=i%4==0,rank=i+1,review_count=f'{rng.randint(120,950)}K',updated=f'November {rng.randint(1,17)}, 2026',version=f'{rng.randint(2,15)}.{rng.randint(0,9)}.{rng.randint(1,99)}',event_title=rng.choice(['A new season begins','Find your next favorite','Create something brilliant','Your next adventure starts here'])))
    hero=next((a for a in apps if a['name']==('Clash of Clans' if page in {'games','game_detail','kids','charts'} else 'Spotify')),apps[0])
    features=['offline access','search','the latest update','daily challenges','the interface','notifications','account syncing','the recommendations']
    reviews=[]
    for i in range(28):
        stars=rng.choices([1,2,3,4,5],[5,7,12,30,46])[0]
        positive=stars>=4
        text=(fake.random_element(['I use this almost every day.','There is a lot to like here.','I have been trying this for a few weeks.'])+' '+fake.random_element(['The layout is clear and easy to navigate.','Finding what I need takes just a few taps.','The recent update made the app feel much faster.']) if positive else fake.random_element(['The idea is good, but I am having trouble after the latest update.','It worked well at first, but the app sometimes freezes.','I would like better control over downloads and notifications.']))
        text+=' '+fake.random_element([f'I would love more options for {rng.choice(features)}.','A small improvement to the settings would make this even better.','Thanks to the team for continuing to improve the experience.'])
        reviews.append(dict(id=f'review_{i:03d}',name=fake.name(),stars=stars,date=fake.date_between(start_date=__import__('datetime').date(2026,8,1),end_date=__import__('datetime').date(2026,11,17)).strftime('%B %d, %Y'),text=text,helpful=rng.randint(1,620),avatar_color=COLORS[i%len(COLORS)],reply=('Thanks for sharing your feedback. Please contact our support team from the in-app Help menu so we can look into this.' if i%4==0 else ''),device=rng.choice(['Pixel 9','Galaxy S24','OnePlus 12']),version=hero['version']))
    font=ASSET_ROOT/'material-symbols.ttf'
    return dict(page=page,title=title,layout=layout,states=states,apps=apps,hero=hero,reviews=reviews,sample_index=sample_index,profile=dict(name=fake.name(),email=fake.email()),font_uri=asset_uri(font) if font.exists() else '',device='Phone',text_generator='Faker seeded per page and sample',rating_counts=[81,12,4,2,1],media_source='Bundled official Play listing artwork; all reviews and scenario statistics are synthetic')

def apply_state(base,state):
    if state not in base['states']:raise ValueError(state)
    d=copy.deepcopy(base)
    d.update(state=state,popup_visible=state in POPUPS,popup_title=state.replace('_',' ').title(),selected=state not in {'for_you','overview','featured','all_items','all_reviews'},notification=state in {'installed','updating','price_drop','coupon_selected','gold_level','category_selected'},progress=43,query='puzzle games',active_tab=state,sort_label='Most relevant',filter_label='',state_message='',section_titles=['Recommended for you','Top-rated apps','Events happening now','Popular this week','More to explore','Based on your activity'])
    if state=='no_results':d['apps']=[]
    elif state in {'top_paid','premium'}:d['apps']=[a for a in d['apps'] if a['price']!='Free']
    elif state in {'top_charts','top_free','top_grossing'}:d['apps']=sorted(d['apps'],key=lambda a:a['rating'],reverse=True)
    elif state in {'games_filter','games_chart','games'}:d['apps']=[a for a in d['apps'] if a['category'] in {'Casual','Arcade','Adventure','Strategy'}]
    elif state in {'apps_filter','apps_chart','apps'}:d['apps']=[a for a in d['apps'] if a['category'] not in {'Casual','Arcade','Adventure','Strategy'}]
    elif state in {'productivity','social','action','puzzle','education'}:
        groups={'productivity':['Productivity','Art & design'],'social':['Video players','Music & audio'],'action':['Arcade','Adventure','Strategy'],'puzzle':['Casual'],'education':['Education']}
        d['apps']=[a for a in d['apps'] if a['category'] in groups[state]]
        d['filter_label']=state.title()
    elif state=='new_releases':d['apps']=list(reversed(d['apps']));d['sort_label']='Recently updated'
    if state=='five_star':d['reviews']=[v for v in d['reviews'] if v['stars']==5]
    elif state=='critical':d['reviews']=[v for v in d['reviews'] if v['stars']<=2]
    elif state=='most_recent':
        from datetime import datetime
        d['reviews'].sort(key=lambda v:datetime.strptime(v['date'],'%B %d, %Y'),reverse=True);d['sort_label']='Most recent'
    if state in {'installed','installing','updating','update_available','not_installed','pre_register','price_drop','coupon_selected','gold_level'}:d['state_message']=state.replace('_',' ').capitalize()
    if state.startswith('ages_'):d['filter_label']=state.replace('_',' ').title()
    titles={'notifications_open':'Notifications','cookie_dialog':'Your privacy choices','screenshots_open':'Screenshots','permissions_dialog':'App permissions','write_review':'Write a review','share_dialog':'Share this app','country_dialog':'Country & region','switch_account':'Choose an account','sample_dialog':'Read a sample','purchase_dialog':'Complete your purchase','subscribe_dialog':'Subscribe to Play Pass','parental_dialog':'Parental controls','voice_dialog':'Search by voice','uninstall_dialog':'Uninstall app?','remove_dialog':'Remove from library?','cancel_dialog':'Cancel subscription?','redeem_dialog':'Redeem a code','points_dialog':'Use Play Points','payment_dialog':'Payment details','signout_dialog':'Sign out?','preferences_dialog':'Preferences','report_dialog':'Report review'}
    d['popup_title']=titles.get(state,d['popup_title'])
    d['tab_items']=tab_items(d['page'])
    return d

def tab_items(page):
    groups={
     'games':[('for_you','For you'),('top_charts','Top charts'),('premium','Premium'),('new_releases','New releases')],
     'apps':[('for_you','For you'),('productivity','Productivity'),('social','Entertainment'),('recommended','Recommended')],
     'reviews':[('all_reviews','All reviews'),('five_star','5 stars'),('critical','Critical'),('most_recent','Most recent')],
     'charts':[('top_free','Top free'),('top_grossing','Top grossing'),('top_paid','Top paid')],
     'kids':[('featured','For you'),('ages_5_and_under','Ages 5 and under'),('ages_6_to_8','Ages 6–8'),('ages_9_to_12','Ages 9–12')],
     'books':[('ebooks','Ebooks'),('audiobooks','Audiobooks'),('bestsellers','Bestsellers'),('genres','Genres')],
     'installations':[('overview','Overview'),('installed','Manage'),('updates_available','Updates available')],
     'payments':[('payment_methods','Payment methods'),('subscriptions','Subscriptions'),('budget','Budget & history')],
     'play_points':[('earn','Earn'),('use','Use'),('perks','Perks'),('history','History')],
     'library':[('apps','Apps'),('games','Games'),('books','Books')],
     'wishlist':[('all_items','All items'),('apps','Apps'),('games','Games'),('books','Books')],
     'offers':[('featured','For you'),('games','Games'),('apps','Apps'),('books','Books')],
    }
    return groups.get(page,[])
