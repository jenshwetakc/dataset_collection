(function(){
'use strict';const prefix={{(app_data['page']~'/'~app_data['state'])|tojson}};const counts=new Map();
document.querySelectorAll('[data-class]').forEach(el=>{
 const parts=[];for(let n=el;n&&n!==document.body;n=n.parentElement){if(n.dataset.scope)parts.unshift(n.dataset.scope);}
 const type=el.dataset.class,hint=(el.dataset.semantic&&el.dataset.semantic!==type?el.dataset.semantic:'')||el.getAttribute('aria-label')||el.getAttribute('alt')||type;
 const seed=String(hint).trim().toLowerCase().replace(/[^a-z0-9_-]+/g,'_').slice(0,90)||type;
 const stem=[prefix,...parts,type,seed].join('/'),index=(counts.get(stem)||0)+1;counts.set(stem,index);el.dataset.semantic=stem+'/'+String(index).padStart(2,'0');
});
function sync(){
 // Measure the actual responsive composer/nav, including its offset to the bottom.
 document.querySelectorAll('.bottom-occlusion-region').forEach(region=>{
   const bar=region.querySelector('.phone-nav,.composer');
   if(!bar)return;
   const box=bar.getBoundingClientRect();
   region.style.left=box.left+'px';
   region.style.width=box.width+'px';
   region.style.right='auto';
   region.style.height=Math.max(0,innerHeight-box.top)+'px';
 });

 const max=Math.max(0,document.documentElement.scrollHeight-innerHeight),pct=max?scrollY/max:0,size=Math.min(.9,Math.max(.06,innerHeight/document.documentElement.scrollHeight));
 const thumb=document.querySelector('.scroll-thumb');thumb.style.height=size*100+'%';thumb.style.top=pct*(1-size)*100+'%';document.querySelector('.scroll-label').textContent=Math.round(pct*100)+'%';document.documentElement.dataset.scrollPercent=Math.round(pct*100);
 const body=document.querySelector('.sheet-body'),handle=document.querySelector('.sheet-scroll-thumb');if(body&&handle){const extent=body.scrollHeight-body.clientHeight,ratio=extent>0?body.scrollTop/extent:0,h=Math.min(.85,Math.max(.1,body.clientHeight/body.scrollHeight));handle.parentElement.style.display=extent>2?'block':'none';handle.style.height=h*100+'%';handle.style.top=ratio*(1-h)*100+'%';}
}
window.androidCommunicationsDebug=function(){
 const elements=[...document.querySelectorAll('[data-class]')].map(el=>{const r=el.getBoundingClientRect();let hidden=false;for(let n=el;n;n=n.parentElement){const s=getComputedStyle(n);if(s.display==='none'||s.visibility==='hidden'||Number(s.opacity)<=.01)hidden=true;}return {semantic:el.dataset.semantic,class:el.dataset.class,skipped:!!el.closest('[data-annotation-skip="true"]'),hidden,bbox_css:{x:r.x,y:r.y,width:r.width,height:r.height},parent:el.parentElement.closest('[data-class]')?.dataset.semantic||null};});
 const ids=elements.map(e=>e.semantic);return {scene:prefix,scrollY,scrollPercent:document.documentElement.dataset.scrollPercent,viewport:{width:innerWidth,height:innerHeight},duplicates:ids.filter((id,i)=>!id||ids.indexOf(id)!==i),elements};
};window.androidCommunicationsReady=true;window.androidCommunicationsSyncScroll=sync;
addEventListener('scroll',sync,{passive:true});addEventListener('resize',sync);addEventListener('load',sync);document.fonts.ready.then(sync);if(window.ResizeObserver){const observer=new ResizeObserver(sync);document.querySelectorAll('.phone-nav,.composer').forEach(el=>observer.observe(el));}document.querySelector('.sheet-body')?.addEventListener('scroll',sync,{passive:true});sync();
})();
