
(function(){
var cache={};
function fileFor(path){var p=path.replace(/^\//,'').replace(/\/$/,'');
  if(!p)return 'index.html';
  if(p==='bn')return 'bn/index.html';
  if(/\.html$/.test(p))return p;
  return p+'.html';}
function cleanFor(file){if(file==='index.html')return '/';if(file==='bn/index.html')return '/bn/';return '/'+file.replace(/\.html$/,'');}
function currentFile(){return fileFor(location.pathname);}
function apply(doc,file,anchor){
  document.title=doc.title;
  var d=doc.querySelector('meta[name="description"]'),m=document.querySelector('meta[name="description"]');
  if(d&&m)m.setAttribute('content',d.getAttribute('content'));
  var c=doc.querySelector('link[rel="canonical"]'),cm=document.querySelector('link[rel="canonical"]');
  if(c&&cm)cm.setAttribute('href',c.getAttribute('href'));
  document.documentElement.lang=doc.documentElement.lang||'en';document.body.className=doc.body.className;
  document.body.innerHTML=doc.body.innerHTML;
  if(file==='index.html'){window.__introReplay=true;window.__introStarted=false;
    document.documentElement.classList.add('intro-on');}
  if(window.__initSite)window.__initSite();
  if(anchor){var el=document.getElementById(anchor);
    if(el){el.scrollIntoView();return;}}
  window.scrollTo({top:0,left:0,behavior:'instant'});
}
function render(file,anchor){
  if(cache[file]){apply(cache[file],file,anchor);return;}
  document.body.setAttribute('aria-busy','true');
  fetch('/'+file,{headers:{'X-Requested-With':'spa'}}).then(function(r){
    if(!r.ok)throw new Error(r.status);return r.text();
  }).then(function(t){
    var doc=new DOMParser().parseFromString(t,'text/html');
    cache[file]=doc;document.body.removeAttribute('aria-busy');
    apply(doc,file,anchor);
  }).catch(function(){location.href=cleanFor(file);});
}
function go(file,anchor,push){
  var url=cleanFor(file)+(anchor?'#'+anchor:'');
  if(push)history.pushState({file:file},'',url);
  render(file,anchor);
}
document.addEventListener('click',function(e){
  if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  var t=e.target;while(t&&t.tagName!=='A')t=t.parentElement;
  if(!t||t.target==='_blank'||t.hasAttribute('download'))return;
  var href=t.getAttribute('href')||'';
  var m=/^(?:\/)?((?:bn\/)?[a-z0-9-]+|bn)(?:\.html)?(?:#(.+))?$/.exec(href);
  if(!m||href.charAt(0)==='#')return;
  if(href.indexOf('://')>-1||href.indexOf('mailto:')===0||href.indexOf('tel:')===0)return;
  e.preventDefault();
  go(m[1]==='index'?'index.html':(m[1]==='bn'?'bn/index.html':m[1]+'.html'),m[2]||null,true);
});
document.addEventListener('mouseover',function(e){
  var t=e.target.closest&&e.target.closest('a[href]');if(!t)return;
  var href=t.getAttribute('href')||'';
  var m=/^(?:\/)?([a-z0-9-]+)(?:\.html)?(?:#.+)?$/.exec(href);
  if(!m||href.indexOf('://')>-1)return;
  var f=m[1]==='index'?'index.html':(m[1]==='bn'?'bn/index.html':m[1]+'.html');
  if(cache[f])return;cache[f]=null;
  fetch('/'+f).then(function(r){return r.text()}).then(function(t){
    cache[f]=new DOMParser().parseFromString(t,'text/html');}).catch(function(){delete cache[f];});
},{passive:true});
window.addEventListener('popstate',function(){render(currentFile(),null);});
try{if('scrollRestoration' in history)history.scrollRestoration='manual'}catch(e){}
function desktop(){return window.innerWidth>720}
window.addEventListener('wheel',function(e){if(desktop()&&e.ctrlKey)e.preventDefault()},{passive:false});
window.addEventListener('keydown',function(e){
  if(desktop()&&(e.ctrlKey||e.metaKey)&&['+','-','=','0'].indexOf(e.key)>-1)e.preventDefault();});
['gesturestart','gesturechange','gestureend'].forEach(function(t){
  document.addEventListener(t,function(e){e.preventDefault()})});
// old hash URLs (#/projects) -> clean URL, no hash left in address bar
if(location.hash.indexOf('#/')===0){
  var slug=location.hash.slice(2);
  var file=slug?slug+'.html':'index.html';
  history.replaceState({file:file},'',cleanFor(file));
  if(file!==currentFile())render(file,null);
  else if(window.__initSite)window.__initSite();
}else if(window.__initSite){window.__initSite();}
// Hero lab: icons static, owner cutout only floats up/down (no tilt/rotation)
(function(){
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  var tx=0,ty=0,cx=0,cy=0,raf=null;
  function frame(){
    raf=null;
    var el=document.querySelector('.hero .lab-person-wrap');
    if(!el)return;
    cx+=(tx-cx)*.08;cy+=(ty-cy)*.08;
    el.style.transform='translate3d(0,'+(cy*8).toFixed(1)+'px,0)';
    if(Math.abs(tx-cx)>.001||Math.abs(ty-cy)>.001)raf=requestAnimationFrame(frame);
  }
  function kick(){if(!raf)raf=requestAnimationFrame(frame);}
  document.addEventListener('mousemove',function(e){
    var hero=document.querySelector('.hero');if(!hero)return;
    var r=hero.getBoundingClientRect();
    if(e.clientY<r.top-80||e.clientY>r.bottom+80)return;
    ty=Math.max(-1,Math.min(1,((e.clientY-r.top)/r.height-.5)*2));
    kick();
  },{passive:true});
  window.addEventListener('deviceorientation',function(e){
    if(e.gamma==null||e.beta==null)return;
    ty=Math.max(-1,Math.min(1,(e.beta-45)/28));
    kick();
  },{passive:true});
})();
})();

(function(){
 if(window.__tiltInit)return;window.__tiltInit=true;
 if(!window.matchMedia||!matchMedia('(hover:hover)').matches||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 var active=null;
 document.addEventListener('pointermove',function(e){
  var card=e.target&&e.target.closest?e.target.closest('.card.proj,.card.serv,.card.exp,.card.tile,.card.case-box'):null;
  if(active&&active!==card){active.style.removeProperty('--rx');active.style.removeProperty('--ry');active.classList.remove('is-tilting');active=null;}
  if(!card)return;
  active=card;
  var r=card.getBoundingClientRect();
  var px=(e.clientX-r.left)/r.width-.5;
  var py=(e.clientY-r.top)/r.height-.5;
  card.style.setProperty('--rx',(-py*5.5).toFixed(2)+'deg');
  card.style.setProperty('--ry',(px*5.5).toFixed(2)+'deg');
  card.classList.add('is-tilting');
 },{passive:true});
 document.addEventListener('pointerleave',function(){
  if(active){active.style.removeProperty('--rx');active.style.removeProperty('--ry');active.classList.remove('is-tilting');active=null;}
 },true);
})();
