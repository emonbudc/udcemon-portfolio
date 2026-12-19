(function(){
"use strict";
var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
var saveData=navigator.connection&&navigator.connection.saveData;
// header shadow + burger + year
var header=document.querySelector('header');
addEventListener('scroll',function(){header.classList.toggle('scrolled',scrollY>8)},{passive:true});
var burger=document.querySelector('.burger'),links=document.querySelector('nav.links');
function closeMenu(){if(links)links.classList.remove('open');if(burger)burger.setAttribute('aria-expanded','false')}
if(burger)burger.addEventListener('click',function(){var o=links.classList.toggle('open');burger.setAttribute('aria-expanded',o)});
if(links)links.addEventListener('click',function(e){if(e.target.closest('a'))closeMenu()});
addEventListener('keydown',function(e){if(e.key==='Escape'&&links&&links.classList.contains('open')){closeMenu();burger.focus()}});
var y=document.getElementById('year');if(y)y.textContent=new Date().getFullYear().toLocaleString('bn-BD',{useGrouping:false});
// tilt card (pointer + touch hold), spring-ish return via CSS transition
var tilt=document.querySelector('.tilt');
if(tilt&&!reduced){
  var wrap=tilt.parentElement;
  function move(e){var r=tilt.getBoundingClientRect();var x=(e.clientX-r.left)/r.width-.5,y2=(e.clientY-r.top)/r.height-.5;
    tilt.style.transform='rotateY('+(x*14)+'deg) rotateX('+(-y2*12)+'deg)';}
  function reset(){tilt.style.transform=''}
  wrap.addEventListener('pointermove',function(e){if(e.pointerType==='touch'&&e.buttons===0)return;move(e)});
  wrap.addEventListener('pointerleave',reset);wrap.addEventListener('pointerup',reset);
}
// GSAP pinned hero + reveals (fallback: show all)
function showAll(){document.documentElement.classList.add('no-anim')}
if(window.gsap&&window.ScrollTrigger&&!reduced){
  gsap.registerPlugin(ScrollTrigger);
  if(document.querySelector('.hero'))gsap.to('.hero-grid',{opacity:.25,y:-30,ease:'none',
    scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
  gsap.utils.toArray('.reveal').forEach(function(el){
    gsap.to(el,{opacity:1,y:0,duration:.7,ease:'power2.out',
      scrollTrigger:{trigger:el,start:'top 88%'}});});
}else showAll();
// Three.js particle wave (lazy, capped, paused off-screen)
var canvas=document.getElementById('wave');
if(canvas&&!reduced&&!saveData&&innerWidth>360){
  var load=function(){var s=document.createElement('script');
    s.src='https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
    s.onload=initWave;document.head.appendChild(s);};
  if('requestIdleCallback'in window)requestIdleCallback(load,{timeout:2500});else setTimeout(load,600);
}
function initWave(){
  if(!window.THREE)return;
  var renderer;try{renderer=new THREE.WebGLRenderer({canvas:canvas,alpha:true,antialias:false})}catch(e){return}
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  var scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(60,1,.1,100);cam.position.set(0,2.2,7);
  var cols=innerWidth<640?60:110,rows=34,n=cols*rows,pos=new Float32Array(n*3),col=new Float32Array(n*3);
  var red=new THREE.Color(0xd92323),sand=new THREE.Color(0xe8c9a0),k=0;
  for(var i=0;i<cols;i++)for(var j=0;j<rows;j++){pos[k]=(i/cols-.5)*16;pos[k+1]=0;pos[k+2]=(j/rows-.5)*7;
    var c=Math.random()<.18?red:sand;col[k]=c.r;col[k+1]=c.g;col[k+2]=c.b;k+=3;}
  var geo=new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.BufferAttribute(pos,3));
  geo.setAttribute('color',new THREE.BufferAttribute(col,3));
  scene.add(new THREE.Points(geo,new THREE.PointsMaterial({size:.045,vertexColors:true,transparent:true,opacity:.8})));
  var inView=true,lastFrame=0,t0=performance.now();
  function resize(){var w=canvas.clientWidth,h=canvas.clientHeight;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
  resize();addEventListener('resize',resize);
  new IntersectionObserver(function(e){inView=e[0].isIntersecting}).observe(canvas);
    (function loop(now){requestAnimationFrame(loop);if(!inView||document.hidden)return;
    if(now-lastFrame<33)return;lastFrame=now;
    var t=(now-t0)/1000,p=geo.attributes.position.array;k=0;
    for(var i=0;i<cols;i++)for(var j=0;j<rows;j++){p[k+1]=Math.sin(i*.32+t*1.4)*.28+Math.cos(j*.4+t)*.18;k+=3;}
    geo.attributes.position.needsUpdate=true;cam.lookAt(0,0,0);renderer.render(scene,cam);})(t0);
}
// contact form: validate -> spinner -> mailto + copy fallback
var form=document.getElementById('contact-form');
if(form)form.addEventListener('submit',function(e){e.preventDefault();
  var name=form.name,email=form.email,msg=form.message,firstInvalid=null;
  [[name,name.value.trim().length>1,'আপনার নাম লিখুন (অন্তত ২ অক্ষর)'],
   [email,/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value),'সঠিক ইমেইল ঠিকানা লিখুন, যেমন name@example.com'],
   [msg,msg.value.trim().length>3,'বার্তা লিখুন (অন্তত ৪ অক্ষর)']]
  .forEach(function(pair){var el=pair[0],valid=pair[1];el.setAttribute('aria-invalid',!valid);
    var err=document.getElementById(el.getAttribute('aria-describedby'));
    if(err)err.textContent=valid?'':pair[2];
    if(!valid&&!firstInvalid)firstInvalid=el;});
  if(firstInvalid){firstInvalid.focus();return;}
  var btn=form.querySelector('button[type=submit]');btn.disabled=true;
  btn.querySelector('.spinner').style.display='inline-block';
  var body='নাম: '+name.value+'\nইমেইল: '+email.value+'\n\n'+msg.value;
  setTimeout(function(){
    location.href='mailto:support@repdoc.xyz?subject='+encodeURIComponent('পোর্টফলিও থেকে বার্তা — '+name.value)+'&body='+encodeURIComponent(body);
    var done=document.getElementById('form-done');done.hidden=false;
    document.getElementById('copy-msg').onclick=function(){
      navigator.clipboard&&navigator.clipboard.writeText(body);
      this.textContent='কপি হয়েছে';};
    btn.disabled=false;btn.querySelector('.spinner').style.display='none';
  },700);
});
})();
// gallery lightbox
(function(){
var items=[].slice.call(document.querySelectorAll('.gal button[data-full]'));
if(!items.length)return;
var lb=document.createElement('div');lb.className='lb';lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','ছবি বড় করে দেখুন');
lb.innerHTML='<img alt=""><div class="cap"></div><div class="bar"><button type="button" data-act="prev" aria-label="আগের ছবি"><span class="material-icons" aria-hidden="true">chevron_left</span></button><span class="count"></span><button type="button" data-act="next" aria-label="পরের ছবি"><span class="material-icons" aria-hidden="true">chevron_right</span></button><button type="button" data-act="close" aria-label="বন্ধ করুন"><span class="material-icons" aria-hidden="true">close</span></button></div>';
document.body.appendChild(lb);
var img=lb.querySelector('img'),cap=lb.querySelector('.cap'),count=lb.querySelector('.count'),cur=0,lastFocus=null;
var bn=function(n){return n.toLocaleString('bn-BD',{useGrouping:false})};
function show(i){cur=(i+items.length)%items.length;var b=items[cur];
  img.src=b.getAttribute('data-full');img.alt=b.getAttribute('data-alt')||'';
  cap.textContent=b.getAttribute('data-cap')||'';
  count.textContent=bn(cur+1)+' / '+bn(items.length);}
function open(i){lastFocus=document.activeElement;show(i);lb.classList.add('open');
  document.body.style.overflow='hidden';lb.querySelector('[data-act=close]').focus();}
function close(){lb.classList.remove('open');document.body.style.overflow='';
  img.removeAttribute('src');if(lastFocus)lastFocus.focus();}
items.forEach(function(b,i){b.addEventListener('click',function(){open(i)})});
lb.addEventListener('click',function(e){
  var act=e.target.closest('button')&&e.target.closest('button').getAttribute('data-act');
  if(act==='close'||e.target===lb)close();
  else if(act==='prev')show(cur-1);
  else if(act==='next')show(cur+1);});
addEventListener('keydown',function(e){if(!lb.classList.contains('open'))return;
  if(e.key==='Escape')close();
  else if(e.key==='ArrowLeft')show(cur-1);
  else if(e.key==='ArrowRight')show(cur+1);});
var tx=null;
lb.addEventListener('touchstart',function(e){tx=e.changedTouches[0].clientX},{passive:true});
lb.addEventListener('touchend',function(e){if(tx===null)return;
  var dx=e.changedTouches[0].clientX-tx;tx=null;
  if(dx>48)show(cur-1);else if(dx<-48)show(cur+1);},{passive:true});
})();
