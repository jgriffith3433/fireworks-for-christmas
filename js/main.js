/* The player: load, press play, follow the song */
const $=id=>document.getElementById(id),STILL=window.STILLS;
async function boot(){
  if(!gl){document.body.className='no';$('go').textContent='Sorry';return}
  const step=async(p)=>{if(!STILL){$('go').textContent='Loading '+p+'%';await new Promise(r=>setTimeout(r,0))}};
  await step(5);makePost();makeFire();fireBuffers();await step(15);makeCity();await step(30);knitSweaters();makePeople();makeKit();uploadKit();await step(45);makeShade();makeSigns();makeSets();const c=loadCast();await step(55);await c;await step(80);
  for(const p of PROGS)p.done();await step(92);prepare();SHOTS.sort((a,b)=>a.T-b.T);CUES.length=0;/* nothing but the song */setWorldTimes(worldTime);window.READY=1;if(!STILL)ready()}
window.still=(T,w,h)=>{cv.width=w;cv.height=h;render(T,w,h);gl.finish();return cv.toDataURL('image/jpeg',.93)};

/* ---------- how many pixels this phone or computer can paint in time ---------- */
let SCALE=0,slow=0,quick=0,avg=16,sized='';
function fit(){const w=innerWidth,h=innerHeight,d=Math.min(devicePixelRatio||1,3);if(!SCALE)SCALE=Math.min(d,Math.sqrt(900000/(w*h)));SCALE=cl(SCALE,.45,Math.min(d,Math.sqrt(2400000/(w*h))));const W=Math.round(w*SCALE/2)*2,H=Math.round(h*SCALE/2)*2,k=W+'x'+H;if(k!=sized){sized=k;cv.width=W;cv.height=H}}
function pace(ms){if(ms>250)return;avg+=(ms-avg)*.06;if(avg>24){if(++slow>40){SCALE*=.86;fit();slow=0;avg=18}}else slow=0;if(avg<13.5){if(++quick>240){SCALE*=1.08;fit();quick=0}}else quick=0}

const mmss=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');let hideAt=0,poster=1;
function ready(){const at=+(new URLSearchParams(location.search).get('t')||0);clock=at;audioEl=new Audio();audioEl.preload='auto';audioEl.playsInline=true;fit();
  fetch(SONG+VER).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(b=>{if(!/html/.test(b.type))useSong(b);else throw 0}).catch(()=>shelf('readonly',s=>s.get('mine')).then(b=>{if(!b)throw 0;useSong(b);$('note').textContent='Your song is loaded.'}).catch(()=>{$('pickL').hidden=false;$('note').textContent='Pick your song file once and this device remembers it.'}));
  $('go').disabled=false;$('go').textContent='Play';frame(performance.now())}
function useSong(b){audioEl.src=URL.createObjectURL(b);silent=0;$('pickL').hidden=true;$('note').textContent='Best with sound on.'}
/* the file somebody picks stays on their own device, and is remembered there */
const shelf=(mode,f)=>new Promise((ok,no)=>{const r=indexedDB.open('fireworks',1);r.onupgradeneeded=()=>r.result.createObjectStore('song');r.onerror=no;r.onsuccess=()=>{const q=f(r.result.transaction('song',mode).objectStore('song'));q.onsuccess=()=>ok(q.result);q.onerror=no}});
$('pick').onchange=e=>{const f=e.target.files[0];if(f){useSong(f);$('note').textContent=f.name+' is ready, and stays on this device.';$('pickL').hidden=false;$('pickL').firstChild.textContent='Use another file';f.arrayBuffer().then(b=>shelf('readwrite',s=>s.put(new Blob([b],{type:'audio/mpeg'}),'mine'))).catch(()=>{})}};
async function play(){if(clock>=LENGTH-.2)clock=0;poster=0;$('top').className='off';makeSound();if(AC&&AC.state!='running')AC.resume();if(!silent){try{const s=songAt(clock);if(s>=0){if(Math.abs(audioEl.currentTime-s)>.05)audioEl.currentTime=s;await audioEl.play()}}catch(e){silent=1;console.warn(e)}}playing=1;lastNow=performance.now();cueI=CUES.findIndex(c=>c[0]>=clock);ui();try{await(navigator.wakeLock&&navigator.wakeLock.request('screen'))}catch(e){}}
/* after the song has ended there is a moment of quiet, and then it starts again */
const songAt=T=>T<ENDT?T:T>=AGAIN?T-AGAIN:-1;
function pause(){playing=0;if(!silent)audioEl.pause();ui()}
function seek(T){clock=cl(T,0,LENGTH-.05);const s=songAt(clock);if(!silent&&s>=0)audioEl.currentTime=s;runCues(clock,-1)}
function ui(){$('ico').setAttribute('d',playing?'M6 4h4v16H6zM14 4h4v16h-4z':'M7 4l14 8-14 8z');hideAt=performance.now()+2200}
$('go').onclick=play;$('pp').onclick=()=>playing?pause():play();
$('fs').onclick=()=>{const d=document,e=d.documentElement;if(d.fullscreenElement||d.webkitFullscreenElement)(d.exitFullscreen||d.webkitExitFullscreen).call(d);else(e.requestFullscreen||e.webkitRequestFullscreen||(()=>{})).call(e)};
cv.onclick=()=>{if(poster)return;if(performance.now()<hideAt||!playing){playing?pause():play()}else hideAt=performance.now()+2600};
const sk=$('seek');let drag=0;const to=e=>{const r=sk.getBoundingClientRect();seek((e.clientX-r.left)/r.width*LENGTH);hideAt=performance.now()+2600};sk.onpointerdown=e=>{drag=1;sk.setPointerCapture(e.pointerId);if(!silent)audioEl.muted=true;to(e)};sk.onpointermove=e=>{if(drag)to(e)};sk.onpointerup=sk.onpointercancel=()=>{drag=0;audioEl.muted=false};
onkeydown=e=>{const k=e.key;if(k==' '){e.preventDefault();playing?pause():play()}else if(k=='ArrowRight'||k=='ArrowLeft'){const i=shotAt(clock)+(k=='ArrowRight'?1:-1);poster=0;$('top').className='off';seek(SHOTS[cl(i,0,SHOTS.length-1)].T+.01);hideAt=performance.now()+3000}else if(k=='f')$('fs').onclick()};
addEventListener('resize',()=>fit());document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});cv.addEventListener('webglcontextlost',()=>setTimeout(()=>location.reload(),400));
function frame(now){requestAnimationFrame(frame);const dt=Math.min(.25,(now-lastNow)/1000);if(playing){pace(now-lastNow);clock+=dt;if(!silent&&!drag){const s=songAt(clock);if(s<0||clock>231){if(!audioEl.paused)audioEl.pause()}else{if(audioEl.paused&&(clock>=AGAIN)){audioEl.currentTime=s;audioEl.play().catch(()=>{})}const e=audioEl.currentTime-s;if(clock<ENDT&&!audioEl.ended){if(Math.abs(e)>.14)clock+=e;else clock+=e*.10}}}if(clock>=LENGTH-.02){pause();clock=0;if(!silent)audioEl.currentTime=0;poster=1;$('go').textContent='Again';$('say').textContent='That song has now played one more time.';$('top').className='';$('note').textContent=''}}lastNow=now;
  const T=poster?B(36)+.75+1.9*(.5-.5*Math.cos(now/5200)):clock;render(T,cv.width,cv.height);
  const show=!poster&&(!playing||now<hideAt||drag);$('bar').className=show?'':'off';$('shot').className=!poster&&!playing?'on':'';if(show){$('seek').lastChild.style.width=clock/LENGTH*100+'%';$('time').textContent=mmss(clock);const i=shotAt(clock);$('shot').textContent='Shot '+(i+1)+' · '+SHOTS[i].name+' · '+mmss(clock)}}
boot().catch(e=>{console.error(e.stack||e);if(!STILL){$('go').textContent='Something broke';$('note').textContent=String(e.message||e).slice(0,160)}throw e});
