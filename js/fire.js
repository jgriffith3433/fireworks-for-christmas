/* Fireworks. Nothing here is stored from one picture to the next: where every spark is follows from when its shell went off.
   So time can be slowed down, stopped, or run backwards, and the camera can ride along on any one of them. */

const INK={gold:[1,.52,.16],amber:[1,.36,.07],white:[1,.9,.74],silver:[.82,.92,1],red:[1,.055,.045],green:[.09,1,.2],blue:[.1,.2,1],violet:[.55,.1,1],pink:[1,.17,.42],aqua:[.08,.8,.95],lemon:[1,.82,.2],orange:[1,.26,.04],ice:[.5,.8,1]};
const ink=c=>typeof c=='string'?(INK[c]||hexc(c)):c;

/* what a shell is made of. n stars, R how far they get, k how hard the air holds them, life, tail: how long a streak each one draws,
   sheds: how many glowing crumbs each star leaves behind and for how long they last */
const KIND={
  peony:{n:170,R:62,k:1.9,life:1.9,tail:.09,shed:0},
  chrys:{n:150,R:78,k:1.45,life:2.3,tail:.42,shed:26,crumb:.55},
  willow:{n:84,R:82,k:1.15,life:4.6,tail:.55,shed:64,crumb:1.9,g:1.15,cool:1},
  kamuro:{n:120,R:104,k:1.2,life:5.4,tail:.5,shed:60,crumb:2.3,g:1.05,cool:1,twinkle:1},
  brocade:{n:96,R:74,k:1.35,life:3.2,tail:.4,shed:46,crumb:1.3,cool:1,twinkle:1},
  palm:{n:13,R:88,k:1.05,life:2.7,tail:.7,shed:150,crumb:1.0,size:1.9,spread:.12,cool:1},
  cross:{n:112,R:64,k:1.5,life:2.1,tail:.3,shed:18,crumb:.45,shape:8,extra:.95},
  strobe:{n:110,R:66,k:1.8,life:4.2,tail:.04,shed:0,strobe:9,g:.35},
  crackle:{n:90,R:58,k:1.7,life:1.55,tail:.2,shed:20,crumb:.4,cool:1,pop:1},
  ring:{n:56,R:70,k:1.7,life:2.0,tail:.1,shed:0,shape:1,spread:.015},
  heart:{n:72,R:64,k:1.6,life:2.7,tail:.07,shed:0,shape:2,spread:.012,g:.6},
  star:{n:80,R:66,k:1.6,life:2.6,tail:.07,shed:0,shape:3,spread:.012,g:.6},
  flake:{n:126,R:70,k:1.6,life:3.0,tail:.06,shed:0,shape:4,spread:.01,g:.45},
  tree:{n:110,R:78,k:1.5,life:3.6,tail:.05,shed:0,shape:5,spread:.008,g:.3},
  mine:{n:46,R:92,k:1.05,life:1.7,tail:.3,shed:36,crumb:.7,shape:6,extra:.22,cool:1,ground:1,flash:.12},
  fan:{n:9,R:120,k:.95,life:2.1,tail:.45,shed:120,crumb:.8,shape:7,extra:1.0,size:1.5,spread:.02,cool:1,ground:1,flash:.1},
  leaf:{n:46,R:52,k:2.3,life:6.5,tail:.05,shed:0,g:.42,flutter:1,size:1.2},
  salute:{n:0,R:20,k:3,life:.5,tail:.05,shed:0,flash:4}
};

const FIRE=`
layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;
layout(location=4) in vec4 a4;layout(location=5) in vec4 a5;layout(location=6) in vec4 a6;layout(location=7) in vec4 a7;
/* a0 burst xyz, when | a1 from xyz, rise | a2 colour, how many | a3 second colour, when it changes | a4 R k life tail | a5 shape seed spread strobe | a6 axis, extra | a7 cool, gravity, size, bright */
vec3 v0,vt;float kk,K2;vec3 split;float ts;uint sd;float inner;
void star(uint i){sd=uint(a5.y);uint s=sd*977u+i*31u;float n=a2.w,fi=float(i);kk=a4.y;ts=1e9;inner=0.;vec3 d;float sp=1.+a5.z*(h1(s+1u)-.5)*2.;int sh=int(a5.x);
  if(sh==0||sh==8){float m=sh==8?floor(fi/4.):fi,N=sh==8?floor(n/4.):n;uint q=sh==8?sd*977u+uint(m)*31u*4u:s;float z=1.-2.*(m+.5)/N,r=sqrt(max(1.-z*z,0.)),a=m*2.3999632+float(sd%64u);d=normalize(vec3(cos(a)*r,z,sin(a)*r)+(vec3(h1(q+2u),h1(q+3u),h1(q+4u))-.5)*.16);
    if(sh==8){sp=1.+a5.z*(h1(q+1u)-.5)*2.;ts=a6.w*(.94+.12*h1(q+5u));float c=mod(fi,4.)*1.5707963+h1(q+6u)*TAU;vec3 u=normalize(cross(d,vec3(.31,.9,.2))),w=cross(d,u);split=(u*cos(c)+w*sin(c))*a4.x*.62;}
    else if(a6.w>0.&&fract(fi*.61803)<a6.w){sp*=.46;inner=1.;}}
  else if(sh==6||sh==7){vec3 ax=normalize(a6.xyz),u=normalize(cross(ax,vec3(0.,0.,1.))),w=cross(u,ax);float a=sh==7?0.:h1(s+2u)*TAU,r=sh==7?(n>1.?(fi/(n-1.)-.5)*2.:0.)*a6.w:sqrt(h1(s+3u))*a6.w;
    d=sh==7?normalize(ax*cos(r)+u*sin(r)):normalize(ax+(u*cos(a)+w*sin(a))*r);sp*=sh==7?1.:.55+.45*h1(s+4u);}
  else{float t=fi/n;vec2 p;
    if(sh==1){p=vec2(cos(t*TAU),sin(t*TAU));}
    else if(sh==2){float a=t*TAU;float c=sin(a);p=vec2(16.*c*c*c,13.*cos(a)-5.*cos(2.*a)-2.*cos(3.*a)-cos(4.*a))/16.;}
    else if(sh==3){float a=t*10.,j=floor(a),f=a-j;float r0=mod(j,2.)<.5?1.:.42,r1=mod(j,2.)<.5?.42:1.;float b0=j*TAU/10.+TAU/4.,b1=(j+1.)*TAU/10.+TAU/4.;p=mix(vec2(cos(b0),sin(b0))*r0,vec2(cos(b1),sin(b1))*r1,f);}
    else if(sh==4){float arm=mod(fi,6.),m=floor(fi/6.),q=n/6.,a=arm*TAU/6.+TAU/12.;float f=m/q;vec2 e=vec2(cos(a),sin(a));if(f<.5){p=e*(f*2.);}else{float g=(f-.5)*2.,side=mod(m,2.)*2.-1.,lvl=g<.5?.48:.76,r=fract(g*2.)*(g<.5?.34:.22);p=e*lvl+vec2(cos(a+side*1.05),sin(a+side*1.05))*r;}}
    else{float f=t;if(f<.86){float b=f/.86,side=mod(fi,2.)*2.-1.,y=1.-b*1.75,lay=fract(b*3.999);p=vec2(side*(.10+(b*.62+lay*.2)*.72),y);}else if(f<.93){float b=(f-.86)/.07;p=vec2((mod(fi,2.)*2.-1.)*.09,-.78-b*.24);}else{float b=(f-.93)/.07*TAU;p=vec2(cos(b),sin(b))*.10+vec2(0.,1.08);inner=1.;}}
    vec3 ax=normalize(a6.xyz),u=normalize(cross(vec3(0.,1.,0.),ax)),w=cross(ax,u);float l=max(length(p),1e-3);d=(u*p.x+w*p.y)/l;sp*=l;}
  K2=kk;v0=d*sp*a4.x*kk;vt=vec3(wind.x,-9.8*a7.y/max(kk,.6),wind.z);}
vec3 at(float t){float u=min(t,ts),e=exp(-kk*u);vec3 p=a0.xyz+v0*(1.-e)/kk+vt*(u-(1.-e)/kk);if(t>ts){float b=t-ts,f=exp(-2.2*b);p+=(v0*e*.35+split*2.2)*(1.-f)/2.2+vt*(b-(1.-f)/2.2);}return p;}
vec3 vel(float t){float u=min(t,ts),e=exp(-kk*u);if(t>ts){float f=exp(-2.2*(t-ts));return(v0*e*.35+split*2.2)*f+vt*(1.-f);}return v0*e+vt*(1.-e);}
vec3 sway(uint i,float t){return a5.x==0.&&a7.z>1.15&&a4.y>2.2?vec3(sin(t*1.7+h1(i)*TAU),0.,cos(t*1.4+h1(i+9u)*TAU))*min(t,2.)*2.4:vec3(0);}
/* the shell on its way up: fast, then slower and slower, until it hangs still */
vec3 rising(float s){float u=clamp(s/a1.w,0.,1.),e=1.-(1.-u)*(1.-u);vec3 p=mix(a1.xyz,a0.xyz,vec3(u*.4+e*.6,e,u*.4+e*.6));p.x+=sin(s*7.+a5.y)*.5*u;return p;}
float px(float d){return 1./(max(d,.1)*cam.w);}
float coc(float d){return lens.y*abs(d-lens.x)/max(d,.3);}
`;
const DISC=`
in vec4 col;in float soft;out vec4 o;
void main(){vec2 p=gl_PointCoord*2.-1.;float r=dot(p,p);if(r>1.)discard;float a=mix(exp(-r*3.2)*(1.-r),(.75+.45*r)*smoothstep(1.,.86,r),soft);o=vec4(col.rgb*a,1.);}`;

let pStreak,pCrumb,pRise,pGlow,pSmoke,puffs;
const SEGS=[3,14];
function makeFire(){
  /* the stars themselves, each drawn as the streak it leaves on film */
  pStreak=program('streak',FIRE+`uniform int SEG;out vec3 col;out float sd1;
  void main(){int q=SEG*6,i=gl_VertexID/q,r=gl_VertexID%q,seg=r/6,c=r%6;float al=float(c==1||c==2||c==4),side=c==0||c==1||c==3?-1.:1.;if(c==3)al=0.;if(c==4)al=1.;if(c==5)al=0.;if(c==3||c==4)side=1.;if(c==5)side=-1.;if(c==2)side=1.;
    float T=now.y-a0.w;gl_Position=vec4(2.,2.,2.,1.);col=vec3(0);sd1=side;if(float(i)>=a2.w||T<=0.)return;star(uint(i));uint s=sd*977u+uint(i)*31u;float life=a4.z*(.86+.28*h1(s+7u));if(T>life+a4.w)return;
    float s1=(float(seg)+al)/float(SEG),t=T-min(T,a4.w)*s1;if(t>life)t=life;vec3 p=at(t)+sway(s,t),v=vel(t);if(lens.z>.5)p.y=2.*lens.w-p.y,v.y=-v.y;
    float d=distance(p,cam.xyz);vec4 a=VP*vec4(p,1.),b=VP*vec4(p+v*.02+vec3(0.,1e-3,0.),1.);if(a.w<.2)return;vec2 dir=b.xy/max(b.w,.01)-a.xy/a.w;dir.x*=now.z;dir=length(dir)>1e-6?normalize(dir):vec2(0.,1.);vec2 nr=vec2(-dir.y,dir.x);
    float w0=.34*a7.z*px(d),bl=coc(d),w1=sqrt(w0*w0+bl*bl+1.0),gain=clamp(w0/w1,.0,1.);gain=mix(gain,sqrt(gain),step(bl,1.));w1*=mix(1.,.35,s1);
    a.xy+=nr*vec2(1./now.z,1.)*side*w1*2./now.w*a.w;gl_Position=a;
    float old=t/life,k=smoothstep(a3.w-.07,a3.w+.07,t/a4.z+(h1(s+8u)-.5)*.06);vec3 c0=mix(inner>.5?a3.rgb:a2.rgb,a3.rgb,k);c0=mix(c0,vec3(1.,.93,.82)*1.5,exp(-T*9.)*.75);
    float hot=1.-old;c0=mix(c0,c0*vec3(.95,.5,.28)*(.35+.65*hot),a7.x*smoothstep(.15,1.,old));
    float I=smoothstep(1.,.82,old)*(1.+2.6*exp(-T*5.));if(T>life)I*=exp(-(T-life)*12.);if(a5.w>0.)I*=step(.62,h1(s+uint(T*a5.w*4.)*131u))*2.6;
    col=c0*I*a7.w*gain*pow(1.-s1,a4.w>.2?1.7:1.)*62.*exp(-d*air.a*.35);}`,
  `in vec3 col;in float sd1;out vec4 o;void main(){float a=1.-sd1*sd1;o=vec4(col*a*a*1.4,1.);}`);
  /* crumbs of burning metal that come off the stars, hang there, and wink out */
  pCrumb=program('crumb',FIRE+`uniform int PER;out vec4 col;out float soft;
  void main(){int i=gl_VertexID/PER,j=gl_VertexID%PER;float T=now.y-a0.w;gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;col=vec4(0);soft=0.;float per=a4.w;if(float(i)>=a2.w||T<=0.||float(j)>=per)return;star(uint(i));uint s=sd*977u+uint(i)*31u,r=s*131u+uint(j)*7u;
    float life=a4.z*(.86+.28*h1(s+7u)),te=(float(j)+h1(r))/per*life,A=T-te,cl_=a5.w*(.45+.9*h1(r+1u));if(A<=0.||A>cl_)return;
    vec3 rd=vec3(h1(r+2u),h1(r+3u),h1(r+4u))-.5,p=at(te)+vel(te)*.05*(1.-exp(-6.*A))+rd*(1.1+2.6*A)*(1.+a4.x*.006)+vec3(wind.x*.7,-2.6*a7.y,wind.z*.7)*A;if(lens.z>.5)p.y=2.*lens.w-p.y;
    float d=distance(p,cam.xyz);vec4 a=VP*vec4(p,1.);if(a.w<.15)return;gl_Position=a;float w0=.2*a7.z*px(d),bl=coc(d),w1=sqrt(w0*w0+bl*bl+.55);gl_PointSize=min(w1*2.,120.);soft=smoothstep(1.5,5.,bl);
    float f=1.-A/cl_,g=f*f*(.35+1.3*step(.55,h1(r+uint(T*23.)*17u)));vec3 c=mix(vec3(1.,.28,.05),mix(a2.rgb,vec3(1.,.72,.36),.6),f);float gain=w0*w0/(w1*w1);col=vec4(c*g*a7.w*sqrt(gain)*mix(1.,sqrt(gain),step(1.,bl))*120.*exp(-d*air.a*.35),1.);}`,DISC);
  /* the way up: a thin thread of light */
  pRise=program('rise',FIRE+`uniform int PER;out vec4 col;out float soft;
  void main(){int j=gl_VertexID;float S=now.y-a0.w+a1.w;gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;col=vec4(0);soft=0.;if(S<=0.||a1.w<=0.)return;uint r=uint(a5.y)*577u+uint(j)*13u;float N=float(PER),u=(float(j)+h1(r))/N*a1.w,A=S-u,L=.25+1.15*h1(r+1u)*h1(r+5u);bool head=j<3;if(head){u=min(S,a1.w)-float(j)*.012;A=0.;if(S>a1.w)return;}
    if(A<0.||A>L)return;vec3 rd=vec3(h1(r+2u),h1(r+3u),h1(r+4u))-.5,p=rising(u)+(head?vec3(0):rd*(.5+4.*A)+vec3(wind.x*.6,-4.*A-1.5,wind.z*.6)*A);if(lens.z>.5)p.y=2.*lens.w-p.y;
    float d=distance(p,cam.xyz);vec4 a=VP*vec4(p,1.);if(a.w<.15)return;gl_Position=a;float w0=(head?.42:.15)*px(d),bl=coc(d),w1=sqrt(w0*w0+bl*bl+.5);gl_PointSize=min(w1*2.,140.);soft=smoothstep(1.5,5.,bl);
    float f=1.-A/L,gain=w0*w0/(w1*w1);vec3 c=mix(vec3(1.,.32,.07),vec3(1.,.74,.4),f);col=vec4(c*(head?3.:f*f*(.3+1.4*step(.5,h1(r+uint(S*25.)*19u))))*sqrt(gain)*mix(1.,sqrt(gain),step(1.,bl))*40.*exp(-d*air.a*.35)*a7.w,1.);}`,DISC);
  /* the flash, and the air around it lighting up */
  pGlow=program('glow',`layout(location=0) in vec4 a;layout(location=1) in vec4 b;out vec2 q;out vec3 col;out float kind;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c;col=b.rgb;kind=b.w;vec3 p=a.xyz;if(lens.z>.5)p.y=2.*lens.w-p.y;vec4 v=VP*vec4(p,1.);v=VP*vec4(p+(right.xyz*c.x+up.xyz*c.y)*a.w,1.);gl_Position=v;}`,
  `in vec2 q;in vec3 col;in float kind;out vec4 o;void main(){float r=dot(q,q);if(r>1.)discard;float g=1.-r;o=vec4(col*(kind>.5?exp(-r*26.)*1.+exp(-r*90.)*3.:g*g*g*.5*(.3+.7*exp(-r*3.))),1.);}`);
  /* smoke: dull by itself, beautiful when something goes off behind it */
  pSmoke=program('smoke',LIGHT+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;out vec2 q;out vec4 col;out vec2 tc;out vec3 tilt;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c;float an=b.y,cs=cos(an),sn=sin(an);vec2 e=vec2(c.x*cs-c.y*sn,c.x*sn+c.y*cs);vec3 off=(right.xyz*e.x+up.xyz*e.y)*a.w,p=a.xyz+off;if(lens.z>.5)p.y=2.*lens.w-p.y;
    vec3 n=normalize(off/a.w+cross(right.xyz,up.xyz)*.8);vec3 L=vec3(0);for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-(a.xyz+off*.7);float d2=dot(l,l);L+=Lc[i].rgb*(.55+.45*dot(n,l)/sqrt(d2+1.))/(d2+700.+a.w*a.w*.5);}
    float d=distance(p,cam.xyz);vec3 am=glow.rgb*.020*exp(-max(p.y,0.)*.004)+vec3(.004,.005,.009);col=vec4(haze(L*.22+am,d,normalize(p-cam.xyz)),b.x*smoothstep(3.,a.w*1.1+4.,d));int k=int(b.z);tc=(vec2(k&1,k>>1)+c*.5+.5)*.5;tilt=n;gl_Position=VP*vec4(p,1.);}`,
  `in vec2 q;in vec4 col;in vec2 tc;uniform sampler2D puff;out vec4 o;void main(){vec4 t=texture(puff,tc);float a=t.a*col.a;o=vec4(col.rgb*(.55+.9*t.r)*a,a);}`);
  puffs=puffTexture();
}
function puffTexture(){ // four little clouds, painted once
  const p=program('puff',FULL,`in vec2 uv;out vec4 o;float f3(vec2 p,float s){float a=.5,r=0.;for(int i=0;i<6;i++){r+=a*vn(p+s);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.52;}return r;}
   void main(){vec2 c=floor(uv*2.),p=(fract(uv*2.)*2.-1.);float s=(c.x+c.y*2.)*19.7;vec2 w=vec2(f3(p*1.6+3.,s),f3(p*1.6+11.,s+5.))-.5;float n=f3(p*2.1+w*1.5,s+2.),r=length(p+w*.55);float a=smoothstep(.98,.12,r+(.5-n)*1.0);a*=smoothstep(1.,.72,length(p));float sh=f3(p*2.1+w*1.5+vec2(.10,.16),s+2.);o=vec4(vec3(sat(.5+(n-sh)*3.2)),a*a*.9);}`);
  const S=512,t=gl.createTexture(),fb=gl.createFramebuffer();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,8,gl.RGBA8,S,S);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.viewport(0,0,S,S);gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);p.use();full();gl.bindTexture(gl.TEXTURE_2D,t);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.deleteFramebuffer(fb);return t}

/* ---------- the list of shells, and what is in the air right now ---------- */
const SHELLS=[];let shellN=0;
/* one shell. T is the moment of the song when it opens. rise 0: it goes straight from the ground */
function shell(T,kind,p,o={}){const K=KIND[kind],s={T,kind,p,from:o.from||[p[0]*.82+(hf(shellN*3)-.5)*24,-3,o.z||p[2]+(hf(shellN*3+1)-.5)*16],rise:K.ground?0:o.rise??2.6,c0:ink(o.c||'gold'),c1:ink(o.c2||o.c||'gold'),turn:o.turn??2,n:o.n??K.n,R:(o.R??K.R)*(o.big||1),k:o.k??K.k,life:(o.life??K.life)*(o.big?Math.sqrt(o.big):1),tail:o.tail??K.tail,shed:o.shed??K.shed,crumb:o.crumb??K.crumb??0,
    shape:K.shape||0,seed:o.seed??++shellN,spread:o.spread??K.spread??.07,strobe:o.strobe??K.strobe??0,axis:o.axis||(K.shape>5&&K.shape<8?[0,1,0]:[0,0,1]),extra:o.extra??K.extra??0,cool:o.cool??K.cool??0,g:o.g??K.g??1,size:(o.size??K.size??1)*(o.big||1)**.5,bright:o.bright??1,flash:o.flash??K.flash??1,pop:K.pop||0,dark:o.dark,smoke:o.smoke??1,mute:o.mute};
  if(K.flutter)s.size=Math.max(s.size,1.2);SHELLS.push(s);return s}
function setWorldTimes(W){for(const s of SHELLS)s.tb=W(s.T);SHELLS.sort((a,b)=>a.tb-b.tb)}

const WIND=[2.6,0,.5];
/* the same flight in plain numbers, for a camera that rides on star i */
function starAt(s,i,t){const sd=s.seed,q=(Math.imul(sd,977)+Math.imul(i,31))|0,n=s.n;let sp=1+s.spread*(hf(q+1)-.5)*2,z=1-2*(i+.5)/n,r=Math.sqrt(Math.max(0,1-z*z)),a=i*2.3999632+sd%64;let d=V.norm([Math.cos(a)*r+(hf(q+2)-.5)*.16,z+(hf(q+3)-.5)*.16,Math.sin(a)*r+(hf(q+4)-.5)*.16]);
  if(s.extra>0&&(i*.61803)%1<s.extra)sp*=.46;const k=s.k,e=Math.exp(-k*t),v=V.mul(d,sp*s.R*k),vt=[WIND[0],-9.8*s.g/Math.max(k,.6),WIND[2]];return[0,1,2].map(j=>s.p[j]+v[j]*(1-e)/k+vt[j]*(t-(1-e)/k))}
function riseAt(s,S){const u=cl(S/s.rise),e=1-(1-u)*(1-u),h=u*.4+e*.6;return[lerp(s.from[0],s.p[0],h)+Math.sin(S*7+s.seed)*.5*u,lerp(s.from[1],s.p[1],e),lerp(s.from[2],s.p[2],h)]}

const bufs={},MAXI=64;
function slot(name,floats){const b=bufs[name]||(bufs[name]={a:new Float32Array(MAXI*8*floats/floats*floats)});return b}
let sky_=[];                                                           // everything alive at this moment
const LIGHTS=[];
function gather(w){sky_=[];LIGHTS.length=0;for(const s of SHELLS){if(s.tb-s.rise>w)continue;const t=w-s.tb;if(t>s.life*1.3+s.crumb+11)continue;sky_.push(s);
    if(t<0&&!s.dark&&s.rise){const p=riseAt(s,t+s.rise);LIGHTS.push({p,r:6,c:V.mul([1,.6,.28],420*s.bright),I:420})}
    if(t<0&&t+s.rise<.5&&t+s.rise>=0){const u=t+s.rise;LIGHTS.push({p:[s.from[0],s.from[1]+6,s.from[2]],r:8,c:V.mul([1,.7,.4],9000*Math.exp(-u*11)),I:9000*Math.exp(-u*11)})}
    if(t>=0&&t<s.life*1.15){const f=s.flash*Math.exp(-t*13)*1.6e5,k=t/s.life,age=smoother(Math.min(1,t*7))*(1-smoother((k-.45)/.7)),b=age*s.bright*(s.strobe?.5:1)*Math.min(1,s.n/70+.35)*(s.R/75)**1.2*2.3e4,cm=cl((k-s.turn)/.12+.5),c=V.lerp(s.c0,s.c1,s.turn<1.5?cm:0),cool=s.cool*cl(k*1.1);
      const cc=[c[0]*(1-.2*cool),c[1]*(1-.5*cool),c[2]*(1-.7*cool)];const L=.25+.75*Math.max(...cc);LIGHTS.push({p:[s.p[0]+WIND[0]*t,s.p[1]-(s.shape==6||s.shape==7?-s.R*.5:9.8*s.g/Math.max(s.k,.6)*t*.8),s.p[2]],r:s.R*.45,c:[0,1,2].map(j=>(cc[j]/L)*b+[1,.92,.8][j]*f),I:b+f})}}
  for(const x of EXTRA_LIGHTS)x(w);return LIGHTS}
const EXTRA_LIGHTS=[];

let instBuf,vaoFire,vaoSprite,spriteBuf;
const INST=new Float32Array(MAXI*32),SPR=new Float32Array(600*8);
function fireBuffers(){instBuf=mesh(INST.byteLength,128,Array.from({length:8},(_,i)=>[i,4,0,0,i*16]),{step:1});spriteBuf=mesh(SPR.byteLength,32,[[0,4,0,0,0],[1,4,0,0,16]],{step:1})}
function feed(list,swap){let n=0;for(const s of list){if(n>=MAXI)break;const o=n++*32,a=INST;a[o]=s.p[0];a[o+1]=s.p[1];a[o+2]=s.p[2];a[o+3]=s.tb;a[o+4]=s.from[0];a[o+5]=s.from[1];a[o+6]=s.from[2];a[o+7]=s.rise;a[o+8]=s.c0[0];a[o+9]=s.c0[1];a[o+10]=s.c0[2];a[o+11]=s.n;a[o+12]=s.c1[0];a[o+13]=s.c1[1];a[o+14]=s.c1[2];a[o+15]=s.turn;
    a[o+16]=s.R;a[o+17]=s.k;a[o+18]=s.life;a[o+19]=swap?s.shed*QUAL.crumbs:s.tail;a[o+20]=s.shape;a[o+21]=s.seed;a[o+22]=s.spread;a[o+23]=swap?s.crumb:s.strobe;a[o+24]=s.axis[0];a[o+25]=s.axis[1];a[o+26]=s.axis[2];a[o+27]=s.extra;a[o+28]=s.cool;a[o+29]=s.g;a[o+30]=s.size;a[o+31]=s.bright}
  gl.bindBuffer(gl.ARRAY_BUFFER,instBuf.vb);gl.bufferSubData(gl.ARRAY_BUFFER,0,INST.subarray(0,n*32));return n}
const QUAL={crumbs:1,smoke:1};

/* all the bright things. small=1 for the reflection in the river, where half as much is plenty */
function drawFire(w,small){gl.bindVertexArray(instBuf.vao);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);
  const up_=sky_.filter(s=>s.rise&&!s.dark&&w<s.tb+1.4);if(up_.length){const n=feed(up_);pRise.use().i('PER',small?90:260);gl.drawArraysInstanced(gl.POINTS,0,small?90:260,n)}
  const on=sky_.filter(s=>w>s.tb&&w<s.tb+s.life*1.2+s.tail&&s.n);
  for(const g of[0,1]){const l=on.filter(s=>(s.tail>.15)==!!g);if(!l.length)continue;const n=feed(l),K=SEGS[g],m=Math.max(...l.map(s=>s.n));pStreak.use().i('SEG',K);gl.drawArraysInstanced(gl.TRIANGLES,0,m*K*6,n)}
  const cr=sky_.filter(s=>s.shed&&w>s.tb&&w<s.tb+s.life*1.2+s.crumb*1.4);
  if(cr.length){/* grouped by how much each star sheds, so that nothing is drawn for nothing */const by={};for(const s of cr)(by[s.shed>100?2:s.shed>40?1:0]??=[]).push(s);for(const g in by){const l=by[g],keep=QUAL.crumbs;if(small)QUAL.crumbs*=.45;const n=feed(l,1),per=Math.ceil(Math.max(...l.map(s=>s.shed))*QUAL.crumbs),m=Math.max(...l.map(s=>s.n));QUAL.crumbs=keep;pCrumb.use().i('PER',per);gl.drawArraysInstanced(gl.POINTS,0,per*m,n)}}
}
function drawGlows(w){let n=0;const put=(p,r,c,k)=>{if(n>=600)return;const o=n++*8;SPR.set(p,o);SPR[o+3]=r;SPR.set(c,o+4);SPR[o+7]=k};
  for(const s of sky_){const t=w-s.tb;if(t<0){if(s.rise&&!s.dark&&t+s.rise<.35)put([s.from[0],s.from[1]+4,s.from[2]],26,V.mul([1,.62,.3],14*Math.exp(-(t+s.rise)*14)),1);continue}
    if(t<.5&&s.flash){const f=Math.exp(-t*15)*s.flash;put(s.p,s.R*.95,V.mul([1,.93,.82],34*f),1)}
    if(t<s.life*1.1&&s.n){const k=t/s.life,b=smoother(Math.min(1,t*6))*(1-smoother((k-.35)/.7))*s.bright*Math.min(1,s.n/60);const c=s.turn<1.5&&k>s.turn?s.c1:s.c0;put([s.p[0]+WIND[0]*t,s.p[1]-(s.shape==6||s.shape==7?-s.R*.4:3*t),s.p[2]],s.R*2.3,V.mul(c,.040*b),0)}}
  for(const x of EXTRA_GLOWS)x(w,put);
  if(!n)return;gl.bindBuffer(gl.ARRAY_BUFFER,spriteBuf.vb);gl.bufferSubData(gl.ARRAY_BUFFER,0,SPR.subarray(0,n*8));gl.bindVertexArray(spriteBuf.vao);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);pGlow.use();gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n)}
const EXTRA_GLOWS=[];
function drawSmoke(w){let n=0;const L=[];for(const s of sky_){if(!s.smoke)continue;const t=w-s.tb,m=Math.ceil(5*QUAL.smoke);
    if(t>0)for(let i=0;i<m;i++){const h=s.seed*53+i*7,d=V.norm([hf(h)-.5,hf(h+1)-.5,hf(h+2)-.5]),e=1-Math.exp(-2.2*t),g=1-Math.exp(-t*.55);L.push([V.add(V.mad(s.p,d,s.R*.5*e),[WIND[0]*t*1.5,.7*t-.02*t*t,WIND[2]*t*1.5]),s.R*(.34+.30*e+.55*g)+t*1.6,s.smoke*.17*Math.min(1,t*5)*Math.exp(-t/6.5),hf(h+3)*6.28+t*(hf(h+4)-.5)*.12,h&3])}
    const S=t+s.rise;if(s.rise&&!s.dark)for(let i=0;i<4;i++){const u=(i+.6)/4.4*s.rise*.8,a=S-u;if(a>0&&a<9){const p=riseAt(s,u);L.push([V.add(p,[WIND[0]*a,.5*a,WIND[2]*a]),3+a*2.6,.10*s.smoke*Math.min(1,a*3)*Math.exp(-a/2.6),i+s.seed,(i+s.seed)&3])}}}
  for(const x of EXTRA_SMOKE)x(w,L);
  const f=[IVPz[0],IVPz[1],IVPz[2]];L.sort((a,b)=>V.dot(b[0],f)-V.dot(a[0],f));for(const[p,r,a,an,k]of L){if(n>=600||a<.003)continue;const o=n++*8;SPR.set(p,o);SPR[o+3]=r;SPR[o+4]=a;SPR[o+5]=an;SPR[o+6]=k;SPR[o+7]=0}
  if(!n)return;gl.bindBuffer(gl.ARRAY_BUFFER,spriteBuf.vb);gl.bufferSubData(gl.ARRAY_BUFFER,0,SPR.subarray(0,n*8));gl.bindVertexArray(spriteBuf.vao);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);pSmoke.use().t('puff',0,puffs);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n)}
const EXTRA_SMOKE=[];let IVPz=[0,0,-1];
