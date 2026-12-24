# film.py : a shot is a function that builds a set, puts people in it and says where the camera is at every moment.
# this renders any stretch of the film:   python film.py out_dir first_frame last_frame [width height samples] [every nth]
import sys,os,math,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector as V,Quaternion as Q,Matrix
import actor as A,env as E,stage as S,fire as F,post as T,wear as X,dance80 as D,perform as H
FPS=24.;bar=D.bar;beat=D.beat;BEAT=D.BEAT
def ease(x,p=2):x=min(1,max(0,x));return x*x*(3-2*x)
def mix(a,b,k):return a+(b-a)*k
def noise(t,s=0):return (math.sin(t*1.31+s*1.7)+math.sin(t*2.17+s*3.1)*.6+math.sin(t*3.73+s*5.3)*.35)/1.95
def kick(b,k=5.):
    """used to jump on every beat. The camera floats now"""
    return b
def spline(keys,t):
    """keys: [(time, value or tuple), ...], smooth all the way through"""
    K=[k[0] for k in keys];P=[np.atleast_1d(np.array(k[1],float)) for k in keys];n=len(K)
    if t<=K[0]:return P[0]
    if t>=K[-1]:return P[-1]
    i=max(j for j in range(n) if K[j]<=t);h=K[i+1]-K[i];u=(t-K[i])/h;m=lambda j:np.zeros_like(P[0]) if j in(0,n-1) else (P[j+1]-P[j-1])/(K[j+1]-K[j-1]);a,b=m(i)*h,m(i+1)*h;return (2*u**3-3*u*u+1)*P[i]+(u**3-2*u*u+u)*a+(-2*u**3+3*u*u)*P[i+1]+(u**3-u*u)*b
PROF=[]
class Sky:
    """the fireworks: the light they give, what the water sees of them, and what we see"""
    def __init__(s,shells,centre=(0,225,120),half=150.,power=4.2e6,card=True,lights=3,frm=None,gain=3.0,cardgain=14.):
        s.sh=shells;s.c=centre;s.h=half;s.p=power;s.frm=frm;s.gain=gain;s.L=[S.burst_light(centre,(1,1,1),20,0) for _ in range(lights)];s.card=None
        if card:
            s.im=E.Live('ref');s.card=S.card(centre,half,s.im.im);s.card.active_material.node_tree.nodes['Emission'].inputs[1].default_value=cardgain
    def now(s,w):
        o=[]
        for q in s.sh:
            l=q.light(w)
            if l is not None and l[1].max()>.004:o.append(l)
        return sorted(o,key=lambda l:-l[1].max())
    def segs(s,w,sh,seed):
        o=[]
        for i,q in enumerate(s.sh):
            r=np.random.default_rng(seed*131+i)
            if q.t<w<q.t+q.K['life']*1.6+3:o+=q.draw(w,sh,r)
            if s.frm is not None and q.rise and w<q.t+1.3:o+=F.rising(q,w,sh,r,s.frm(q) if callable(s.frm) else s.frm)
        return o
    def set(s,w,seed):
        n=s.now(w)
        for i,l in enumerate(s.L):
            if i<len(n):p,c,r=n[i];l.location=[float(x) for x in p];m=float(c.max());l.data.energy=s.p*m;l.data.color=[float(x)/m for x in c];l.data.shadow_soft_size=float(r)
            else:l.data.energy=0
        if s.card:
            K=384;h=s.h;cx,cy,cz=s.c;Pc=np.array([[1/h,0,0,-cx/h],[0,0,1/h,-cz/h],[0,0,0,0],[0,0,0,1.]]);g=s.segs(w,1/48,seed);im=F.paint(g,Pc,K,K,None,1.,K/(2*h),0) if g else np.zeros((K,K,3),np.float32);im=T.cv2.GaussianBlur(im,(0,0),.9);s.im.set(im)
class Shot:
    def __init__(s,**k):
        s.cam=None;s.clock=lambda t:t;s.sky=None;s.every=[];s.snow=dict(n=5200,box=34.);s.light=(.05,.06,.09);s.lamps=[(x,2.6,3.7) for x in(-15,-5.4,5.8,15.5)];s.expo=1.25;s.warm=.02;s.sat=1.12;s.power=1.24;s.vig=.30;s.grain=.014;s.glare=.11;s.haze=(.018,.013,.012);s.hazeon=True;s.after=None;s.mid=None;s.smoke=None;s.spp=None;s.blur=.5;s.flat=None;s.air=.0009;s.__dict__.update(k)
def curves(act,path,vals,fr,grp,keep=None):
    for i in range(vals.shape[1]):
        c=act.fcurves.new(path,index=i,action_group=grp) if vals.shape[1]>1 else act.fcurves.new(path,action_group=grp);c.keyframe_points.add(len(fr));co=np.empty(len(fr)*2,np.float32);co[0::2]=fr;co[1::2]=vals[:,i];c.keyframe_points.foreach_set('co',co);c.keyframe_points.foreach_set('interpolation',[1]*len(fr));c.update()
def assign(o,act):
    ad=o.animation_data or o.animation_data_create();ad.action=act
    if getattr(act,'slots',None) and ad.action_slot is None:ad.action_slot=act.slots[0]
def bake(shot,f0,f1):
    """every pose written down as keyframes, so that the renderer can blur what moves"""
    F0,F1=getattr(shot,'span',None) or (f0,f1);F0,F1=min(F0,f0),max(F1,f1);PD=9;fx=np.arange(F0-1-PD,F1+2+PD);fr=np.arange(f0-1,f1+2);cut=slice(f0-1-fx[0],f1+2-fx[0]);full=fr;tr=[shot.clock(f/FPS) for f in fx];rate=FPS/max(.05,(tr[len(tr)//2+1]-tr[len(tr)//2-1])*FPS/2)
    for a in A.ALL:
        if a.me.hide_render and not getattr(a,'always',False):continue
        fr=fx
        n=len(a.names);QS=np.empty((len(fr),n,4),np.float32);L=np.empty((len(fr),3),np.float32);R=np.empty((len(fr),4),np.float32);RL=np.empty((len(fr),3),np.float32);RY=np.empty((len(fr),1),np.float32);SC=[]
        LD=np.zeros(len(fr))
        for k,f in enumerate(fr):q,l,r,at,y=a.compute(shot.clock(f/FPS));LD[k]=getattr(a,'lid',0.);QS[k]=q;L[k]=l;R[k]=r;RL[k]=at;RY[k]=y
        for k in range(1,len(fr)):
            s=(QS[k]*QS[k-1]).sum(-1)<0;QS[k][s]*=-1
            if (R[k]*R[k-1]).sum()<0:R[k]*=-1
        if isinstance(a,A.Actor) and not getattr(a,'free',False):
            QS,L,_=H.plant(a,QS,L,R,RL,RY,rate,lock=not getattr(a,'slide',False),seat=getattr(a,'seat',any('sit_' in g[1] and 'stand' not in g[1] and 'down' not in g[1] for g in a.play)))
            for k in range(1,len(fr)):s=(QS[k]*QS[k-1]).sum(-1)<0;QS[k][s]*=-1
        QS,L,R,RL,RY=QS[cut],L[cut],R[cut],RL[cut],np.unwrap(RY[:,0])[cut][:,None];fr=full
        act=bpy.data.actions.new(a.name);still=np.ptp(QS,axis=0).max(-1)<1e-4
        for j in range(n):
            b=a.arm.pose.bones[j];b.rotation_mode='QUATERNION'
            if still[j]:b.rotation_quaternion=[float(x) for x in QS[0,j]]
            else:curves(act,'pose.bones["%s"].rotation_quaternion'%a.names[j],QS[:,j],fr,'p')
        curves(act,'location',L,fr,'o');curves(act,'rotation_quaternion',R,fr,'o');assign(a.arm,act)
        fc=getattr(a,'faces',None)
        if fc and a.me.data.shape_keys:
            K=[fc(shot.clock(f/FPS)) for f in fr]
            if getattr(a,'gaze',None):ld=np.convolve(np.pad(LD,1,'edge'),(.25,.5,.25),'valid')[cut];K=[{**k,'blink':min(1.,k.get('blink',0.)+.40*max(0.,float(v))*(1-k.get('blink',0.))),'wide':min(1.,k.get('wide',0.)+.30*max(0.,-float(v)))} for k,v in zip(K,ld)]
            ka=bpy.data.actions.new(a.name+'_face')
            for kb in a.me.data.shape_keys.key_blocks[1:]:
                for n_,ids in A.FACE.items():
                    if kb.name[:5] in ids and n_ in K[0]:curves(ka,'key_blocks["%s"].value'%kb.name,np.array([[k.get(n_,0.)] for k in K],np.float32),fr,'f')
            assign(a.me.data.shape_keys,ka)
        ar=bpy.data.actions.new(a.name+'_at');curves(ar,'location',RL,fr,'o');a.root.rotation_euler=(0,0,float(RY[0]));y=np.zeros((len(fr),3),np.float32);y[:,2]=RY[:,0];curves(ar,'rotation_euler',y,fr,'o');assign(a.root,ar)
def bake_camera(shot,cam,f0,f1):
    fr=np.arange(f0-1,f1+2);L,R,ln,fo=[],[],[],[]
    for f in fr:
        c=shot.cam(f/FPS);p=V(c['loc']);q=c['rot'] if 'rot' in c else (V(c['at'])-p).to_track_quat('-Z','Y');q=q@Q((0,0,1),math.radians(c.get('roll',0)));L.append(tuple(p));R.append(tuple(q));ln.append(c.get('lens',35));fo.append((c['focus'] if not isinstance(c.get('focus'),(tuple,list,V)) else (V(c['focus'])-p).length) if c.get('focus') else 10.);st=c.get('stop',2.8)
    R=np.array(R,np.float32)
    for k in range(1,len(R)):
        if (R[k]*R[k-1]).sum()<0:R[k]*=-1
    cam.rotation_mode='QUATERNION';a=bpy.data.actions.new('cam');curves(a,'location',np.array(L,np.float32),fr,'o');curves(a,'rotation_quaternion',R,fr,'o');assign(cam,a);d=bpy.data.actions.new('lens');curves(d,'lens',np.array(ln,np.float32)[:,None],fr,'o') if 0 else None;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=st;shot.L=dict(zip(fr.tolist(),zip(ln,fo,L)))
def moving(o,f0,f1,fn,clock=lambda t:t):
    """an object that is not a person: fn(t) gives place, turn (euler), size"""
    PD=8;fx=np.arange(f0-1-PD,f1+2+PD);P=[fn(clock(f/FPS)) for f in fx];fr=np.arange(f0-1,f1+2);P=[tuple(np.ravel(x) for x in p) for p in P];sg=o.get('soft',1.7);cuts=[0]+[k for k in range(1,len(fx)) if np.abs(P[k][0]-P[k-1][0]).max()>.55]+[len(fx)];C=[]
    for c in range(len(P[0])):Y=np.array([p[c] for p in P],float);C.append(np.concatenate([H.gauss(Y[x:y],sg) for x,y in zip(cuts,cuts[1:])]) if sg else Y)
    P=[tuple(c[k] if len(c[k])>1 else float(c[k][0]) for c in C) for k in range(PD,len(fx)-PD)];a=bpy.data.actions.new(o.name);curves(a,'location',np.array([p[0] for p in P],np.float32),fr,'o')
    if len(P[0])>1:curves(a,'rotation_euler',np.array([p[1] for p in P],np.float32),fr,'o')
    if len(P[0])>2:curves(a,'scale',np.array([(p[2],)*3 if np.isscalar(p[2]) else p[2] for p in P],np.float32),fr,'o')
    assign(o,a)
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True);A.reset();E._tubes.clear();X._w.clear();bpy.context.scene.render.fps=int(FPS)
SPAN={}
def steady(sh,s=.15):
    """nobody bumps into the camera any more: its path is averaged over a moment"""
    if sh.cam is None or getattr(sh,'steady',None)==0:return
    f=sh.cam;s=getattr(sh,'steady',None) or s;X=np.linspace(-2.2,2.2,9)*s;w=np.exp(-.5*(X/s)**2);w/=w.sum()
    def g(t):
        C=[f(t+x) for x in X];o=dict(C[4])
        for k,v in o.items():
            if k=='rot':q=sum((np.array(tuple(c[k]))*(1 if np.dot(tuple(c[k]),tuple(v))>0 else -1)*q_ for c,q_ in zip(C,w)),np.zeros(4));o[k]=Q(q).normalized()
            elif isinstance(v,(tuple,list,V)):o[k]=V(np.tensordot(w,np.array([tuple(c[k]) for c in C],float),1))
            elif isinstance(v,(int,float,np.floating)):o[k]=float(np.dot(w,[float(c[k]) if not isinstance(c[k],(tuple,list,V)) else float(v) for c in C]))
        return o
    sh.cam=g
def render(name,make,f0,f1,out,W=1280,H=720,spp=24,step=1,log=True,frames=None,quick=False):
    os.makedirs(out,exist_ok=True);t0=time.time();fresh();sh=Shot();sh.f0,sh.f1=f0,f1;sh.name=name;make(sh);E.flush_tubes();sh.span=SPAN.get(name);steady(sh);RS=float(os.environ.get('BASE','1'));w3,h3=int(round(W*RS/2))*2,int(round(H*RS/2))*2;sc=S.setup(w3,h3,sh.spp or spp,int(FPS));[(setattr(m,'use_limit_surface',False),setattr(m,'quality',1)) for o in bpy.data.objects for m in o.modifiers if m.type=='SUBSURF'];bpy.app.handlers.frame_change_pre.clear();sc.cycles.transparent_max_bounces=getattr(sh,'bounce',8);cam=S.camera((0,0,0),(0,1,0),35,10,2.8);bake(sh,f0,f1);bake_camera(sh,cam,f0,f1)
    for m in sh.every:
        if isinstance(m,tuple):moving(m[0],f0,f1,m[1],sh.clock)
    sc.render.use_motion_blur=bool(sh.blur);sc.render.motion_blur_shutter=sh.blur or .5;tmp=out+'/tmp%d_'%os.getpid();sc.render.filepath=tmp+'a.exr';zn=sc.node_tree.nodes['Z'];zn.base_path=out;zn.file_slots[0].path='tmp%d_z'%os.getpid();tb=time.time()-t0;tr=0
    frames=frames or list(range(f0,f1,step))
    if quick:
        import quick as K;o=[]
        for f in frames:
            w=sh.clock(f/FPS);cam.data.lens=sh.L[f][0]
            for m in sh.every:
                if callable(m):m(w,f/FPS)
            sc.frame_set(f);o.append(K.shot(cam,W,H))
        return o
    for f in frames:
        if getattr(sh,'black',None) and sh.black(f):T.save(out+'/%05d.jpg'%f,sh.flat(sh,np.zeros((H,W,3),np.uint8),f/FPS,None,None),95);continue
        t=f/FPS;w=sh.clock(t);dt=max(1e-4,(sh.clock(t+.01)-sh.clock(t-.01))/.02)/FPS*(sh.blur or .5);ln,fo,lo=sh.L[f];cam.data.lens=ln;cam.data.dof.focus_distance=max(.05,fo)
        if sh.sky:sh.sky.set(w,f)
        E.flow(w)
        for m in sh.every:
            if callable(m):m(w,t)
        t1=time.time();sc.frame_set(f);bpy.ops.render.render(write_still=True);tr+=time.time()-t1;zp=out+'/tmp%d_z%04d.exr'%(os.getpid(),f);im=np.nan_to_num(T.exr(tmp+'a.exr'),nan=0.,posinf=40.,neginf=0.);z=T.exr(zp);z=z[...,0].copy(order='C') if z.ndim==3 else z;os.remove(zp);z=np.minimum(np.nan_to_num(z,nan=1e5,posinf=1e5),1e5).astype(np.float32).copy(order='C');z=T.cv2.medianBlur(T.cv2.medianBlur(z,5),5)      # where the picture is soft the depth is a mixture of near and far: take what most of it says
        if (w3,h3)!=(W,H):
            # people and places are drawn a little smaller and enlarged; sparks, snow and words are drawn at full size
            im=np.maximum(T.cv2.resize(im,(W,H),interpolation=T.cv2.INTER_LANCZOS4),0);lo_=T.cv2.GaussianBlur(im,(0,0),1.1);im=np.maximum(im+.45*np.clip(im-lo_,-.25*lo_-.01,.25*lo_+.01),0).astype(np.float32).copy(order='C');z=T.cv2.resize(z,(W,H),interpolation=T.cv2.INTER_NEAREST).copy(order='C')
        t2=time.time();T.save(out+'/%05d.jpg'%f,finish(sh,im,z,f,t,w,dt,cam,W,H),95);tp=time.time()-t2;PROF.append((t2-t1,tp))
        if log:print('%s frame %d  %.1f s'%(name,f,time.time()-t1),flush=True)
    os.path.exists(tmp+'a.exr') and os.remove(tmp+'a.exr');n=len(frames);print('%s: built in %.0f s, %.1f s a frame, finishing %.1f s'%(name,tb,tr/max(n,1),sum(p[1] for p in PROF[-n:])/max(n,1)),flush=True)
def finish(sh,im,z,f,t,w,dt,cam,W,H):
    M=S.matrix(cam,W,H);ln,fo,lo=sh.L[f];ppm=W*ln/36;rng=f
    if sh.hazeon:far=np.clip((z-200)/1500,0,1)[...,None];im=im*(1-far*.4)+np.array(sh.haze,np.float32)*far
    if sh.mid:im=sh.mid(sh,im,z,M,ppm,t,w)
    glow=np.zeros(3)
    if sh.sky:
        n=sh.sky.now(w);glow=sum([l[1] for l in n[:3]],np.zeros(3))
        if n:
            sm=np.zeros_like(im)
            for l in n[:3]:
                c2,d=F.project(M,np.array([l[0]]),W,H)
                if d[0]>1:sm+=T.smoke((H,W),c2[0],max(20.,ppm*l[2]*2.4/d[0]),l[1]*.045,3,w)
            im=im+sm*(z>300)[...,None]
        g=sh.sky.segs(w,dt,f)
        if g:im=im+F.paint(g,M,W,H,z,sh.sky.gain,ppm,sh.air)
    if sh.snow:
        la=np.array([[1.,.6,.3]])
        def lit(p):
            o=np.array(sh.light)[None]+glow[None]*.34
            for q in sh.lamps:o=o+la*(1.4/(1+((p-np.array(q)[None])**2).sum(1)))[:,None]
            return o
        k={**dict(n=5200,box=34.),**sh.snow};im=im+F.snowfall(M,lo,W,H,z,ppm,fo,cam.data.lens/1000/cam.data.dof.aperture_fstop/2,w,dt,lit,k['n'],k['box'],ground=k.get('ground',0))
    if sh.after:im=sh.after(sh,im,z,M,ppm,t,w) 
    o=T.grade(T.glare(im,sh.glare),sh.expo if not callable(sh.expo) else sh.expo(t),sh.warm if not callable(sh.warm) else sh.warm(t),sh.vig,sh.grain,f,sh.sat if not callable(sh.sat) else sh.sat(t),sh.power)
    return sh.flat(sh,o,t,M,z) if sh.flat else o
