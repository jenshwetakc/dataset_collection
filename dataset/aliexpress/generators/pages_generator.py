"""Fictional shopping screenshot scenarios; no live commerce."""
import base64,copy
from functools import lru_cache
from pathlib import Path
CONFIG={
'home':('Discover something new','recommended deals selected','cookie_banner category_popover notifications_drawer'),
'search':('Search: desk accessories','relevance price_low selected','filters_dialog sort_popover search_popover'),
'category':('Home and office','office lighting storage','filters_dialog category_popover cookie_dialog'),
'product':('Adjustable desk lamp with soft light','overview selected specifications','gallery_dialog shipping_dialog coupon_dialog'),
'reviews':('Customer reviews','all with_photos selected','review_dialog review_filters_popover report_dialog'),
'store':('Studio Finds Store','products best_sellers selected','follow_dialog message_dialog store_info_dialog'),
'deals':('Today’s sample deals','flash bundles selected','coupon_dialog deal_dialog cookie_banner'),
'cart':('Shopping cart','all selected saved','remove_dialog shipping_dialog coupon_dialog'),
'checkout':('Review your order','summary payment selected','address_dialog payment_dialog confirmation_dialog'),
'orders':('My orders','all awaiting_delivery completed','order_dialog cancel_dialog tracking_dialog'),
'order_detail':('Order DEMO-2617','overview items tracking','tracking_dialog receipt_dialog return_dialog'),
'tracking':('Track your package','timeline delivery details','delivery_dialog address_dialog contact_dialog'),
'wishlist':('Wishlist','all collections selected','collection_dialog move_dialog remove_dialog'),
'messages':('Message Center','inbox unread selected','message_dialog attachment_dialog report_dialog'),
'account':('My AliExpress','overview preferences security','profile_dialog password_dialog delete_dialog'),
'addresses':('Shipping addresses','all default selected','address_dialog remove_dialog region_dialog'),
'coupons':('Coupons and credits','available used expired','coupon_dialog terms_dialog cookie_dialog'),
'returns':('Returns and refunds','requests in_progress completed','return_dialog upload_dialog refund_dialog'),
'notifications':('Notifications','all orders promotions','notifications_drawer notification_settings_dialog account_popover'),
'help':('Buyer Help Center','topics article contact','contact_dialog feedback_dialog cookie_banner'),
}
PAGE_STATES={p:(v[1]+' scrolled '+v[2]).split() for p,v in CONFIG.items()}
POPUPS={s for v in CONFIG.values() for s in v[2].split()}
NAMES=['Maya Rivers','Alex Chen','Nora Fields','Theo Brooks','Lina Park','Amir Costa','Emma Lane','Ravi Morgan']
TITLES=['Adjustable desk lamp with soft light','Compact wireless headphones','Reusable insulated travel cup','Desk organizer with three compartments','Foldable laptop stand','Braided charging cable set','Everyday canvas tote bag','Soft-touch notebook set','Portable mini keyboard','Clip-on reading light','Travel packing organizer','Ceramic planter with tray','Multi-angle phone holder','Quiet desktop fan','Cable management clips','Slim protective tablet sleeve','Reusable storage pouch set','Small precision tool kit','Flexible silicone kitchen mat','Compact digital timer','Magnetic weekly planner','Minimal wall clock','Lightweight exercise band set','Stackable storage baskets']
@lru_cache
def font_uri():return 'data:font/woff2;base64,'+base64.b64encode((Path(__file__).resolve().parents[1]/'assets/material-symbols-rounded.woff2').read_bytes()).decode()
@lru_cache
def art(i):
 colors=['#5e7b91','#c89478','#798f78','#8e7d9b','#ba9c61','#547f83'];c=colors[i%6]
 v=i%8
 if v==0:shape=f'<path d="M185 340h160M265 338V190l100-93M320 71l85 50-20 35-86-50Z" fill="none" stroke="{c}" stroke-width="27" stroke-linejoin="round"/><path d="m350 155 45 75H290Z" fill="#efd997" opacity=".7"/>'
 elif v==1:shape=f'<path d="M150 235V165q0-130 125-130t125 130v70" stroke="{c}" fill="none" stroke-width="38"/><rect x="115" y="175" width="75" height="135" rx="32" fill="{c}"/><rect x="360" y="175" width="75" height="135" rx="32" fill="{c}"/>'
 elif v==2:shape=f'<rect x="195" y="75" width="170" height="265" rx="25" fill="{c}"/><rect x="207" y="48" width="147" height="48" rx="15" fill="#374a54"/><path d="M220 160h120" stroke="#fff" stroke-width="6" opacity=".5"/>'
 elif v==3:shape=f'<path d="M90 200h365v130H90Z" fill="{c}"/><path d="M90 200 200 110h270l-15 90ZM210 200v130M335 200v130" fill="{c}" stroke="#ffffff" stroke-width="7"/><path d="M128 160v-60h18v60M275 150V60h18v90" stroke="#7c694f" stroke-width="19"/>'
 elif v==4:shape=f'<path d="M120 245 360 95l90 125-260 140Z" fill="{c}"/><path d="M155 245 360 125l55 78-220 122Z" fill="#d6dde1"/><path d="M170 335 400 200M190 355 430 220" stroke="#657786" stroke-width="12"/>'
 elif v==5:shape=f'<path d="M150 105c-80 230 290 240 240 20" stroke="{c}" fill="none" stroke-width="22"/><rect x="120" y="60" width="70" height="90" rx="10" fill="#3a4851"/><rect x="355" y="65" width="65" height="80" rx="10" fill="#3a4851"/>'
 elif v==6:shape=f'<path d="M125 135h290l-20 215H145Z" fill="{c}"/><path d="M210 150V90q65-100 125 0v60" fill="none" stroke="{c}" stroke-width="25"/><path d="M175 190h180" stroke="#fff" stroke-width="5" opacity=".6"/>'
 else:shape=f'<rect x="130" y="80" width="230" height="280" rx="12" fill="{c}"/><path d="M165 80v280M190 150h135M190 190h135M190 230h100" stroke="#f7efe5" stroke-width="7"/><rect x="345" y="65" width="20" height="290" rx="8" fill="#ccae76"/>'
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 550 420"><rect width="550" height="420" fill="#f4f1ec"/><ellipse cx="275" cy="370" rx="185" ry="19" fill="#dedbd5"/>{shape}</svg>'
 return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
def generate_data(sample_index=0,page='home',media_dir=None):
 if page not in CONFIG:raise ValueError(page)
 people=[dict(name=n,initials=''.join(w[0] for w in n.split())) for n in NAMES]
 pool=sorted(p for p in (Path(media_dir)/'products').glob('*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}) if media_dir else []
 def image(i):
  if not pool:return art(i+sample_index)
  p=pool[(i+sample_index)%len(pool)];return 'data:image/'+('jpeg' if p.suffix.lower() in {'.jpg','.jpeg'} else p.suffix[1:])+';base64,'+base64.b64encode(p.read_bytes()).decode()
 products=[dict(id=i,title=TITLES[(i+sample_index)%24],image=image(i),price=round(5.49+i*1.73,2),old_price=round(12.99+i*2.9,2),rating=round(4.5+i%5*.1,1),sold=120+i*73,store=['Studio Finds','Daily Essentials','Bright Desk','Small Space Shop'][i%4]) for i in range(32)]
 reviews=[dict(id=i,person=people[i%8],rating=5 if i%4 else 4,date='Nov '+str(2+i%14)+', 2026',text=['The lamp fits my small desk well. The adjustable arm is useful and the light is comfortable for evening reading.','The item matched the description. Packaging was neat and the controls were easy to understand.','A practical addition to my workspace. I checked the dimensions before ordering and the size works well.'][i%3],image=image(i%8),variant=['Warm white','Neutral white','Black finish'][i%3]) for i in range(30)]
 return apply_state(dict(page=page,title=CONFIG[page][0],font_uri=font_uri(),people=people,profile=people[0],products=products,reviews=reviews,sample=sample_index),PAGE_STATES[page][0])
def apply_state(data,state):
 if state not in PAGE_STATES[data['page']]:raise ValueError(state)
 d=copy.deepcopy(data);i=PAGE_STATES[d['page']].index(state)
 if state=='price_low':d['products']=sorted(d['products'],key=lambda c:c['price'])
 d.update(state=state,state_index=i if i<3 else 0,labels=[v.replace('_',' ').title() for v in PAGE_STATES[d['page']][:3]],popup_visible=state in POPUPS,popup_title=state.rsplit('_',1)[0].replace('_',' ').title(),scroll_percent=46 if state=='scrolled' else 0,notification_visible=state in ['selected','saved','scrolled','unread'] and d['page']!='reviews',pointer_x=81 if state in POPUPS else 47 if state=='selected' else 74,pointer_y=74 if state in POPUPS else 58 if state=='selected' else 64)
 return d
def reference_theme(mode='light'):
 dark=mode=='dark'
 return dict(mode=mode,semantic={'background':'#1b1b20' if dark else '#f6f6f6','on_background':'#f4f4f8' if dark else '#202024','surface':'#292930' if dark else '#ffffff','on_surface':'#f4f4f8' if dark else '#202024','surface_variant':'#3a3a44' if dark else '#f1f1f1','on_surface_variant':'#d4d4df' if dark else '#55555d','primary':'#ffaf9e' if dark else '#c62b0e','on_primary':'#3e0c04' if dark else '#ffffff','border':'#6c6c79' if dark else '#cdced2','icon':'#f4f4f8' if dark else '#202024','error':'#ffa0a5' if dark else '#a42031'})
