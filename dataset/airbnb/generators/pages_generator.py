"""Offline travel UI scenes; all people, offers, prices and bookings are fictional."""
import base64,copy
from pathlib import Path
from functools import lru_cache
CONFIG={
'home':('Find your next place','popular nearby coastal','destination_popover date_dialog cookie_banner'),
'search':('Stays in Lisbon','list map selected','filters_dialog date_dialog guests_popover'),
'listing':('Sunny terrace near the old town','overview amenities reviews','gallery_dialog reserve_dialog share_dialog'),
'experiences':('Discover local experiences','recommended culture outdoor','filters_dialog experience_dialog cookie_banner'),
'services':('Make your stay special','chef photography wellness','service_dialog guests_popover date_dialog'),
'wishlists':('Your wishlists','collections saved voted','wishlist_dialog invite_dialog remove_dialog'),
'trips':('Your trips','upcoming past selected','trip_dialog change_dialog cancel_dialog'),
'trip_detail':('Your Lisbon itinerary','itinerary check_in directions','invite_dialog receipt_dialog message_dialog'),
'messages':('Messages','inbox unread selected','message_dialog attachment_dialog report_dialog'),
'notifications':('Notifications','all travel account','notification_drawer notification_settings_dialog cookie_banner'),
'profile':('Your profile','about reviews connections','profile_dialog photo_dialog verification_dialog'),
'account':('Account settings','personal security privacy','password_dialog delete_dialog notification_settings_dialog'),
'payments':('Payments and payouts','methods history credits','payment_dialog receipt_dialog remove_dialog'),
'checkout':('Confirm and pay','summary payment selected','payment_dialog coupon_dialog confirmation_dialog'),
'help':('How can we help?','topics article contact','contact_dialog feedback_dialog cookie_dialog'),
'host_dashboard':('Your hosting overview','today reservations performance','announcement_dialog notification_drawer calendar_dialog'),
'host_listings':('Your listings','grid list selected','listing_dialog publish_dialog remove_dialog'),
'host_calendar':('Hosting calendar','month week selected','calendar_dialog price_dialog availability_dialog'),
'host_reservations':('Reservations','upcoming current completed','reservation_dialog message_dialog cancel_dialog'),
'guidebook':('A local guide to Lisbon','neighborhoods food activities','map_dialog share_dialog cookie_banner'),
}
PAGE_STATES={p:(' '.join([v[1],'scrolled',v[2]])).split() for p,v in CONFIG.items()}
POPUPS={s for v in CONFIG.values() for s in v[2].split()}
NAMES=['Maya Rivers','Alex Costa','Nora Silva','Theo Brooks','Lina Park','Amir Santos','Emma Lane','Ravi Morgan']
CITIES=['Lisbon, Portugal','Porto, Portugal','Sintra, Portugal','Cascais, Portugal','Seoul, South Korea','Kyoto, Japan','Pokhara, Nepal','Bath, United Kingdom']
TITLES=['Sunny terrace in the old town','A quiet courtyard apartment','Coastal cottage with a garden','Design loft above the market','A hillside cabin among the trees','Family home near the river','Bright studio with balcony','Restored townhouse with a view']
@lru_cache
def font_uri():
 return 'data:font/woff2;base64,'+base64.b64encode((Path(__file__).resolve().parents[1]/'assets/material-symbols-rounded.woff2').read_bytes()).decode()
@lru_cache
def art(i):
 colors=[('#acc7cb','#dfb5a2','#567c72'),('#d9c6a1','#ede4d3','#7f9571'),('#b9bbd5','#d9ab97','#776b8a'),('#abc4b7','#e0d3b5','#4f8074')]
 sky,house,trees=colors[i%4]
 variant=i%3
 scene=(f'<path d="M0 240L190 75 340 235 500 130 640 250V400H0Z" fill="{trees}"/>' if variant==0 else f'<rect y="230" width="640" height="170" fill="{trees}"/><path d="M0 290Q240 240 640 310" stroke="#d5e6e3" stroke-width="50"/>' if variant==1 else f'<rect x="0" y="200" width="640" height="200" fill="{trees}"/>')
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400"><rect width="640" height="400" fill="{sky}"/><circle cx="520" cy="65" r="37" fill="#f6e3b9"/>{scene}<rect x="110" y="155" width="345" height="210" rx="4" fill="{house}"/><path d="m80 165 200-105 210 105Z" fill="#795d56"/><g fill="#496a76"><rect x="145" y="195" width="65" height="70"/><rect x="255" y="195" width="65" height="70"/><rect x="365" y="195" width="55" height="70"/></g><rect x="250" y="295" width="66" height="70" fill="#725f52"/><path d="M95 287H470M132 272v32M350 272v32" stroke="#f8eddd" stroke-width="7"/><path d="M0 390H640" stroke="#e6d5bb" stroke-width="30"/></svg>'
 return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
def generate_data(sample_index=0,page='home',media_dir=None):
 if page not in CONFIG:raise ValueError(page)
 pool=sorted(p for p in (Path(media_dir)/'interiors').glob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'}) if media_dir else []
 def image(i):
  if not pool:return art(i+sample_index)
  p=pool[(i+sample_index)%len(pool)];return 'data:image/'+('jpeg' if p.suffix.lower() in {'.jpg','.jpeg'} else p.suffix[1:])+';base64,'+base64.b64encode(p.read_bytes()).decode()
 people=[dict(name=n,initials=''.join(x[0] for x in n.split())) for n in NAMES]
 stays=[dict(id=i,title=TITLES[(i+sample_index)%8],city=CITIES[i%8],image=image(i),host=people[i%8],price=89+i*7,rating=round(4.72+i%6*.04,2),reviews=48+i*13) for i in range(24)]
 return apply_state(dict(page=page,title=CONFIG[page][0],font_uri=font_uri(),people=people,profile=people[0],stays=stays,sample=sample_index),PAGE_STATES[page][0])
def apply_state(data,state):
 if state not in PAGE_STATES[data['page']]:raise ValueError(state)
 d=copy.deepcopy(data);i=PAGE_STATES[d['page']].index(state)
 d.update(state=state,state_index=min(i,2),labels=[x.replace('_',' ').title() for x in PAGE_STATES[d['page']][:3]],popup_visible=state in POPUPS,popup_title=state.rsplit('_',1)[0].replace('_',' ').title(),
 scroll_percent=45 if state=='scrolled' else 0,pointer_visible=True,notification_visible=state in ['selected','voted','unread','scrolled','confirmation_dialog'],selected_id=2)
 return d
def reference_theme(mode='light'):
 dark=mode=='dark'
 return dict(mode=mode,semantic={'background':'#19191c' if dark else '#ffffff','on_background':'#f6f6f8' if dark else '#222222','surface':'#27272c' if dark else '#ffffff','on_surface':'#f6f6f8' if dark else '#222222','surface_variant':'#36363c' if dark else '#f4f4f4','on_surface_variant':'#d9d9df' if dark else '#5a5a5a','primary':'#ff8cac' if dark else '#c9003d','on_primary':'#3c0716' if dark else '#ffffff','border':'#696971' if dark else '#d4d4d4','icon':'#f6f6f8' if dark else '#222222','error':'#ffa5a5' if dark else '#b3261e'})
