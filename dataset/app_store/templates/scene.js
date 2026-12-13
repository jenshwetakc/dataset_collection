(function(){
'use strict';
const prefix={{(app_data['page']~'/'~app_data['state'])|tojson}};
const counts=new Map();
document.querySelectorAll('[data-class]').forEach(el=>{
 const scopes=[];for(let n=el;n&&n!==document.body;n=n.parentElement){if(n.dataset.scope)scopes.unshift(n.dataset.scope);}
 const type=el.dataset.class;
 const hint=(el.dataset.semantic&&el.dataset.semantic!==type?el.dataset.semantic:'')||el.getAttribute('aria-label')||el.getAttribute('alt')||el.getAttribute('name')||type;
 const seed=String(hint).trim().toLowerCase().replace(/[^a-z0-9_-]+/g,'_').slice(0,90)||type;
 const stem=[prefix,...scopes,type,seed].join('/'),index=(counts.get(stem)||0)+1;counts.set(stem,index);
 el.dataset.semantic=stem+'/'+String(index).padStart(2,'0');
});
function syncScroll(){
 const root=document.documentElement,max=Math.max(0,root.scrollHeight-innerHeight),ratio=max?scrollY/max:0;
 const thumb=document.querySelector('.scroll-thumb'),size=Math.max(.08,Math.min(.9,innerHeight/root.scrollHeight));
 thumb.style.height=size*100+'%';thumb.style.top=ratio*(1-size)*100+'%';thumb.setAttribute('aria-valuenow',Math.round(ratio*100));
 document.querySelector('.scroll-percent').textContent=Math.round(ratio*100)+'%';
 root.dataset.scrollPercent=Math.round(ratio*100);
 const pointer=document.querySelector('.mouse-pointer');if(!pointer.classList.contains('over-popup'))pointer.style.top=Math.min(innerHeight-105,innerHeight*(.3+ratio*.3))+'px';
}
function syncSheet(){
 const body=document.querySelector('.sheet-body'),thumb=document.querySelector('.sheet-scroll-thumb');if(!body||!thumb)return;
 const max=Math.max(0,body.scrollHeight-body.clientHeight),pct=max?body.scrollTop/max:0,size=Math.max(.1,Math.min(.85,body.clientHeight/body.scrollHeight));
 const track=thumb.parentElement;track.style.display=max>2?'block':'none';thumb.style.height=size*100+'%';thumb.style.top=pct*(1-size)*100+'%';
}
window.appStoreAnnotationDebug=function(){
 const elements=[...document.querySelectorAll('[data-class]')].map(el=>{
  const b=el.getBoundingClientRect(),s=getComputedStyle(el);let ancestor=el,hidden=false;
  while(ancestor){const style=getComputedStyle(ancestor);if(style.display==='none'||style.visibility==='hidden'||Number(style.opacity)<=.01)hidden=true;ancestor=ancestor.parentElement;}
  return {semantic:el.dataset.semantic,class:el.dataset.class,skipped:!!el.closest('[data-annotation-skip="true"]'),hidden,bbox_css:{x:b.x,y:b.y,width:b.width,height:b.height},parent:el.parentElement.closest('[data-class]')?.dataset.semantic||null};
 });const ids=elements.map(el=>el.semantic);
 return {scene:prefix,scrollY,scrollPercent:document.documentElement.dataset.scrollPercent,viewport:{width:innerWidth,height:innerHeight},duplicates:ids.filter((id,i)=>!id||ids.indexOf(id)!==i),elements};
};
window.appStoreSceneReady=true;window.appStoreSyncScroll=syncScroll;
addEventListener('scroll',syncScroll,{passive:true});addEventListener('resize',()=>{syncScroll();syncSheet();});
document.querySelector('.sheet-body')?.addEventListener('scroll',syncSheet,{passive:true});
addEventListener('load',()=>{syncScroll();syncSheet();});syncScroll();syncSheet();
})();
