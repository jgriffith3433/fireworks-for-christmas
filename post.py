# post.py : what the lens and the film do: glare, haze, colour, grain
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
def exr(p):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED);return (a[...,:3][...,::-1] if a.ndim==3 else a).astype(np.float32).copy(order='C')
def glare(im,amount=.10,H=720):
    """light spreads in glass: many blurs, each twice as wide"""
    o=np.zeros_like(im);q=im.copy();t=0;h=im.shape[0]
    for i in range(7):
        if min(q.shape[:2])<8:break
        q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.2),(max(1,q.shape[1]//2),max(1,q.shape[0]//2)),interpolation=cv2.INTER_AREA);w=(1.,.9,.8,.7,.6,.5,.4)[i];u=cv2.resize(q,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC);o+=u*w;t+=w
    return im*(1-amount)+o/t*amount*2.2
def smoke(shape,xy,rad,col,seed=1,t=0.,stretch=1.):
    """what a firework leaves behind, lit by itself"""
    h,w=shape;r=np.random.default_rng(seed);n=np.zeros((h,w),np.float32);a=1.
    for k in range(6):
        s=2**(k+1);g=r.random((s+3,int(s*w/h)+3)).astype(np.float32);M=np.float32([[w/(g.shape[1]-3),0,-w/(g.shape[1]-3)*(1+.12*t)],[0,h/(g.shape[0]-3),-h/(g.shape[0]-3)*(1+.05*t)]]);n+=a*cv2.warpAffine(g,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);a*=.55
    n=(n-n.mean())/n.std();yy,xx=np.mgrid[0:h,0:w].astype(np.float32);d=np.sqrt(((xx-xy[0])/rad/stretch)**2+((yy-xy[1])/rad)**2);m=np.clip(1.05-d+.20*n,0,1);m=m*m*(3-2*m)*np.clip(.62+.30*n,0,1.4);return m[...,None]*np.array(col,np.float32)
IN=np.array([[.856627153315983,.0951212405381588,.0482516061458583],[.137318972929847,.761241990602591,.101439036467562],[.11189821299995,.0767994186031903,.811302368396859]]);OUT=np.array([[1.1271005818144368,-.11060664309660323,-.016493938717834573],[-.1413297634984383,1.157823702216272,-.016493938717834257],[-.14132976349843826,-.11060664309660294,1.2519364065950405]])
def agx(x,sat=1.12,power=1.12):
    x=np.maximum(x,0)@IN.T.astype(np.float32);x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/16.5,0,1);x2=x*x;x4=x2*x2;x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;x=np.maximum(x,0)**power;l=(x*np.array([.2126,.7152,.0722],np.float32)).sum(-1,keepdims=True);x=l+(x-l)*sat;x=x@OUT.T.astype(np.float32);return np.clip(x,0,1)
def grade(im,expo=1.,warm=0.,vig=.28,grain=.022,seed=1,sat=1.12,power=1.12,lift=(0,0,0)):
    h,w=im.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);r=((xx/w-.5)**2*1.1+(yy/h-.5)**2*.9);im=im*expo*(1-vig*np.clip(r*2.6,0,1))[...,None]*np.array([1+warm,1.,1-warm],np.float32);o=agx(im,sat,power)
    g=np.random.default_rng(seed).normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.75)*1.6;l=o.mean(-1);o=o+(g*grain*(.35+1.1*np.sqrt(np.clip(l*(1-l),0,1))))[...,None]+np.array(lift,np.float32);return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def save(p,a,q=92):cv2.imwrite(p,a[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,q])
