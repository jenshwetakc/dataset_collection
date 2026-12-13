"""Measure an anchor for the existing renderer's percentage-based capture API."""
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined,select_autoescape
ROOT=Path(__file__).resolve().parents[1]
async def review_capture_percent(browser,data,theme,system,viewport):
    """Keep the review feed visible when the shared renderer sets document scroll."""
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=select_autoescape(default=True))
    probe=await browser.new_page(viewport={'width':viewport['width'],'height':viewport['height']},device_scale_factor=viewport.get('dpr',1))
    try:
        await probe.set_content(env.get_template('reviews.html').render(app_data=data,theme=theme,system=system))
        await probe.evaluate('document.fonts.ready')
        await probe.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        return await probe.evaluate("""() => {
            const anchor=document.querySelector('#review_section').getBoundingClientRect().top+scrollY;
            const max=document.documentElement.scrollHeight-innerHeight;
            return max>0?Math.max(0,Math.min(100,(anchor-110)/max*100)):0;
        }""")
    finally:
        await probe.close()
