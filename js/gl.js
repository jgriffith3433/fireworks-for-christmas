/* the graphics card: programs, pictures to draw into, and what every shader knows about the moment */
const cv=document.getElementById('film'),gl=cv.getContext('webgl2',{antialias:false,alpha:false,depth:false,stencil:false,powerPreference:'high-performance',preserveDrawingBuffer:!!window.STILLS});
const HDR=gl&&(gl.getExtension('EXT_color_buffer_float')?1:gl.getExtension('EXT_color_buffer_half_float')?1:0),ANISO=gl&&gl.getExtension('EXT_texture_filter_anisotropic');
if(gl)gl.getExtension('OES_texture_float_linear');

const NL=8;                                                          // how many bursts can light the world at once
const HEAD=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;
#define NL ${NL}
#define TAU 6.2831853
layout(std140) uniform Frame{
  mat4 VP;mat4 IVP;
  vec4 cam;          // xyz where the camera is, w how tall one pixel is at a distance of one metre
  vec4 now;          // x song time, y world time, z aspect, w height of the picture in pixels
  vec4 air;          // rgb haze, a density
  vec4 glow;         // rgb light of the streets, a how awake the city is (0..1)
  vec4 wind;         // xyz, w how much snow
  vec4 lens;         // x focus distance, y how blurred (pixels at infinity), z mirrored (1) or not, w height of the water
  vec4 right;vec4 up;vec4 mood; // mood: x lightshow phase, y lightshow amount, z blackout, w clouds
  vec4 Lp[NL];       // where a burst is, w its size
  vec4 Lc[NL];       // its light
  vec4 SH[9];        // the whole sky as seen by a face
};
uint uh(uint x){x=x*747796405u+2891336453u;x=((x>>((x>>28u)+4u))^x)*277803737u;return(x>>22u)^x;}
float h1(uint x){return float(uh(x)&0xffffffu)/16777216.;}
float h2(ivec2 p){return h1(uint(p.x)*73856093u^uint(p.y)*19349663u);}
float vn(vec2 p){ivec2 i=ivec2(floor(p));vec2 f=p-vec2(i);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+ivec2(1,0)),f.x),mix(h2(i+ivec2(0,1)),h2(i+ivec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+vec2(17.3,9.1);a*=.5;}return s;}
float sat(float x){return clamp(x,0.,1.);}
`;
const LIGHT=`
/* the sky at night, with whatever is going off in it */
vec3 skyc(vec3 d){float h=max(d.y,0.);vec3 c=mix(vec3(.030,.034,.062),vec3(.0035,.005,.014),1.-exp(-h*4.5));c+=air.rgb*exp(-h*7.)*1.15;return c;}
vec3 haze(vec3 c,float dist,vec3 d){float y=max(cam.y,0.)*.0045,k=dist*air.a*exp(-y)*(d.y>.001||d.y<-.001?(1.-exp(-max(d.y*dist*.0045,-6.)))/max(abs(d.y*dist*.0045),1e-4)*sign(d.y):1.);
  float f=1.-exp(-max(k,0.));vec3 hc=air.rgb*1.1+vec3(.004,.005,.010);for(int i=0;i<4;i++){vec3 o=Lp[i].xyz-cam.xyz;float t=clamp(dot(o,d),0.,dist);vec3 q=o-d*t;hc+=Lc[i].rgb*.05/(dot(q,q)+9000.);}return mix(c,hc,f);}
vec3 lit(vec3 p,vec3 n,float wrap){vec3 s=vec3(0);for(int i=0;i<NL;i++){vec3 l=Lp[i].xyz-p;float d2=dot(l,l);float k=(dot(n,l)/sqrt(d2)+wrap)/(1.+wrap);s+=Lc[i].rgb*max(k,0.)/(d2+Lp[i].w*Lp[i].w);}return s;}
`;
const ubo=gl&&gl.createBuffer(),FRAME=new Float32Array(16*2+4*9+NL*8+36);
if(gl){gl.bindBuffer(gl.UNIFORM_BUFFER,ubo);gl.bufferData(gl.UNIFORM_BUFFER,FRAME.byteLength,gl.DYNAMIC_DRAW);gl.bindBufferBase(gl.UNIFORM_BUFFER,0,ubo)}
function sendFrame(){gl.bindBuffer(gl.UNIFORM_BUFFER,ubo);gl.bufferSubData(gl.UNIFORM_BUFFER,0,FRAME)}

const PROGS=[];
/* programs are handed to the driver all at once and only asked about later, so the loading bar can move */
function program(name,vs,fs){const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,HEAD+s);gl.compileShader(o);return o},p=gl.createProgram(),a=mk(gl.VERTEX_SHADER,vs),b=mk(gl.FRAGMENT_SHADER,fs);gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p);
  const loc={},o={name,p,ready:0,done(){if(o.ready)return 1;if(!gl.getProgramParameter(p,gl.LINK_STATUS)){const e=(gl.getShaderInfoLog(a)||'')+(gl.getShaderInfoLog(b)||'')+(gl.getProgramInfoLog(p)||'');throw new Error(name+': '+e.slice(0,900))}
      const i=gl.getUniformBlockIndex(p,'Frame');if(i!=gl.INVALID_INDEX)gl.uniformBlockBinding(p,i,0);return o.ready=1},
    use(){o.done();gl.useProgram(p);return o},at:n=>n in loc?loc[n]:loc[n]=gl.getUniformLocation(p,n),
    f(n,...v){const l=o.at(n);if(l)gl['uniform'+v.length+'f'](l,...v);return o},i(n,v){const l=o.at(n);if(l)gl.uniform1i(l,v);return o},
    t(n,unit,tex,kind){gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(kind||gl.TEXTURE_2D,tex);return o.i(n,unit)}};PROGS.push(o);return o}

/* somewhere to draw: colour (with room for very bright light) and, if asked, depth */
function target(w,h,{depth=0,mips=0,half=0,ms=0}={}){w=Math.max(1,w|0);h=Math.max(1,h|0);const t={w,h,fb:gl.createFramebuffer(),tex:gl.createTexture(),mips};const f=HDR?(half?gl.R11F_G11F_B10F:gl.RGBA16F):gl.RGBA8,fm=half&&HDR?gl.RGB:gl.RGBA,ty=HDR?gl.HALF_FLOAT:gl.UNSIGNED_BYTE;
  gl.bindTexture(gl.TEXTURE_2D,t.tex);const lv=mips?Math.floor(Math.log2(Math.max(w,h)))+1:1;gl.texStorage2D(gl.TEXTURE_2D,lv,f,w,h);
  for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,mips?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);
  gl.bindFramebuffer(gl.FRAMEBUFFER,t.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t.tex,0);
  if(depth){t.db=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,t.db);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,t.db)}
  /* many samples for each pixel: clean edges on rooftops and people */
  if(ms){const S=Math.min(ms,gl.getInternalformatParameter(gl.RENDERBUFFER,f,gl.SAMPLES)[0]||0);if(S>1){t.ms=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,t.ms);const c=gl.createRenderbuffer(),d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,c);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,S,f,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,c);
    gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,S,gl.DEPTH_COMPONENT24,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);t.rb=[c,d];if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!=gl.FRAMEBUFFER_COMPLETE)t.ms=null}}
  t.on=()=>{gl.bindFramebuffer(gl.FRAMEBUFFER,t.ms||t.fb);gl.viewport(0,0,w,h);return t};
  t.settle=()=>{if(t.ms){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,t.ms);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,t.fb);gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST)}if(t.mips){gl.bindTexture(gl.TEXTURE_2D,t.tex);gl.generateMipmap(gl.TEXTURE_2D)}};
  t.free=()=>{gl.deleteFramebuffer(t.fb);gl.deleteTexture(t.tex);if(t.db)gl.deleteRenderbuffer(t.db);if(t.ms){gl.deleteFramebuffer(t.ms);t.rb.forEach(r=>gl.deleteRenderbuffer(r))}};return t}

/* geometry. attributes: [location, size, type, normalised, offset], step 1 = once per copy */
function mesh(data,stride,attrs,{index,step=0,vao}={}){const m={vao:vao||gl.createVertexArray(),vb:gl.createBuffer()};gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,m.vb);gl.bufferData(gl.ARRAY_BUFFER,data,typeof data=='number'?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);
  for(const[l,n,ty,nr,off]of attrs){gl.enableVertexAttribArray(l);if(ty==gl.UNSIGNED_INT)gl.vertexAttribIPointer(l,n,ty,stride,off);else gl.vertexAttribPointer(l,n,ty||gl.FLOAT,!!nr,stride,off);gl.vertexAttribDivisor(l,step)}
  if(index){m.ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,m.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,index,gl.STATIC_DRAW);m.n=index.length;m.it=index.BYTES_PER_ELEMENT==4?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT}gl.bindVertexArray(null);return m}
const NOTHING=gl&&gl.createVertexArray();
const FULL=`out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`;
function full(){gl.bindVertexArray(NOTHING);gl.drawArrays(gl.TRIANGLES,0,3)}
function picture(src,{mips=1,srgb=0,wrap=0,flip=0}={}){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,!!flip);gl.texImage2D(gl.TEXTURE_2D,0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,src);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wrap?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wrap?gl.REPEAT:gl.CLAMP_TO_EDGE);if(mips){gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(ANISO)gl.texParameterf(gl.TEXTURE_2D,ANISO.TEXTURE_MAX_ANISOTROPY_EXT,4)}else gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);return t}
