/* The audience. Every one of them has bones, a face, and something on their mind. */
let CAST=null,BI={},pPeople,actTex;
const ROWS=112,RW=178,ACT=new Float32Array(ROWS*RW*4);let rowN=0;
const R3={I:[1,0,0,0,1,0,0,0,1],mul:(a,b)=>{const o=new Array(9);for(let r=0;r<3;r++)for(let c=0;c<3;c++)o[r*3+c]=a[r*3]*b[c]+a[r*3+1]*b[3+c]+a[r*3+2]*b[6+c];return o},v:(m,a)=>[m[0]*a[0]+m[1]*a[1]+m[2]*a[2],m[3]*a[0]+m[4]*a[1]+m[5]*a[2],m[6]*a[0]+m[7]*a[1]+m[8]*a[2]],
  t:m=>[m[0],m[3],m[6],m[1],m[4],m[7],m[2],m[5],m[8]],
  /* nod (x), turn (y), tilt (z), all in radians */
  eul:(x,y,z)=>{const a=Math.cos(x),b=Math.sin(x),c=Math.cos(y),d=Math.sin(y),e=Math.cos(z),f=Math.sin(z);return[c*e+d*b*f,-c*f+d*b*e,d*a,a*f,a*e,-b,-d*e+c*b*f,d*f+c*b*e,c*a]},
  rot:(u,g)=>{const c=Math.cos(g),s=Math.sin(g),k=1-c,[x,y,z]=u;return[c+x*x*k,x*y*k-z*s,x*z*k+y*s,y*x*k+z*s,c+y*y*k,y*z*k-x*s,z*x*k-y*s,z*y*k+x*s,c+z*z*k]},
  frame:(d,n)=>{const x=V.norm(d),z=V.norm(V.mad(n,x,-V.dot(n,x))),y=V.cross(z,x);return[x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]]}};

/* learn one body: how long the arms are, which way the fingers close */
function measure(w){const j=n=>w.j[BI[n]];w.k=w.h/1.75;w.side={};for(const[s,g]of[['l',1],['r',-1]]){const sh=j('upperarm_'+s),el=j('lowerarm_'+s),wr=j('hand_'+s),hp=j('thigh_'+s),kn=j('calf_'+s),an=j('foot_'+s),o=w.side[s]={g,l1:V.len(V.sub(el,sh)),l2:V.len(V.sub(wr,el)),m1:V.len(V.sub(kn,hp)),m2:V.len(V.sub(an,kn))};
    const d=V.norm(V.sub(wr,sh)),q=V.norm(V.mad(V.sub(el,sh),d,-V.dot(V.sub(el,sh),d))),n=V.cross(q,d);o.fu=R3.t(R3.frame(V.sub(el,sh),n));o.fl=R3.t(R3.frame(V.sub(wr,el),n));o.arm=V.norm(V.sub(wr,el));
    const e=V.norm(V.sub(an,hp)),m=V.cross([0,0,1],e);o.ft=R3.t(R3.frame(V.sub(kn,hp),m));o.fc=R3.t(R3.frame(V.sub(an,kn),m));
    const ix=j('index_01_'+s),pk=j('pinky_01_'+s),f=V.norm(V.sub(w.tip[BI['middle_03_'+s]],j('middle_01_'+s))),K=V.norm(V.sub(ix,pk)),N=V.norm(V.cross(f,K)),palm=V.dot(V.sub(j('thumb_02_'+s),ix),N)>0?N:V.mul(N,-1);o.palm=palm;o.curl=V.dot(V.cross(K,f),palm)>0?K:V.mul(K,-1);o.th=V.norm(V.cross(f,palm));o.reach=o.l1+o.l2}
  return w}
/* put bones where the pose wants them.
   pose: hip [x,y,z] moved, hr hips turned, ch chest, hd head, L and R: hands {on,v,pole,tw,bend,fist}, l and r: feet {v,yaw,tip} */
const REST={on:'sh',v:[.18,-.93,.12],pole:[.5,-.2,-1],fist:.25};
function solve(w,p,o){const J=w.j,n=J.length,P=new Array(n),R=new Array(n),k=w.k,par=CAST.bones,b=x=>BI[x],go=(x,r)=>{const i=b(x),q=par[i][1];P[i]=V.add(P[q],R3.v(R[q],V.sub(J[i],J[q])));R[i]=r;return i};
  P[0]=J[0];R[0]=R3.I;const hr=p.hr||[0,0,0],ch=p.ch||[0,0,0],hd=p.hd||[0,0,0],pel=b('pelvis');R[pel]=R3.eul(...hr);P[pel]=V.add(J[pel],V.mul(p.hip||[0,0,0],k));
  const ce=f=>R3.mul(R[pel],R3.eul(ch[0]*f,ch[1]*f,ch[2]*f));go('spine_01',ce(.25));go('spine_02',ce(.62));const sp=go('spine_03',ce(1));
  go('neck_01',R3.mul(R[sp],R3.eul(hd[0]*.4,hd[1]*.4,hd[2]*.4)));const he=go('head',R3.mul(R[sp],R3.eul(...hd)));
  for(const s of['l','r']){const S=w.side[s],g=S.g,a=(s=='l'?p.L:p.R)||REST,v=a.v,cl_=b('clavicle_'+s),J1=b('upperarm_'+s);
    const up=cl(a.shrug??(a.on=='sh'||!a.on?(v[1]-.1)*.42:.05),-.15,.42);go('clavicle_'+s,R3.mul(R[sp],R3.rot([0,0,1],g*up)));
    P[J1]=V.add(P[cl_],R3.v(R[cl_],V.sub(J[J1],J[cl_])));const sh=P[J1],m=[v[0]*g,v[1],v[2]];
    let T;if(a.on=='hip')T=V.add(P[pel],R3.v(R[pel],V.mul(m,k)));else if(a.on=='head')T=V.add(P[he],R3.v(R[he],V.mul(m,k)));else if(a.on=='body')T=V.mul(m,k);else if(a.on=='world')T=V.mul(v,k);else T=V.add(sh,R3.v(R[sp],V.mul(m,S.reach)));
    let d=V.sub(T,sh),D=V.len(d);d=V.norm(d);D=cl(D,Math.abs(S.l1-S.l2)+.02,S.reach*.995);const q0=a.pole||REST.pole,q1=R3.v(R[sp],[q0[0]*g,q0[1],q0[2]]),q=V.norm(V.mad(q1,d,-V.dot(q1,d))),c=cl((S.l1*S.l1+D*D-S.l2*S.l2)/(2*S.l1*D),-1,1),E=V.add(sh,V.add(V.mul(d,c*S.l1),V.mul(q,Math.sqrt(1-c*c)*S.l1))),W=V.add(sh,V.mul(d,D)),N=V.cross(q,d);
    R[J1]=R3.mul(R3.frame(V.sub(E,sh),N),S.fu);const l=go('lowerarm_'+s,R3.mul(R3.frame(V.sub(W,E),N),S.fl));let H=R[l];if(a.tw)H=R3.mul(H,R3.rot(S.arm,a.tw*g));if(a.bend)H=R3.mul(H,R3.rot(S.curl,a.bend));const h=go('hand_'+s,H);
    const f=a.fist??.25;for(const[nm,k1]of[['index',a.point?.05:1],['middle',1],['ring',1.03],['pinky',1.06]]){let r=H;for(let i=1;i<4;i++){r=R3.mul(r,R3.rot(S.curl,f*k1*[1.25,1.65,1.1][i-1]));go(nm+'_0'+i+'_'+s,r)}}
    let r=H;for(let i=1;i<4;i++){r=R3.mul(r,R3.mul(R3.rot(S.curl,f*[.35,.55,.7][i-1]),R3.rot(S.th,f*[.5,.15,0][i-1]*-g)));go('thumb_0'+i+'_'+s,r)}
    /* legs */
    const F=(s=='l'?p.l:p.r)||{},hp=b('thigh_'+s);P[hp]=V.add(P[pel],R3.v(R[pel],V.sub(J[hp],J[pel])));const an=J[b('foot_'+s)],fv=F.v||[0,0,0],A=F.at?V.mul([F.at[0]*g,F.at[1],F.at[2]],k):V.add(an,V.mul([(fv[0]-.085)*g,fv[1],fv[2]],k));let e=V.sub(A,P[hp]),L=V.len(e);e=V.norm(e);L=Math.min(L,(S.m1+S.m2)*.999);
    const y=(F.yaw||0)*g,kp=F.pole?[F.pole[0]*g,F.pole[1],F.pole[2]]:[Math.sin(y+hr[1]*.5)+.12*g,0,Math.cos(y)],q2=V.norm(V.mad(kp,e,-V.dot(kp,e))),c2=cl((S.m1*S.m1+L*L-S.m2*S.m2)/(2*S.m1*L),-1,1),Kn=V.add(P[hp],V.add(V.mul(e,c2*S.m1),V.mul(q2,Math.sqrt(1-c2*c2)*S.m1))),An=V.add(P[hp],V.mul(e,L)),N2=V.cross(q2,e);
    R[hp]=R3.mul(R3.frame(V.sub(Kn,P[hp]),N2),S.ft);go('calf_'+s,R3.mul(R3.frame(V.sub(An,Kn),N2),S.fc));const tp=F.tip||0;go('foot_'+s,R3.eul(tp,y,0));go('ball_'+s,R3.eul(tp*.15,y,0))}
  for(let i=0;i<n;i++){const r=R[i],t=V.sub(P[i],R3.v(r,J[i])),q=o+i*12;ACT[q]=r[0];ACT[q+1]=r[1];ACT[q+2]=r[2];ACT[q+3]=t[0];ACT[q+4]=r[3];ACT[q+5]=r[4];ACT[q+6]=r[5];ACT[q+7]=t[1];ACT[q+8]=r[6];ACT[q+9]=r[7];ACT[q+10]=r[8];ACT[q+11]=t[2]}
  return{P,R}}

/* what somebody looks like. top/bottom.. [colour, second colour], wear: 0 plain knit 1 ugly sweater 2 puffer 3 plaid 4 santa 5 hoodie 6 pyjamas 7 tracksuit 8 hi-vis */
const HIDE=(...r)=>r.reduce((m,x)=>m&~(1<<x),0x7fff),SEEN=(...r)=>r.reduce((m,x)=>m|(1<<x),1<<0|1<<1|1<<2|1<<3|1<<4|1<<5|1<<6|1<<7|1<<8|1<<9);
function dress(o,L,f,turn,line,w){const put=(i,a)=>{for(let j=0;j<4;j++)ACT[o+640+i*4+j]=a[j]??0},c=(x,d,a=0)=>[...(x?ink(x):ink(d)),a],B=L.party||L;
  const hat=Object.keys({...L.on}).some(x=>['beanie','santahat','elfhat','cowboy','cap'].includes(x)),mask=SEEN(...(L.cap===0?[]:[10]),...(L.long!==undefined?[11]:[]),...(L.tache?[13]:[]),...(L.skirt?[14]:[]));
  put(0,[mask,L.wear||0,B.wear||0,turn??-1]);put(1,[f.blink||0,f.smile||0,f.open||0,f.wow||0]);put(2,[f.grump||0,f.gx||0,f.gy||0,f.glow||0]);put(3,[L.puff||0,B.puff||0,hat?.03:L.cap??.3,L.long??0]);put(4,[hat?1:0,L.curl||0,L.skirt||0,line]);
  put(5,c(L.skin,'#e8b48f',f.red??.55));put(6,c(L.top,'#7a2b2b'));put(7,c(L.top2,'#e8e0d0'));put(8,c(L.legs,'#2d3b55'));put(9,c(L.boots,'#2a211c'));put(10,L.gloves?c(L.gloves,'#333333',1):c(L.skin,'#e8b48f',0));put(11,c(L.hair,'#3a2718'));put(12,c(B.top,'#d02040'));put(13,c(B.top2,'#ffe9a0'));put(14,c(B.legs,'#2d3b55'));put(15,c(L.eyes,'#4a3320'));put(16,[w.mouth[1],L.stubble||0,w.mouth[2],w.eyeL[0]])}

const CROWD={};                                                        // body type + detail -> people to draw this time
const QUEUE=[];
/* one person in this picture. Returns where their hands and head are, for whatever they hold or wear */
function person(who,look,pose,{at=[0,0,0],yaw=0,size=1,face={},turn,far=0}={}){if(rowN>=ROWS)return null;const w=CAST.who[who],row=rowN++,o=row*RW*4,B=solve(w,pose,o);dress(o,look,face,turn,w.skull[1]+w.skull[4]*.30,w);const c=Math.cos(yaw),s=Math.sin(yaw),G=[c,0,s,0,1,0,-s,0,c];
  (CROWD[who+(far?'lo':'hi')]??=[]).push(at[0],at[1],at[2],yaw,row,size,0,0);
  const out={row,who,w,at,yaw,size,look,bone(n,local=[0,0,0]){const i=BI[n];const q=V.add(B.P[i],R3.v(B.R[i],local));return V.add(at,V.mul(R3.v(G,q),size))},rot:n=>R3.mul(G,B.R[BI[n]]),anchor(n,rest){return out.bone(n,V.sub(rest,w.j[BI[n]]))}};
  shadow([at[0]+B.P[1][0]*c+B.P[1][2]*s,0,at[2]+B.P[1][2]*c-B.P[1][0]*s],.27*w.k*size,w.h*size,at[1]+.012);
  if(look.on)for(const[n,f]of Object.entries(look.on)){const x=typeof f=='object'?f:{};wear(out,n,x,turn)}
  if(turn!==undefined&&look.party?.on)for(const[n,f]of Object.entries(look.party.on))wear(out,n,typeof f=='object'?f:{},turn,1);
  return out}
/* the same person again and again, somewhere else: cheap, for a crowd */
function again(p,at,yaw=0,size=1,far=1){(CROWD[p.who+(far?'lo':'hi')]??=[]).push(at[0],at[1],at[2],yaw,p.row,size,0,0);shadow(at,.27*p.w.k*size,p.w.h*size,at[1]+.012);if(!p.worn)return;const a=yaw-p.yaw,c=Math.cos(a),s=Math.sin(a),k=size/p.size,R=[c*k,0,s*k,0,k,0,-s*k,0,c*k];
  for(const[n,m,o]of p.worn){const x=R3.mul(R,[m[0],m[1],m[2],m[4],m[5],m[6],m[8],m[9],m[10]]),q=V.add(at,R3.v(R,V.sub([m[3],m[7],m[11]],p.at)));thing(n,[x[0],x[1],x[2],q[0],x[3],x[4],x[5],q[1],x[6],x[7],x[8],q[2]],o.c||'#b3202c',o.c2||'#f3efe6',o.glow||0)}}

async function loadCast(){const[a,b]=await Promise.all([fetch('data/cast.json'+VER).then(r=>r.json()),fetch('data/cast.bin'+VER).then(r=>r.arrayBuffer())]);CAST=a;CAST.bones.forEach((x,i)=>BI[x[0]]=i);
  for(const n in CAST.who){const w=measure(CAST.who[n]);for(const d of['hi','lo']){const m=w[d],vao=gl.createVertexArray();gl.bindVertexArray(vao);const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(b,m.v,m.nv*48),gl.STATIC_DRAW);
      const at=(l,s,t,nr,o)=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,t,nr,48,o)};at(0,4,gl.SHORT,false,0);at(1,4,gl.BYTE,true,8);at(2,4,gl.BYTE,true,12);at(3,4,gl.UNSIGNED_BYTE,true,16);gl.enableVertexAttribArray(4);gl.vertexAttribIPointer(4,4,gl.UNSIGNED_BYTE,48,20);at(5,4,gl.UNSIGNED_BYTE,true,24);for(let i=0;i<5;i++)at(6+i,3,gl.BYTE,true,28+i*4);
      const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(b,m.i,m.ni),gl.STATIC_DRAW);m.ins=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,m.ins);gl.bufferData(gl.ARRAY_BUFFER,512*32,gl.DYNAMIC_DRAW);for(const l of[11,12]){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,32,(l-11)*16);gl.vertexAttribDivisor(l,1)}gl.bindVertexArray(null);m.vao=vao}}
  actTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,actTex);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,RW,ROWS);for(const q of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,q,gl.NEAREST)}

const SKINFX=LIGHT+`
/* knitted, quilted, woven, furry: every cloth has its own way with the light */
uniform sampler2D knits;
vec3 bumped(vec3 n,vec3 p,float h){vec3 a=dFdx(p),b=dFdy(p),r=cross(b,n),s=cross(n,a);float d=dot(a,r);vec3 g=(r*dFdx(h)+s*dFdy(h))*sign(d);return normalize(abs(d)*n-g);}
`;
function makePeople(){
  pPeople=program('people',`layout(location=0) in vec4 p;layout(location=1) in vec4 n;layout(location=2) in vec4 bn;layout(location=3) in vec4 ab;layout(location=4) in uvec4 bi;layout(location=5) in vec4 bw;
   layout(location=6) in vec3 m0;layout(location=7) in vec3 m1;layout(location=8) in vec3 m2;layout(location=9) in vec3 m3;layout(location=10) in vec3 m4;layout(location=11) in vec4 place;layout(location=12) in vec4 who;uniform sampler2D act;
   out vec3 wp;out vec3 nr;out vec3 rp;out vec4 be;out vec2 qa;flat out ivec2 id;
   vec4 A(int i){return texelFetch(act,ivec2(160+i,int(who.x)),0);}
   void main(){int R=int(p.w),row=int(who.x);vec4 k0=A(0);id=ivec2(R,row);rp=p.xyz/14000.;qa=ab.xy;gl_Position=vec4(2.,2.,2.,1.);wp=nr=vec3(0);be=vec4(0);if(((int(k0.x)>>R)&1)==0)return;
    vec4 f=A(1),g=A(2),h=A(3),e=A(4);vec3 q=rp+(m0*f.x+m1*f.y+m2*f.z+m3*f.w+m4*g.x)*.05,N=n.xyz;
    if(R==1){float pu=mix(h.x,h.y,step(rp.y,mix(-.1,2.1,k0.w)));float pt=mix(k0.y,k0.z,step(rp.y,mix(-.1,2.1,k0.w)));q+=N*pu*(pt==2.?.35+.65*abs(sin(rp.y*36.+ab.y*rp.x*20.)):1.)*min(1.,ab.x*2.+.3);}
    if(R==10){float c=e.y;float nz=vn(rp.xz*28.+rp.y*19.)*.6+vn(rp.zy*52.+4.)*.4;float bowl=step(1.5,h.z),t=h.z-bowl*2.;float g=mix(ab.x,min(1.,ab.x*4.),bowl);q+=N*t*.055*pow(g,.8)*(1.-c*.5+c*nz*1.6)*mix(1.,mix(.55,1.2,max(bowl,step(.8,c))),ab.y);q.y+=ab.y*(1.-ab.x)*.017*(1.-bowl);}
    if(R==11){float c=e.y;q+=N*(.004+c*.03*vn(rp.xy*30.+rp.z*22.));}
    mat3x4 B=mat3x4(0.);for(int i=0;i<4;i++){float w=bw[i];if(w<=0.)continue;int c=int(bi[i])*3;B[0]+=texelFetch(act,ivec2(c,row),0)*w;B[1]+=texelFetch(act,ivec2(c+1,row),0)*w;B[2]+=texelFetch(act,ivec2(c+2,row),0)*w;}
    vec4 s=vec4(q,1.);vec3 o=vec3(dot(B[0],s),dot(B[1],s),dot(B[2],s));vec3 m=vec3(dot(B[0].xyz,N),dot(B[1].xyz,N),dot(B[2].xyz,N)),bd=vec3(dot(B[0].xyz,bn.xyz),dot(B[1].xyz,bn.xyz),dot(B[2].xyz,bn.xyz));
    float c=cos(place.w),t=sin(place.w);mat3 G=mat3(c,0.,-t,0.,1.,0.,t,0.,c);wp=G*o*who.y+place.xyz;nr=G*m;be=vec4(G*bd,bn.w);if(lens.z>.5){wp.y=2.*lens.w-wp.y;nr.y=-nr.y;be.y=-be.y;}gl_Position=VP*vec4(wp,1.);}`,
  SKINFX+`in vec3 wp;in vec3 nr;in vec3 rp;in vec4 be;in vec2 qa;flat in ivec2 id;uniform sampler2D act;out vec4 o;
   vec4 A(int i){return texelFetch(act,ivec2(160+i,id.y),0);}
   void main(){int R=id.x;if(R==11&&(rp.y<A(3).w||(qa.y>.30&&rp.y<A(4).w)||(A(4).x>.5&&rp.y>A(4).w-.012)))discard;if(R==14&&rp.y<A(4).z)discard;vec3 d=wp-cam.xyz;float D=length(d);d/=D;vec3 n=normalize(nr);if(dot(n,d)>0.)n=-n;vec4 k0=A(0),g=A(2);float sweep=mix(-.1,2.1,k0.w),nz=vn(rp.xy*18.+rp.z*13.),edge=rp.y+(nz-.5)*.22-sweep;bool party=k0.w>=0.&&edge<0.;
    vec3 alb=vec3(.5),E=vec3(0);float rough=.75,spec=.02,fuzz=0.,wrap=.18;vec3 sss=vec3(0);float px=fwidth(rp.x)+fwidth(rp.y)+fwidth(rp.z),fine=1.-smoothstep(.0008,.004,px),mid=1.-smoothstep(.004,.02,px);
    if(R==0||(R==4&&A(10).w<.5)){vec4 s=A(5);alb=s.rgb;float mot=vn(rp.xy*90.+rp.z*70.);alb*=.93+.12*mot;if(R==0){alb=mix(alb,alb*vec3(1.04,.62,.58),qa.x*s.w*.8);alb=mix(alb,alb*vec3(.90,.46,.45),qa.y*.8);vec4 z=A(16);if(z.y>0.){float b=smoothstep(z.x+z.w*.75,z.x+z.w*.35,rp.y)*smoothstep(z.z-z.w*4.2,z.z-z.w*3.2,rp.z)*smoothstep(z.x-z.w*3.,z.x-z.w*1.9,rp.y)*(1.-qa.y);alb*=mix(vec3(1.),vec3(.42,.44,.48)+.25*vn(rp.xy*1500.),b*z.y);}}rough=.46;spec=.032;wrap=.40;sss=alb*vec3(.55,.16,.09);float h=(vn(rp.xy*900.)+vn(rp.zy*900.))*.00016;if(fine>.05)n=mix(n,bumped(n,wp,h),fine*.8);}
    else if(R==1){float pt=party?k0.z:k0.y;vec3 c1=party?A(12).rgb:A(6).rgb,c2=party?A(13).rgb:A(7).rgb;float ang=atan(rp.x,rp.z+.02)/TAU,arm=step(.5,qa.y),v=mix(rp.y,abs(rp.x)*1.45,arm),u=mix(ang*96.,(rp.y+rp.z)*80.,arm);alb=c1;fuzz=.5;
      if(pt<.5||(pt>.5&&pt<1.5)){vec2 st=vec2(u,v*84.);if(pt>.5){vec4 t=texture(knits,vec2((floor(st.x)+.5)/64.,(floor(st.y)+.5)/64.));vec4 tl=textureLod(knits,st/64.,3.);t=mix(tl,t,mid);alb=mix(c1,c2,t.r);alb=mix(alb,vec3(.02,.22,.08),t.g);alb=mix(alb,vec3(.75,.55,.12),t.b);}
        vec2 f=fract(st*vec2(1.,1.))-.5;float vv=abs(f.x)*.9-f.y;float kn=.5+.5*sin(vv*TAU);alb*=mix(1.,.72+.42*kn,fine*.9);if(fine>.02)n=mix(n,bumped(n,wp,kn*.0016),fine*.7);if(qa.x<.45||v>1.0*arm+9.*(1.-arm))alb*=.85+.15*sin(u*3.);fuzz=1.;}
      else if(pt<2.5){float q=abs(sin(rp.y*36.+qa.y*rp.x*20.));alb*=.62+.45*sqrt(q);rough=.35;spec=.05;fuzz=.05;float w=vn(rp.xy*vec2(60.,22.)+rp.z*30.);n=mix(n,bumped(n,wp,w*.004),mid*.8);if(abs(ang)<.008&&arm<.5)alb*=.3;}
      else if(pt<3.5){vec2 q=vec2(u*.24,v*20.);float a=smoothstep(.45,.55,abs(fract(q.x)-.5)*2.),b=smoothstep(.45,.55,abs(fract(q.y)-.5)*2.);alb=mix(mix(c1,c2,.5*(a+b)),c2*.25,a*b*.8);if(abs(ang)<.02)alb*=.7;}
      else if(pt<4.5){alb=c1;fuzz=1.2;if((abs(ang)<.035&&arm<.5)||qa.x<.8){alb=vec3(.86,.84,.80);n=bumped(n,wp,vn(rp.xy*240.+rp.z*200.)*.004*mid);fuzz=2.;}float bl=abs(rp.y-1.02);if(arm<.5&&bl<.035){alb=vec3(.02);rough=.3;spec=.05;if(abs(ang)<.045){alb=vec3(.75,.5,.12);spec=.5;rough=.25;}}}
      else if(pt<5.5){alb=c1;fuzz=.6;if(abs(ang)<.12&&rp.y<1.12&&rp.y>.9&&arm<.5)alb*=.82;if(arm<.5&&abs(abs(ang)-.03)<.004&&rp.y>1.2)alb=vec3(.8);}
      else if(pt<6.5){float q=step(.5,fract(u*.33));alb=mix(c1,c2,q*.8);fuzz=.3;}
      else if(pt<7.5){alb=c1;rough=.3;spec=.06;fuzz=.05;if(arm>.5&&abs(fract((rp.y-rp.z*.4)*9.)-.5)<.16)alb=c2;if(arm<.5&&rp.y>1.28)alb=c2;if(abs(ang)<.006)alb=vec3(.7);n=mix(n,bumped(n,wp,vn(rp.xy*vec2(50.,16.))*.004),mid*.7);}
      else{alb=c1;if(arm<.5&&(abs(rp.y-1.05)<.025||abs(rp.y-1.18)<.025||abs(abs(ang)-.11)<.018)){alb=vec3(.75,.78,.8);spec=.5;rough=.3;}}
      }
    else if(R==2){alb=party?A(14).rgb:A(8).rgb;float w=vn(rp.xy*vec2(260.,30.)),t=sin((rp.x+rp.y)*2600.);alb*=.82+.25*w;alb*=1.+.12*t*fine;n=mix(n,bumped(n,wp,vn(rp.xy*vec2(34.,14.)+rp.z*20.)*.006),mid*.7);fuzz=.2;}
    else if(R==3){alb=A(9).rgb;rough=.42;spec=.04;if(qa.x<.55){alb=vec3(.62,.58,.52);fuzz=1.6;n=mix(n,bumped(n,wp,vn(rp.xy*200.+rp.z*160.)*.004),mid);}if(rp.y<.022)alb*=.25;alb=mix(alb,vec3(.8,.85,.95),smoothstep(.75,1.05,vn(rp.xz*60.)*.5+vn(rp.xz*150.)*.3+.45*smoothstep(.07,.0,rp.y))*.8);}
    else if(R==4){alb=A(10).rgb;fuzz=1.;float kn=.5+.5*sin(rp.x*900.)*sin(rp.y*900.);alb*=mix(1.,.75+.4*kn,fine);}
    else if(R==5){vec2 q=qa*2.-1.-vec2(g.y*(1.),g.z)*.55;float r=length(q);vec3 iris=A(15).rgb*3.2;float an=atan(q.y,q.x);iris*=.55+.75*vn(vec2(an*7.,r*9.))+.5*smoothstep(.12,.4,r);alb=mix(vec3(.70,.66,.64),iris,smoothstep(.50,.44,r));alb*=mix(1.,.25,smoothstep(.36,.47,r)*smoothstep(.56,.47,r));alb=mix(vec3(.003),alb,smoothstep(.17,.22,r));alb*=.55+.45*smoothstep(1.,.3,abs(qa.x*2.-1.));rough=.06;spec=.05;wrap=.3;}
    else if(R==6){alb=vec3(.62,.58,.50);rough=.2;spec=.04;wrap=.5;}
    else if(R==7){alb=vec3(.42,.09,.08);rough=.3;}
    else if(R==9||R==10||R==11||R==12||R==13){alb=A(11).rgb;if(R==9)alb*=.8;vec3 q=rp*vec3(320.,60.,320.);float st=vn(vec2(atan(rp.x,rp.z)*90.,rp.y*22.))*.6+vn(vec2(atan(rp.x,rp.z)*260.,rp.y*60.))*.4;if(A(4).y>.7&&(R==10||R==11)){vec2 g2=vec2(atan(rp.x,rp.z-.02)*11.,rp.y*62.);ivec2 gi=ivec2(floor(g2));float best=9.;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++){ivec2 c2=gi+ivec2(a,b);vec2 f2=vec2(c2)+.5+(vec2(h2(c2),h2(c2+77))-.5)*.7-g2;best=min(best,dot(f2,f2));}st=1.-best*.9;n=mix(n,bumped(n,wp,st*.010),.9);}
      alb*=mix(1.,.45+1.1*st,mid);rough=.4;spec=.045;fuzz=.8;wrap=.35;n=mix(n,bumped(n,wp,st*.004),mid*.8);}
    else if(R==14){alb=party?A(14).rgb:A(8).rgb;fuzz=.8;}
    /* light: every burst, softened by what stands in its way */
    float occ=.25+.75*be.w;vec3 bent=normalize(mix(n,be.xyz,.5)),I=vec3(0),S=vec3(0),F=vec3(0);float nv=max(-dot(n,d),.02),rim=pow(1.-nv,3.);
    for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-wp;float L2=dot(l,l);l/=sqrt(L2);vec3 c=Lc[i].rgb/(L2+Lp[i].w*Lp[i].w);float nl=dot(n,l),sh=mix(1.,smoothstep(-.45,.75,dot(be.xyz,l)),1.-be.w*.75),w=max((nl+wrap)/(1.+wrap),0.);I+=c*w*sh;if(sss.r>0.)F+=c*sss*max(w-max(nl,0.),0.)*1.6*sh;
      vec3 h=normalize(l-d);float a=rough*rough,nh=max(dot(n,h),0.),q=nh*nh*(a*a-1.)+1.;S+=c*min(a*a/(3.1416*q*q),R==5?900.:18.)*(spec+(1.-spec)*pow(1.-max(dot(h,l),0.),5.))*max(nl,0.)*sh*.8;F+=c*fuzz*alb*rim*max(dot(-d,-l)*.5+.6,0.)*.55*sh;}
    vec3 amb=glow.rgb*glow.a*(.030+.05*max(-n.y,0.))+vec3(.011,.015,.028)*(.8+.6*n.y);amb+=glow.rgb*glow.a*.05*rim*fuzz;
    vec3 c=alb*(I+amb*occ)+S+F;
    /* turning: a line of gold dust runs up them, and below it they are somebody else */
    if(k0.w>=0.&&k0.w<1.2){float b=exp(-abs(edge)*22.);c+=vec3(1.,.72,.32)*b*(2.+9.*step(.86,h2(ivec2(rp.xy*420.+now.y*9.))));}
    c+=alb*g.w;o=vec4(haze(c,D,d),1.);}`);
}
function drawPeople(){if(rowN){gl.bindTexture(gl.TEXTURE_2D,actTex);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,RW,rowN,gl.RGBA,gl.FLOAT,ACT)}gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.disable(gl.BLEND);let used=0;
  for(const k in CROWD){const l=CROWD[k];if(!l.length)continue;if(!used){pPeople.use().t('act',0,actTex).t('knits',1,KNITS);used=1}const m=CAST.who[k.slice(0,-2)][k.slice(-2)],n=Math.min(512,l.length/8);gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,m.ins);gl.bufferSubData(gl.ARRAY_BUFFER,0,new Float32Array(l.slice(0,n*8)));gl.drawElementsInstanced(gl.TRIANGLES,m.ni,gl.UNSIGNED_SHORT,0,n)}}
function clearPeople(){rowN=0;for(const k in CROWD)CROWD[k].length=0}

/* the ugliest sweaters: 64 stitches wide. r second colour, g green, b gold */
let KNITS;
function knitSweaters(){const c=document.createElement('canvas');c.width=c.height=64;const q=c.getContext('2d');q.fillStyle='#000';q.fillRect(0,0,64,64);const row=(y,s,c='#f00')=>{q.fillStyle=c;for(let x=0;x<64;x++)if(s[x%s.length]=='#')q.fillRect(x,63-y,1,1)};
  const art=(x,y,c,rows)=>{q.fillStyle=c;rows.forEach((r,j)=>[...r].forEach((p,i)=>{if(p=='#')q.fillRect((x+i)%64,63-y+j,1,1)}))};
  for(const y of[2,33]){row(y,'#...');row(y+1,'##.#');row(y+2,'#...');}
  for(let x=0;x<64;x+=16){art(x+1,20,'#0f0',['.....#.....','....###....','...#####...','.....#.....','...#####...','..#######..','.#########.']);art(x+6,21,'#00f',['#']);art(x+5,12,'#00f',['.#.','###','.#.'])}
  for(let x=0;x<64;x+=32){art(x+3,60,'#f00',['..#...#.....','...#.#......','.#.###......','..####......','#####.......','..##########','...#########','...#######.#','...##..##...','...#....#...','...#....#...']);art(x+3,56,'#00f',['#']);art(x+20,57,'#f00',['...#...','.#.#.#.','..###..','#######','..###..','.#.#.#.','...#...'])}
  KNITS=picture(c,{mips:1,wrap:1})}
