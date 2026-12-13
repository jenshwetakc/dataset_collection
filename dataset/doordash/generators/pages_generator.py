"""Seeded, fictional DoorDash consumer scenarios; never connects to an account."""
import base64, copy, random
from pathlib import Path
from functools import lru_cache
from faker import Faker

ROOT = Path(__file__).resolve().parents[1]
PAGE_STATES = {
 'discover': ['delivery', 'pickup', 'offers_selected', 'cookie_banner', 'address_dialog'],
 'restaurant_results': ['relevance', 'rating_selected', 'filters_dialog', 'no_matches'],
 'store_menu': ['delivery', 'pickup', 'category_scrolled', 'cart_open', 'store_info', 'closed_notice'],
 'item_customizer': ['required_options', 'customized', 'validation_error', 'instructions_expanded'],
 'store_reviews': ['most_helpful', 'newest', 'photos_selected', 'reviews_scrolled'],
 'grocery_aisle': ['produce', 'pantry_selected', 'item_drawer', 'substitution_dialog'],
 'dashmart': ['essentials', 'deals_selected', 'cookie_preferences'],
 'group_setup': ['host_pays', 'split_pay', 'deadline_dialog'],
 'group_lobby': ['collecting', 'participant_added', 'locked', 'share_dialog'],
 'checkout': ['standard', 'express_selected', 'scheduled', 'delivery_instructions', 'fee_breakdown', 'promo_error'],
 'order_tracker': ['confirming', 'preparing', 'on_the_way', 'arrived', 'contact_dasher'],
 'order_history': ['past_orders', 'upcoming', 'receipt_dialog', 'help_drawer'],
 'dashpass': ['benefits', 'annual_selected', 'terms_dialog'],
 'account_addresses': ['saved', 'default_selected', 'edit_address', 'notification_drawer'],
}
POPUPS = {'cookie_banner','address_dialog','filters_dialog','store_info','closed_notice','item_drawer','substitution_dialog','cookie_preferences','deadline_dialog','share_dialog','delivery_instructions','fee_breakdown','promo_error','contact_dasher','receipt_dialog','help_drawer','terms_dialog','edit_address','notification_drawer'}
CUISINES = ['Burgers','Mexican','Mediterranean','Pizza','Thai','Japanese','Breakfast','Indian']
MENUS = {
 'Burgers':['Double smash burger','Crispy chicken sandwich','Mushroom Swiss burger','Seasoned crinkle fries','Onion rings','Vanilla milkshake'],
 'Mexican':['Chicken al pastor tacos','Carne asada burrito','Roasted vegetable bowl','Chips and guacamole','Street corn','Horchata'],
 'Mediterranean':['Chicken shawarma wrap','Falafel rice bowl','Lamb gyro plate','Hummus and pita','Greek chopped salad','Mint lemonade'],
 'Pizza':['Margherita pizza','Spicy pepperoni pizza','Wild mushroom pizza','Garlic knots','Caesar salad','Tiramisu'],
 'Thai':['Chicken pad Thai','Basil tofu stir fry','Green coconut curry','Vegetable spring rolls','Mango sticky rice','Thai iced tea'],
 'Japanese':['Salmon rice bowl','Chicken katsu curry','Avocado cucumber roll','Edamame','Miso soup','Yuzu sparkling water'],
 'Breakfast':['Bacon egg bagel','Avocado toast','Blueberry pancakes','Breakfast potatoes','Yogurt parfait','Cold brew'],
 'Indian':['Chicken tikka masala','Paneer makhani','Chana masala','Garlic naan','Vegetable samosas','Mango lassi'],
}
def money(cents): return f'${cents/100:,.2f}'
@lru_cache(maxsize=64)
def image_uri(index):
 files=sorted(ROOT.joinpath('assets').glob('food_*.jpg'))
 if not files: raise RuntimeError('Bundled food assets missing')
 return 'data:image/jpeg;base64,'+base64.b64encode(files[index%len(files)].read_bytes()).decode()

def generate_data(seed=0, page='discover', assets_dir=None):
 if page not in PAGE_STATES: raise ValueError(page)
 fake=Faker('en_US'); fake.seed_instance(seed); rng=random.Random(seed)
 streets=[fake.street_address() for _ in range(4)]
 stores=[]
 for i in range(24):
  cuisine=CUISINES[i%len(CUISINES)]
  stores.append(dict(id=i,name=f'{fake.last_name()} {rng.choice(["Kitchen","Table","Grill","Eatery"])}',cuisine=cuisine,rating=f'{rng.uniform(4.2,4.9):.1f}',ratings=rng.randint(80,2400),eta=rng.randrange(15,46,5),distance=f'{rng.uniform(.3,4):.1f}',image=image_uri(i),offer=rng.choice(['$5 off $25+','Buy 1, get 1 free','$0 delivery fee']),sponsored=i%5==0))
 cuisine=CUISINES[seed%len(CUISINES)]
 products=[]
 for i in range(24):
  name=MENUS[cuisine][i%6]; cents=rng.randrange(495,2095,50)
  photo_indices={'Burgers':[2,1,2,4,4,0],'Mexican':[7,22,19,5,5,5],'Mediterranean':[7,19,20,5,5,5],'Pizza':[18,18,18,17,5,16],'Thai':[15,19,10,14,11,5],'Japanese':[19,23,5,5,13,5],'Breakfast':[8,9,6,6,5,5],'Indian':[10,12,13,11,14,15]}[cuisine]
  products.append(dict(id=i,name=name if i<6 else name+[' · Large',' · Family size',' · Combo'][i//6-1],description=f'{rng.choice(["Freshly prepared","Made to order","Our house favorite"])} with {rng.choice(["house-made sauce","seasonal vegetables","a side of your choice"])}.',cents=cents,price=money(cents),image=image_uri(photo_indices[i%6]),likes=rng.randint(82,99),popular=i%4==0))
 reviews=[]
 for i in range(32):
  item=rng.choice(products)
  reviews.append(dict(id=i,name=fake.first_name()+' '+fake.last_name()[0]+'.',initials=fake.first_name()[0],date=f'{rng.randint(1,28)} days ago',stars=rng.choice([4,5,5,5]),title=rng.choice(['Fresh and carefully packed','Great weeknight dinner','Would order again','Generous portions']),body=f'The {item["name"].lower()} {rng.choice(["arrived hot and tasted great","was well packed and full of flavor","was delicious, although the sauce came on the side"])}. {rng.choice(["The portion was enough for lunch tomorrow.","Everything matched my instructions.","Delivery was a little later than expected."])}',helpful=rng.randint(0,24),image=image_uri(i+4)))
 people=[dict(name=fake.name(),initials=fake.first_name()[0],item=rng.choice(products)['name']) for _ in range(6)]
 subtotal=products[0]['cents']*2+products[2]['cents']; fee=199;tax=round(subtotal*.0875);tip=400
 return dict(seed=seed,page=page,title=page.replace('_',' ').title(),stores=stores,store=stores[seed%24],products=products,reviews=reviews,people=people,user=fake.name(),address=streets[0],addresses=streets,city=fake.city(),dasher=fake.first_name(),order_id='DD-'+str(rng.randint(100000,999999)),phone=fake.numerify('(202) 555-01##'),subtotal=money(subtotal),tax=money(tax),fee=money(fee),tip=money(tip),total=money(subtotal+fee+tax+tip),base_total=subtotal+fee+tax+tip,eta=f'{rng.randint(25,35)}–{rng.randint(36,45)} min',grocery=[dict(id=i,name=n,price=money(rng.randrange(199,899,25)),image=image_uri(i+8)) for i,n in enumerate(['Organic bananas','Hass avocados, 2 ct','Whole milk, 1 gal','Cage-free eggs, 12 ct','Baby spinach, 5 oz','Strawberries, 1 lb','Sourdough bread','Greek yogurt, 32 oz','Penne pasta, 16 oz','Marinara sauce','Sparkling water, 8 pack','Sea salt potato chips','Dark chocolate bar','Paper towels, 6 rolls','Ground coffee, 12 oz','Olive oil, 16.9 oz'])])

def apply_state(base,state):
 d=copy.deepcopy(base)
 if state not in PAGE_STATES[d['page']]: raise ValueError((d['page'],state))
 d.update(state=state,popup_visible=state in POPUPS,pickup=state=='pickup',scroll_percent=35 if state=='category_scrolled' else 0,review_scroll=state=='reviews_scrolled',notification=state in {'participant_added','cart_open','arrived','default_selected'},notification_text={'participant_added':d['people'][2]['name']+' joined your group order','cart_open':'Added to your cart','arrived':'Your Dasher has arrived','default_selected':'Default delivery address updated'}.get(state,''))
 if state=='express_selected':d['total']=money(d['base_total']+299)
 if state=='rating_selected':d['stores']=sorted(d['stores'],key=lambda s:float(s['rating']),reverse=True)
 if state=='newest':d['reviews']=sorted(d['reviews'],key=lambda r:int(r['date'].split()[0]))
 if state=='pantry_selected':d['grocery']=d['grocery'][8:]+d['grocery'][:8]
 if state=='deals_selected':
  for p in d['grocery']:p['price']=money(199+p['id']*25)
 d['popup_title']={'cookie_banner':'Your privacy choices','address_dialog':'Enter your delivery address','filters_dialog':'Filter restaurants','store_info':'Store information','closed_notice':'This store is currently closed','item_drawer':'Item details','substitution_dialog':'If this item is unavailable','cookie_preferences':'Cookie preferences','deadline_dialog':'Set an order deadline','share_dialog':'Invite your group','delivery_instructions':'Delivery instructions','fee_breakdown':'Fees & estimated tax','promo_error':'Add a promo code','contact_dasher':'Contact your Dasher','receipt_dialog':'Order receipt','help_drawer':'How can we help?','terms_dialog':'DashPass terms','edit_address':'Edit address','notification_drawer':'Notifications'}.get(state,'')
 return d

def reference_theme(mode='light'):
 return {'semantic':{'background':'#ffffff' if mode=='light' else '#171717','on_background':'#191919' if mode=='light' else '#f5f5f5','surface':'#ffffff' if mode=='light' else '#242424','on_surface':'#191919' if mode=='light' else '#f5f5f5','surface_variant':'#f5f5f5' if mode=='light' else '#333333','border':'#e5e5e5' if mode=='light' else '#505050','primary':'#eb1700','on_primary':'#ffffff','muted':'#606060' if mode=='light' else '#bdbdbd'}}
