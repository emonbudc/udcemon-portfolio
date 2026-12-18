(function(){
"use strict";
var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
var saveData=navigator.connection&&navigator.connection.saveData;
// header shadow + burger + year
var header=document.querySelector('header');
addEventListener('scroll',function(){header.classList.toggle('scrolled',scrollY>8)},{passive:true});
var burger=document.querySelector('.burger'),links=document.querySelector('nav.links');
if(burger)burger.addEventListener('click',function(){var o=links.classList.toggle('open');burger.setAttribute('aria-expanded',o)});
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
  var running=true,t0=performance.now();
  function resize(){var w=canvas.clientWidth,h=canvas.clientHeight;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
  resize();addEventListener('resize',resize);
  new IntersectionObserver(function(e){running=e[0].isIntersecting}).observe(canvas);
  document.addEventListener('visibilitychange',function(){running=!document.hidden});
  (function loop(now){requestAnimationFrame(loop);if(!running)return;
    var t=(now-t0)/1000,p=geo.attributes.position.array;k=0;
    for(var i=0;i<cols;i++)for(var j=0;j<rows;j++){p[k+1]=Math.sin(i*.32+t*1.4)*.28+Math.cos(j*.4+t)*.18;k+=3;}
    geo.attributes.position.needsUpdate=true;cam.lookAt(0,0,0);renderer.render(scene,cam);})(t0);
}
// contact form: validate -> spinner -> mailto + copy fallback
var form=document.getElementById('contact-form');
if(form)form.addEventListener('submit',function(e){e.preventDefault();
  var name=form.name,email=form.email,msg=form.message,ok=true;
  [[name,name.value.trim().length>1],[email,/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)],[msg,msg.value.trim().length>3]]
  .forEach(function(pair){var el=pair[0],valid=pair[1];el.setAttribute('aria-invalid',!valid);
    el.parentElement.querySelector('.err').textContent=valid?'':'সঠিকভাবে পূরণ করুন';if(!valid)ok=false;});
  if(!ok)return;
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
