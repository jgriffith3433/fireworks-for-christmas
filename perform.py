# perform.py : recorded people. Real dancing, cheering, clapping, laid on the beat, handed over softly from one to the next,
# and then everybody's feet put on the ground
import math,random,numpy as np
from mathutils import Quaternion as Q,Vector as V
import actor as A,dance80 as D
BEAT=D.BEAT;beat=D.beat
R0=Q((0,0,1),-math.pi/2)
def mirrored(n):
    """the same movement, the other way round"""
    k=n+'~'
    if k in A._c:return A._c[k]
    c=A.clip(n);arm=next(iter(A._lib.values()))[0];B={b.name:b for b in arm.data.bones};nm=c.names;ix={x:i for i,x in enumerate(nm)};sw=lambda x:x.replace(' L ',' #').replace(' R ',' L ').replace(' #',' R ') if (' L ' in x or ' R ' in x) else x
    inv=lambda q:q*np.array([1,-1,-1,-1.]);W={};Wm={};order=[b.name for b in arm.data.bones if b.name in ix];rest={x:np.array(tuple(R0@B[x].matrix_local.to_quaternion())) for x in order};par={x:(B[x].parent.name if B[x].parent else None) for x in order};q=np.empty_like(c.q)
    q[:]=c.q
    for x in order:p=par[x];W[x]=A.qmul(c.rq.astype(float),c.q[:,ix[x]].astype(float)) if p is None or p not in W else A.qmul(W[p],c.q[:,ix[x]].astype(float))
    fl=np.array([1,1,-1,-1.])
    for x in order:
        s=sw(x)
        if s not in W:s=x
        d=A.qmul(W[s],np.broadcast_to(inv(rest[s]),W[s].shape));Wm[x]=A.qmul(d*fl,np.broadcast_to(rest[x],d.shape))
    r0=np.broadcast_to(np.array(tuple(R0)),c.rq.shape);rq=A.qmul(A.qmul(c.rq.astype(float),inv(r0))*fl,r0)
    for x in order:p=par[x];q[:,ix[x]]=A.qmul(inv(rq),Wm[x]) if p is None or p not in Wm else A.qmul(inv(Wm[p]),Wm[x])
    m=object.__new__(A.Clip);m.__dict__.update(c.__dict__);m.name=k;m.q=q.astype(np.float32);m.q/=np.linalg.norm(m.q,axis=-1,keepdims=True);m.loc=c.loc*np.array([-1,1,1]);m.rq=rq.astype(np.float32);A._c[k]=m;return m
_an={}
def shape(n):
    """hips over time at 30 a second: height, side, heading. And how lively the hands are"""
    if n in _an:return _an[n]
    c=A.clip(n);arm=next(iter(A._lib.values()))[0];ix={x:i for i,x in enumerate(c.names)};pel=c.q[:,ix['Bip01 Pelvis']];g=np.array([tuple(Q(r)@Q(q)@(R0@arm.data.bones['Bip01 Pelvis'].matrix_local.to_quaternion()).inverted()@V((1,0,0))) for r,q in zip(c.rq,pel)]);yaw=np.unwrap(np.arctan2(g[:,1],g[:,0]));_an[n]=(c.loc[:,2].astype(float),c.loc[:,0].astype(float),yaw);return _an[n]
def fit(n,beats,start=None,speeds=(.86,.90,.94,.98,1.02,1.06,1.10,1.14),pick=0,lo=1.2):
    """where in a recording, and how fast, so that its bounce falls on our beat. pick: 0 is the best place, 1 the next best ..."""
    z,x,yw=shape(n);L=len(z)/30.;T=beats*BEAT;o=[];b=np.arange(0,T,1/30.)
    zz=z-np.convolve(np.pad(z,15,'edge'),np.ones(31)/31,'valid')
    for sp in speeds:
        s=lo if start is None else start-.35
        while s+T*sp<L-.4 and (start is None or s<=start+.35):
            u=(s+b*sp)*30;w=np.interp(u,np.arange(len(zz)),zz);t=b/BEAT;am=np.hypot((w*np.cos(math.tau*t)).mean(),(w*np.sin(math.tau*t)).mean())+.001;c1=-(w*np.cos(math.tau*t)).mean();c2=-(w*np.cos(math.pi*t)).mean();r=w.std()+.004;tr=np.interp(u,np.arange(len(yw)),yw);turn=abs(tr-tr.mean()).max();o.append((max(c1,c2*.9)/r-.55*abs(sp-1)-.25*max(0,turn-.9),s,sp));s+=.05
    o.sort(reverse=True);k=[]
    for q in o:
        if all(abs(q[1]-p[1])>1.6 for p in k):k.append(q)
        if len(k)>pick:break
    return (k[min(pick,len(k)-1)][1:] if k else (lo,1.))
def smooth(e):e=max(0.,min(1.,e));return e*e*e*(e*(e*6-15)+10)
def facing(a,p):
    """where the hips look"""
    g=a.rig;W,Pp=g.fk(np.array(p[0]),V([float(v) for v in p[1]]),Q([float(v) for v in p[2]]));d=Pp[g.i['L Thigh']]-Pp[g.i['R Thigh']];return math.atan2(d.y,d.x)
class Perform:
    """segs: [(beat, movement, second in it or None to find one, speed or None), ...]. A '~' at the end of a movement mirrors it. late in beats. stay: how firmly they keep to their spot"""
    def __init__(s,a,segs,late=0.,gain=1.,stay=.75,fade=.90,turn=.8,span=None,pick=0):
        s.a=a;a.rig=getattr(a,'rig',None) or D.Rig(a);s.late=late;s.gain=gain;s.fade=fade;s.S=[];s.M={};s.Y={};segs=sorted(segs,key=lambda x:x[0])
        for i,g in enumerate(segs):
            b,n=g[0],g[1];st=g[2] if len(g)>2 else None;sp=g[3] if len(g)>3 else None;m=bool(n) and n[-1]=='~';n=n.rstrip('~') if n else n;nb=(segs[i+1][0]-b if i+1<len(segs) else (span or 8))
            if n is None:s.S.append((b,None,0,1,np.zeros(3),0));continue
            if (st is None or sp is None) and ('danc' in n or 'cheer' in n or 'm_x' in n):f=fit(n,min(max(nb,3),16),st,pick=pick) ;st=f[0];sp=sp or f[1]
            st=0. if st is None else st;sp=sp or 1.;z,x,yw=shape(n);i0=int(max(0,st*30));i1=int(min(len(z)-1,(st+max(nb,3)*BEAT*sp)*30));c=A.clip(n);ce=c.loc[i0:max(i1,i0+1)].mean(0)
            if m:mirrored(n)
            s.S.append((b,n+('~' if m else ''),st,sp,np.array([-ce[0] if m else ce[0],ce[1],0]),(-1 if m else 1)*yw[i0:max(i1,i0+1)].mean()*turn))
        a.dance=s
    def swing(s,k,b,base):
        """a new movement starts the way the old one was facing, and comes round while they dance on, never faster than somebody turns"""
        if k==0 or s.S[k][1] is None or s.S[k-1][1] is None:return 0.
        bm=s.S[k][0]+.5*s.fade/BEAT
        if k not in s.Y:s.Y[k]=0.;y1=facing(s.a,s.pose(k,bm,base));y0=facing(s.a,s.pose(k-1,bm,base));d=(y0-y1+math.pi)%(2*math.pi)-math.pi;s.Y[k]=d
        d=s.Y[k];return d*(1-smooth((b-bm)*BEAT/(1.0+abs(d)/.95)))
    def pose(s,k,b,base=None):
        a=s.a;b0,n,st,sp,ce,yw=s.S[k]
        if n is None:return base
        yw=yw-s.swing(k,b,base)
        q,l,r=a.raw((0.,n,st+(b-b0)*BEAT*sp,0.),0.);kk=a.leg/(.895 if n[0]=='m' else .923);l=l-ce*kk;z=Q((0,0,1),-yw);l=np.array(z@V(l));l[:2]*=s.stay if hasattr(s,'stay') else .8;r=np.array(tuple(z@Q(r)))
        if s.gain!=1 and base is not None:
            if not hasattr(s,'up'):s.up=[i for i,x in enumerate(a.names) if any(w in x for w in('Spine1','Spine2','Clavicle','UpperArm','Forearm'))]
            q=q.copy();q[s.up]=A.slerp(base[0][s.up],q[s.up],s.gain)
        return q,l,r
    def __call__(s,q,l,r,t):
        b=beat(t)-s.late;k=max([i for i,g in enumerate(s.S) if g[0]<=b] or [0]);o=s.pose(k,b,(q,l,r));u=(b-s.S[k][0])*BEAT/s.fade
        if u<1:
            old=s.pose(k-1,b,(q,l,r)) if k else (q,l,r)
            if k or s.S[0][0]>-50:
                e=max(0,min(1,u));e=e*e*e*(e*(e*6-15)+10)
                if k and e>0:
                    if k not in s.M:bm=s.S[k][0]+.5*s.fade/BEAT;p0=np.array(s.pose(k-1,bm,(q,l,r))[0]);s.M[k]=(p0,A.align(np.array(s.pose(k,bm,(q,l,r))[0]),p0))
                    qq=A.glide(np.array(old[0]),np.array(o[0]),e,*s.M[k])
                else:qq=A.slerp(old[0],o[0],e)
                o=(qq,np.array(old[1])*(1-e)+o[1]*e,A.slerp(np.array(old[2]),o[2],e))
        if b<s.S[0][0]:return q,l,r
        return o
# ---- what people stand on
GROUND=[]
def ground(x,y):
    """height of the snow, sand or ice at some places"""
    x=np.asarray(x,float);y=np.asarray(y,float);z=np.zeros(np.broadcast(x,y).shape);done=np.zeros(z.shape,bool)
    for x0,y0,st,Z,dz in GROUND:
        u=(x-x0)/st;v=(y-y0)/st;ok=(u>=0)&(v>=0)&(u<Z.shape[1]-1)&(v<Z.shape[0]-1)&~done
        if not ok.any():continue
        i=np.clip(u.astype(int),0,Z.shape[1]-2);j=np.clip(v.astype(int),0,Z.shape[0]-2);f=u-i;g=v-j;h=Z[j,i]*(1-f)*(1-g)+Z[j,i+1]*f*(1-g)+Z[j+1,i]*(1-f)*g+Z[j+1,i+1]*f*g;z=np.where(ok,h+dz,z);done|=ok
    return z
def gauss(X,s):
    """smooth along time"""
    if s<=0 or len(X)<3:return X
    n=int(3*s+1);k=np.exp(-.5*(np.arange(-n,n+1)/s)**2);k/=k.sum();P=np.pad(X,((n,n),)+((0,0),)*(X.ndim-1),'edge');return np.stack([np.tensordot(k,P[i:i+2*n+1],(0,0)) for i in range(len(X))])
def smoothq(QS,s):
    """smooth turning: averages of neighbouring orientations, good for small steps"""
    X=gauss(QS.astype(float),s);return (X/np.linalg.norm(X,axis=-1,keepdims=True)).astype(np.float32)
def plant(a,QS,L,R,RL,RY,fps=24.,lock=True,seat=False):
    """feet stop sliding, stop sinking and stop floating. All arrays run over frames"""
    g=a.rig=getattr(a,'rig',None) or D.Rig(a);n=len(QS);i=g.i;sc=a.root.scale[0];B=a.arm.data.bones;hA=max(.03,B['Bip01 L Foot'].head_local.z*.01) ;hT=max(.005,B['Bip01 L Toe0'].head_local.z*.01);PW=np.zeros((n,2,2,3));W_=[None]*n;Pp_=[None]*n
    for f in range(n):
        W,Pp=g.fk(QS[f],V(L[f]),Q(R[f]));W_[f]=W;Pp_[f]=Pp;z=Q((0,0,1),float(RY[f,0]))
        for k,s in enumerate('LR'):
            for j,b in enumerate((' Foot',' Toe0')):PW[f,k,j]=(z@Pp[i[s+b]])*sc+V(RL[f])
    gz=ground(PW[...,0],PW[...,1])
    if abs(RL[:,2].mean()-gz.mean())>.45:gz=np.broadcast_to(RL[:,2][:,None,None],gz.shape)      # on a floor of their own
    cl=np.minimum(PW[:,:,0,2]-hA*sc-gz[:,:,0],PW[:,:,1,2]-hT*sc-gz[:,:,1])      # room under each foot
    low=cl.min(1);w=int(.42*fps);base=np.array([np.percentile(low[max(0,f-w):f+w+1],12) for f in range(n)]);base=gauss(base[:,None],fps*.16)[:,0]*(0 if seat else 1);cl=cl-base[:,None];dz=-base/sc
    T=PW[:,:,0].copy();T[:,:,2]+=(dz*sc)[:,None];v=np.linalg.norm(np.gradient(gauss(T[:,:,:2],1.),axis=0),axis=-1)*fps if n>2 else np.zeros((n,2))
    off=np.zeros((n,2,3));I=[[],[]]
    for k in range(2):
        on=((cl[:,k]<.035)&(v[:,k]<.42)) if not seat else (v[:,k]<.30);f=0
        while f<n:
            if on[f]:
                e=f
                while e+1<n and on[e+1]:e+=1
                if e-f>=2 or n<8:I[k].append((f,e))
                f=e+1
            else:f+=1
        if not lock:I[k]=[]
        for (f0,f1) in I[k]:m=T[f0:f1+1,k,:2].mean(0);off[f0:f1+1,k,:2]=m-T[f0:f1+1,k,:2];off[f0:f1+1,k,2]=-cl[f0:f1+1,k]
        # between two places where the foot stands, the correction changes gently
        ks=I[k]
        if ks:
            off[:ks[0][0],k]=off[ks[0][0],k]*np.linspace(.6,1,max(ks[0][0],1))[:ks[0][0],None];off[ks[-1][1]+1:,k]=off[ks[-1][1],k]*np.linspace(1,.6,max(n-1-ks[-1][1],1))[:,None]
            for (p0,p1),(q0,q1) in zip(ks,ks[1:]):
                m=q0-p1
                for f in range(p1+1,q0):u=(f-p1)/m;e=u*u*(3-2*u);off[f,k]=off[p1,k]*(1-e)+off[q0,k]*e
        off[:,k,2]=np.maximum(off[:,k,2],-np.minimum(cl[:,k],0)*0-cl[:,k]*(cl[:,k]<0))      # never below the ground
        off[:,k]=gauss(off[:,k],.8)
    oL=L.copy();oL[:,2]+=dz;ey=X_=V((1,0,0))
    for f in range(n):
        q=QS[f].copy();l1=V(oL[f]);r1=Q(R[f]);iz=Q((0,0,1),-float(RY[f,0]));tg=[iz@(V(T[f,k]+off[f,k])-V(RL[f]))/sc for k in range(2)];W0=W_[f];P0=[p+V((0,0,dz[f])) if p is not None else None for p in Pp_[f]];hip=[P0[i[s+' Thigh']] for s in 'LR'];M_=(g.th+g.ca)*.994;dr=0
        for k in range(2):
            d=hip[k]-tg[k]
            if d.length>M_:
                h2=d.x**2+d.y**2
                if seat:sh=math.sqrt(max(M_*M_-d.z**2,.01)/max(h2,1e-6));tg[k]=V((hip[k].x-d.x*sh,hip[k].y-d.y*sh,tg[k].z))      # a foot that cannot reach comes closer
                else:dr=max(dr,d.z-math.sqrt(max(M_*M_-h2,.01)))
        if dr>0:l1.z-=min(dr,.12);oL[f,2]-=min(dr,.12);P0=[p-V((0,0,min(dr,.12))) if p is not None else None for p in P0]
        def put(nm,Wd,q=q,l1=l1,r1=r1):W,_=g.fk(q,l1,r1);kk=i[nm];p=g.p[kk];q[kk]=tuple((W[p]@g.R[kk]).inverted()@Wd)
        for k,s in enumerate('LR'):
            if off[f,k]@off[f,k]<1e-8 and dr<=0:continue
            W,Pp=g.fk(q,l1,r1);kn=P0[i[s+' Calf']];hp=P0[i[s+' Thigh']];an=P0[i[s+' Foot']];pole=kn-(hp+an)*.5
            if pole.length<.012:pole=(W0[i[s+' Foot']]@g.R[0]).inverted()@V((0,0,0)) if 0 else (P0[i[s+' Toe0']]-an)
            D.limb(g,q,W,Pp,W0,P0,put,i,s+' Thigh',s+' Calf',s+' Foot',tg[k],pole,g.th,g.ca,l1,r1,None,leg=True);put(s+' Foot',W0[i[s+' Foot']])
        QS[f]=q
    return QS,oL,(PW,off,cl,I)
