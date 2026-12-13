"""Project-local DOM visibility regression; does not replace the shared extractor."""
import asyncio, json, os
from validate import ROOT, Environment, FileSystemLoader, StrictUndefined, select_autoescape, render, system
from playwright.async_api import async_playwright

async def main():
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
    results=[]
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
        page=await browser.new_page()
        for state,p in [('cookie_banner','home'),('unread','messages')]:
            for mode in ['light','dark']:
                for position in ['top','bottom']:
                    for w,h in [(320,568),(390,844),(844,390),(768,1024),(1366,768),(1920,1080),(3840,2160)]:
                        html=render(env,p,state,mode)
                        if position=='bottom':
                            # Render again with the bottom-bar fixture, not a CSS-only simulation.
                            from airbnb_simulator.generators.pages_generator import generate_data,apply_state,reference_theme
                            fixture=system();fixture['layout'].update(position='bottom',height=48)
                            html=env.get_template(p+'.html').render(app_data=apply_state(generate_data(0,p),state),theme=reference_theme(mode),system=fixture)
                        await page.set_viewport_size(dict(width=w,height=h))
                        await page.set_content(html);await page.evaluate('document.fonts.ready')
                        await page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                        for scroll in [0,100]:
                            await page.evaluate('(s)=>window.scrollTo(0,s ? document.documentElement.scrollHeight : 0)',scroll)
                            errors=await page.evaluate("""() => {
                                const errors=[], surface=document.querySelector('.popup,.toast');
                                const bar=document.querySelector('.system-chrome');
                                const r=surface.getBoundingClientRect(), b=bar.getBoundingClientRect();
                                if(r.top<0||r.bottom>innerHeight+1)errors.push('surface outside viewport');
                                if(bar.classList.contains('bottom')&&r.bottom>b.top)errors.push('system bar overlap');
                                if(surface.closest('[data-annotation-skip="true"]'))errors.push('surface skipped');
                                if(bar.dataset.annotationSkip!=='false')errors.push('system bar skipped');
                                if(document.querySelector('.app-header').closest('[data-annotation-skip="true"]'))errors.push('appbar skipped');
                                if(document.querySelector('.page-background').dataset.annotationSkip==='true')errors.push('visible background skipped');
                                for(const el of surface.querySelectorAll('[data-class]')){
                                    const q=el.getBoundingClientRect();
                                    if(!q.width||!q.height)continue;
                                    if(q.top<0||q.bottom>innerHeight+1)errors.push('clipped '+el.dataset.semantic);
                                    const top=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);
                                    if(top!==el&&!el.contains(top))errors.push('covered '+el.dataset.semantic);
                                }
                                return errors;
                            }""")
                            results.append(dict(state=state,mode=mode,position=position,viewport=[w,h],scroll=scroll,errors=errors))
        await browser.close()
    report=dict(cases=len(results),failures=[x for x in results if x['errors']],scope='DOM geometry, hit testing and annotation-skip ancestry; shared extractor not bundled')
    (ROOT/'FLOATING_SURFACES_VALIDATION.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
    assert not report['failures']
if __name__=='__main__':asyncio.run(main())
