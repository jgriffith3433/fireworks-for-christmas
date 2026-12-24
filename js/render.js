/* one picture of the film, for any moment of the song */
let MS=4,NOWT=0;
function render(T,W,H){const w=worldTime(T),asp=W/H,v=aim(T,w,asp),S=v.S;
  NOWT=T;const all=gather(w);const near=v.eye;all.sort((a,b)=>b.I/(V.dot(V.sub(b.p,near),V.sub(b.p,near))+9e4)-a.I/(V.dot(V.sub(a.p,near),V.sub(a.p,near))+9e4));const own=val2(S.lamps,v.s,v.k,w)||[];v.lights=[...own.map(l=>({p:l[0],r:l[1],c:l[2].slice(),I:Math.max(...l[2]),own:1})),...(S.stage&&!S.fire?[]:all)].slice(0,NL);
  const gain=laneAt('fire',T)??1;if(gain!=1)for(const l of v.lights)if(!l.own)l.c=V.mul(l.c,gain);v.sh=skySH(S.who||V.mad(v.eye,v.z,-6),all);
  /* the eye behind the camera squints when it gets very bright */
  let sum=0;for(const l of all){const d=V.sub(l.p,v.eye);sum+=l.I/(V.dot(d,d)+6e4)}v.squint=1/(1+sum*.55);
  sizeRT(W,H,MS);const river=!S.noRiver&&!S.stage;gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);
  if(river){setFrame(T,w,W>>1,H>>1,1);RT.refl.on();gl.depthMask(true);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);drawSky();drawBuildings();drawLamps(1.25);drawGlows(w);if(!S.noFire)drawFire(w,1);RT.refl.settle()}
  clearPeople();clearThings();SHOWN.length=SPARKS.length=BEAMS.length=0;if(S.cast)try{S.cast(T,w,v)}catch(e){if(STILL)throw e;if(!S.sick){S.sick=1;console.error(S.name,e.stack||e)}}
  setFrame(T,w,W,H,0);RT.main.on();gl.depthMask(true);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  {if(S.stage)STAGE[S.stage](T,w,v);else{drawSky();drawBuildings();drawGround();if(river)drawWater(RT.refl,W,H)}
    const b=v.blur*H/1000;if(b>2.2&&v.focus<300)blurBehind(Math.min(b,60));
    if(!S.stage||S.fire){drawSmoke(w);if(!S.stage)drawLamps();drawGlows(w);drawFire(w,0);drawFigures(T,w)}gl.depthMask(true);gl.disable(gl.BLEND);drawShade();drawThings();drawBoards();drawPeople();if(laneAt('snow',T)>0)drawSnow(S.flakes||5200,S.snowbox||46);drawSparks()}
  const e=val(S.expo,v.s,v.k,w,1);finish({expo:1.0*laneAt('expo',T)*e*lerp(1,v.squint,S.squint??.8),bloom:laneAt('bloom',T),box:val(S.box,v.s,v.k,w,laneAt('box',T)),grade:[laneAt('sat',T),laneAt('contrast',T),laneAt('warm',T),laneAt('lift',T)],fx:[laneAt('vig',T),laneAt('grain',T),laneAt('ca',T),0],fade:[...(S.fadeC||[0,0,0]),cl(laneAt('fadeK',T)+val(S.fade,v.s,v.k,w,0))]});if(S.over)S.over(T,W,H,v)}
const val2=(v,s,k,w)=>typeof v=='function'?v(s,k,w):v;
