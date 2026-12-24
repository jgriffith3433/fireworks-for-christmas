/* Helpers for directing people: when, who, how they feel, and how a crowd stands */
const BAR=240/124,B=(bar,q=0)=>.136+(bar+q/4)*BAR;
const WHO={dad:'man',mom:'woman',uncle:'uncle',granny:'granny',teen:'teen',girl:'kid',boy:'kid',santa:'uncle',loner:'man',elf:'teen'},SEED={dad:.11,mom:.24,uncle:.37,granny:.52,teen:.63,girl:.71,boy:.83,santa:.05,loner:.44,elf:.92};
/* the moment somebody stops being grey */
const TURN={granny:B(40),uncle:B(41),mom:B(41,1),dad:B(41,2),boy:B(41,3),teen:B(76),girl:B(95),loner:B(97,2),santa:1e9,elf:1e9};
const turnOf=(n,T)=>T<TURN[n]?undefined:Math.min(1.3,(T-TURN[n])/1.5);
const blinkAt=(T,s)=>{const t=(T*.27+s*7.3)%1;return t<.045?Math.sin(t/.045*Math.PI):0};
const face=(T,s,o={})=>({...o,blink:Math.max(o.blink||0,blinkAt(T,s))}),
  joy=(T,s=0,k=1)=>face(T,s,{smile:.8*k,open:(.20+.42*bob(beat(T)+.5))*k,wow:.12}),
  meh=(T,s=0)=>face(T,s,{grump:.55,smile:0,blink:.18}),
  awe=(T,s=0,k=1)=>face(T,s,{wow:.75*k,open:.34*k,smile:.28*k}),
  calm=(T,s=0)=>face(T,s,{smile:.22});
const CUES=[];const cue=(T,n,v=1,o={})=>CUES.push([T,n,v,o]);
/* everybody in the world knows the same steps */
const STEPS=['pump','hips','pump2','point','pump','clap','hips','pump2'];
function groove(T,s=0,list=STEPS){const b=beat(T),p=b/8,i=Math.floor(p),f=p-i,n=list.length,a=MOVES[list[((i%n)+n)%n]](b,s);return f<.94?a:mixPose(a,MOVES[list[(((i+1)%n)+n)%n]](b,s),smoother((f-.94)/.06))}
const act=(n,pose,at,yaw=0,f,o={})=>person(WHO[n],o.look||LOOK[n],pose,{at,yaw,face:f||joy(NOWT,SEED[n]),turn:'turn'in o?o.turn:turnOf(n,NOWT),size:o.size||1,far:o.far||0});
const ex=(i,pose,at,yaw=0,f,o={})=>{const e=o.as||extra(i);return person(e.who,e.look,pose,{at,yaw,face:f||joy(NOWT,hf(i)),turn:o.turn,size:o.size||1,far:o.far??1})};
/* rows of strangers */
function crowd(T,n,o={}){const P=[],U=Math.min(n,o.unique||18),cols=o.cols||10,dx=o.dx||1.05,dz=o.dz||1.15;for(let i=0;i<n;i++){const c=i%cols,r=Math.floor(i/cols),s=hf(i*71+(o.seed||5)),q=hf(i*37+9);const x=(o.x||0)+(c-(cols-1)/2)*dx+(r&1)*dx*.5+(s-.5)*.34,z=(o.z||9)+r*dz*(o.back||1)+(q-.5)*.4,yaw=(o.yaw??Math.PI)+(s-.5)*(o.loose??.3);if(o.skip&&o.skip(x,z))continue;
    if(P.length<U){const k=P.length,id=(o.from||0)+i;P.push(ex(id,o.pose?o.pose(i,s,x,z):groove(T,s),[x,o.y||0,z],yaw,o.face?o.face(i,s):joy(T,s),{turn:o.turn?o.turn(i,x,z):undefined,far:o.far??1,as:o.as&&o.as(i)}))}else{const p=P[Math.floor(q*P.length)];if(p)again(p,[x,o.y||0,z],yaw,.94+.12*s,o.far??1)}}return P}
/* light that is always there: lamp posts and a little from behind */
const LAMP=(x,z,k=1,y=3.7)=>[[x,y,z],.7,[13*k,7.2*k,3.0*k]],PARK=[LAMP(-6.5,2.2),LAMP(6.5,2.2),[[0,5,19],2,[9,7,8]]];
const glowLamp=(p,c,I,r=.3)=>[p,r,V.mul(ink(c),I)];
/* hands */
const HOLD={mug:{on:'sh',v:[-.16,-.30,.52],pole:[.9,-.8,-.4],fist:.6},lap:{on:'hip',v:[.12,.13,.32],pole:[1,-.1,-.4],fist:.35},eat:{on:'sh',v:[-.36,.20,.44],pole:[.9,-.6,.1],fist:.6},plate:{on:'sh',v:[-.12,-.46,.50],pole:[1,-.4,-.4],fist:.15},rail:{on:'sh',v:[.12,-.50,.62],pole:[1,-.2,-.5],fist:.8},head:{on:'head',v:[.09,.11,.02],pole:[1,.2,.1],fist:.1},up:{on:'sh',v:[.14,.95,.18],pole:[1,.1,-.2],fist:.2},give:{on:'sh',v:[-.04,-.16,.80],pole:[.9,-.6,-.2],fist:.25},hush:{on:'sh',v:[-.33,.27,.36],pole:[1,-.7,.2],fist:.7,point:1}};
const mixArm=(a,b,k)=>mixPose({L:a},{L:b},k).L;
/* the folding chairs along the river, and who is in them */
const SEATS={mom:-3.6,granny:-2.4,uncle:-1.2,santa:0,boy:1.2,teen:2.4},CHAIRC={mom:'#4a5560',granny:'#6a5a4a',uncle:'#3f4a3f',santa:'#7a2630',boy:'#3a4a66',teen:'#33363c',dad:'#3d6a86'};
function seat(n,o={}){const x=SEATS[n];chair([x,0,7],Math.PI,1,CHAIRC[n],n=='granny'?'lawnchair':'campchair')}
const phoneHands=()=>{const p=MOVES.phone(0,0);return{L:p.L,R:p.R}};
function holdPhone(p,c='#9fc4ff',g=1){const a=V.lerp(p.bone('hand_l'),p.bone('hand_r'),.5),F=p.rot('head');const h=p.bone('head',[0,.05,.1]);const z=V.norm(V.sub(h,a)),x=V.norm(V.cross([0,1,0],z)),y=V.cross(z,x),q=V.mad(V.mad(a,y,.055),z,.02);thing('phone',place(q,[x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]]),c,c,g*.5);spark(V.mad(q,z,.02),.22,V.mul(ink(c),.05*g),0);return q}
/* thing between two hands */
const between=(p,k=.5)=>V.lerp(p.bone('hand_l',[0,0,0]),p.bone('hand_r',[0,0,0]),k);
/* snow kicked up by a boot */
function puff(p,t,s=1){if(t<0||t>.8)return;for(let i=0;i<16;i++){const a=hf(i*7)*TAU,v=.35+.8*hf(i*3),r=.10+v*t*1.1,y=Math.max(0,(1.1*hf(i*5)+.3)*t-2.4*t*t);spark([p[0]+Math.cos(a)*r*s,p[1]+.03+y*s,p[2]+Math.sin(a)*r*s],.05*s*(1+t*2),V.mul([.5,.56,.7],.35*(1-t/.8)),1)}}
