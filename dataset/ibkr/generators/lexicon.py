"""Vocabulary for the synthetic brokerage world. Every company, fund, bank,
news source and person here is fictional. Commodity futures, currency pairs,
crypto assets and US Treasuries use their generic market names."""
# fmt: off
NAMES = {
    'anglo': (['Alex', 'Jamie', 'Taylor', 'Jordan', 'Riley', 'Morgan', 'Casey', 'Avery', 'Quinn', 'Hannah', 'Oliver',
               'Grace', 'Ethan', 'Chloe', 'Liam', 'Megan', 'Ben', 'Sophie', 'Ryan', 'Abigail', 'Tom', 'Kate', 'Will',
               'Eleanor', 'Jack', 'Lucy', 'Nathaniel', 'Maddie', 'Christopher', 'Beth'],
              ['Morgan', 'Smith', 'Johnson', 'Brown', 'Taylor', 'Wilson', 'Clarke', 'Walker', 'Wright', 'Hughes',
               'Edwards', 'Turner', 'Collins', 'Bennett', 'Reed', 'Foster', 'Hayes', 'Murphy', "O'Connor",
               'Fitzgerald-Hughes', 'Price', 'Sullivan', 'Barnes', 'Mitchell']),
    'hispanic': (['José', 'María', 'Lucía', 'Mateo', 'Sofía', 'Diego', 'Valentina', 'Alejandro', 'Camila', 'Javier',
                  'Isabel', 'Andrés', 'Paula', 'Joaquín', 'Ximena'],
                 ['García', 'Rodríguez', 'Martínez', 'Hernández', 'López', 'González', 'Pérez', 'Sánchez', 'Ramírez',
                  'Torres', 'Flores', 'Rivera', 'Gómez', 'Díaz Ortega', 'de la Cruz']),
    'east_asian': (['Wei', 'Jun', 'Mei', 'Hiroshi', 'Yuki', 'Min-jun', 'Seo-yeon', 'Haruto', 'Xiaoling', 'Kenji',
                    'Ji-woo', 'Aiko', 'Chen', 'Sakura', 'Hao'],
                   ['Chen', 'Wang', 'Li', 'Zhang', 'Liu', 'Tanaka', 'Suzuki', 'Kim', 'Park', 'Lee', 'Nakamura',
                    'Watanabe', 'Choi', 'Huang', 'Yamamoto']),
    'south_asian': (['Priya', 'Arjun', 'Ananya', 'Rohan', 'Kavya', 'Vikram', 'Riya', 'Aditya', 'Sneha', 'Rahul',
                     'Meera', 'Siddharth', 'Lakshmi', 'Karthik', 'Divya'],
                    ['Sharma', 'Patel', 'Singh', 'Reddy', 'Iyer', 'Nair', 'Gupta', 'Kumar', 'Mehta', 'Chowdhury',
                     'Venkataraman', 'Bhattacharya', 'Krishnamurthy', 'Das', 'Joshi']),
    'european': (['Søren', 'Zoë', 'Lukas', 'Amélie', 'Matteo', 'Ingrid', 'Björn', 'Chiara', 'Jean-Luc', 'Anja',
                  'François', 'Katarzyna', 'Pieter', 'Élodie', 'Nikolai'],
                 ['Müller', 'Dubois', 'Rossi', 'Jansen', 'Kowalski', 'Andersen', 'Lefèvre', 'Novák', 'Schmidt',
                  'Bianchi', 'van der Berg', 'Johansson', 'Popescu', 'Fischer', 'Ivanova']),
    'african': (['Amara', 'Kwame', 'Chiamaka', 'Tendai', 'Oluwaseun', 'Zanele', 'Kofi', 'Ngozi', 'Thabo', 'Abebe',
                 'Fatou', 'Emeka', 'Wanjiru', 'Sipho', 'Adaeze'],
                ['Okafor', 'Mensah', 'Adeyemi', 'Mwangi', 'Nkosi', 'Diallo', 'Okonkwo', 'Banda', 'Abiodun', 'Kamau',
                 'Ndlovu', 'Osei', 'Achebe', 'Tesfaye', 'Oyelaran-Williams']),
    'mena': (['Omar', 'Layla', 'Yusuf', 'Noor', 'Karim', 'Fatima', 'Hassan', 'Amira', 'Tariq', 'Leila', 'Rami',
              'Yasmin', 'Ziad', 'Dalia', 'Samir'],
             ['Haddad', 'Al-Sayed', 'Khalil', 'Nasser', 'Farouk', 'Mansour', 'Aziz', 'Rahman', 'Hamdan', 'Saleh',
              'El-Amin', 'Yilmaz', 'Demir', 'Karimi', 'Tehrani']),
    'southeast_asian': (['Minh', 'Linh', 'Thanh', 'Siti', 'Arif', 'Ploy', 'Somchai', 'Maria Clara', 'Rizal',
                         'Nurul', 'Bao', 'Anh'],
                        ['Nguyễn', 'Trần', 'Phạm', 'Santos', 'Reyes', 'Wijaya', 'Rahman', 'Srisai', 'Tan', 'Lim',
                         'Đặng', 'Lê']),
}
REGION_WEIGHTS = {'anglo': 30, 'hispanic': 12, 'east_asian': 12, 'south_asian': 14, 'european': 12, 'african': 8,
                  'mena': 6, 'southeast_asian': 6}
# region -> (country, base currency, home exchange, phone prefix, cities)
REGION_HOME = {
    'anglo': [('United States', 'USD', 'US', '+1', ['Austin', 'Denver', 'Chicago', 'Seattle', 'Boston', 'Raleigh', 'San Diego']),
              ('United Kingdom', 'GBP', 'LSE', '+44', ['London', 'Manchester', 'Leeds', 'Bristol', 'Edinburgh']),
              ('Canada', 'CAD', 'TSX', '+1', ['Toronto', 'Vancouver', 'Calgary', 'Ottawa']),
              ('Australia', 'AUD', 'ASX', '+61', ['Sydney', 'Melbourne', 'Brisbane', 'Perth'])],
    'hispanic': [('Spain', 'EUR', 'XETRA', '+34', ['Madrid', 'Barcelona', 'Valencia']),
                 ('Mexico', 'USD', 'US', '+52', ['Mexico City', 'Monterrey', 'Guadalajara']),
                 ('United States', 'USD', 'US', '+1', ['Miami', 'Houston', 'Los Angeles'])],
    'east_asian': [('Hong Kong', 'HKD', 'SEHK', '+852', ['Hong Kong', 'Kowloon']),
                   ('Japan', 'JPY', 'TSE', '+81', ['Tokyo', 'Osaka', 'Yokohama']),
                   ('Singapore', 'USD', 'US', '+65', ['Singapore']),
                   ('United States', 'USD', 'US', '+1', ['San Francisco', 'New York', 'Irvine'])],
    'south_asian': [('India', 'USD', 'US', '+91', ['Bengaluru', 'Mumbai', 'Pune', 'Hyderabad']),
                    ('United Arab Emirates', 'USD', 'US', '+971', ['Dubai', 'Abu Dhabi']),
                    ('United Kingdom', 'GBP', 'LSE', '+44', ['Leicester', 'London', 'Birmingham']),
                    ('United States', 'USD', 'US', '+1', ['Edison', 'San Jose', 'Dallas'])],
    'european': [('Germany', 'EUR', 'XETRA', '+49', ['Berlin', 'Munich', 'Hamburg', 'Frankfurt']),
                 ('Switzerland', 'CHF', 'SWX', '+41', ['Zürich', 'Geneva', 'Basel']),
                 ('Netherlands', 'EUR', 'XETRA', '+31', ['Amsterdam', 'Rotterdam', 'Utrecht']),
                 ('France', 'EUR', 'XETRA', '+33', ['Paris', 'Lyon', 'Toulouse'])],
    'african': [('South Africa', 'USD', 'US', '+27', ['Johannesburg', 'Cape Town']),
                ('Nigeria', 'USD', 'US', '+234', ['Lagos', 'Abuja']),
                ('Kenya', 'USD', 'US', '+254', ['Nairobi']),
                ('United Kingdom', 'GBP', 'LSE', '+44', ['London', 'Croydon'])],
    'mena': [('United Arab Emirates', 'USD', 'US', '+971', ['Dubai', 'Sharjah']),
             ('Türkiye', 'EUR', 'XETRA', '+90', ['Istanbul', 'Izmir']),
             ('Israel', 'USD', 'US', '+972', ['Tel Aviv', 'Haifa'])],
    'southeast_asian': [('Singapore', 'USD', 'US', '+65', ['Singapore']),
                        ('Philippines', 'USD', 'US', '+63', ['Manila', 'Cebu']),
                        ('Australia', 'AUD', 'ASX', '+61', ['Sydney', 'Perth'])],
}
EMAIL_DOMAINS = ['gmail.com', 'outlook.com', 'proton.me', 'yahoo.com', 'icloud.com', 'fastmail.com', 'gmx.de',
                 'hotmail.co.uk', 'web.de', 'mail.com']

# exchange -> (currency, utc offset hours (standard time), dst rule, open minute, close minute, lot, data bundle)
EXCHANGES = {
    'NASDAQ': ('USD', -5, 'us', 570, 960, 1, 'US Equities L1'),
    'NYSE': ('USD', -5, 'us', 570, 960, 1, 'US Equities L1'),
    'ARCA': ('USD', -5, 'us', 570, 960, 1, 'US Equities L1'),
    'LSE': ('GBP', 0, 'eu', 480, 990, 1, 'UK Equities L1'),
    'XETRA': ('EUR', 1, 'eu', 540, 1050, 1, 'Europe Equities L1'),
    'SBF': ('EUR', 1, 'eu', 540, 1050, 1, 'Europe Equities L1'),
    'AEB': ('EUR', 1, 'eu', 540, 1050, 1, 'Europe Equities L1'),
    'SWX': ('CHF', 1, 'eu', 540, 1050, 1, 'Swiss Equities L1'),
    'TSE': ('JPY', 9, None, 540, 900, 100, 'Japan Equities L1'),
    'SEHK': ('HKD', 8, None, 570, 960, 100, 'Hong Kong Equities L1'),
    'ASX': ('AUD', 10, None, 600, 960, 1, 'Australia Equities L1'),
    'TSX': ('CAD', -5, 'us', 570, 960, 1, 'Canada Equities L1'),
    'CME': ('USD', -6, 'us', 0, 1439, 1, 'US Futures L1'),
    'NYMEX': ('USD', -5, 'us', 0, 1439, 1, 'US Futures L1'),
    'COMEX': ('USD', -5, 'us', 0, 1439, 1, 'US Futures L1'),
    'CBOT': ('USD', -6, 'us', 0, 1439, 1, 'US Futures L1'),
    'IDEALPRO': ('USD', -5, 'us', 0, 1439, 1, None),
    'PAXOS': ('USD', -5, 'us', 0, 1439, 1, None),
    'BOND': ('USD', -5, 'us', 480, 1020, 1, 'US Bonds'),
}
HOME_EXCH = {'US': ['NASDAQ', 'NYSE'], 'LSE': ['LSE'], 'XETRA': ['XETRA', 'SBF', 'AEB'], 'SWX': ['SWX'],
             'TSE': ['TSE'], 'SEHK': ['SEHK'], 'ASX': ['ASX'], 'TSX': ['TSX']}
US_VENUES = ['NASDAQ', 'ISLAND', 'ARCA', 'NYSE', 'BATS', 'EDGX', 'IEX', 'DARK', 'MEMX', 'BYX', 'EDGEA', 'PEARL', 'DRCTEDGE']
OPT_VENUES = ['CBOE', 'ISE', 'PHLX', 'AMEX', 'BOX', 'MIAX', 'PSE', 'GEMINI', 'EDGX', 'C2']
EXCH_VENUES = {'LSE': ['LSE', 'CHIXUK', 'BATEUK', 'TRQXUK'], 'XETRA': ['IBIS', 'GETTEX', 'TGATE', 'CHIXEN'],
               'SBF': ['SBF', 'CHIXEN', 'BATEEN'], 'AEB': ['AEB', 'CHIXEN', 'TRQXEN'], 'SWX': ['EBS', 'CHIXCH'],
               'TSE': ['TSEJ', 'CHIXJ'], 'SEHK': ['SEHK'], 'ASX': ['ASX', 'CHIXAU'], 'TSX': ['TSE', 'ALPHA', 'CHIXCA', 'OMEGA']}

SECTORS = {
    'Technology': (['Systems', 'Software', 'Networks', 'Cloud', 'Data', 'Digital', 'Logic', 'Labs'], 1.25, 0.38, 0.003, 28),
    'Semiconductors': (['Semiconductor', 'Microsystems', 'Silicon', 'Photonics', 'Devices'], 1.45, 0.48, 0.004, 32),
    'Healthcare': (['Health', 'Medical', 'Care', 'Diagnostics', 'Instruments'], 0.8, 0.27, 0.012, 22),
    'Biotech': (['Therapeutics', 'Biologics', 'Bio', 'Genomics', 'Pharma'], 1.1, 0.62, 0.0, -1),
    'Financials': (['Financial', 'Bancorp', 'Capital', 'Holdings', 'Insurance', 'Trust'], 1.05, 0.26, 0.028, 12),
    'Energy': (['Energy', 'Petroleum', 'Resources', 'Midstream', 'Drilling'], 1.0, 0.35, 0.038, 10),
    'Utilities': (['Power', 'Electric', 'Utilities', 'Water', 'Gas & Light'], 0.5, 0.18, 0.036, 17),
    'Consumer': (['Brands', 'Foods', 'Retail', 'Apparel', 'Beverages', 'Home'], 0.85, 0.28, 0.02, 21),
    'Industrials': (['Industries', 'Aerospace', 'Machinery', 'Logistics', 'Rail', 'Engineering'], 1.0, 0.29, 0.017, 19),
    'Materials': (['Materials', 'Chemicals', 'Mining', 'Steel', 'Minerals'], 1.1, 0.33, 0.025, 14),
    'Real Estate': (['Realty', 'Properties', 'REIT', 'Residential'], 0.9, 0.26, 0.045, 30),
    'Communication': (['Media', 'Telecom', 'Interactive', 'Entertainment', 'Wireless'], 1.0, 0.33, 0.012, 20),
}
ROOTS = ['Halvorsen', 'Bluecrest', 'Tidewater', 'Northwind', 'Granite Peak', 'Silverline', 'Ardent', 'Corvane', 'Lumora',
         'Kestrel', 'Valemont', 'Brightwater', 'Orrin', 'Pinecastle', 'Stellan', 'Quarry Hill', 'Aldermoor', 'Cindral',
         'Westmark', 'Harborview', 'Ironbridge', 'Solenne', 'Marrow & Finch', 'Trilith', 'Veyra', 'Oakhurst', 'Novalis',
         'Redfern', 'Castellum', 'Everline', 'Zephyrine', 'Arcturus', 'Bramblewood', 'Calloway', 'Driftstone',
         'Emberly', 'Fenwick', 'Glenmore', 'Hollis', 'Juniper Ridge', 'Kaltberg', 'Larkspur', 'Meridel', 'Nordvik',
         'Ostrava', 'Prairie Sky', 'Quillon', 'Rosemere', 'Sablewood', 'Thornbury', 'Umberto', 'Vantor', 'Whitlock',
         'Yarrow', 'Zenthe', 'Altamira', 'Beaconsfield', 'Copperleaf', 'Delacroix', 'Elmstead', 'Foxglove', 'Gallatin',
         'Highgarden', 'Isarwerk', 'Jadeport', 'Kirin Bay', 'Lindqvist', 'Mosaic', 'Nakamori', 'Orchid Lane',
         'Pellucid', 'Rivenhall', 'Sunderby', 'Tamarind', 'Uplift', 'Verdance', 'Wyvern', 'Xantia', 'Ysolde', 'Zircon',
         'Hokuto', 'Shinsei Kogyo', 'Taihei', 'Lungmen', 'Jinhai', 'Wah Fung', 'Rheinfels', 'Lac Léman', 'Côte Blanche',
         'Aurelian', 'Borealis', 'Cascadia', 'Dunmore', 'Eastgate', 'Fairhaven', 'Goldcrest', 'Hearthstone']
SUFFIX = {'US': ['Inc', 'Corp', 'Co', 'Holdings Inc', 'Group Inc', 'Ltd', ''], 'LSE': ['PLC', 'Group PLC', 'Holdings PLC'],
          'XETRA': ['AG', 'SE', 'NV', 'SA', 'GmbH & Co KGaA'], 'SWX': ['AG', 'SA', 'Holding AG'],
          'TSE': ['Co Ltd', 'Corp', 'Holdings Inc', 'KK'], 'SEHK': ['Holdings Ltd', 'Group Ltd', 'International Ltd'],
          'ASX': ['Ltd', 'Group Ltd', 'Resources Ltd'], 'TSX': ['Inc', 'Corp', 'Ltd']}
ETF_ISSUERS = ['Summit', 'Keystone', 'Polaris', 'Ridgeline', 'Harbor Point', 'Evergreen']
ETF_THEMES = [('Total Market', 'Equity', 0.95, 0.17, 0.014), ('Large Cap 500', 'Equity', 1.0, 0.17, 0.013),
              ('Tech Leaders', 'Equity', 1.2, 0.24, 0.006), ('Small Cap', 'Equity', 1.15, 0.24, 0.012),
              ('Dividend Growth', 'Equity', 0.85, 0.15, 0.028), ('Developed ex-US', 'Equity', 0.85, 0.16, 0.03),
              ('Emerging Markets', 'Equity', 0.9, 0.2, 0.025), ('Aggregate Bond', 'Fixed income', 0.05, 0.06, 0.035),
              ('Short Treasury', 'Fixed income', 0.0, 0.01, 0.045), ('High Yield Bond', 'Fixed income', 0.35, 0.09, 0.062),
              ('Gold Trust', 'Commodity', 0.1, 0.15, 0.0), ('Semiconductor', 'Equity', 1.45, 0.34, 0.007),
              ('Clean Energy', 'Equity', 1.3, 0.36, 0.01), ('Real Estate', 'Equity', 0.9, 0.21, 0.038),
              ('Healthcare Select', 'Equity', 0.8, 0.16, 0.015), ('Covered Call Income', 'Equity', 0.6, 0.12, 0.085),
              ('2x Leveraged Tech', 'Equity', 2.4, 0.5, 0.0), ('Volatility Short-Term', 'Equity', -2.5, 0.8, 0.0)]
FUTURES = [('MEI', 'Micro US Equity Index', 'CME', 5, 6050.0, 0.17, 0.95, 2400), ('MTX', 'Micro Tech Index', 'CME', 2, 21400.0, 0.22, 1.2, 3300),
           ('CL', 'Light Sweet Crude Oil', 'NYMEX', 1000, 72.0, 0.35, 0.4, 6100), ('MCL', 'Micro Crude Oil', 'NYMEX', 100, 72.0, 0.35, 0.4, 610),
           ('GC', 'Gold', 'COMEX', 100, 2600.0, 0.15, 0.1, 9500), ('MGC', 'Micro Gold', 'COMEX', 10, 2600.0, 0.15, 0.1, 950),
           ('ZN', '10-Year T-Note', 'CBOT', 1000, 110.5, 0.06, -0.1, 2100), ('NG', 'Natural Gas', 'NYMEX', 10000, 3.1, 0.6, 0.2, 4200),
           ('M6E', 'Micro EUR/USD', 'CME', 12500, 1.08, 0.07, 0.1, 260)]
FUT_MONTHS = 'FGHJKMNQUVXZ'
FX_PAIRS = ['EUR.USD', 'GBP.USD', 'USD.JPY', 'USD.CHF', 'AUD.USD', 'USD.CAD', 'USD.HKD', 'EUR.GBP', 'EUR.CHF']
FX_START = {'EUR': 1.08, 'GBP': 1.27, 'JPY': 1 / 150.0, 'CHF': 1.12, 'AUD': 0.66, 'CAD': 0.73, 'HKD': 0.128, 'USD': 1.0}
CRYPTO = [('BTC', 'Bitcoin', 65000.0, 0.55), ('ETH', 'Ethereum', 3200.0, 0.7), ('LTC', 'Litecoin', 80.0, 0.75)]
BOND_ISSUERS = ['US-T', 'US-T', 'US-T', 'Halvorsen Systems', 'Bluecrest Energy', 'Ironbridge Rail', 'Westmark Bancorp']

INDICES = [('US 500 Index', 5900.0, 0.95), ('US Tech 100', 20800.0, 1.2), ('Small Cap 2000', 2300.0, 1.15),
           ('Volatility Idx', 16.0, -3.0), ('Euro Stoxx Composite', 4950.0, 0.85), ('Asia Pacific 225', 38500.0, 0.8)]

ORDER_TYPES = {'LMT': 'Limit', 'MKT': 'Market', 'STP': 'Stop', 'STP LMT': 'Stop Limit', 'TRAIL': 'Trailing Stop',
               'MOC': 'Market on Close', 'LOC': 'Limit on Close', 'MIDPRICE': 'Midprice', 'REL': 'Relative'}
REJECT_REASONS = ['Insufficient available funds for this order', 'Order price is outside the price cap (exceeds 3% of last)',
                  'No trading permissions for this exchange', 'Market orders are not accepted outside regular hours',
                  'Order size exceeds the account limit of {n} shares', 'Short sale not allowed: no shares available to borrow',
                  'Cash account: options writing not permitted', 'Security is halted']
INACTIVE_REASONS = ['Awaiting parent fill', 'Market data subscription required for this order type',
                    'Held: outside trading hours', 'Order on hold for review']

NEWS_SOURCES = ['MarketPulse', 'Briefing Desk', 'Wirefeed', 'Street Ledger', 'Capital Courier', 'Tickerline',
                'Sector Watch', 'Fixed Income Daily', 'Global Macro Wire', 'Earnings Hub']
BANKS = ['Harrow & Finch', 'Northbridge Securities', 'Castellan Capital', 'Ostrow Partners', 'Bellweather & Co',
         'Kingsmere Research', 'Aldgate Markets']
NEWS_UP = ['{co} beats Q{q} estimates as {product} demand jumps', '{bank} upgrades {tk} to Buy, sets ${pt} target',
           '{co} raises full-year outlook; shares climb {pct}%', '{co} announces ${n}B share buyback',
           '{co} wins multi-year contract with {co2}', '{tk} hits 52-week high on heavy volume',
           '{co} shares jump after FDA-style regulatory approval for {product}', '{sector} rally lifts {tk}, peers']
NEWS_DOWN = ['{co} misses Q{q} revenue estimates, cuts guidance', '{bank} downgrades {tk} to Underperform',
             '{co} shares slide {pct}% on weaker {product} margins', '{co} discloses regulatory inquiry into {product} sales',
             '{tk} falls as CFO departs unexpectedly', '{sector} stocks drop as yields climb',
             '{co} prices ${n}00M convertible notes offering', 'Short seller report targets {co}']
NEWS_FLAT = ['{co} to present at {bank} technology conference', '{co} declares quarterly dividend of ${div}',
             '{co} names new head of {product}', 'Options traders eye {tk} ahead of earnings on {date}',
             '{co} files 10-Q; no change to guidance', '{tk} added to {idx} rebalancing list',
             'What to watch in {sector} this week']
NEWS_MACRO = ['Central bank holds rates; signals {n2} cuts ahead', 'Payrolls rise {n}k, above forecasts',
              'Inflation cools to {pct2}% y/y; bonds rally', 'Oil swings as supply talks stall',
              'Dollar firms against yen ahead of policy meeting', 'Treasury yields hit {pct2}% on supply worries',
              'Global equities mixed as earnings season kicks off', 'Gold steadies near record as real yields ease']
PRODUCTS = ['cloud', 'chip', 'subscription', 'device', 'data center', 'consumer', 'enterprise', 'pipeline', 'battery',
            'advertising', 'freight', 'insurance', 'wealth management', 'diagnostic', 'retail', 'licensing']
NEWS_SENT = ['Management said {product} bookings grew {pct}% year over year.', 'The company reaffirmed its margin target of {pct}%.',
             'Analysts had expected earnings of ${eps} per share.', 'Shares have moved {pct}% since the start of the year.',
             'Volume was about {x}x the 30-day average.', 'The board also approved a ${div} quarterly dividend.',
             'Peers in {sector} traded {dir} in sympathy.', 'A conference call is scheduled for {time} ET.',
             'The stock trades at {pe} times forward earnings.', 'Options implied a move of about {pct}% into the report.']

MSG_TOPICS = ['statement', 'dividend', 'deposit', 'withdrawal', 'security', 'expiry', 'alert', 'margin', 'tax',
              'permission', 'marketdata', 'interest', 'corpaction', 'survey']
LOGIN_DEVICES = ['Chrome on macOS', 'Safari on iPhone', 'Mobile app (Android)', 'Edge on Windows', 'Desktop platform (Windows)',
                 'Firefox on Linux', 'Mobile app (iOS)', 'Desktop platform (macOS)']
LOGIN_CITIES = ['Frankfurt', 'Ashburn', 'London', 'Singapore', 'Toronto', 'Sydney', 'Zürich', 'Mumbai', 'São Paulo',
                'Tokyo', 'Dublin', 'Chicago']
BANK_NAMES = ['First Lakeside Bank', 'Harbor Federal', 'Union Mutual', 'Crescent Savings', 'Alpenbank', 'Banca Serena',
              'Kowloon Commercial', 'Maple Trust', 'Southern Cross Bank', 'Thames & Mersey', 'Rhein Sparkasse', 'Atlas Credit Union']
SCANNERS = [('top_gainers', 'Top % Gainers'), ('top_losers', 'Top % Losers'), ('most_active', 'Most Active'),
            ('hot_volume', 'Hot by Volume'), ('high_iv', 'High Option Implied Vol'), ('new_highs', '52-Week Highs'),
            ('gap_up', 'Top Gap Up'), ('halted', 'Halted')]
WATCHLIST_NAMES = ['Watchlist', 'Core holdings', 'Tech', 'Earnings this week', 'Dividend income', 'Europe', 'Japan',
                   'Options ideas', 'Crypto', 'Short candidates', 'ETFs', 'Momentum', 'Swing setups', '🚀 Moonshots',
                   'Retirement', 'Kids college']
TOASTS = ['Order transmitted: {side} {qty} {sym} {otype} @ {px}', 'Order cancelled: {sym} {qty} {otype}',
          'Watchlist "{wl}" saved', 'Alert created for {sym}', 'Layout saved', 'Market data connected',
          'Statement queued for delivery', 'Settings saved', 'Copied account number']
# fmt: on
