"""Exercise scheduling with mocked shared services; no preview/browser launched."""
import sys,types,asyncio,importlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent))
import ios_communications
from ios_communications import config
from ios_communications.generators import data
sys.modules['social_media']=types.ModuleType('social_media');sys.modules['social_media'].__path__=[]
sys.modules['social_media.ios_communications']=ios_communications
sys.modules['social_media.ios_communications.config']=config
sys.modules['social_media.ios_communications.generators']=importlib.import_module('ios_communications.generators')
sys.modules['social_media.ios_communications.generators.data']=data
common=types.ModuleType('social_media.common');common.__path__=[];sys.modules['social_media.common']=common
calls=[];active=0;peak=0
async def render_page(**kw):
 global active,peak
 active+=1;peak=max(peak,active);await asyncio.sleep(0)
 assert kw['context_key']=='app_data'
 assert kw['template_name']==f"pages/{kw['page_data']['page']}.html"
 assert kw['page_data']['state'] in data.PAGES[kw['page_data']['page']][2]
 calls.append((kw['sample_index'],kw['page_type'],kw['viewport']['name']));active-=1
for name,attrs in [('all_common',{'render_page':render_page}),('viewport',{'get_all_viewports':lambda:[{'name':'phone'},{'name':'tablet'}],'get_viewports_by_names':lambda n:[{'name':x} for x in n]}),('palette_generator',{'generate_accessible_theme':lambda **k:{'mode':k['mode']}}),('dynamic_system_generator',{'generate_system_data':lambda **k:{'time_text':'9:41','right_icons':[]}})]:
 m=types.ModuleType('social_media.common.'+name);m.__dict__.update(attrs);sys.modules[m.__name__]=m
class Browser:
 async def close(self):pass
class Chromium:
 async def launch(self,**kw):return Browser()
class Playwright:
 async def __aenter__(self):return types.SimpleNamespace(chromium=Chromium())
 async def __aexit__(self,*args):pass
m=types.ModuleType('playwright.async_api');m.async_playwright=Playwright;sys.modules['playwright']=types.ModuleType('playwright');sys.modules['playwright.async_api']=m
runner=importlib.import_module('ios_communications.renderers.runner')
asyncio.run(runner.run(samples=1,viewport_names=['phone','tablet']))
assert len(calls)==156*2 and len(set(calls))==156*2
assert 1<=peak<=config.MAX_CONCURRENT_WORKERS
p=R/'VALIDATION.json';result=json.loads(p.read_text());result.update(runner_mock_jobs=len(calls),runner_all_states='passed',runner_concurrency_peak=peak);p.write_text(json.dumps(result,indent=2))
print('Mocked runner: 312 unique jobs, all states, concurrency bound passed')
