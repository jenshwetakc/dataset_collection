(function(){
const prefix={{ (app_data['page']~'/'~app_data['state'])|tojson }};
const counts=new Map();
document.querySelectorAll('[data-class]').forEach(el=>{
 const scopes=[];let n=el;
 while(n&&n!==document.body){if(n.dataset.scope)scopes.unshift(n.dataset.scope);n=n.parentElement;}
 const type=el.dataset.class;
 const hint=(el.dataset.semantic!==type?el.dataset.semantic:'')||el.getAttribute('aria-label')||el.getAttribute('alt')||el.getAttribute('name')||type;
 const clean=String(hint).trim().toLowerCase().replace(/[^a-z0-9_-]+/g,'_').slice(0,90)||type;
 const stem=[prefix,...scopes,type,clean].join('/');const count=(counts.get(stem)||0)+1;counts.set(stem,count);
 el.dataset.semantic=stem+'/'+String(count).padStart(2,'0');
});
function syncScroll(){
 const max=Math.max(0,document.documentElement.scrollHeight-innerHeight),pct=max?scrollY/max:0;
 const rail=document.querySelector('.scroll-rail'),thumb=document.querySelector('.scroll-thumb');
 const ratio=Math.min(.85,Math.max(.08,innerHeight/document.documentElement.scrollHeight));
 thumb.style.height=(ratio*100)+'%';thumb.style.minHeight='20px';thumb.style.top=(pct*(1-ratio)*100)+'%';
 document.querySelector('.scroll-label').textContent=Math.round(pct*100)+'%';
 document.documentElement.dataset.scrollPercent=String(Math.round(pct*100));
 const pointer=document.querySelector('.mouse-pointer');
 if(!pointer.classList.contains('popup-pointer'))pointer.style.top=Math.min(innerHeight-35,innerHeight*(.30+pct*.28))+'px';
}
window.playStoreAnnotationDebug=function(){
 const elements=[...document.querySelectorAll('[data-class]')].map(el=>{
  const r=el.getBoundingClientRect(),style=getComputedStyle(el);
  const skipped=!!el.closest('[data-annotation-skip="true"]');
  const clipped={x:Math.max(0,r.left),y:Math.max(0,r.top),width:Math.max(0,Math.min(innerWidth,r.right)-Math.max(0,r.left)),height:Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(0,r.top))};
  return {semantic:el.dataset.semantic,class:el.dataset.class,skipped,bbox_css:{x:r.x,y:r.y,width:r.width,height:r.height},viewport_bbox_css:clipped,visible:!skipped&&style.display!=='none'&&style.visibility!=='hidden'&&clipped.width>0&&clipped.height>0,parent:el.parentElement.closest('[data-class]')?.dataset.semantic||null};
 });
 const ids=elements.map(e=>e.semantic);
 return {page:prefix,scroll_y:scrollY,viewport:{width:innerWidth,height:innerHeight},duplicates:ids.filter((id,i)=>!id||ids.indexOf(id)!==i),elements};
};
window.playStoreSyncScroll=syncScroll;window.playStoreSemanticsReady=true;
addEventListener('scroll',syncScroll,{passive:true});addEventListener('resize',syncScroll);addEventListener('load',syncScroll);syncScroll();
})();
