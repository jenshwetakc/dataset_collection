"""Render templates in memory and check all states/themes/viewports. No previews are written."""
from pathlib import Path
import asyncio,argparse,importlib.util,json,sys
from jinja2 import Environment,FileSystemLoader,StrictUndefined
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('dp_generator',ROOT/'generators/pages_generator.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
VIEWPORTS=[('small_mobile',320,568),('standard_android',360,800),('standard_iphone',390,844),('large_mobile',430,932),('mobile_landscape',844,390),('tablet_portrait',768,1024),('large_tablet_portrait',820,1180),('tablet_landscape',1024,768),('foldable',884,1104),('small_laptop',1280,720),('laptop',1366,768),('large_laptop',1440,900),('desktop_fhd',1920,1080),('desktop_qhd',2560,1440),('desktop_4k',3840,2160),('ultrawide',3440,1440)]
ALLOWED={'section','card','app_bar','navigation_bar','dialog','bottom_sheet','image','video','map','status_bar','icon','system_icon','button','avatar','input_field','search_bar','badge','selection_indicator','tab','switch','slider','progress_bar','checkbox','chip','logo'}

def fallback_system(style='macos',**kwargs):
 return dict(style=style,layout={'height':28,'position':'top','clock_position':'right'},display={'icon_gap':5,'icon_size':15},time_text='09:41',desktop_time_text='09:41',time_period='',left_icons=[],right_icons=[{'annotation_class':'icon','id':'wifi','icon':'wifi','text':''},{'annotation_class':'icon','id':'battery','icon':'battery_full','text':'84%'}],desktop={'menu_items':['File','Edit','View']},ios_device_variant='classic',system_states=[])

def system_generator():
 sys.path.insert(0,str(ROOT.parents[1]))
 try:
  from social_media.common.dynamic_system_generator import generate_system_data
  return generate_system_data
 except ModuleNotFoundError:return fallback_system

def validate_html(html):
 soup=BeautifulSoup(html,'html.parser')
 for e in soup.select('[data-class]'):assert e['data-class'] in ALLOWED,e['data-class']
 for e in soup.select('.material-symbols-rounded'):assert e.get('data-class') in {'icon','system_icon'}
 for b in soup.select('button.btn'):
  c=b.select_one('.button-content');assert c is not None
  if 'icon-only' in b['class']:
   assert b['data-annotate']=='false' and not b.has_attr('data-class') and not c.has_attr('data-class')
   assert c.select_one('[data-class="icon"]')
  elif 'plain' in b['class']:assert b['data-annotate']=='true' and not b.has_attr('data-class') and c['data-class']=='button' and c['data-button-bounds']=='content'
  else:assert b['data-class']=='button' and b['data-button-bounds']=='visible' and not c.has_attr('data-class')
 for b in soup.select('button'):assert b.has_attr('data-class') or b.select_one('[data-class="button"],[data-class="icon"],[data-class="avatar"]')
 for e in soup.select('input,textarea'):assert e.has_attr('data-class')
 for e in soup.select('input[type="checkbox"]'):assert e['data-class']=='checkbox'
 dialog=soup.select_one('[role="dialog"]')
 if dialog:
  assert not dialog.find_parent(attrs={'data-annotation-skip':'true'})
  for e in soup.select('[data-class]'):assert e is dialog or dialog in e.parents or e.get('data-annotation-skip')=='true' or e.find_parent(attrs={'data-annotation-skip':'true'})

CHECK='''() => {
 const errs=[];const rect=e=>e.getBoundingClientRect();const vis=e=>{const r=rect(e);return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 if(document.documentElement.scrollWidth>innerWidth+1)errs.push('horizontal document overflow');
 for(const sel of ['.app-header','.mobile-nav','.page','.hero','.catalog-grid','.settings-layout','.dialog','.player']){const e=document.querySelector(sel);if(!e||!vis(e))continue;const r=rect(e);if(r.left < -1||r.right>innerWidth+1)errs.push(sel+' exceeds viewport');}
 if(!document.fonts.check('18px "Material Symbols Rounded"'))errs.push('font not loaded');
 for(const e of document.querySelectorAll('.material-symbols-rounded')){if(!vis(e))continue;const t=document.createRange();t.selectNodeContents(e);if(t.getBoundingClientRect().width>parseFloat(getComputedStyle(e).fontSize)*1.6)errs.push('unsupported glyph '+e.textContent.trim());}
 for(const e of document.querySelectorAll('.catalog-grid>.catalog-card,.profile-grid>.profile-card')){if(!vis(e))continue;const r=rect(e);if(r.left < -1||r.right>innerWidth+1)errs.push('grid item outside viewport');}
 for(const b of document.querySelectorAll('button.btn')){if(!vis(b))continue;const c=b.querySelector('.button-content'), br=rect(b), cr=rect(c);
 const label=b.querySelector('.button-label');const visibleIcon=c.querySelector('[data-class="icon"]');if(visibleIcon&&vis(visibleIcon)&&(!label||!vis(label))&&(b.hasAttribute('data-class')||c.hasAttribute('data-class')))errs.push('visually icon-only button has duplicate button label');
 if(cr.width>br.width+1)errs.push('content overflows button '+b.getAttribute('data-semantic'));
 if(b.classList.contains('icon-only')&&(b.hasAttribute('data-class')||c.hasAttribute('data-class')))errs.push('duplicate icon wrapper');
 if(c.getAttribute('data-button-bounds')==='content'&&(parseFloat(getComputedStyle(c).paddingLeft)!==0||parseFloat(getComputedStyle(c).paddingRight)!==0))errs.push('content target includes padding');}
 return errs;
}'''
async def main(args):
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True);system=system_generator();templates=0;layouts=0;failures=[]
 browser=None
 if not args.templates_only:
  from playwright.async_api import async_playwright
  pw=await async_playwright().start();opts={'headless':True}
  if args.browser_executable:opts.update(executable_path=args.browser_executable,args=['--no-sandbox','--disable-gpu'])
  browser=await pw.chromium.launch(**opts);page=await browser.new_page()
 try:
  for name,states in g.PAGE_STATES.items():
   for state in states:
    data=g.apply_state(g.generate_data(0,name),state)
    for mode in ['light','dark']:
     for style in ['android','ios','windows','macos','ubuntu']:
      html=env.get_template(name+'.html').render(app_data=data,theme=g.reference_theme(mode),system=system(style=style,icon_density='full'))
      validate_html(html);templates+=1
      if style=='macos' and browser:
       await page.set_content(html);await page.evaluate('document.fonts.ready')
       for vp,w,h in VIEWPORTS:
        await page.set_viewport_size({'width':w,'height':h})
        if name=='downloads':
         category='mobile' if w<=430 else 'mobile_landscape' if vp=='mobile_landscape' else 'tablet' if 'tablet' in vp else 'foldable' if vp=='foldable' else 'desktop'
         adapted=g.adapt_to_viewport(data,{'width':w,'category':category})
         await page.set_content(env.get_template(name+'.html').render(app_data=adapted,theme=g.reference_theme(mode),system=system(style='macos',icon_density='full')));await page.evaluate('document.fonts.ready');validate_html(await page.content())
        errors=await page.evaluate(CHECK);layouts+=1
        if errors:failures.append(dict(page=name,state=state,theme=mode,viewport=vp,errors=errors))
 finally:
  if browser:await browser.close();await pw.stop()
 report={'templates':templates,'layouts':layouts,'failures':failures}
 Path(args.output).write_text(json.dumps(report,indent=2));print(json.dumps({'templates':templates,'layouts':layouts,'failures':len(failures),'examples':failures[:6]},indent=2))
 if failures:raise SystemExit(1)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--templates-only',action='store_true');parser.add_argument('--browser-executable');parser.add_argument('--output',default='disneyplus_validation.json');args=parser.parse_args();asyncio.run(main(args))
