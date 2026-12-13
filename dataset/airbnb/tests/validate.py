"""Validate rendered states without writing previews."""
import argparse, asyncio, json, sys
from pathlib import Path
from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
from airbnb_simulator.generators.pages_generator import PAGE_STATES, POPUPS, apply_state, generate_data, reference_theme

def system():
    return dict(style='macos',layout=dict(height=25,position='top',clock_position='right'),display=dict(icon_gap=5,icon_size=15),time_text='09:41',time_period='',left_icons=[],right_icons=[],desktop={'menu_items':['File','Edit','View']},system_states=[])

def render(env,p,s,theme):
    return env.get_template(p+'.html').render(app_data=apply_state(generate_data(0,p),s),theme=reference_theme(theme),system=system())

CHECK = """() => {
 const errors=[], box=e=>e.getBoundingClientRect();
 if(document.documentElement.scrollWidth>innerWidth+1)errors.push('document overflows viewport');
 const p=document.querySelector('.popup');
 if(p){const r=box(p),h=box(p.querySelector('.popup-header')),b=box(p.querySelector('.popup-body'));if(r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1||b.height<40||h.height<25)errors.push('popup clipping');}
 for(const i of document.querySelectorAll('svg.ui-icon')) {
   const r=box(i); if(!r.width||!r.height)continue;
   const v=i.viewBox.baseVal;
   if(Math.abs(r.width/r.height-v.width/v.height)>.035)errors.push('icon aspect mismatch '+i.dataset.semantic);
 }
 for(const b of document.querySelectorAll('button.btn')) {
   const r=box(b), c=box(b.querySelector('.button-content'));
   if(r.width && c.width>r.width+1)errors.push('button content overflow '+b.dataset.semantic);
 }
 return errors;
}"""
CLASSES=set('section card app_bar navigation_bar bottom_sheet dialog image video map status_bar icon system_icon button avatar input_field search_bar badge timestamp system_text progress_bar selection_indicator tab switch slider checkbox chip logo emoji'.split())

async def main(args):
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
    report=dict(template_cases=0,layout_cases=0,popup_types=len(POPUPS),failures=[])
    async with async_playwright() as pw:
        browser=None if args.templates_only else await pw.chromium.launch(executable_path=args.browser,args=['--no-sandbox','--disable-gpu'])
        page=await browser.new_page() if browser else None
        for p,states in PAGE_STATES.items():
            for s in states:
                for t in ['light','dark']:
                    html=render(env,p,s,t)
                    soup=BeautifulSoup(html,'lxml')
                    assert {e['data-class'] for e in soup.select('[data-class]')}<=CLASSES
                    assert len(soup.select('.chrome-tab'))==4 and len(soup.select('.page .ad'))>=2
                    assert soup.select_one('[data-semantic="footer_airbnb_logo"]')
                    assert bool(soup.select_one('.popup'))==(s in POPUPS)
                    assert all('toast' in e.get('class',[]) or (s=='cookie_banner' and 'popup' in e.get('class',[])) for e in soup.select('[data-occluder="true"]'))
                    floating=s=='cookie_banner' or bool(soup.select_one('.toast'))
                    assert soup.select_one('.page-background').get('data-annotation-skip')!='true'
                    for surface in soup.select('.popup,.toast'):
                        assert surface.get('data-occluder')==('true' if floating else 'false')
                        assert surface.get('data-annotation-skip')=='false'
                        assert not any(a.get('data-annotation-skip')=='true' for a in surface.parents)
                    if floating:
                        for selector in ['.chrome','.app-header','.system-chrome']:
                            element=soup.select_one(selector)
                            assert element.get('data-annotation-skip')!='true'
                            assert not any(a.get('data-annotation-skip')=='true' for a in element.parents)

                    assert soup.select_one('.chrome-tab.active')['data-semantic']=='chrome_tab_3'
                    assert soup.select_one('[data-semantic="mouse_pointer"]')
                    for btn in soup.select('.btn'):
                        c=btn.select_one('.button-content')
                        if 'icon-only' in btn['class']:
                            assert btn['data-annotate']=='false' and not btn.has_attr('data-class') and c.select_one('svg[data-class="icon"]')
                        elif 'plain' in btn['class']:
                            assert not btn.has_attr('data-class') and c['data-class']=='button'
                        else:
                            assert btn['data-class']=='button' and not c.has_attr('data-class')
                    assert all(x.has_attr('data-class') for x in soup.select('input,textarea,img,svg.ui-icon'))
                    report['template_cases']+=1
                    if not page: continue
                    await page.set_content(html)
                    await page.evaluate('document.fonts.ready')
                    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1366,768),(1920,1080),(3840,2160)]:
                        await page.set_viewport_size(dict(width=w,height=h))
                        errs=await page.evaluate(CHECK)
                        report['layout_cases']+=1
                        if errs:report['failures'].append(dict(page=p,state=s,theme=t,viewport=[w,h],errors=errs[:8]))
        if browser: await browser.close()
    (ROOT/'VALIDATION.json').write_text(json.dumps(report,indent=2))
    print({**report,'failures':report['failures'][:4],'failure_count':len(report['failures'])})
    assert not report['failures']
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser',default=None);parser.add_argument('--templates-only',action='store_true');asyncio.run(main(parser.parse_args()))
