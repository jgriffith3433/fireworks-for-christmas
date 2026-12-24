// fx.c : light drawn straight into the picture: sparks as the streaks they leave on film, snowflakes as soft discs, all hidden correctly behind people
#include <math.h>
#include <stdlib.h>
// seg: x0 y0 x1 y1 half-width r g b distance. z: how far each pixel is, in metres
void streaks(float*im,const float*z,int W,int H,const float*s,int n){for(int k=0;k<n;k++,s+=9){float x0=s[0],y0=s[1],x1=s[2],y1=s[3],w=s[4]<.45f?.45f:s[4],e=s[4]/w,R=s[5]*e,G=s[6]*e,B=s[7]*e,D=s[8],m=w*3.2f+1;int ax=floorf(fminf(x0,x1)-m),bx=ceilf(fmaxf(x0,x1)+m),ay=floorf(fminf(y0,y1)-m),by=ceilf(fmaxf(y0,y1)+m);if(ax<0)ax=0;if(ay<0)ay=0;if(bx>W-1)bx=W-1;if(by>H-1)by=H-1;float dx=x1-x0,dy=y1-y0,L=dx*dx+dy*dy+1e-6f,c=-.5f/(w*w);
  for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){int i=y*W+x;if(z&&z[i]<D)continue;float px=x+.5f-x0,py=y+.5f-y0,t=(px*dx+py*dy)/L;t=t<0?0:t>1?1:t;float qx=px-t*dx,qy=py-t*dy,q=(qx*qx+qy*qy)*c;if(q<-9)continue;float a=expf(q);im[i*3]+=R*a;im[i*3+1]+=G*a;im[i*3+2]+=B*a;}}}
// disc: x y radius r g b distance. brighter at the rim, the way a lens draws it
void discs(float*im,const float*z,int W,int H,const float*s,int n){for(int k=0;k<n;k++,s+=7){float x0=s[0],y0=s[1],r=s[2]<.7f?.7f:s[2],D=s[6],e=s[2]*s[2]/(r*r);int ax=x0-r-1,bx=x0+r+2,ay=y0-r-1,by=y0+r+2;if(ax<0)ax=0;if(ay<0)ay=0;if(bx>W-1)bx=W-1;if(by>H-1)by=H-1;
  for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){int i=y*W+x;if(z&&z[i]<D)continue;float dx=x+.5f-x0,dy=y+.5f-y0,d=sqrtf(dx*dx+dy*dy);float a=r-d+.5f;a=a<0?0:a>1?1:a;float q=d/r;a*=(r>2.5f?.62f+.38f*q*q:exp(-q*q*1.6f))*e;im[i*3]+=s[3]*a;im[i*3+1]+=s[4]*a;im[i*3+2]+=s[5]*a;}}}
