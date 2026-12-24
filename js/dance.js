/* How everybody moves. b is the beat (a number that goes up by one with every kick drum), s is who you are (0..1), so that nobody is a copy */
const beat=T=>(T-.136)*124/60,hit=(b,k=5)=>Math.exp(-(b-Math.floor(b))*k),bob=b=>.5-.5*Math.cos(b*TAU),sw=b=>Math.sin(b*Math.PI),even=b=>((Math.floor(b)%2)+2)%2;
/* snappy: gets there right on the beat, then waits */
const snap=(b,q=.45)=>{const f=b-Math.floor(b);return smoother(cl(f/q))};
const HIP=(o={})=>({on:'hip',v:[.205,.075,.045],pole:[1,.05,-.55],fist:.75,tw:-.9,bend:.75,...o});
const MOVES={
  /* one fist punches the sky on every beat, the other hand stays on the hip */
  pump(b,s=0){const side=Math.floor(b/8)%2,p=1-snap(b,.55)*.0-bob(b)*1.0,u=1-bob(b),a={on:'sh',v:[.16+.1*(1-u),lerp(.12,.97,u),lerp(.40,.16,u)],pole:[.9,-.35,-.25],fist:1};const h=HIP();return{hip:[(side?-1:1)*.045*sw(b),-.045*(1-u)-.01,0],hr:[0,(side?1:-1)*.16,sw(b)*.05],ch:[-.06,(side?-1:1)*.22*u,(side?1:-1)*.10*u],hd:[-.22*u+.08,(side?1:-1)*.15,0],L:side?a:h,R:side?h:a,l:{v:[.05,0,0],yaw:.25},r:{v:[.05,0,0],yaw:.25,tip:.0}}},
  /* both fists, up and down */
  pump2(b){const u=1-bob(b),a={on:'sh',v:[.22,lerp(.08,.96,u),lerp(.42,.12,u)],pole:[1,-.2,-.2],fist:1};return{hip:[0,-.07*(1-u),0],ch:[-.10*u+.05,0,0],hd:[-.32*u+.12,0,0],L:a,R:a,l:{v:[.08,0,0],yaw:.3},r:{v:[.08,0,0],yaw:.3}}},
  /* hands on hips, and the hips have opinions */
  hips(b,s=0){const k=sw(b);return{hip:[.085*k,-.02-.015*Math.abs(k),0],hr:[0,.10*k,-.13*k],ch:[-.05,-.12*k,.19*k],hd:[-.06+.07*bob(b*1),.22*Math.sin(b*TAU/8+s*6),-.10*k],L:HIP(),R:HIP(),l:{v:[.09,0,.02],yaw:.35,tip:k>0?0:.22*-k},r:{v:[.09,0,.02],yaw:.35,tip:k<0?0:.22*k}}},
  /* the pose: held for four beats, chest out, chin up */
  hero(b,s=0){const k=hit(b,4);return{hip:[0,-.012*k,.02],hr:[0,.12,0],ch:[-.13,0,0],hd:[-.20-.03*k,.12,0],L:HIP(),R:HIP(),l:{v:[.13,0,.03],yaw:.4},r:{v:[.13,0,.0],yaw:.4}}},
  /* point at the ceiling, point at the floor */
  point(b){const u=smoother(cl(1.5-Math.abs(((b%2)+2)%2-1)*2+0));const k=even(b)?snap(b,.4):1-snap(b,.4);return{hip:[.06*(k*2-1),-.03,0],hr:[0,-.1,.07*(k*2-1)],ch:[-.05,.25*(k*2-1),-.12*(k*2-1)],hd:[lerp(.18,-.34,k),lerp(-.25,.35,k),0],L:{on:'sh',v:V.lerp([-.55,-.52,.42],[.62,.76,.18],k),pole:[.4,-.6,-.3],fist:1,point:1},R:HIP(),l:{v:[.12,0,.02],yaw:.4,tip:0},r:{v:[.10,0,0],yaw:.35,tip:.2*k}}},
  /* the sprinkler */
  sprinkler(b){const f=((b%4)+4)%4,a=f<3?lerp(-1,1,(Math.floor(f*2)/2+snap(f*2,.5)*.5)/3):lerp(1,-1,smoother(f-3));return{hip:[0,-.05-.02*hit(b*2,3),0],hr:[0,a*.15,0],ch:[.05,a*.55,0],hd:[-.04,a*.35,0],L:{on:'sh',v:[.55+.0*a,.06,.80],pole:[.2,-1,0],fist:.1},R:{on:'head',v:[.10,.10,-.10],pole:[1,.35,-.1],fist:.5},l:{v:[.07,0,0],yaw:.3},r:{v:[.07,0,0],yaw:.3}}},
  /* running on the spot */
  running(b){const k=sw(b*1),u=Math.abs(k);const A=g=>({on:'sh',v:[.10,-.42+.16*g,.38+.42*g],pole:[.4,-.4,-1],fist:1});return{hip:[0,-.05+.05*bob(b*1),.0],hr:[0,.12*k,0],ch:[.12,-.24*k,0],hd:[-.05,0,.05*k],L:A(k),R:A(-k),l:{v:[0,.24*Math.max(0,-k),.22*Math.max(0,-k)-.18*Math.max(0,k)],tip:.5*Math.max(0,k)},r:{v:[0,.24*Math.max(0,k),.22*Math.max(0,k)-.18*Math.max(0,-k)],tip:.5*Math.max(0,-k)}}},
  /* stirring an invisible pot */
  cabbage(b){const a=b*Math.PI;const A=g=>({on:'sh',v:[-.36+.24*Math.cos(a)*g,-.18+.16*Math.sin(a),.56+.06*Math.sin(a)],pole:[1,-.45,-.1],fist:1});return{hip:[.05*Math.cos(a),-.05,0],hr:[0,.1*Math.cos(a),0],ch:[.05,.2*Math.cos(a),.06*Math.sin(a)],hd:[-.04,.12*Math.cos(a),.1*Math.sin(a)],L:A(1),R:A(-1),l:{v:[.09,0,0],yaw:.3},r:{v:[.09,0,0],yaw:.3}}},
  clap(b){const c=Math.exp(-Math.pow(((b+.5)%2+2)%2-1.5,2)*14),g=lerp(.42,-.30,c);const A={on:'sh',v:[g,.05+.10*c,.58],pole:[1,-.5,0],fist:.05};return{hip:[.055*sw(b),-.02-.02*bob(b),0],hr:[0,0,.05*sw(b)],ch:[-.03,.08*sw(b),-.06*sw(b)],hd:[-.12+.1*bob(b),0,.08*sw(b)],L:A,R:A,l:{v:[.05,0,0],yaw:.2,tip:.18*Math.max(0,sw(b))},r:{v:[.05,0,0],yaw:.2,tip:.18*Math.max(0,-sw(b))}}},
  /* arms over the head, side to side, like a field of wheat */
  sway(b){const k=Math.sin(b*Math.PI/2),A=g=>({on:'sh',v:[.18+.42*k*g,.88,.10],pole:[1,.1,-.2],fist:.12});return{hip:[.07*k,-.012,0],hr:[0,0,-.05*k],ch:[-.06,0,-.13*k],hd:[-.24,0,-.08*k],L:A(1),R:A(-1),l:{v:[.05,0,0],yaw:.2},r:{v:[.05,0,0],yaw:.2}}},
  robot(b){const q=Math.floor(b),p=i=>[[0,1,.5],[1,0,-.5],[1,1,0],[0,0,.3]][((q+i)%4+4)%4],k=snap(b,.28),A=i=>{const a=p(-1)[i],c=p(0)[i],m=lerp(a,c,k);return{on:'sh',v:[.34,lerp(-.52,.18,m),lerp(.42,.44,m)],pole:[.6,lerp(1,-1,m),-.3],fist:.1}};return{hip:[0,-.02,0],hr:[0,0,0],ch:[.02,lerp(p(-1)[2],p(0)[2],k),0],hd:[0,lerp(-p(-1)[2],-p(0)[2],k)*.8,0],L:A(0),R:A(1),l:{v:[.03,0,0]},r:{v:[.03,0,0]}}},
  twist(b){const k=sw(b);const A=g=>({on:'sh',v:[.22,-.42,.42+.22*k*g],pole:[.8,-.3,-.8],fist:.9});return{hip:[0,-.13-.03*Math.cos(b*TAU),0],hr:[0,.6*k,0],ch:[.08,-1.0*k,0],hd:[-.08,.45*k,0],L:A(1),R:A(-1),l:{v:[.05,0,.02],yaw:.1+.55*k,tip:.25},r:{v:[.05,0,-.02],yaw:.1-.55*k,tip:.25}}},
  airguitar(b){const k=hit(b*2,3);return{hip:[0,-.09,0],hr:[0,-.35,0],ch:[-.18+.10*bob(b),-.1,.10],hd:[.10+.35*bob(b),.1,0],L:{on:'sh',v:[.62,.02,.52],pole:[.3,-1,-.2],fist:.7},R:{on:'hip',v:[.10,.16-.12*k,.24],pole:[1,.0,-.6],fist:.6},l:{v:[.20,0,.10],yaw:.5},r:{v:[.16,0,-.08],yaw:.4}}},
  /* small, embarrassed, but it is a start */
  tap(b,s=0){return{hip:[.012,0,0],ch:[.10,0,0],hd:[.16+.09*bob(b),.05,0],L:{on:'hip',v:[.17,.02,.10],pole:[.8,-.2,-1],fist:.5},R:{on:'hip',v:[.17,.02,.10],pole:[.8,-.2,-1],fist:.5},l:{},r:{v:[.02,0,.05],tip:-.32*bob(b)}}},
  stand(b,s=0){const k=Math.sin(b*.26+s*9);return{hip:[.014*k,-.006,0],hr:[0,.05*Math.sin(s*30),-.015*k],ch:[.02+.012*Math.sin(b*.4+s*5),0,.02*k],hd:[.02,.16*Math.sin(b*.11+s*17),0],L:{...REST,v:[.14,-.95,.10]},R:{...REST,v:[.14,-.95,.10]},l:{yaw:.12},r:{yaw:.12}}},
  look(b,s=0){const p=MOVES.stand(b,s);p.hd=[-.46,.10*Math.sin(b*.07+s*13),0];p.ch=[-.10,0,0];return p},
  phone(b,s=0){const p=MOVES.stand(b,s);p.hd=[.42,0,0];p.ch=[.10,0,0];p.L={on:'sh',v:[-.18,-.38,.52],pole:[.8,-.8,-.2],fist:.55,tw:.9};p.R={on:'sh',v:[-.20,-.40,.50],pole:[.8,-.8,-.2],fist:.45,tw:.9};return p},
  /* arms wrapped around herself, knees together */
  shiver(b,s=0){const q=Math.sin(b*41)*.012;return{hip:[q,-.03,0],hr:[0,0,0],ch:[.22,q*3,0],hd:[.14,q*4,q*2],L:{on:'sh',v:[-.62+q,-.26,.30],pole:[.6,-1,-.1],fist:.5},R:{on:'sh',v:[-.60-q,-.36,.36],pole:[.6,-1,-.1],fist:.5},l:{v:[-.03,0,0],yaw:-.15},r:{v:[-.03,0,0],yaw:-.15}}},
  /* walking as loudly as a small person can. One step on every beat */
  stomp(b){const k=sw(b),u=Math.max(0,k),d=Math.max(0,-k);const A=g=>({on:'sh',v:[.20,-.86,.30*g],pole:[.7,0,-1],fist:1});return{hip:[0,-.03+.03*Math.abs(k),0],hr:[0,.10*k,0],ch:[.06,-.2*k,0],hd:[.10,0,0],L:A(-k),R:A(k),l:{v:[0,.20*u,.26*k],tip:-.2*u},r:{v:[0,.20*d,-.26*k],tip:-.2*d}}},
  /* one step on every beat, .62 m each */
  walk(b,s=0,o={}){const a=b*Math.PI,k=Math.cos(a),q=Math.sin(a),A=g=>({on:'sh',v:[.14,-.90,.10+.30*g],pole:[.5,-.1,-1],fist:.35});return{hip:[0,-.02-.018*Math.cos(a*2),0],hr:[0,.10*k,0],ch:[.05,-.14*k,0],hd:[.03,.10*k,0],L:o.L||A(-k),R:o.R||A(k),l:{v:[-.02,.13*Math.max(0,-q),.30*k],tip:.35*Math.max(0,-k)*(q<0?1:.3)},r:{v:[-.02,.13*Math.max(0,q),-.30*k],tip:.35*Math.max(0,k)*(q>0?1:.3)}}},
  /* arms crossed: absolutely not */
  crossed(b,s=0){const p=MOVES.stand(b,s);p.hr=[0,0,.04];p.hip=[.03,-.01,0];p.ch=[.02,0,-.03];p.L={on:'sh',v:[-.52,-.38,.36],pole:[.9,-.9,.1],fist:.5};p.R={on:'sh',v:[-.50,-.46,.42],pole:[.9,-.9,.1],fist:.5};return p},
  /* down in a chair */
  sit(b,s=0,o={}){const h=o.seat??.47,y=.07*0;return{hip:[0,h-.90,-.06],hr:[-.10,0,0],ch:[o.lean??.02,0,.02*Math.sin(b*.3+s*8)],hd:[o.nod??-.06+.05*bob(b)*(o.dance||0),o.turn||0,0],L:o.L||{on:'hip',v:[.17,.10,.34],pole:[1,-.1,-.4],fist:.3},R:o.R||{on:'hip',v:[.17,.10,.34],pole:[1,-.1,-.4],fist:.3},l:{at:[.13,.075,.42],yaw:.15,tip:-(o.dance||0)*.3*bob(b)},r:{at:[.13,.075,.46],yaw:.2,tip:-(o.dance||0)*.3*bob(b+.5)}}},
};
const mixPose=(a,b,k)=>{if(k<=0)return a;if(k>=1)return b;const m=(x,y,d)=>V.lerp(x||d,y||d,k),z=[0,0,0],h=(p,q)=>{p=p||REST;q=q||REST;if((p.on||'sh')!=(q.on||'sh'))return k<.5?p:q;return{on:q.on,v:V.lerp(p.v,q.v,k),pole:V.lerp(p.pole||REST.pole,q.pole||REST.pole,k),fist:lerp(p.fist??.25,q.fist??.25,k),tw:lerp(p.tw||0,q.tw||0,k),bend:lerp(p.bend||0,q.bend||0,k),point:q.point}},f=(p={},q={})=>p.at||q.at?(k<.5?p:q):{v:m(p.v,q.v,z),yaw:lerp(p.yaw||0,q.yaw||0,k),tip:lerp(p.tip||0,q.tip||0,k)};
  return{hip:m(a.hip,b.hip,z),hr:m(a.hr,b.hr,z),ch:m(a.ch,b.ch,z),hd:m(a.hd,b.hd,z),L:h(a.L,b.L),R:h(a.R,b.R),l:f(a.l,b.l),r:f(a.r,b.r)}};
