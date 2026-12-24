/* what the lens and the film do to the light: glow, blur, exposure, colour, grain */
let pDown,pUp,pEnd,pBlur,pCopy;
function makePost(){
  pDown=program('down',FULL,`in vec2 uv;uniform sampler2D src;uniform vec2 px;uniform float first;out vec4 o;vec3 s(float x,float y){return min(textureLod(src,uv+vec2(x,y)*px,0.).rgb,vec3(60.));}
   void main(){vec3 a=s(-2.,2.),b=s(0.,2.),c=s(2.,2.),d=s(-2.,0.),e=s(0.,0.),f=s(2.,0.),g=s(-2.,-2.),h=s(0.,-2.),i=s(2.,-2.),j=s(-1.,1.),k=s(1.,1.),l=s(-1.,-1.),m=s(1.,-1.);
    vec3 r=e*.125+(a+c+g+i)*.03125+(b+d+f+h)*.0625+(j+k+l+m)*.125;o=vec4(r,1.);}`);
  pUp=program('up',FULL,`in vec2 uv;uniform sampler2D src;uniform vec2 px;uniform float k;out vec4 o;void main(){vec3 r=vec3(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)r+=textureLod(src,uv+vec2(x,y)*px,0.).rgb*float((2-abs(x))*(2-abs(y)));o=vec4(r/16.*k,1.);}`);
  /* a round blur, like a wide open lens gives */
  pBlur=program('blur',FULL,`in vec2 uv;uniform sampler2D src;uniform vec2 px;out vec4 o;void main(){vec3 r=vec3(0);float w=0.,a=h2(ivec2(gl_FragCoord.xy))*TAU;for(int i=0;i<44;i++){float f=sqrt((float(i)+.5)/44.);a+=2.3999632;vec3 c=min(textureLod(src,uv+vec2(cos(a),sin(a))*f*px,0.).rgb,vec3(40.));r+=c;w+=1.;}o=vec4(r/w,1.);}`);
  pCopy=program('copy',FULL,`in vec2 uv;uniform sampler2D src;out vec4 o;void main(){o=vec4(textureLod(src,uv,0.).rgb,1.);}`);
  pEnd=program('end',FULL,`in vec2 uv;uniform sampler2D src,glare;uniform vec4 grade,fx,fade;uniform float expo,bloom,box;out vec4 o;
   const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
   vec3 film(vec3 v){v=A*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(B*v,0.,1.);}
   void main(){vec2 c=uv-.5;float r2=dot(c*vec2(now.z,1.),c*vec2(now.z,1.))/(.25+.25*now.z*now.z);vec2 ca=c*r2*fx.z;vec3 h=vec3(textureLod(src,uv+ca,0.).r,textureLod(src,uv,0.).g,textureLod(src,uv-ca,0.).b),g=textureLod(glare,uv,0.).rgb;
    h=mix(h,g,bloom);h*=expo*mix(1.,smoothstep(1.35,.15,r2),fx.x);
    h*=mix(vec3(1.),vec3(1.10,1.,.86),grade.z);h=film(h);float l=dot(h,vec3(.2126,.7152,.0722));h=mix(vec3(l),h,grade.x);h=mix(h,h*h*(3.-2.*h),grade.y);h=h*(1.-grade.w)+grade.w*vec3(.030,.040,.066);
    h=pow(max(h,0.),vec3(1./2.2));uvec2 q=uvec2(gl_FragCoord.xy);uint s=q.x*1973u+q.y*9277u+uint(now.x*24.)*26699u;float n=h1(s)+h1(s+1u)-1.;h+=n*fx.y*(1.-.55*l);
    h=mix(h,fade.rgb,fade.a);if(box>0.){float asp=now.z,hh=asp/box*.5;h*=smoothstep(hh+.0015,hh-.0015,abs(c.y));}o=vec4(h,1.);}`);
}
let RT=null;
function sizeRT(w,h,ms){if(RT&&RT.w==w&&RT.h==h)return;if(RT){RT.main.free();RT.back.free();RT.refl.free();RT.chain.forEach(t=>t.free())}
  RT={w,h,main:target(w,h,{depth:1,ms}),back:target(w>>1,h>>1,{half:1}),refl:target(w>>1,h>>1,{depth:1,mips:1}),chain:[]};let a=w>>1,b=h>>1;for(let i=0;i<7&&Math.min(a,b)>3;i++){RT.chain.push(target(a,b,{half:1}));a>>=1;b>>=1}}
/* put a blur over everything drawn so far, for the shots where somebody is close and sharp */
function blurBehind(px){RT.main.settle();gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);RT.back.on();pBlur.use().t('src',0,RT.main.tex).f('px',px/RT.w,px/RT.h);full();RT.main.on();pUp.use().t('src',0,RT.back.tex).f('px',1.6/RT.back.w,1.6/RT.back.h).f('k',1);full();gl.enable(gl.DEPTH_TEST)}
function finish(L){const R=RT;R.main.settle();if(window.DEBUG=='refl'){gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);pCopy.use().t('src',0,R.refl.tex);full();return}gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.depthMask(false);let src=R.main;pDown.use();
  for(const t of R.chain){t.on();pDown.t('src',0,src.tex).f('px',1/src.w,1/src.h);full();src=t}
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);pUp.use();for(let i=R.chain.length-1;i>0;i--){const a=R.chain[i],b=R.chain[i-1];b.on();pUp.t('src',0,a.tex).f('px',1/a.w,1/a.h).f('k',i>3?1.0:.92);full()}gl.disable(gl.BLEND);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);const g=L.grade,f=L.fx,d=L.fade;pEnd.use().t('src',0,R.main.tex).t('glare',1,R.chain[0].tex).f('expo',L.expo).f('bloom',L.bloom).f('box',L.box).f('grade',...g).f('fx',...f).f('fade',...d);full()}
