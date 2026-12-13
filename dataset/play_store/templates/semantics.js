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

function placePointer(){
 const pointer=document.getElementById('synthetic_pointer');
 if(!pointer)return;
 pointer.style.display='none';
 const popup=document.querySelector('[data-popup-root="true"]');
 const parent=popup||document.body;
 if(pointer.parentElement!==parent)parent.appendChild(pointer);
 const scope=popup||document.querySelector('main');
 if(!scope)return;
 for(const button of scope.querySelectorAll('button')){
  const r=button.getBoundingClientRect(),css=getComputedStyle(button);
  if(button.disabled||!r.width||!r.height||css.visibility!=='visible'||Number(css.opacity)===0)continue;
  let x=Math.max(2,Math.min(innerWidth-22,r.left+r.width*.45));
  let y=Math.max(2,Math.min(innerHeight-29,r.top+r.height*.30));
  if(popup){
   const b=popup.getBoundingClientRect();
   const loX=Math.max(2,b.left+popup.clientLeft+3),loY=Math.max(2,b.top+popup.clientTop+3);
   const hiX=Math.min(innerWidth-22,b.left+popup.clientLeft+popup.clientWidth-23),hiY=Math.min(innerHeight-29,b.top+popup.clientTop+popup.clientHeight-30);
   if(hiX<loX||hiY<loY)continue;
   x=Math.max(loX,Math.min(hiX,x));y=Math.max(loY,Math.min(hiY,y));
  }
  const hit=document.elementFromPoint(x,y);
  if(!hit||!(hit===button||button.contains(hit)))continue;
  if(popup){const b=popup.getBoundingClientRect();pointer.style.position='absolute';pointer.style.left=(x-b.left-popup.clientLeft+popup.scrollLeft)+'px';pointer.style.top=(y-b.top-popup.clientTop+popup.scrollTop)+'px';}
  else{pointer.style.position='fixed';pointer.style.left=x+'px';pointer.style.top=y+'px';}
  pointer.style.display='block';return;
 }
}
window.playStorePlacePointer=placePointer;
document.addEventListener('scroll',placePointer,{capture:true,passive:true});
document.fonts.ready.then(placePointer);

function syncScroll(){
 const max=Math.max(0,document.documentElement.scrollHeight-innerHeight),pct=max?scrollY/max:0;
 const rail=document.querySelector('.scroll-rail'),thumb=document.querySelector('.scroll-thumb');
 const ratio=Math.min(.85,Math.max(.08,innerHeight/document.documentElement.scrollHeight));
 thumb.style.height=(ratio*100)+'%';thumb.style.minHeight='20px';thumb.style.top=(pct*(1-ratio)*100)+'%';
 document.querySelector('.scroll-label').textContent=Math.round(pct*100)+'%';
 document.documentElement.dataset.scrollPercent=String(Math.round(pct*100));
 placePointer();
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
