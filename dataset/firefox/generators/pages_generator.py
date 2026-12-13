"""Deterministic Firefox-inspired screenshot fixtures."""
from pathlib import Path
from functools import lru_cache
import base64
import copy

# Each row defines a surface and its normal and overlay states.
SCENARIOS = {
    'new_tab': ('Firefox Home', 'about:newtab', 'shortcuts stories recent', 'customize_drawer shortcut_dialog sponsored_popover'),
    'search': ('Search the web', 'search.example.invalid/?q=weekend+rail+trips', 'results images news', 'suggestions_popover engine_popover cookie_banner'),
    'article': ('The Weekend Edition', 'weekend.example.invalid/rail-guide', 'front_page article related', 'cookie_banner cookie_dialog ad_dialog'),
    'firefox_view': ('Firefox View', 'about:firefoxview', 'recent_browsing open_tabs recently_closed', 'tab_menu_popover sync_dialog history_drawer'),
    'bookmarks': ('Bookmarks Library', 'chrome://browser/content/places/places.xhtml', 'toolbar other mobile', 'bookmark_dialog folder_dialog bookmark_menu_popover'),
    'history': ('Browsing History', 'about:history', 'today yesterday last_week', 'history_drawer clear_dialog forget_popover'),
    'downloads': ('Downloads', 'about:downloads', 'recent in_progress completed', 'downloads_popover download_warning_dialog clear_dialog'),
    'addons': ('Add-ons Manager', 'about:addons', 'extensions themes recommendations', 'install_dialog addon_menu_popover permission_popover'),
    'general': ('General Settings', 'about:preferences#general', 'startup language applications', 'language_dialog file_dialog update_dialog'),
    'home_settings': ('Home Settings', 'about:preferences#home', 'home_content custom_urls blank_page', 'customize_drawer reset_dialog shortcut_dialog'),
    'privacy': ('Privacy & Security', 'about:preferences#privacy', 'standard strict custom', 'cookies_dialog exceptions_dialog clear_dialog'),
    'protections': ('Protections Dashboard', 'about:protections', 'weekly monthly site_details', 'tracking_popover exceptions_dialog cookie_dialog'),
    'passwords': ('Passwords', 'about:logins', 'all recent alerts', 'password_dialog import_dialog delete_dialog'),
    'sync': ('Sync Settings', 'about:preferences#sync', 'connected devices disconnected', 'sync_dialog device_dialog disconnect_dialog'),
    'reader': ('Reader View', 'about:reader?url=https://weekend.example.invalid/rail-guide', 'light_article dark_article sepia_article', 'reader_popover narration_popover translate_popover'),
    'pdf': ('Document Viewer', 'docs.example.invalid/field-guide.pdf', 'first_page thumbnails outline', 'print_dialog annotation_popover download_warning_dialog'),
    'developer_tools': ('Web Developer Tools', 'studio.example.invalid/dashboard', 'inspector console network', 'devtools_popover device_dialog screenshot_dialog'),
    'support': ('Firefox Help', 'support.mozilla.org/', 'topics articles troubleshooting', 'cookie_dialog feedback_dialog app_menu_popover'),
    'private': ('Private Browsing', 'about:privatebrowsing', 'welcome search_ready privacy_tips', 'permission_popover find_panel app_menu_popover'),
    'site_controls': ('Site Controls', 'studio.example.invalid/workspace', 'workspace activity site_identity', 'site_info_popover permission_popover tracking_popover'),
}
PAGE_STATES = {k: (v[2]+' '+v[3]).split() for k,v in SCENARIOS.items()}
POPUPS = {s for v in SCENARIOS.values() for s in v[3].split()}
SITES = ['Weekend Edition','Open Maps','Studio Workspace','Design Notebook','Local Forecast','Camera Journal','Trail Atlas','Public Library','City Rail Guide','Community Radio','Recipe Exchange','Project Notes']
STORIES = ['A weekend by rail: six small towns to explore','A field guide to the night sky','The quiet craft of repairing old cameras','Why cities are planting tiny forests','A beginner’s guide to reading trail maps','Cooking for friends without a recipe','How a neighborhood library lends more than books','What a tide chart can tell you','Small studios with big ideas','Making time for a digital spring clean','A slower route through the mountains','How community radio finds its voice']
@lru_cache
def font_uri():
    return 'data:font/woff2;base64,'+base64.b64encode((Path(__file__).resolve().parents[1]/'assets/material-symbols-rounded.woff2').read_bytes()).decode()

@lru_cache
def artwork(i):
    palette = [('264f72','edaa69','779b91'),('513878','fbc078','bc779b'),('174845','eadb98','67a386'),('753c44','f0b087','d28665')]
    a,b,c=palette[i%4]
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 270"><rect width="480" height="270" fill="#{a}"/><circle cx="{100+i%7*44}" cy="{65+i%4*15}" r="45" fill="#{b}"/><path d="M0 215L116 102 222 212 332 121 480 205V270H0Z" fill="#{c}"/><path d="M0 248Q180 173 480 241V270H0Z" fill="#{a}"/></svg>'
    return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()

def generate_data(sample_index=0,page='new_tab',media_dir=None):
    title,url,_,_=SCENARIOS[page]
    return apply_state(dict(page=page,title=title,url=url,font_uri=font_uri(),sample=sample_index,
        sites=SITES,lists=LISTS,preferences=PREFERENCES,stories=[dict(title=t,image=artwork(i+sample_index),source=SITES[i],minutes=4+i%6) for i,t in enumerate(STORIES)],
        tabs=['Firefox View','Weekend Edition','Open Maps','Design Notebook',title]),PAGE_STATES[page][0])

def apply_state(data,state):
    page=data['page']
    states=PAGE_STATES[page]
    if state not in states: raise ValueError(f'{page}: {state}')
    d=copy.deepcopy(data)
    i=states.index(state)
    d.update(state=state,state_label=state.replace('_',' ').title(),state_index=i if i<3 else 0,
             labels=[s.replace('_',' ').title() for s in states[:3]],popup_visible=state in POPUPS,
             popup_title=state.rsplit('_',1)[0].replace('_',' ').title())
    return d

def reference_theme(mode='light'):
    dark=mode=='dark'
    return dict(mode=mode,semantic=dict(background='#1c1b22' if dark else '#f9f9fb',on_background='#fbfbfe' if dark else '#15141a',
        surface='#2b2a33' if dark else '#ffffff',on_surface='#fbfbfe' if dark else '#15141a',
        surface_variant='#383641' if dark else '#ededf2',on_surface_variant='#ededf6' if dark else '#36343e',
        primary='#00ddff' if dark else '#0060df',on_primary='#092630' if dark else '#ffffff',
        border='#62606c' if dark else '#c5c5d0',icon='#fbfbfe' if dark else '#15141a',error='#ff9aa2' if dark else '#a4000f'))

# Page-specific row schemas for list and manager surfaces.
LISTS = {
 'firefox_view': ('Resume browsing', 'Your activity from open and recently closed tabs', 'Open tab', 'article', SITES),
 'bookmarks': ('Manage bookmarks', 'Organize saved pages and bookmark folders', 'Open bookmark', 'bookmark_border', SITES),
 'history': ('Recent visits', 'Browse pages by date and site', 'Reopen page', 'article', SITES),
 'downloads': ('Downloaded files', 'Files from your recent browsing sessions', 'Open file', 'download', ['rail-map.pdf','trail-atlas.zip','studio-notes.txt','camera-guide.pdf','forecast.csv','design-assets.zip','reading-list.pdf','field-notes.txt']),
 'addons': ('Manage add-ons', 'Customize your browser with extensions and themes', 'Manage', 'settings', ['Quiet Reader','Color Studio','Link Organizer','Focus Timer','Tab Stacks','Page Notes','Night Sky','Ocean Morning']),
 'passwords': ('Saved logins', 'Manage demo credentials saved in this browser', 'Edit login', 'edit', SITES),
 'support': ('Find answers', 'Explore help for Firefox settings, browsing, and troubleshooting', 'Read article', 'article', ['Import bookmarks','Manage your passwords','Change your home page','Restore previous tabs','Configure privacy','Fix slow browsing','Install extensions','Update Firefox','Set up Sync','Clear site data']),
 'site_controls': ('Studio Workspace', 'Review recent activity and site permissions', 'View details', 'article', ['Workspace overview','Shared documents','Recent uploads','Project board','Activity log','Access requests','Site information','Saved preferences']),
}
PREFERENCES = {
 'general': [('Startup','Open previous windows and tabs','Always check if Firefox is your default browser'),('Language and appearance','Use system theme','Check spelling as you type'),('Files and applications','Ask where to save files','Show downloads when a download begins'),('Updates','Check for updates automatically','Show update notifications')],
 'home_settings': [('New windows and tabs','Use Firefox Home for new tabs','Open home page in new windows'),('Firefox Home Content','Web search','Shortcuts'),('Recommendations','Recommended stories','Sponsored stories'),('Recent activity','Visited pages','Recently saved bookmarks')],
 'privacy': [('Enhanced Tracking Protection','Block tracking content','Block known fingerprinting scripts'),('Cookies and site data','Delete site data when Firefox closes','Keep exceptions for trusted sites'),('Passwords','Ask to save passwords','Show alerts for breached sites'),('Permissions','Block pop-up windows','Warn when websites try to install add-ons')],
 'sync': [('Account','Sync automatically','Show account notifications'),('Browsing data','Bookmarks','Open tabs'),('Personal settings','Passwords','Settings'),('Connected devices','Laptop','Mobile browser')],
}
