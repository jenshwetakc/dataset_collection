import asyncio,json,argparse
from pathlib import Path
from playwright.async_api import async_playwright
VIEWPORTS=[('small_mobile',320,568),('standard_android',360,800),('standard_iphone',390,844),('large_mobile',430,932),('mobile_landscape',844,390),('tablet_portrait',768,1024),('large_tablet_portrait',820,1180),('tablet_landscape',1024,768),('foldable',884,1104),('small_laptop',1280,720),('laptop',1366,768),('large_laptop',1440,900),('desktop_fhd',1920,1080),('desktop_qhd',2560,1440),('desktop_4k',3840,2160),('ultrawide',3440,1440)]
CHECK='''() => {
 const rect=e=>e.getBoundingClientRect();const vis=e=>{const r=rect(e);return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const errs=[];const root=document.querySelector('.workbench');const r=rect(root);
 if(document.documentElement.scrollWidth>innerWidth+1)errs.push('document horizontal overflow');
 if(r.right>innerWidth+1||r.bottom>innerHeight+1)errs.push('workbench exceeds viewport');
 for(const area of ['.titlebar','.statusbar','.main-grid','.editor-area','.sidebar','.activity','.panel-header']){const e=document.querySelector(area);if(!e||!vis(e))continue;const q=rect(e);if(q.left < -1||q.right>innerWidth+1)errs.push(area+' outside viewport');}
 for(const b of document.querySelectorAll('button.btn')){if(!vis(b))continue;const c=b.querySelector('.button-content'), br=rect(b), cr=rect(c);
 if(br.right<0||br.left>innerWidth||br.bottom<0||br.top>innerHeight)continue;
 if(cr.width>br.width+1)errs.push('button content overflow '+b.getAttribute('data-semantic'));
 if(b.classList.contains('plain')&&!b.classList.contains('icon-only')){if(c.getAttribute('data-class')!=='button'||cr.width>br.width+1)errs.push('content bbox incorrect');}
 if(b.classList.contains('icon-only')&&(b.hasAttribute('data-class')||c.hasAttribute('data-class')))errs.push('duplicate icon wrapper label');}
 for(const e of document.querySelectorAll('.material-symbols-rounded')){if(!vis(e))continue;const text=document.createRange();text.selectNodeContents(e);if(text.getBoundingClientRect().width>parseFloat(getComputedStyle(e).fontSize)*1.6)errs.push('unsupported icon '+e.textContent.trim());}
 return {errors:errs,fontLoaded:document.fonts.check('18px "Material Symbols Rounded"'),width:innerWidth,height:innerHeight};
}'''
async def main():
 failures=[];count=0
 async with async_playwright() as pw:
  options={'headless':True}
  if args.executable:options['executable_path']=args.executable
  browser=await pw.chromium.launch(**options)
  page=await browser.new_page()
  for f in sorted((Path(__file__).resolve().parents[1]/'previews').glob('*.html')):
   if f.name=='index.html':continue
   await page.goto(f.resolve().as_uri());await page.evaluate('document.fonts.ready');
   for name,w,h in VIEWPORTS:
    await page.set_viewport_size({'width':w,'height':h})
    result=await page.evaluate(CHECK);count+=1
    if result['errors']:failures.append({'file':f.name,'viewport':name,**result})
  await browser.close()
 Path(args.output).write_text(json.dumps({'checks':count,'failures':failures},indent=2));print('Checks',count,'Failures',len(failures));print(json.dumps(failures[:12],indent=2))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--executable',help='Optional custom Chromium path');parser.add_argument('--output',default='vscode_layout_results.json');args=parser.parse_args();asyncio.run(main())
