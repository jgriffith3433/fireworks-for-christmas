/* The city. A river runs through it: z=0 is our bank, where everybody sits, z=-470 is the far one, with the skyline.
   Fireworks go up from barges in the middle. Everything is worked out from numbers, nothing is loaded. */
const RIVER=-470,WATER=-3.2,BX=94,BZ=78,CITY={};

/* light behind windows: every dot in this picture is one room */
function roomLights(){const N=256,L=4,d=new Uint8Array(N*N*4*L),r=dice(5);
  for(let l=0;l<L;l++)for(let y=0;y<N;y++){const row=r(),busy=l==1?(row<.3?.93:row<.62?.16:.45):0;for(let x=0;x<N;x++){const o=(l*N*N+y*N+x)*4;let on,c,b;
      if(l==0){on=r()<.40;b=.35+r()*.65;const q=r();c=q<.74?[255,170+r(36),92+r(40)]:q<.90?[255,222,176]:q<.955?[120,160,255]:q<.98?[255,90,70]:[120,255,150]}       // homes
      else if(l==1){on=r()<busy;b=.45+r()*.4;c=r()<.72?[226,236,255]:[255,226,184]}                                                                                  // offices
      else if(l==2){on=r()<.24;b=.3+r()*.8;c=r()<.6?[255,196,128]:[214,228,255]}                                                                                     // towers late at night
      else{on=r()<.62;b=.5+r()*.5;c=r()<.8?[255,186,110]:[255,232,200]}                                                                                               // hotels
      if(!on)b=.012+r()*.03;for(let k=0;k<3;k++)d[o+k]=Math.min(255,c[k]*b);d[o+3]=r(255)}}
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,9,gl.SRGB8_ALPHA8,N,N,L);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,0,N,N,L,gl.RGBA,gl.UNSIGNED_BYTE,d);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(ANISO)gl.texParameterf(gl.TEXTURE_2D_ARRAY,ANISO.TEXTURE_MAX_ANISOTROPY_EXT,4);return t}

const BLD=[],LAMPS=[];                                               // boxes: x z w d y0 h style seed | points of light: x y z r g b kind phase
function lamp(x,y,z,c,k=0,ph=0){LAMPS.push(x,y,z,c[0],c[1],c[2],k,ph)}
function box(x,z,w,d,y0,h,style,seed){BLD.push(x,z,w,d,y0,h,style,seed)}
/* one building: a base, a shaft, maybe a step or two, maybe a crown */
function building(x,z,w,d,h,r){const s=Math.floor(r(9999)),style=h>120?(r()<.55?2:1):h>45?(r()<.5?1:3):0;
  if(h>120){const steps=r()<.62?1+Math.floor(r(3)):0;let y=0,cw=w,cd=d;const pod=12+r(14);box(x,z,Math.min(w*1.18,w+8),Math.min(d*1.18,d+8),0,pod,3,s+1);
      for(let i=0;i<=steps;i++){const top=i==steps?h:h*(.45+.22*i+r(.1));box(x,z,cw,cd,y,top-y,style,s);y=top;cw*=.72+r(.14);cd*=.72+r(.14)}
      const q=r();if(q<.5){box(x,z,cw*.5,cd*.5,h,5+r(8),7,s);if(q<.3){const sp=22+r(46);box(x,z,1.5,1.5,h,sp,7,s);lamp(x,h+sp+.6,z,[60,3,2],2,r())}}lamp(x-cw*.4,h+1,z+cd*.4,[26,1.6,1.2],2,r());
      if(r()<.42){const c=[[.9,.95,1],[1,.25,.18],[.2,1,.4],[1,.62,.25]][Math.floor(r(4))];CITY.crowns.push([x,z,cw/.8,cd/.8,h,c])}}
  else{box(x,z,w,d,0,h,style,s);if(r()<.6)box(x+w*(r()-.5)*.4,z+d*(r()-.5)*.4,4+r(5),4+r(5),h,2.5+r(3),7,s);if(h>45&&r()<.35)lamp(x,h+4,z,[22,1.4,1],2,r())}}
function layCity(){const r=dice(2412);CITY.crowns=[];
  const warm=[7.2,3.9,1.55],cool=[4.6,4.9,5.4],mix_=()=>r()<.72?warm:cool;
  /* far bank: the skyline, tallest in two hearts, then falling away into the distance */
  for(let j=0;j<24;j++)for(let i=-22;i<22;i++){const cx=i*BX+BX/2,cz=RIVER-38-j*BZ-BZ/2,far=Math.hypot(cx-60,(cz+760)*.9),far2=Math.hypot(cx+760,cz+980),core=Math.exp(-((far/330)**2))+.62*Math.exp(-((far2/250)**2));
      if(Math.hypot(cx,cz)>2300)continue;const n=core>.34?1+(r()<.55):core>.1?2+Math.floor(r(2)):3+Math.floor(r(3)),bw=(BX-20)/(n>3?2:n),bd=(BZ-18)/(n>3?2:1);
      for(let k=0;k<n;k++){const ix=n>3?k%2:k,iz=n>3?k>>1:0;if(iz>1)continue;const w=bw*(.70+r(.24)),d=Math.min(bd*(.72+r(.22)),w*2.2),h=core>.1?(26+core*(110+r()**1.6*285))*(.62+r(.5)):8+r(16)+(r()<.05?r(50):0);
        building(cx-(BX-20)/2+bw*(ix+.5)+r(4)-2,cz-(BZ-18)/2+bd*(iz+.5)+r(4)-2,w,d,h,r)}}
  /* our bank: old brick houses behind the park, low, with people at the windows */
  for(let j=0;j<9;j++)for(let i=-13;i<13;i++){const cx=i*BX+BX/2,cz=126+j*BZ+BZ/2;if(Math.abs(cx)<BX*.9&&j<1)continue;const n=3;for(let k=0;k<n;k++)for(let m=0;m<2;m++){if(r()<.08)continue;const w=(BX-20)/n*(.86+r(.12)),d=25+r(5);building(cx-(BX-20)/2+(BX-20)/n*(k+.5),cz+(m?1:-1)*15.5,w,d,13+r(15)+(r()<.12?r(24):0),r)}}
  /* street lamps, on both banks */
  for(let i=-22;i<=22;i++)for(let z=RIVER-24;z>-2150;z-=26)if(Math.hypot(i*BX,z)<2150)lamp(i*BX+(Math.round(z/26)&1?7.5:-7.5),8.2,z,V.mul(mix_(),z<-1500?.8:1));
  for(let j=0;j<24;j++)for(let x=-2050;x<2050;x+=28){const z=RIVER-38-j*BZ;if(Math.hypot(x,z)<2150)lamp(x,8.2,z+(Math.round(x/28)&1?6:-6),mix_())}
  for(let x=-2100;x<2100;x+=22)lamp(x,5.2,RIVER-6,V.mul(warm,1.15));                                                                                                  // the far promenade, right on the water
  for(let j=0;j<=9;j++)for(let x=-1200;x<1200;x+=30)lamp(x,7.6,126+j*BZ+(Math.round(x/30)&1?6:-6),warm);
  for(let i=-13;i<=13;i++)for(let z=126;z<820;z+=30)lamp(i*BX+(Math.round(z/30)&1?7:-7),7.6,z,warm);
  /* traffic: kind 1 runs along a street, phase and speed in one number */
  for(let i=-16;i<=16;i++)for(let k=0;k<26;k++)LAMPS.push(i*BX+(k&1?2.6:-2.6),1.1,RIVER-60,k&1?1:-1,0,0,1,r());
  for(let j=0;j<16;j++)for(let k=0;k<30;k++)LAMPS.push(-1600,1.1,RIVER-38-j*BZ+(k&1?2.6:-2.6),k&1?1:-1,1,0,1,r());
  landmarks(r)}

/* the bridge, the wheel, the tree */
const BRIDGE={x:560,y:34,top:104},WHEEL={x:-560,y:66,z:RIVER-26,r:58},TREE={x:-150,z:24,h:30};
function landmarks(r){const b=BRIDGE,z0=60,z1=RIVER-60,L=z0-z1;
  box(b.x,(z0+z1)/2,15,L,b.y-2.2,2.2,7,1);for(const f of[.27,.73]){const z=z0-L*f;for(const s of[-1,1])box(b.x+s*7.6,z,3.2,5,WATER-2,b.top-WATER+2,7,2);for(const y of[b.y+18,b.top-4])box(b.x,z,15,4,y,3.4,7,3);lamp(b.x,b.top+2.6,z,[70,3,2],2,f)}
  const sag=z=>{const a=z0-L*.27,c=z0-L*.73,m=(a+c)/2;if(z<a&&z>c){const k=(z-m)/((a-c)/2);return b.y+5+(b.top-b.y-6)*k*k}const e=z>=a?(z-a)/(z0-a):(c-z)/(c-z1);return lerp(b.top-1,b.y+2,cl(e))**1};
  for(let z=z0;z>z1;z-=6.5)for(const s of[-1,1]){lamp(b.x+s*7.6,sag(z),z,[5.2,5.6,6.6],3,(z0-z)/L);if(Math.round((z0-z)/6.5)%4==0)lamp(b.x+s*7.6,b.y+.8,z,V.mul([7.2,3.9,1.55],.8))}
  for(let k=0;k<54;k++)LAMPS.push(b.x+(k&1?3:-3),b.y+1,z0,k&1?1:-1,2,0,1,r());
  CITY.sag=sag;
  /* the big tree in the square on our side, wound with lights */
  const t=TREE,N=1500;for(let i=0;i<N;i++){const u=(i+.5)/N,h=u**.86,R=(1-h)*t.h*.34*(1+.10*Math.sin(h*46)),a=i*2.39996,c=[[9,4.4,1.3],[9,4.4,1.3],[8.5,.7,.5],[.8,6.4,1.4],[1.2,2.2,9],[9,4.4,1.3]][i%6];lamp(t.x+Math.cos(a)*R,2.6+h*t.h,t.z+Math.sin(a)*R,V.mul(c,.42),4,r())}
  lamp(t.x,t.h+4.2,t.z,[190,120,46],5,0)}

let pBld,pGround,pWater,pLamp,pSky,pSnow,pTreeB,bldM,lampM,rooms;
function makeCity(){layCity();rooms=roomLights();
  const cube=[];for(const[n,u,v]of[[[1,0,0],[0,0,-1],[0,1,0]],[[-1,0,0],[0,0,1],[0,1,0]],[[0,0,1],[1,0,0],[0,1,0]],[[0,0,-1],[-1,0,0],[0,1,0]],[[0,1,0],[1,0,0],[0,0,-1]]])for(const[a,b]of[[0,0],[1,0],[1,1],[0,0],[1,1],[0,1]]){const p=[0,1,2].map(i=>n[i]*.5+u[i]*(a-.5)+v[i]*(b-.5));cube.push(...p,...n,a,b)}
  bldM=mesh(new Float32Array(cube),32,[[0,3,0,0,0],[1,3,0,0,12],[2,2,0,0,24]]);mesh(new Float32Array(BLD),32,[[3,4,0,0,0],[4,4,0,0,16]],{step:1,vao:bldM.vao});bldM.n=BLD.length/8;
  lampM=mesh(new Float32Array(LAMPS),32,[[0,3,0,0,0],[1,3,0,0,12],[2,2,0,0,24]]);lampM.n=LAMPS.length/8;
  pBld=program('buildings',`layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec2 t;layout(location=3) in vec4 b;layout(location=4) in vec4 c;out vec3 wp;out vec3 nr;out vec2 cu;flat out vec4 st;
   void main(){vec3 s=vec3(b.z,c.y,b.w);wp=vec3(b.x,c.x+c.y*.5,b.y)+p*s;if(lens.z>.5)wp.y=2.*lens.w-wp.y;nr=lens.z>.5?vec3(n.x,-n.y,n.z):n;float W=n.y>.5?1.:(abs(n.x)>.5?b.w:b.z);float cw=c.z<.5?2.7:c.z<1.5?1.9:c.z<2.5?1.55:2.4,ch=c.z<.5?3.1:3.7;
    vec2 N=vec2(max(floor(W/cw),1.),max(floor(c.y/ch),1.));cu=t*N;st=vec4(c.z,c.w+dot(n,vec3(3.,7.,11.)),N);gl_Position=VP*vec4(wp,1.);}`,
  LIGHT+`in vec3 wp;in vec3 nr;in vec2 cu;flat in vec4 st;uniform highp sampler2DArray rooms;out vec4 o;
   void main(){vec3 d=wp-cam.xyz;float D=length(d);d/=D;float y=lens.z>.5?2.*lens.w-wp.y:wp.y;vec3 n=nr,E=vec3(0),A;uint s=uint(abs(st.y)*13.);float awake=1.-mood.z*step(h1(s+77u),mood.z*1.02);
    if(abs(n.y)>.5){A=vec3(.62,.68,.80)*(.8+.35*vn(wp.xz*.35));}
    else{vec2 f=fract(cu),c=floor(cu),w=fwidth(cu);float far=smoothstep(.45,1.5,max(w.x,w.y));vec2 lo=st.x<.5?vec2(.27,.24):st.x<1.5?vec2(.07,.30):st.x<2.5?vec2(.06,.10):vec2(.2,.2),hi=1.-lo*vec2(1.,.62);
      vec2 a=smoothstep(lo-w,lo+w,f)*(1.-smoothstep(hi-w,hi+w,f));float m=mix(a.x*a.y,(hi.x-lo.x)*(hi.y-lo.y),far);if(st.x>6.5)m=0.;
      vec2 off=vec2(h1(s),h1(s+3u))*256.;float lay=st.x<3.5?st.x:0.;vec3 rm=textureGrad(rooms,vec3((mix(c+.5,cu,far)+floor(off))/256.,lay),dFdx(cu)/256.,dFdy(cu)/256.).rgb;
      float near=1.-far;rm*=1.+near*(.55*(f.y-.4)-.35*smoothstep(.12,.0,abs(f.x-.5))*step(st.x,.5));
      E=rm*m*(st.x<.5?1.5:st.x<1.5?1.15:1.)*(.55+.9*h1(s+9u));
      A=st.x<.5?mix(vec3(.16,.085,.06),vec3(.17,.15,.13),h1(s+5u)):st.x<1.5?vec3(.075,.08,.09):st.x<2.5?vec3(.03,.036,.045):st.x<3.5?vec3(.14,.13,.12):vec3(.07,.075,.085);A*=.75+.5*(1.-m);if(st.x<.5&&near>.1)A=mix(A,vec3(.5,.55,.65),near*smoothstep(lo.y,lo.y-.05,f.y)*smoothstep(lo.y-.11,lo.y-.06,f.y)*step(lo.x-.05,f.x)*step(f.x,hi.x+.05));
      /* glass: each pane hangs a little differently, so a burst breaks into pieces in it */
      if(st.x>.5&&st.x<2.5){vec3 R=reflect(d,n);uint q=s+uint(c.x)*71u+uint(c.y)*193u;R=normalize(R+(vec3(h1(q),h1(q+1u),h1(q+2u))-.5)*.028*(1.-far*.4));float fr=.10+.75*pow(1.-abs(dot(d,n)),4.);vec3 G=skyc(R)*1.3;for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-wp;float L2=dot(l,l);float k=max(dot(R,l)/sqrt(L2),0.);float w2=clamp(Lp[i].w*Lp[i].w*.35/L2,2e-5,.2);G+=Lc[i].rgb/(L2)*exp(-(1.-k)/w2)*4.5;}E+=G*fr*mix(1.,m,.4);}}
    E*=awake*(.25+.75*glow.a);
    /* the show in the windows, when the whole city plays along */
    if(mood.y>0.&&st.x<3.5&&abs(n.y)<.5){float row=floor(cu.y)/st.w,ph=fract(mood.x-h1(s+21u)*.0);float wv=.5+.5*sin((y*.045-mood.x*TAU)+wp.x*.012);E*=mix(1.,.35+2.6*wv*wv*wv,mood.y);}
    float street=exp(-y/13.);vec3 I=glow.rgb*(street*.62+.018)*(.2+.8*glow.a)+vec3(.010,.013,.024)*(1.+n.y*1.4);I+=lit(wp,n,.12)*mix(.30,1.,smoothstep(0.,70.,y+(n.y>.5?30.:0.)));
    o=vec4(haze(A*I+E,D,d),1.);}`);
  /* streets, snow, and our side of the river */
  pGround=program('ground',`out vec3 wp;uniform vec4 R;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1);wp=vec3(mix(R.x,R.z,c.x),0.,mix(R.y,R.w,c.y));gl_Position=VP*vec4(wp,1.);}`,
  LIGHT+`in vec3 wp;out vec4 o;void main(){vec3 d=wp-cam.xyz;float D=length(d);d/=D;vec2 p=wp.xz;bool ours=p.y>-60.;vec3 A,I=vec3(.010,.013,.022);float wet=0.;
   vec2 g=ours?vec2(p.x,p.y-126.):vec2(p.x,p.y-(${(RIVER-38).toFixed(1)}));vec2 cell=vec2(${BX}.,${BZ}.),q=abs(fract(g/cell+.5)-.5)*cell,fw=fwidth(g);float park=ours?smoothstep(118.,112.,p.y):smoothstep(${(RIVER-30).toFixed(1)},${(RIVER-26).toFixed(1)},p.y);
   float w=max(max(fw.x,fw.y),.05),rx=1.-smoothstep(6.6-w,6.6+w,q.x),rz=1.-smoothstep(5.6-w,5.6+w,q.y),road=max(rx,rz)*(1.-park);float walk=max(1.-smoothstep(9.5-w,9.5+w,q.x),1.-smoothstep(8.5-w,8.5+w,q.y))*(1.-park);
   float sn=fbm(p*.16),fine=vn(p*2.3)*.5+vn(p*7.1)*.5;A=mix(vec3(.60,.66,.78)*(.72+.3*sn+.10*fine),vec3(.30,.31,.34),walk*.55);A=mix(A,vec3(.055,.056,.06)+.16*smoothstep(.52,.75,sn+.12*fine)*vec3(.9,.95,1.),road);wet=road*(1.-smoothstep(.5,.7,sn));
   float pool=0.;{float a=mod(p.y+13.,26.)-13.,b=mod(p.x+14.,28.)-14.;pool=rx*(.30+.9*exp(-a*a/62.))+rz*(.30+.9*exp(-b*b/70.));pool+=walk*.35;}
   vec3 street=glow.rgb*(.25+.75*glow.a)*(1.-mood.z);I+=street*(pool*(1.-park)*.55+.018);if(ours){float a=mod(p.x+17.5,35.)-17.5;I+=street*.42*exp(-(a*a+(p.y-6.)*(p.y-6.))/60.)*park;I+=street*.40*exp(-max(118.-p.y,0.)/16.)*park;vec2 t=p-vec2(${TREE.x.toFixed(1)},${TREE.z.toFixed(1)});I+=vec3(1.5,.62,.24)*1.1*exp(-length(t)/17.)*(1.-mood.z);}
   else I+=street*park*.7*exp(-abs(p.y-(${(RIVER-6).toFixed(1)}))/7.);
   vec3 n=normalize(vec3((vn(p*.55)-.5)*.35,1.,(vn(p*.55+9.)-.5)*.35));vec3 F=lit(wp,n,.2)*mix(.38,1.,max(park,smoothstep(120.,600.,D)*.3));vec3 c=A*(I+F);
   if(wet>0.01){vec3 R=reflect(d,normalize(n+vec3(0.,3.,0.)));vec3 G=vec3(0);for(int i=0;i<4;i++){vec3 l=normalize(Lp[i].xyz-wp);G+=Lc[i].rgb/dot(Lp[i].xyz-wp,Lp[i].xyz-wp)*exp((dot(R,l)-1.)*60.);}c+=(G*2.+skyc(R)+street*.12)*wet*.25*(.1+.9*pow(1.-abs(d.y),4.));}
   o=vec4(haze(c,D,d),1.);}`);
  /* the river: the whole show once more, upside down and shaken */
  pWater=program('water',`out vec3 wp;uniform vec4 R;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1);wp=vec3(mix(R.x,R.z,c.x),${WATER.toFixed(2)},mix(R.y,R.w,c.y));gl_Position=VP*vec4(wp,1.);}`,
  LIGHT+`in vec3 wp;uniform sampler2D refl;uniform vec2 res;out vec4 o;
   vec2 slope(vec2 p,float t){vec2 s=vec2(0);float a=1.;mat2 m=mat2(.8,.6,-.6,.8);for(int i=0;i<4;i++){float e=.35;float h=vn(p+t),hx=vn(p+t+vec2(e,0.)),hy=vn(p+t+vec2(0.,e));s+=vec2(hx-h,hy-h)/e*a;p=m*p*2.1+3.7;a*=.62;t*=1.35;}return s;}
   void main(){vec3 d=wp-cam.xyz;float D=length(d);d/=D;float fa=1./(1.+D*D*2.2e-5);vec2 s=slope(wp.xz*vec2(.11,.19),now.y*.42)*.075;vec2 fine=slope(wp.xz*vec2(.6,.95)+31.,now.y*.9)*.05*smoothstep(420.,20.,D);vec3 n=normalize(vec3(s.x+fine.x,1.,s.y+fine.y));
    float c=max(dot(-d,n),0.02),F=.03+.97*pow(1.-c,5.);vec2 uv=gl_FragCoord.xy/res;uv.y=uv.y*.5+.5;float tv=cam.w*now.w*.5,mic=.035+.055*smoothstep(20.,320.,D);vec3 r=vec3(0);float ws=0.;
    /* long streaks: waves tip the mirror mostly towards and away from us */
    float j=h2(ivec2(gl_FragCoord.xy))-.5;for(int i=0;i<9;i++){float f=(float(i)+.5+j*.8)/9.*2.-1.;vec2 u=uv+vec2(n.x*(c*1.6+.012)/(tv*now.z),-(n.z+f*mic)*.5/tv);float w=exp(-f*f*2.2);r+=textureLod(refl,vec2(u.x,clamp(u.y,.002,.998)),1.2+1.3*abs(f)).rgb*w;ws+=w;}r*=1.25/ws;
    vec3 deep=vec3(.0035,.006,.012)+glow.rgb*.004+lit(wp,vec3(0.,1.,0.),0.)*vec3(.02,.03,.04);vec3 G=vec3(0);vec3 R=reflect(d,n);for(int i=0;i<4;i++){vec3 l=Lp[i].xyz-wp;float L2=dot(l,l);G+=Lc[i].rgb/L2*exp((dot(R,l)/sqrt(L2)-1.)*420.)*1.3;}
    o=vec4(haze(mix(deep,r,F)+G*F,D,d),1.);}`);
  /* everything that is just a point of light */
  pLamp=program('lamps',`layout(location=0) in vec3 p;layout(location=1) in vec3 c;layout(location=2) in vec2 k;out vec4 col;out float soft;uniform float gain;void main(){vec3 q=p,C=c;float ph=k.y,sz=.42;
    if(k.x>.5&&k.x<1.5){float dir=c.x,sp=(7.+8.*h1(uint(ph*9999.)))*dir,L=c.y<.5?1500.:c.y<1.5?3200.:590.;float a=fract(ph+now.y*sp/L);vec3 ax=c.y<.5?vec3(0.,0.,-1.):c.y<1.5?vec3(1.,0.,0.):vec3(0.,0.,-1.);q+=ax*a*L;float f=dot(normalize(cam.xyz-q),ax*dir);C=f>0.?vec3(5.,5.4,6.4)*(.35+2.4*f*f*f):vec3(5.4,.32,.18)*(.4+.6*-f);C*=smoothstep(0.,.02,a)*smoothstep(1.,.98,a);sz=.34;}
    else if(k.x>1.5&&k.x<2.5){C*=smoothstep(.55,1.,sin(now.y*2.4+ph*6.28));sz=.6;}
    else if(k.x>2.5&&k.x<3.5){float wv=.5+.5*sin(mood.x*TAU-ph*22.);C*=mix(1.,.25+3.*wv*wv,mood.y);sz=.5;}
    else if(k.x>3.5&&k.x<4.5){C*=.35+.9*smoothstep(.2,1.,sin(now.y*(.7+ph*1.6)+ph*40.)*.5+.5);sz=.16;}
    else if(k.x>4.5)sz=1.1;
    if(lens.z>.5)q.y=2.*lens.w-q.y;vec4 v=VP*vec4(q,1.);gl_Position=v;if(k.x<2.5||k.x>2.9)C*=(k.x>3.5?1.:.25+.75*glow.a)*(1.-mood.z*step(h1(uint(abs(p.x)*3.+abs(p.z)*7.)),mood.z*1.02));
    float d=distance(q,cam.xyz),w0=sz/(max(d,.5)*cam.w),b=lens.y*abs(d-lens.x)/max(d,.3),w=sqrt(w0*w0+b*b+.5);gl_PointSize=min(w*2.,150.);soft=smoothstep(1.5,5.,b);col=vec4(C*gain*sqrt(w0*w0/(w*w))*mix(1.,sqrt(w0*w0/(w*w)),step(1.,b))*2.1*exp(-d*air.a*.55),1.);}`,DISC);
  pSky=program('sky',`out vec3 d;void main(){vec2 c=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;vec4 a=IVP*vec4(c,1.,1.);d=a.xyz/a.w-cam.xyz;gl_Position=vec4(c,.99999,1.);}`,
  LIGHT+`in vec3 d;out vec4 o;void main(){vec3 r=normalize(d);if(lens.z>.5)r.y=abs(r.y);vec3 c=skyc(r);
    if(r.y>.02){vec3 q=r*420.;ivec3 i=ivec3(floor(q));uint s=uint(i.x)*73856093u^uint(i.y)*19349663u^uint(i.z)*83492791u;float h=h1(s);if(h>.9965){vec3 f=fract(q)-.5;c+=vec3(.75,.85,1.)*.10*smoothstep(.45,.0,length(f))*(.3+.7*h1(s+1u))*smoothstep(.02,.35,r.y)*(1.-mood.w);}
     /* thin cloud, lit from below by the city and by whatever has just gone off */
     vec2 p=(cam.xz+r.xz/r.y*900.)*.0011+now.y*.0016;float cl0=fbm(p*1.7)*.65+fbm(p*4.6+4.)*.35,k=smoothstep(.42,.80,cl0+mood.w*.22)*smoothstep(.02,.16,r.y)*(.35+mood.w*.65);vec3 at=cam.xyz+r*(900./r.y),L=glow.rgb*.013+vec3(.004,.005,.010);for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-at;L+=Lc[i].rgb/(dot(l,l)+60000.)*.42;}c=mix(c,L*(.5+.9*cl0)+c*.25,k);}
    vec3 g=vec3(0);for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-cam.xyz;float t=max(dot(l,r),0.);vec3 q=l-r*t;g+=Lc[i].rgb*.012/(dot(q,q)+5000.);}o=vec4(c+g,1.);}`);
  pSnow=program('snow',LIGHT+`uniform float size;out vec4 col;out float soft;void main(){uint i=uint(gl_VertexID);vec3 r=vec3(h1(i*5u),h1(i*5u+1u),h1(i*5u+2u));float sp=.7+.6*h1(i*5u+3u);vec3 q=r*size;q.y-=now.y*1.15*sp;q.xz+=wind.xz*now.y*.45*sp+vec2(sin(now.y*.9*sp+r.x*40.),cos(now.y*.8*sp+r.z*40.))*.35;
    vec3 b=cam.xyz-size*.5;q=b+mod(q-b,size);float d=distance(q,cam.xyz);vec4 v=VP*vec4(q,1.);gl_Position=v;float w0=.011*(.6+.9*h1(i*5u+4u))/(max(d,.05)*cam.w),c=lens.y*abs(d-lens.x)/max(d,.12),w=sqrt(w0*w0+c*c*.45+.35);if(v.w<.06||q.y<0.)gl_Position=vec4(2.,2.,2.,1.);
    gl_PointSize=min(w*2.,90.);soft=smoothstep(1.5,5.,c)*.7;vec3 L=vec3(.05,.06,.085)+glow.rgb*.10*exp(-max(q.y,0.)/16.)*glow.a+lit(q,normalize(cam.xyz-q),.8)*1.1;float e=smoothstep(size*.5,size*.34,d);col=vec4(L*e*wind.w*min(w0*w0/(w*w)*2.2,1.)*1.5,1.);}`,DISC);
}
function drawBuildings(){gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.disable(gl.BLEND);gl.bindVertexArray(bldM.vao);pBld.use().t('rooms',0,rooms,gl.TEXTURE_2D_ARRAY);gl.drawArraysInstanced(gl.TRIANGLES,0,30,bldM.n)}
function drawLamps(gain=1){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);gl.bindVertexArray(lampM.vao);pLamp.use().f('gain',gain);gl.drawArrays(gl.POINTS,0,lampM.n)}
function drawGround(){gl.bindVertexArray(NOTHING);gl.disable(gl.BLEND);gl.depthMask(true);pGround.use();pGround.f('R',-2600,RIVER,2600,-2700);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);pGround.f('R',-2600,900,2600,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
function drawWater(refl,w,h){gl.bindVertexArray(NOTHING);gl.disable(gl.BLEND);gl.depthMask(true);pWater.use().t('refl',0,refl.tex);pWater.f('res',w,h).f('R',-2600,0,2600,RIVER);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
function drawSky(){gl.bindVertexArray(NOTHING);gl.disable(gl.BLEND);gl.depthMask(false);pSky.use();gl.drawArrays(gl.TRIANGLES,0,3)}
function drawSnow(n=5200,size=46){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);gl.bindVertexArray(NOTHING);pSnow.use().f('size',size);gl.drawArrays(gl.POINTS,0,n)}
