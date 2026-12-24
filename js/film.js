/* The timeline. Everything that can be directed is a curve over the song:
   where the camera is, what it looks at, how long the lens is, what is sharp, how fast time runs, how bright the city is. */
const SHOTS=[],WARP=[[0,1]],LANES={};
const LANE0={city:1,snow:1,lightshow:0,phase:0,blackout:0,cloud:.35,expo:1,bloom:.075,sat:1.14,contrast:.30,warm:.04,lift:.10,vig:.55,grain:.026,ca:.0022,box:0,fadeK:0,haze:1};

/* time[song seconds, how fast the world runs]. 1 is real time, .15 is slow motion, 0 stands still, below 0 it runs backwards */
function worldTime(T){let w=0;for(let i=0;i<WARP.length;i++){const[a,r]=WARP[i],b=WARP[i+1];if(T<=a&&i)break;if(!b||T<=b[0]){const d=T-a;if(!b)return w+r*d;return w+r*d+.5*(b[1]-r)*d*d/(b[0]-a)}w+=(r+b[1])*.5*(b[0]-a)}return w}
const speedAt=T=>track(WARP.map(([t,r])=>[t,r,'l']),T);

/* a lane is one thing that changes over the song: lane('city',[0,1],[60,.2],...) */
function lane(name,...keys){LANES[name]=keys}
const laneAt=(n,T)=>{const o=VIEW.S?.set;if(o&&n in o)return val(o[n],VIEW.s,VIEW.k,T);return LANES[n]?track(LANES[n],T):LANE0[n]};
/* a shot. Times inside it count from its own start. eye, at, fov, roll, focus, blur can be a value, a list of keys, or a function of (seconds, share, world time) */
function shot(T,name,o){SHOTS.push({T,name,...o});return SHOTS[SHOTS.length-1]}
const val=(v,s,k,w,d)=>v===undefined?d:typeof v=='function'?v(s,k,w):Array.isArray(v)&&Array.isArray(v[0])?track(v,s):v;
function shotAt(T){let i=0;while(i<SHOTS.length-1&&T>=SHOTS[i+1].T)i++;return i}

const VIEW={eye:[0,6,60],at:[0,60,-300],fov:42,roll:0,focus:200,blur:0,VP:null,P:null,name:''};
function aim(T,w,asp){const i=shotAt(T),S=SHOTS[i],s=T-S.T,end=SHOTS[i+1]?SHOTS[i+1].T:S.T+(S.len||10),k=cl(s/(end-S.T));const tall=asp<1;
  let eye=val(S.eye,s,k,w),at=val(S.at,s,k,w),fov=val(tall&&S.fovTall!==undefined?S.fovTall:S.fov,s,k,w,42),roll=val(S.roll,s,k,w,0);if(tall&&S.tall){const q=S.tall(s,k,w,eye,at);eye=q.eye||eye;at=q.at||at}
  /* breathing hands, or the shake of something going up very fast */
  const h=val(S.hand,s,k,w,.25),q=val(S.shake,s,k,w,0),D=V.len(V.sub(at,eye));
  at=V.add(at,[wob(T*.55,1)*h*.012*D+wob(T*17,4)*q*.01*D,wob(T*.47,2)*h*.010*D+wob(T*19,5)*q*.01*D,wob(T*.5,3)*h*.010*D]);eye=V.add(eye,[wob(T*.35,6)*h*.05,wob(T*.41,7)*h*.05,0]);roll+=wob(T*.3,8)*h*.006+wob(T*13,9)*q*.01;
  let tv=Math.tan(fov*Math.PI/360);if(tall&&S.fovTall===undefined)tv*=Math.sqrt(1.78/asp)*(S.keep??.92);else if(!tall&&asp<1.6)tv*=Math.sqrt(1.78/asp);
  let up=[0,1,0];const z=V.norm(V.sub(eye,at));if(Math.abs(z[1])>.995)up=S.up||[0,0,z[1]>0?-1:1];else if(S.up)up=S.up;const x=V.norm(V.cross(up,z)),y=V.cross(z,x);up=V.add(V.mul(y,Math.cos(roll)),V.mul(x,Math.sin(roll)));
  Object.assign(VIEW,{i,S,s,k,eye,at,fov,tv,up,x:V.norm(V.cross(up,z)),z,near:S.near||.12,focus:val(S.focus,s,k,w,1e4),blur:val(S.blur,s,k,w,0)});VIEW.y=V.cross(z,VIEW.x);return VIEW}

/* tell the shaders where we are */
function setFrame(T,w,W,H,mirror){const v=VIEW,asp=W/H,F=FRAME;let eye=v.eye,at=v.at;const P=M.proj(2*Math.atan(v.tv),asp,mirror?.5:v.near,5200),VM=M.look(eye,at,v.up);let VPm=M.mul(P,VM);if(mirror)for(let c=0;c<4;c++)VPm[c*4+1]=.5*VPm[c*4+1]+.5*VPm[c*4+3];v.VP=VPm;/* the mirror sees one picture height further down */v.P=P;v.V=VM;IVPz=V.mul(v.z,-1);
  F.set(VPm,0);F.set(M.inv(VPm),16);F.set([...eye,2*v.tv/H],32);F.set([T,w,asp,H],36);const hz=laneAt('haze',T),c=laneAt('city',T);
  F.set([.0078*hz*(.3+.7*c),.0074*hz*(.3+.7*c),.0128*hz*(.4+.6*c),.00036*hz],40);F.set([7.2*.115,3.9*.125,1.55*.14,c],44);F.set([...WIND,laneAt('snow',T)],48);F.set([v.focus,v.blur*H/1000,mirror?1:0,WATER],52);F.set([...v.x,0],56);F.set([...v.y,0],60);
  F.set([laneAt('phase',T),laneAt('lightshow',T),laneAt('blackout',T),laneAt('cloud',T)],64);
  const L=v.lights;for(let i=0;i<NL;i++){const l=L[i];if(l){F.set([...l.p,l.r],68+i*4);F.set([...l.c,0],68+NL*4+i*4)}else{F.set([0,-5000,0,1],68+i*4);F.set([0,0,0,0],68+NL*4+i*4)}}
  F.set(v.sh,68+NL*8);sendFrame()}

/* the light of the whole sky as nine numbers for each colour, for faces and coats */
function skySH(p,lights){const o=new Float32Array(36),add=(d,c)=>{const[x,y,z]=d,b=[.282095,.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)];for(let i=0;i<9;i++)for(let j=0;j<3;j++)o[i*4+j]+=b[i]*c[j]};
  for(const l of lights){const d=V.sub(l.p,p),q=V.dot(d,d)+l.r*l.r;add(V.norm(d),V.mul(l.c,1/q))}return o}
