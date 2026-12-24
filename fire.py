# fire.py : fireworks worked out spark by spark, and drawn as the streaks they leave on film
import numpy as np,ctypes,os,math
_l=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fx.so'));FP=np.ctypeslib.ndpointer(np.float32,flags='C_CONTIGUOUS')
_l.streaks.argtypes=[FP,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,FP,ctypes.c_int];_l.discs.argtypes=[FP,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,FP,ctypes.c_int]
INK={'gold':(1.,.50,.15),'amber':(1.,.34,.07),'white':(1.,.88,.72),'silver':(.80,.90,1.),'red':(1.,.06,.04),'green':(.10,1.,.22),'blue':(.10,.22,1.),'violet':(.55,.12,1.),'pink':(1.,.18,.42),'aqua':(.08,.80,.95),'lemon':(1.,.80,.20)}
WIND=np.array([1.6,.0,0.])
def sphere(n,r):i=np.arange(n)+.5;z=1-2*i/n;a=i*2.39996+r.random()*6;q=np.sqrt(1-z*z);d=np.stack([np.cos(a)*q,np.sin(a)*q,z],1)+r.normal(0,.045,(n,3));return d/np.linalg.norm(d,axis=1,keepdims=True)
KIND={'peony':dict(n=230,R=62,k=1.9,life=1.9,shed=0,tau=.10),'chrys':dict(n=210,R=78,k=1.45,life=2.4,shed=26,crumb=.7,tau=.34),'willow':dict(n=130,R=84,k=1.1,life=4.8,shed=80,crumb=1.7,g=1.1,tau=1.15),'kamuro':dict(n=250,R=112,k=1.15,life=5.6,shed=110,crumb=1.9,g=1.0,tau=1.0),'palm':dict(n=16,R=92,k=1.,life=2.8,shed=240,crumb=1.1,size=1.8,tau=.9),'cross':dict(n=120,R=66,k=1.5,life=2.2,shed=16,crumb=.5,tau=.18)}
class Shell:
    def __init__(s,t,kind,p,c='gold',c2=None,big=1.,seed=1,dirs=None,rise=2.6,**o):
        s.t=t;K={**dict(size=1.,g=1.,crumb=.8),**KIND[kind],**o};s.K=K;s.p=np.array(p,float);r=np.random.default_rng(seed);s.r=r;s.d=sphere(K['n'],r) if dirs is None else np.array(dirs,float);n=len(s.d);s.R=K['R']*big;s.sp=1+.12*(r.random(n)-.5);s.lf=K['life']*(.84+.32*r.random(n))*math.sqrt(big);s.c=np.array(INK[c]);s.c2=np.array(INK[c2 or c]);s.rise=rise;s.gold=kind in('willow','kamuro','palm')
        m=K['shed'];s.te=np.sort(r.random((n,m)),1)**.85 if m else None;s.jit=r.normal(0,1,(n,m,3)) if m else None;s.cl=r.random((n,m)) if m else None;s.fl=r.random((n,m)) if m else None
    def at(s,t,i=slice(None)):
        k=s.K['k'];t=np.maximum(np.asarray(t,float),0);e=np.exp(-k*t);v=s.d[i]*(s.sp[i]*s.R*k)[...,None];u=(1-e)/k;vt=np.array([WIND[0],WIND[1],-9.8*s.K['g']/max(k,.6)]);return s.p+v*u[...,None]+vt*(t-u)[...,None]
    def light(s,w):
        """how brightly it lights the world, and from where"""
        t=w-s.t
        if t<0 or t>s.K['life']*1.25:return None
        f=math.exp(-t*11)*2.6;b=min(1,t*8)*max(0,1-((t/s.K['life']/1.2))**2);c=s.c*b+np.array([1.,.86,.66])*f;return s.p+np.array([WIND[0]*t,0,-min(26,3.4*t*t*s.K['g'])]),c,s.R*.35
    def draw(s,w,shutter,rng):
        """segments: position a, position b, half width in metres, colour"""
        t=w-s.t;o=[]
        if t<=0:return o
        n=len(s.d);al=t<s.lf
        # the thread of light every spark draws behind itself: bright at the head, ember red at the end
        tau=s.K.get('tau',0)*(.75+.5*(np.arange(n)*.618%1));
        if tau.any():
            m=15;a_=np.linspace(0,1,m+1)**1.5*3.1;A_=np.minimum(a_[None]*tau[:,None],0+t);te=t-A_;dead=np.maximum(0,t-s.lf)[:,None];live=te<s.lf[:,None];P_=np.stack([s.at(te[:,j]) for j in range(m+1)],1);dr=np.random.default_rng(7).normal(0,1,(n,3));P_=P_+np.stack([WIND[0]*.6*A_,0*A_,-1.5*s.K['g']*A_*(1+.38*A_)],-1)+dr[:,None]*(.10*A_)[...,None]
            I=np.exp(-A_/tau[:,None])*live*np.clip((1.12-t/(s.lf*1.12))/.30,0,1)[:,None];Im=.5*(I[:,1:]+I[:,:-1])*(A_[:,1:]-A_[:,:-1]>1e-4);q=Im>.012
            if q.any():
                x=(A_[:,1:]/tau[:,None]/3.1)[q][:,None];tw=(.72+.56*rng.random((n,m)))[q][:,None];warm=np.array([1.,.30,.06]);c=(s.c*(1-x)+(warm*.6+s.c*.4)*x)*(1+1.4*math.exp(-t*5));o.append((P_[:,1:][q],P_[:,:-1][q],np.full(int(q.sum()),(.13 if s.gold else .11)*s.K['size'])*(1+.8*x[:,0]),c*Im[q][:,None]*tw*(1.05 if s.gold else .95)))
        if al.any():
            i=np.where(al)[0];tt=np.full(len(i),t);a=s.at(tt-min(shutter,t),i);b=s.at(tt,i);age=t/s.lf[i];mix=np.clip((age-.55)/.2,0,1)[:,None];c=s.c*(1-mix)+s.c2*mix;hot=math.exp(-t*7);c=c*(1-hot*.8)+np.array([1.,.92,.8])*hot*1.6;I=(np.clip((1-age)/.22,0,1)*(1+2.2*math.exp(-t*4)))*(.75+.5*rng.random(len(i)));w0=.26*s.K['size'];o.append((a,b,np.full(len(i),w0),c*I[:,None]*(1.5 if s.gold else 3.0)))
        if s.te is not None:
            te=s.te*np.minimum(s.lf[:,None],99);A=t-te;cl=s.K['crumb']*(.4+1.0*s.cl);ok=(A>0)&(A<cl)
            if ok.any():
                i,j=np.where(ok);age=A[i,j];p0=s.at(te[i,j],i);p1=s.at(te[i,j]+.03,i);v=(p1-p0)/.03;drag=(1-np.exp(-5*age))/5
                def pos(ag):return p0+v*(.55*(1-np.exp(-5*ag))/5)[:,None]+s.jit[i,j]*(.35+.55*ag)[:,None]*(1+s.R*.004)+np.stack([WIND[0]*.6*ag,0*ag,-1.9*s.K['g']*ag*(1+.35*ag)],1)
                a=pos(np.maximum(age-shutter,0));b=pos(age);f=1-age/cl[i,j];tw=np.where(rng.random(len(i))<.30+.5*f,1.,.12);c=np.array([1.,.26,.05])*(1-f[:,None])+(s.c*.55+np.array([1.,.70,.34])*.45)*f[:,None];o.append((a,b,np.full(len(i),.085*s.K['size']),c*(f*f*tw*1.25)[:,None]))
        return o
def rising(s,w,shutter,rng,frm):
    """the thread of light on its way up"""
    S=w-s.t+s.rise
    if S<0 or S>s.rise+1.2:return []
    frm=np.array(frm,float);f=lambda u:frm+(s.p-frm)*np.stack([np.clip(u/s.rise,0,1)*.4+.6*(1-(1-np.clip(u/s.rise,0,1))**2)]*2+[1-(1-np.clip(u/s.rise,0,1))**2],-1)
    n=320;u=rng.random(n)*min(S,s.rise);age=S-u;L=.25+1.1*rng.random(n)**2;ok=age<L;u,age,L=u[ok],age[ok],L[ok];q=f(u)+rng.normal(0,1,(len(u),3))*(.10+.8*age)[:,None]+np.stack([age*0,age*0,-2.5*age*age-1.*age],1);b=(1-age/L)**2;o=[(q,q+np.array([0,0,.05]),np.full(len(u),.10),np.array([1.,.55,.2])*b[:,None]*1.4)]
    if S<s.rise:h=f(np.array([max(0,S-shutter),S]));o.append((h[:1],h[1:],np.array([.24]),np.array([[1.,.8,.5]])*6))
    return o
def project(P,p,W,H):
    q=np.c_[p,np.ones(len(p))]@P.T;w=q[:,3];return np.stack([(q[:,0]/w*.5+.5)*W,(.5-q[:,1]/w*.5)*H],1),w
def paint(segs,P,W,H,z=None,gain=1.,ppm=None,air=.0009):
    """P: the camera as a 4x4 matrix. ppm: pixels per metre at one metre away"""
    im=np.zeros((H,W,3),np.float32)
    for a,b,w,c in segs:
        x0,d0=project(P,a,W,H);x1,d1=project(P,b,W,H);ok=(d0>.5)&(d1>.5)&(x0[:,0]>-60)&(x0[:,0]<W+60)&(x0[:,1]>-60)&(x0[:,1]<H+60)
        if not ok.any():continue
        s=np.c_[x0[ok],x1[ok],w[ok]*ppm/d0[ok],c[ok]*gain*np.exp(-d0[ok]*air)[:,None],d0[ok]].astype(np.float32);s=np.ascontiguousarray(s);L=np.hypot(s[:,2]-s[:,0],s[:,3]-s[:,1]);s[:,5:8]/=np.maximum(1,(L/(2*np.maximum(s[:,4],.45))))[:,None]**.6;_l.streaks(im,z.ctypes.data if z is not None else None,W,H,s,len(s))
    return im
def snowfall(P,cam,W,H,z,ppm,focus,ap,w,shutter,light,n=5200,box=34.,seed=3,ground=0):
    """snowflakes in front of the lens and behind people, soft where the lens is not sharp"""
    r=np.random.default_rng(seed);u=r.random((n,3))*box;sp=.75+.5*r.random(n);ph=r.random(n)*6.28;cam=np.array(cam)
    def pos(w):
        q=u.copy();q[:,2]-=w*1.05*sp;q[:,0]+=w*.55*sp+np.sin(w*1.1*sp+ph)*.22;q[:,1]+=np.cos(w*.9*sp+ph)*.22;b=cam-box/2;return b+np.mod(q-b,box)
    a=pos(w);b=a+np.stack([.55*sp,0*sp,-1.05*sp],1)*shutter;x0,d0=project(P,a,W,H);x1,d1=project(P,b,W,H);ok=(d0>.25)&(d0<box*.5)&(a[:,2]>ground);im=np.zeros((H,W,3),np.float32);x0,x1,d,sz=x0[ok],x1[ok],d0[ok],(.0035+.005*r.random(n)[ok]);coc=ap*np.abs(d-focus)/d*ppm/focus;R=np.sqrt((sz*ppm/d)**2+coc**2);L=light(a[ok]);e=(1-np.clip((d-box*.3)/(box*.2),0,1))[:,None]
    big=R>2.2;s=np.c_[x0,x1,np.maximum(R*.6,.45),L*e*np.minimum(1,(sz*ppm/d/np.maximum(R,.5))**1.1)[:,None]*1.5,d][~big].astype(np.float32);_l.streaks(im,z.ctypes.data,W,H,np.ascontiguousarray(s),len(s));q=np.c_[(x0+x1)/2,np.minimum(R,H*.05),L*e*np.minimum(1,(sz*ppm/d/R)**1.35)[:,None]*1.7,d][big].astype(np.float32);_l.discs(im,z.ctypes.data,W,H,np.ascontiguousarray(q),len(q));return im
