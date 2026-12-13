"""Verify runner orchestration without the user's common code or a browser."""
from pathlib import Path
import sys,types,asyncio,importlib
ROOT=Path(__file__).resolve().parents[1]
def module(name,**attrs):
 m=types.ModuleType(name);m.__dict__.update(attrs);sys.modules[name]=m;return m
social=module('social_media');social.__path__=[str(ROOT.parent)]
common=module('social_media.common');common.__path__=[]
vps=[dict(name='small_mobile',width=320,height=568,dpr=2),dict(name='standard_iphone',width=390,height=844,dpr=3)]
module('social_media.common.viewport',get_all_viewports=lambda:vps,get_viewports_by_names=lambda names:[v for v in vps if v['name'] in names])
module('social_media.common.palette_generator',generate_accessible_theme=lambda mode:{'mode':mode,'semantic':{}})
module('social_media.common.dynamic_system_generator',generate_system_data=lambda **kw:{'time_text':'9:41'})
calls=[]
async def render_page(*,browser,sample_index,page_type,template_name,context_key,page_data,system,theme,viewport,template_dir,output_root,output_subdir,annotation_profiles,capture_full_page,capture_viewports,scroll_percentages,save_visualizations):
 assert context_key=='app_data' and (template_dir/template_name).is_file()
 assert page_data['state'] in page_type
 if page_data['popup_visible']:assert scroll_percentages==[0]
 calls.append((page_data['page'],page_data['state'],viewport['name']))
module('mock_existing_renderer',render_page=render_page)
class Browser:
 async def close(self):pass
class Chromium:
 async def launch(self,**kw):return Browser()
class Playwright:
 chromium=Chromium()
 async def __aenter__(self):return self
 async def __aexit__(self,*args):pass
module('playwright.async_api',async_playwright=Playwright)
runner=importlib.import_module('social_media.ios_tools.renderers.runner')
runner.config.COMMON_RENDERER_MODULE='mock_existing_renderer'
asyncio.run(runner.run(samples=1,viewport_names=[v['name'] for v in vps]))
assert len(calls)==len(set(calls))==sum(len(v[2]) for v in runner.PAGES.values())*2
print('PASS:',len(calls),'renderer calls; all states visited at both viewports')
