/* small tools: numbers, vectors, matrices, repeatable chance */
const TAU=Math.PI*2,cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},
  smoother=x=>{x=cl(x);return x*x*x*(x*(x*6-15)+10)},hexc=h=>{const n=parseInt(h.slice(1),16),f=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4};return[f(n>>16),f(n>>8&255),f(n&255)]};

/* the same dice in JS and in the shaders, so that the camera can ride a spark that only exists on the graphics card */
const hash=x=>{x=(Math.imul(x|0,747796405)+2891336453)>>>0;x=Math.imul(((x>>>((x>>>28)+4))^x)>>>0,277803737)>>>0;return((x>>>22)^x)>>>0},
  hf=x=>(hash(x)&0xffffff)/16777216,
  dice=seed=>{let s=hash(seed*7919+13);return(a=1,b)=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;const r=((t^(t>>>14))>>>0)/4294967296;return b===undefined?r*a:a+r*(b-a)}};

const V={add:(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul:(a,k)=>[a[0]*k,a[1]*k,a[2]*k],
  mad:(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],dot:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],len:a=>Math.hypot(a[0],a[1],a[2]),
  norm:a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]},cross:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],
  lerp:(a,b,k)=>a.map((x,i)=>x+(b[i]-x)*k)};

const M={ // column major
  mul(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o},
  proj(fovy,asp,n,f){const t=1/Math.tan(fovy/2);return new Float32Array([t/asp,0,0,0,0,t,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0])},
  look(eye,at,up){const z=V.norm(V.sub(eye,at)),x=V.norm(V.cross(up,z)),y=V.cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-V.dot(x,eye),-V.dot(y,eye),-V.dot(z,eye),1])},
  inv(m){const a=m,o=new Float32Array(16),b=[];const s0=a[0]*a[5]-a[4]*a[1],s1=a[0]*a[6]-a[4]*a[2],s2=a[0]*a[7]-a[4]*a[3],s3=a[1]*a[6]-a[5]*a[2],s4=a[1]*a[7]-a[5]*a[3],s5=a[2]*a[7]-a[6]*a[3],
    c5=a[10]*a[15]-a[14]*a[11],c4=a[9]*a[15]-a[13]*a[11],c3=a[9]*a[14]-a[13]*a[10],c2=a[8]*a[15]-a[12]*a[11],c1=a[8]*a[14]-a[12]*a[10],c0=a[8]*a[13]-a[12]*a[9],d=1/(s0*c5-s1*c4+s2*c3+s3*c2-s4*c1+s5*c0);
    o[0]=(a[5]*c5-a[6]*c4+a[7]*c3)*d;o[1]=(-a[1]*c5+a[2]*c4-a[3]*c3)*d;o[2]=(a[13]*s5-a[14]*s4+a[15]*s3)*d;o[3]=(-a[9]*s5+a[10]*s4-a[11]*s3)*d;
    o[4]=(-a[4]*c5+a[6]*c2-a[7]*c1)*d;o[5]=(a[0]*c5-a[2]*c2+a[3]*c1)*d;o[6]=(-a[12]*s5+a[14]*s2-a[15]*s1)*d;o[7]=(a[8]*s5-a[10]*s2+a[11]*s1)*d;
    o[8]=(a[4]*c4-a[5]*c2+a[7]*c0)*d;o[9]=(-a[0]*c4+a[1]*c2-a[3]*c0)*d;o[10]=(a[12]*s4-a[13]*s2+a[15]*s0)*d;o[11]=(-a[8]*s4+a[9]*s2-a[11]*s0)*d;
    o[12]=(-a[4]*c3+a[5]*c1-a[6]*c0)*d;o[13]=(a[0]*c3-a[1]*c1+a[2]*c0)*d;o[14]=(-a[12]*s3+a[13]*s1-a[14]*s0)*d;o[15]=(a[8]*s3-a[9]*s1+a[10]*s0)*d;return o}};

/* smooth wandering, for a camera held by a person */
const wob=(x,s=0)=>{const i=Math.floor(x),f=x-i,a=hf(i*31+s*977)*2-1,b=hf((i+1)*31+s*977)*2-1;return a+(b-a)*f*f*(3-2*f)};
/* a curve through points: keys are [time, value, ease?] and values are numbers or lists */
function track(keys,t){let i=0;while(i<keys.length-1&&t>=keys[i+1][0])i++;const a=keys[i],b=keys[i+1];if(!b||t<=a[0])return a[1];
  let k=(t-a[0])/(b[0]-a[0]);const e=b[2]||'s';k=e=='l'?k:e=='i'?k*k:e=='o'?1-(1-k)*(1-k):e=='x'?smoother(k):e=='c'?0:k*k*(3-2*k);
  if(e=='m'){k=(t-a[0])/(b[0]-a[0]);const p=keys[i-1]||a,n=keys[i+2]||b,f=(p,a,b,n)=>.5*(2*a+(b-p)*k+(2*p-5*a+4*b-n)*k*k+(3*a-p-3*b+n)*k*k*k);return typeof a[1]=='number'?f(p[1],a[1],b[1],n[1]):a[1].map((v,j)=>f(p[1][j],v,b[1][j],n[1][j]))}
  return typeof a[1]=='number'?lerp(a[1],b[1],k):V.lerp(a[1],b[1],k)}
