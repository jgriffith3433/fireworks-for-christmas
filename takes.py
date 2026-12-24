# takes.py : the second take. Slower, softer, and everybody really holds what they hold.
# read in at the end of shots.py: a shot that is written again here replaces the first one
def mild(fn,s=.09):
    """anything that changes with time, gently averaged"""
    X_=np.linspace(-2.,2.,7)*s;w=np.exp(-.5*(X_/s)**2);w/=w.sum()
    def g(t):
        v=[fn(t+x) for x in X_];return float(np.dot(w,v)) if np.isscalar(v[0]) else tuple(np.tensordot(w,np.array([tuple(q) for q in v],float),1))
    return g
def gz(x,y):return float(H_.ground(np.array(float(x)),np.array(float(y))))
def local(a,p,t=None):
    """a place in the room, seen by this person: left, forward, up"""
    at,yaw=a.path(t) if a.path and t is not None else (a.where,a.yaw);v=Q((0,0,1),-yaw)@(V(p)-V(at))/a.root.scale[0];return v.x,-v.y,v.z
def grip(a,s,p,t=None,along=(0,1,0),out=.03,lift=0.,el=(1,-.25,-.5),fist=.65,roll=0,wrist=0,**k):
    """the hand closes around p. along: which way the fingers point (left, forward, up); out: how far the wrist stays outside"""
    x,f,u=local(a,p,t);sg=1 if s=='L' else -1;d=V(along).normalized()*.088;return dict(at=('r',(x-d.x)*sg+out,f-d.y,u-d.z+lift),el=el,fist=fist,roll=roll,wrist=wrist,**k)
def onpalm(a,s,p,t=None,along=(0,1,0),face=(0,0,1),gap=.0,el=(1,-.3,-.5),fist=.3,hold=1.,**k):
    """the palm of the hand lies on the point p. along: where the fingers point, face: where the palm looks (left, forward, up)"""
    x,f,u=local(a,p,t);sg=1 if s=='L' else -1;kk=a.leg/.895;u_=V(along).normalized();n=V(face);n=(n-u_*n.dot(u_)).normalized();a.rig=getattr(a,'rig',None) or D.Rig(a);d=u_*D.handrest(a.rig,s+' Hand')[3]+n*(.016*kk+gap);return dict(at=('r',(x-d.x)*sg,f-d.y,u-d.z),el=el,fist=fist,palm=(tuple(u_),tuple(n)),hold=hold,**k)
def joint(a,t,n):
    """where a joint is at this time, in the room"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);q,l,r,at,yaw=a.body(t);W,Pp=a.rig.fk(q,V([float(v) for v in l]),Q([float(v) for v in r]));return V(at)+(Q((0,0,1),yaw)@Pp[a.rig.i[n]])*a.root.scale[0]
def upright(a,yaw=None):a.where=(a.where[0],a.where[1],gz(*a.where[:2]));return a
def liven(L,seed=0,look=None):
    """people who wait, and live while they wait: recorded, every one a different piece"""
    return crowd(L,look,k0=seed)
def gaze(a,yaw,pitch=0,t0=None,t1=None):pass
def cup(c=(.55,.06,.05),name='cup'):
    """a mug that stands by itself"""
    o=P.empty((0,0,0),0,name);m=P.M('cup%d'%(sum(c)*100),c,.25);P.lathe([(.001,0),(.036,0),(.040,.006),(.041,.05),(.041,.098),(.037,.098),(.036,.012),(.001,.010)],m,n=26,parent=o);P.lathe([(.001,.080),(.037,.080)],P.M('cocoa',(.10,.04,.018),.25),n=20,parent=o,cap=False);keep=dict(E._tubes);E._tubes.clear();E.tube([(.038,0,.080),(.062,0,.078),(.068,0,.050),(.060,0,.025),(.038,0,.022)],.006,m,8);v,f=E._tubes[m.name];E._tubes.clear();E._tubes.update(keep);P.mesh('ear',[tuple(p) for p in v],f,m,o);return o
def flask():
    o=P.empty((0,0,0),0,'flask');st=P.M('steel',(.5,.5,.52),.25,1.);P.lathe([(.001,0),(.036,0),(.038,.008),(.038,.20),(.030,.225),(.026,.232),(.026,.262),(.023,.262),(.022,.24),(.001,.24)],st,n=28,parent=o);P.lathe([(.0385,.05),(.0388,.055),(.0388,.13),(.0385,.135)],P.M('flaskband',(.05,.16,.10),.4),n=28,parent=o,cap=False);return o
def pouring(s,frm,to,on,c=(.16,.07,.03),r=.0055,gap=None):
    """a thin stream from one place to another. frm, to, on: functions of time"""
    m=P.M('pour%d'%(sum(c)*1000),c,.12);n,k=14,8;st=P.mesh('pour',[(0,0,-9)]*(n*k),[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)],m)
    def f(w,t):
        a,b=V(frm(w)),V(to(w));q=on(w);Vs=[]
        for i in range(n):
            u=i/(n-1);p=a.lerp(b,u);p.z=a.z+(b.z-a.z)*(.35*u+.65*u*u);rr=r*q*(1.25-.6*u)*(1+.18*math.sin(w*31+i*1.7))
            for j in range(k):h=j/k*r360;Vs.append((p.x+rr*math.cos(h),p.y+rr*math.sin(h),p.z if q>.02 else -9))
        st.data.vertices.foreach_set('co',np.array(Vs,np.float32).ravel());st.data.update()
    s.every.append(f)
def chairtops(o,at,rot,g):
    """the top of a chair's back, left or right, in the room. o: how open"""
    o=max(0,min(1.12,o));w=.27*(.16+.84*o);d=.24*(.22+.78*o);p=V((g*w,d*(1+.33*o),.88*(1+.10*(1-o))));return V(at)+__import__('mathutils').Euler(rot).to_matrix()@p
# ---- 0:07, through the boots
def walk(s):
    """knee height, through boots and folding chairs, until the river opens up"""
    Z.park();t0=bar(5)
    liven([('Female_Adult_04',-4.6,-2.9,60,'w','f_gestic_talk_neutral_02',3.),('Male_Adult_12',-3.9,-2.6,-60,'w','m_gestic_listen_accept_02',1.),('Male_Adult_04',-2.4,-1.2,150,'h','m_idle_look_around_02',2.),('Female_Adult_14',-1.7,-1.5,215,'w','f_gestic_talk_excited_01',4.),('Female_Adult_05',1.6,-.6,190,'w'),('Male_Adult_08',2.3,-.8,160,'w','m_idle_waiting_02',3.),('granny',4.2,-1.8,170,'g','f_sit_chair_idle_neutral_01'),('cop',-6.4,.9,120,'','m_idle_look_around_01',2.),('Male_Adult_02',3.4,1.9,185,'w'),('Female_Adult_08',-.4,2.3,176,'w')])
    for i,(who,mv,p,yaw,how,b) in enumerate((('Male_Adult_10','m_walk_neutral',(-5.4,-4.1,0),100,'w',2.35),('Female_Adult_12','f_walk_neutral_01',(-1.2,-3.3,0),-84,'h',2.3),('driver','m_walk_neutral_01',(4.9,-3.6,0),-82,'h',2.3),('Female_Adult_17','f_walk_neutral',(-8.2,-3.2,0),92,'w',2.35),('boy','m_walk_neutral_02',(-3.9,-4.7,0),84,'h',2.05))):
        a=A.Actor(who,p,D_(yaw),own=True);S.dress(a,who,how,i+30);a.walk(mv,p,D_(yaw),t0+.6,b,start=i*.37)
        if i in(0,2,3):
            # a folded chair hangs from the hand like a bag, and swings a little
            c=P.Chair(p,0,S.CL[('red','grey','blue','green')[i]],open=.02);sg=-1;D.Act(a,lambda t,i=i:dict(R=dict(at=('r',.31+.008*math.sin(t*7),.02+.035*math.sin(t*7+i),.80),el=(.4,-.7,-.5),fist=.95,roll=0)),k=lambda t:1.);a.dance.fn=(lambda f,a=a:(lambda t:f(t)))(a.dance.fn);fn=a.dance.fn;arms_only(a,fn)
            s.every.append((c.root,lambda w,a=a,i=i:(lambda pq:(V(pq[0])+Q((0,0,1),pq[1])@V((-.345,-.02-.035*math.sin(w*7+i)*1.,.80-.955)),(D_(5*math.sin(w*7+i)),D_(3),pq[1]+D_(90))))(a.path(w))))
    f_=1.95
    def gait(t):
        p=t*f_*r360;L_=lambda ph:(27*math.sin(p+ph),0,0);K=lambda ph:(max(0,math.cos(p+ph))*-34,0,0);return {'L UpperArm':L_(0),'R UpperArm':L_(math.pi),'L Thigh':L_(math.pi+.5),'R Thigh':L_(.5),'L Forearm':K(0),'R Forearm':K(math.pi),'L Calf':(max(0,math.cos(p+math.pi+.5))*30,0,0),'R Calf':(max(0,math.cos(p+.5))*30,0,0),'Tail':(0,0,16*math.sin(t*8)),'Neck1':(5*math.sin(2*p),0,0),'Spine1':(0,2.5*math.sin(p),0),'Head':(-4*math.sin(2*p+.6),0,8*math.sin(t*1.7))}
    P.Animal('beagle',pose=gait,path=lambda t:((-7.6+1.18*(t-t0),-4.35,gz(-7.6+1.18*(t-t0),-4.35)),D_(90)),lift=lambda t:(.010*abs(math.sin(t*f_*r360)),0,0))
    area((-7,-9,3.5),(-2,-2,.6),240,(1,.66,.40),2.2);area((2,-9,3.),(0,-2,.6),160,(1,.66,.40),2.2);s.expo=1.9;s.steady=.3
    def cam(t):
        u=(t-t0)/(bar(7)-t0);p=spline([(0,(-9.6,-5.9,.40)),(.45,(-5.6,-5.6,.46)),(1,(-1.3,-5.1,.86))],u);a=spline([(0,(-4.6,-3.2,.56)),(.45,(-1.6,-.4,.76)),(1,(1.2,40,8.0))],u);return dict(loc=V(p)+shake(t,.005),at=a,lens=24+4*u,focus=float(mix(4.2,9.,ease(u*1.2))),stop=2.2,roll=.8*noise(t*.6,2))
    s.cam=cam
def dad(s):
    """a man, a chair, a grudge"""
    Z.park(extra=False);t0=bar(7);b_=lambda t:beat(t)-B(7);cx,cy=-.30,-2.15;cz=gz(cx,cy)
    liven([('he',-3.1,.7,160,'w'),('she',-2.5,.9,200,'w','f_gestic_talk_neutral_03',2.),('Male_Adult_17',3.6,1.4,172,'h','m_idle_look_around_01',1.),('Female_Adult_05',4.2,1.1,196,'w'),('Male_Adult_02',5.6,.2,150,'w'),('Female_Adult_12',-5.2,.4,175,'h')])
    K=[(-.5,.05),(.2,.10),(1.0,.36),(1.55,.24),(2.7,1.03),(3.1,1.),(5.0,1.),(5.45,.93),(6.15,.40),(6.6,.03),(7.0,.09),(8.6,.04)];o=mild(lambda t:keys(b_(t),K),.07);strain=lambda b:ease((b+.3)/.5)*(1-ease((b-2.2)/.5));sag=lambda b:ease((b-5.0)/.5)*(1-ease((b-6.5)/.5))
    place=mild(lambda t:(cx+.014*math.sin(b_(t)*2.6)*strain(b_(t)),cy,cz+.02*strain(b_(t))*max(0,math.sin(b_(t)*2.6))),.06);turn=mild(lambda t:(D_(3.5*math.sin(b_(t)*2.6)*strain(b_(t))),D_(6*math.sin(b_(t)*2.6+.8)*strain(b_(t))-3*sag(b_(t))),D_(4+5*math.sin(b_(t)*1.3)*strain(b_(t)))),.06)
    ch=P.Chair((cx,cy,cz),D_(4),open=o,path=lambda t:(place(t),turn(t)));s.every.append(ch)
    a=A.Actor('dad',(cx+.02,-1.42,gz(cx,-1.42)),D_(2),'m_idle_neutral_02',3.,own=True,smooth=True);S.dress(a,'dad','d',1);proud=lambda b:ease((b-2.9)/.9)*(1-ease((b-5.35)/.8));dis=lambda b:ease((b-5.5)/1.)
    def act(t):
        b=b_(t);p=proud(b);q=strain(b);j=math.sin(b*2.6)*q;d=dis(b);out={}
        for sd,g in(('L',1),('R',-1)):
            tp=chairtops(o(t),place(t),turn(t),g);H=grip(a,sd,tp+V((0,.02,.02)),along=(0,.9,-.35),out=.012,fist=.9,el=(1.,-.35,-.25),wrist=-14);h=dict(at=('p',.205,-.01,.115),el=(1.,-.45,.05),fist=.25,wrist=-38,roll=10);w=ease(p);x=local(a,(a.where[0],a.where[1],a.where[2]));hp=(.235,-.02,1.03);A0=H['at'][1:];mid=.10*math.sin(w*math.pi);H['at']=('r',)+tuple(mix(u,v,w)+(mid if i==0 else 0) for i,(u,v) in enumerate(zip(A0,hp)));H['fist']=mix(.9,.25,w);H['wrist']=mix(-14,-38,w);H['el']=tuple(mix(u,v,w) for u,v in zip((1.,-.35,-.25),(1.,-.45,.05)));out[sd]=H
        return dict(hips=(.03*j,-.03*p-.02*q,.055*q+.03*d,4*j,2*j,13*q-5*p+9*d*(1-p)),chest=(6*j,3*j,13*q-7*p+10*d*(1-p)),head=(5*j+30*p*ease((b-3.6)/.7)*(1-ease((b-4.8)/.6)),2*j,16*q-9*p+20*d*(1-p)),fL=(.17,-.06,0,16,0),fR=(-.17,.09,0,-16,0),**out)
    D.Act(a,act);a.faces=lambda t:(lambda b,p:dict(smile=.85*p,open=.10*p+.28*max(0,1-abs(b-6.2)/.7),brow=.45*p+.8*max(0,1-abs(b-6.1)/.9),wide=.6*max(0,1-abs(b-6.0)/.8),angry=.5*strain(b)+.35*ease((b-7.)/.6),squint=.35,frown=.5*ease((b-6.6)/.6),blink=.12+.88*max(0,1-abs(b-4.2)/.18)))(b_(t),proud(b_(t)))
    # she pours, and watches, and sips
    m=A.Actor('mom',(.90,-1.55,gz(.9,-1.55)),D_(-16),'f_idle_neutral_02',2.,own=True,smooth=True);X.winter(m,4);cu,fk=cup((.6,.05,.04)),flask();R0=lambda x,f,u:V(m.where)+Q((0,0,1),m.yaw)@V((x,-f,u));sip=lambda b:ease((b-6.0)/1.2);ton=lambda b:ease((b-.2)/.8)*(1-ease((b-4.6)/.8))
    cupat=mild(lambda t:tuple(R0(.045-.045*sip(b_(t)),.30-.105*sip(b_(t)),1.035+.355*sip(b_(t)))),.08);fkang=mild(lambda t:mix(12,102,ton(b_(t)))-10*sip(b_(t)),.08);fkat=mild(lambda t:tuple(R0(mix(-.20,-.115,ton(b_(t))),.30,mix(1.02,1.175,ton(b_(t)))-.10*sip(b_(t)))),.08)
    s.every.append((cu,lambda w:(cupat(w),(D_(-46*sip(b_(w))),0,m.yaw+D_(20)))));s.every.append((fk,lambda w:(fkat(w),(0,D_(fkang(w)),m.yaw))));mouth=lambda w:V(fkat(w))+Q((0,0,1),m.yaw)@V((.255*math.sin(D_(fkang(w))),0,.255*math.cos(D_(fkang(w)))-.012))
    pouring(s,mouth,lambda w:V(cupat(w))+V((0,0,.075)),lambda w:1. if fkang(w)>86 else 0.)
    def her(t):
        q=sip(b_(t));c=V(cupat(t));f=V(fkat(t));an=D_(fkang(t));fc=f+Q((0,0,1),m.yaw)@V((.10*math.sin(an),0,.10*math.cos(an)));return dict(hips=(0,0,.008,0,2,2),chest=(3,0,5-6*q),head=(8*(1-q)+22*q,3*(1-q),16*(1-q)-9*q),L=grip(m,'L',c+V((0,0,.05)),along=(-.55,.85,.1),out=.045,fist=.5,el=(.8,-.35,-.6),roll=8),R=grip(m,'R',fc,along=(.55,.8,.05),out=.045,fist=.6,el=(1.,-.1,mix(.05,-.4,q)),roll=mix(-30,0,q)))
    a.gaze=lambda t:(V((cx,cy,cz+.72)),1-proud(b_(t)));m.gaze=lambda t:(V(cupat(t)),1.) if b_(t)<5.4 else (headtop(a,t,.08),ease((b_(t)-5.5)/.7))
    D.Act(m,her);m.faces=lambda t:(lambda b:dict(blink=.16+.6*max(0,1-abs(b-5.3)/.2),brow=.35*ease((b-6.2)/.8),squint=.2,smile=.12))(b_(t))
    area((-1.9,-6.0,2.3),(-.2,-1.6,1.),210,(1,.67,.40),1.6);area((3.5,-4.5,2.6),(0,-1.5,1.),40,(.55,.70,1),2);s.expo=1.6;s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((.60-.26*u,-6.15+.50*u,1.06))+shake(t,.004),at=(.24,-1.6,.96),lens=43,focus=(-.2,-1.7,1.),stop=2.0))((t-t0)/(bar(9)-t0))
def beakpoint(an,t,at=(0,-.10,.0)):
    """where a goose's beak is at some moment"""
    q,l,r,p,y=an.compute(t);an.arm.pose.bones.foreach_set('rotation_quaternion',np.asarray(q).ravel().astype(np.float32));an.arm.location=l;an.arm.rotation_quaternion=r;an.root.location=p;an.root.rotation_euler=(0,0,y);bpy.context.view_layer.update();b=an.arm.pose.bones[an.names[an.bonekey('Head')]];rest=an.arm.data.bones[b.name];sc=an.arm.matrix_world.to_scale().x;off=rest.matrix_local.to_3x3().inverted()@(Q(an.r0).inverted()@V(at))/max(sc/an.root.scale[0],1e-6);return an.arm.matrix_world@b.matrix@V(off)
def santa(s):
    """on his break. Somebody else is hungry too"""
    Z.park(back=True);t0=bar(11);b_=lambda t:beat(t)-B(11);g0=gz(0,-1.15);yw=D_(180-8)
    a=A.Actor('santa',(0,-1.15,g0),yw,'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);S.camp_chair((0,-1.15,g0),yw,S.CL['red'],1.12);R0=lambda x,f,u:V(a.where)+Q((0,0,1),yw)@V((x,-f,u))
    ck=P.M('cookie',(.42,.21,.07),.8,bump=(60,.8,.006));ch_=P.M('choc',(.05,.02,.01),.5)
    def cookie(p=None,bite=False):
        o=P.empty((0,0,0),0,'cookie');v,f=P.cyl(.034,.0325,-.006,.006,22);P.mesh('ck',v,f,ck,o,smooth=False,bev=.003);r=random.Random(5);P.mesh('chips',*P.join(*[P.ellipsoid((.024*math.cos(i*2.4)*(.35+.65*(i%3)/2),.024*math.sin(i*2.4)*(.35+.65*(i%3)/2),.006),(.0042,.0042,.0034),8) for i in range(7)]),ch_,o);return o
    pl=P.lathe([(.001,0),(.07,.0),(.115,.016),(.118,.020),(.07,.006),(.001,.006)],P.M('plate',(.75,.75,.74),.2),n=34);pl.name='plate'
    for i in range(6):c=cookie();c.parent=pl;c.location=(.050*math.cos(i*1.26)*(i<5),.050*math.sin(i*1.26)*(i<5),.016+.013*(i//5));c.rotation_euler=(D_(5*(i%3-1)),D_(6*(i%2)),i)
    pp=lambda w:R0(.085,.375+.006*math.sin(b_(w)*.8),.80+.005*math.sin(b_(w)*.8+1));s.every.append((pl,lambda w:(tuple(pp(w)),(D_(5),D_(-3),yw))))
    go=P.Animal('goose',(0,0,0),0,1.08);wd=P.waddle(1.55,.9);dip=lambda b:ease((b-4.3)/.7)*(1-ease((b-5.35)/.8));gx=lambda b:1.66-.40*(b-1.7)+.16*(ease((b-4.2)/.6)*.5*0)
    slow=lambda b:b-.55*ease((b-4.2)/.9)*1.0      # she slows down for the cookie
    go.pose=lambda t:{**wd(t*1.),**{'Neck1':(wd(t)['Neck1'][0]*.6+16*dip(b_(t)),0,0),'Neck2':(10*dip(b_(t)),0,22*dip(b_(t))),'Head':(wd(t)['Head'][0]*.6-20*dip(b_(t)),0,26*dip(b_(t)))}};go.path=lambda t:((gx(slow(b_(t))),-.12,gz(gx(slow(b_(t))),-.12)),D_(-90));P.on_bone(go,P.loose_hat(scale=.40,tilt=.8,rot=(0,0,D_(160))),'Head',(0,.012,.040));tk=t0+5.05*BEAT;bk=beakpoint(go,tk,(0,-.125,-.012));want=R0(-.24,.50,.80);sx,sy=want.x-bk.x,want.y-bk.y;p0=go.path;go.path=lambda t:(lambda q:((q[0][0]+sx,q[0][1]+sy,q[0][2]),q[1]))(p0(t));bk=beakpoint(go,tk,(0,-.125,-.012))
    # his hand: plate, mouth, chew, out over the arm rest, empty, mouth again, puzzled
    face=lambda t:R0(-.015,.215,1.205);rest=R0(-.045,.385,.845);away=V(bk)
    hand=mild(lambda t:tuple((lambda b:rest.lerp(face(t),ease((b-.35)/1.15)) if b<1.9 else face(t).lerp(away,ease((b-2.35)/1.7)) if b<5.35 else away.lerp(face(t)+V((0,.05,-.01)),ease((b-5.7)/1.2)))(b_(t))),.10)
    c1,c2=cookie(),cookie();s.every.append((c1,lambda w:((hand(w) if b_(w)<5.05 else (0,0,-9)),(D_(74),0,yw+D_(20)),1. if b_(w)<1.75 else .92)));c2.scale=(.92,)*3;P.on_bone(go,c2,'Head',(0,-.125,-.012));c2.rotation_mode='XYZ'
    s.every.append(lambda w,t:[setattr(o_,'hide_render',b_(w)<5.05) for o_ in c2.children])
    look=lambda b:ease((b-6.35)/.7);chew=lambda b:ease((b-1.8)/.2)*(1-ease((b-4.6)/.5))
    def act(t):
        b=b_(t);h=V(hand(t));up_=ease((b-.35)/1.15)*(1-ease((b-2.35)/1.5))+ease((b-5.8)/1.)*(1-.4*look(b));lk=look(b);return dict(hips=(0,.10,0,0,0,-6),chest=(-6*ease((b-2.6)/1.2)*(1-ease((b-5.5)/.8)),1.5*math.sin(b*.9),-3+3*up_),head=(-7+14*lk*0+(-10)*lk,2*math.sin(b*1.1),4*up_-3+13*lk),L=onpalm(a,'L',pp(t)+Q((0,0,1),yw)@V((.035,.02,.0)),along=(-.72,.62,.10),face=(0,-.06,1),fist=.10,el=(1,-.35,-.75)),R=grip(a,'R',h,along=(mix(.35,.1,up_),mix(.95,.35,up_),mix(-.05,.75,up_)),out=.012,fist=.58,roll=mix(26,-14,up_),wrist=14*up_,el=(1,-.15,-.55)))
    a.gaze=lambda t:(V(hand(t)),max(1-ease((b_(t)-1.1)/.6),ease((b_(t)-6.2)/.5)))
    D.Act(a,act);a.faces=lambda t:(lambda b:dict(smile=.55*(1-look(b)),open=.55*max(0,1-abs(b-1.45)/.4)+.16*abs(math.sin(b*2.4))*chew(b)+.5*max(0,1-abs(b-6.75)/.35)+.18*look(b),blink=.12+.85*max(0,1-abs(b-2.2)/.45),brow=.25+.7*look(b),wide=.55*look(b),squint=.2,cheek=.5*chew(b)))(b_(t))
    g=A.Actor('granny',(-1.05,-1.05,gz(-1.05,-1.05)),D_(190),'f_sit_chair_idle_neutral_01',2.,own=True,smooth=True);S.dress(g,'granny','g',2);S.camp_chair((-1.05,-1.05,gz(-1.05,-1.05)),D_(190),S.CL['green']);g.faces=blinky(1,blink=.1,smile=.25);g.gaze=lambda t:(V(go.path(t)[0])+V((0,0,.62)),ease((b_(t)-4.4)/.6)*(1-ease((b_(t)-7.2)/.6)));arms_only(g,lambda t:(lambda b:dict(head=(34*ease((b-4.6)/1.)-10*ease((b-6.6)/1.),0,6*ease((b-4.6)/1.))))(b_(t)))
    liven([('Female_Adult_14',2.0,-2.8,200,'w','f_gestic_talk_neutral_01',2.),('Male_Adult_12',2.7,-3.2,165,'w','m_gestic_listen_accept_03',1.),('Male_Adult_08',-3.0,-3.0,176,'w'),('Female_Adult_04',-3.7,-3.4,196,'w'),('Male_Adult_17',4.4,-4.5,190,'h'),('Female_Adult_17',-5.6,-5.2,170,'w')],9)
    area((-2.2,2.6,3.0),(-.2,-1.1,.9),120,(1,.68,.42),1.4);area((3.2,-3.5,3.2),(0,-1.1,1.1),90,(1,.55,.25),1.);s.expo=1.6;s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((.36-.20*u,2.05-.36*u,1.12))+shake(t,.004),at=(-.10,-1.1,.92),lens=39,focus=(-.05,-1.0,1.05),stop=1.8))((t-t0)/(bar(13)-t0))
def coat(s):
    """she is not cold"""
    Z.park(back=True,extra=False);Z.kiosk((-7.4,-9.6,0),math.pi-.2);t0=bar(13);b_=lambda t:beat(t)-B(13);yl=(.62,.36,.02);P1=(-4.62,-4.95);P2=(-3.55,-4.62)
    m=A.Actor('mom',(P1[0],P1[1],gz(*P1)),D_(112),'f_crouch_idle',1.,own=True,smooth=True);X.winter(m,4);R0=lambda x,f,u:V(m.where)+Q((0,0,1),m.yaw)@V((x,-f,u))
    give=lambda b:keys(b,[(0,0),(.9,1),(1.7,.55),(2.5,1),(3.4,.8),(4.6,.1),(8,0)]);shk=lambda b:math.sin(b*5.2)*ease((b-.4)/.6)*(1-ease((b-2.5)/.6))
    ca=mild(lambda t:tuple(R0(0,.40+.13*give(b_(t)),-.10+.045*give(b_(t))-.10*ease((b_(t)-4.2)/1.6))),.08);c=empty_coat(yl);cr=mild(lambda t:(D_(4*shk(b_(t))),D_(5*shk(b_(t)+.2)),m.yaw+math.pi+D_(3*shk(b_(t)))),.05);s.every.append((c,lambda w:(ca(w),cr(w),(.98,.92,.98))))
    def her(t):
        b=b_(t);o={}
        for sd,g in(('L',1),('R',-1)):p=V(ca(t))+__import__('mathutils').Euler(cr(t)).to_matrix()@V((-g*.15,.0,1.005));o[sd]=grip(m,sd,p,along=(-.15,.85,.35),out=.02,fist=.75,el=(1,-.15,-.5),roll=0)
        return dict(chest=(0,0,-2+5*give(b)),head=(0,3*shk(b),-13+16*ease((b-4.8)/1.4)),**o)
    arms_only(m,her);m.faces=lambda t:(lambda b:dict(smile=.5*(1-ease((b-3.6)/1.)),brow=.6*(1-ease((b-4.6)/1.))+.1,frown=.35*ease((b-4.6)/1.),blink=.12+.88*max(0,1-abs(b-4.5)/.2),open=.12*(1-ease((b-3)/1.))))(b_(t))
    # she shakes her head, turns her back on it, and marches off
    g=A.Actor('girl',(0,0,0),0,'f_idle_nervous_01',2.,own=True,smooth=True);tn=3.1;c1=A.clip('f_walk_neutral_02');sp=c1.len/(2.05*BEAT);v=c1.v*sp*g.leg/.923;g.play=[(0.,'f_idle_nervous_01',2.,1.),(t0+(tn+.1)*BEAT,'f_walk_neutral_02',0.,sp)];ya,yb=-52,168
    def path(t):
        b=b_(t);k=ease((b-tn+.9)/1.9);yaw=D_(ya+(yb-ya)*k);w=max(0,b-tn-.2);d=(w-.8*(1-math.exp(-w/.8)))*BEAT*v;a=D_(yb);x,y=P2[0]+math.sin(a)*d,P2[1]-math.cos(a)*d;return ((x,y,gz(x,y)),yaw)
    g.path=mildpath(path);sh=lambda t,k:.0045*math.sin(t*34+k)*(.6+.4*math.sin(t*5))
    def act(t):
        b=b_(t);no=26*math.sin((b-.3)*math.pi*.72)*ease(b/.6)*(1-ease((b-2.6)/.6));return crossed(hips=(sh(t,0),sh(t,1),0,0,0,2),chest=(0,0,4),head=(no,2.5*math.sin(b*1.3),-9*ease((b-2.3)/.7)+5))
    m.gaze=lambda t:headtop(g,t,.08);g.gaze=lambda t:(headtop(m,t,.08),1-ease((b_(t)-2.2)/.7))
    arms_only(g,act);g.faces=lambda t:dict(angry=.8,frown=.75,squint=.4,blink=.16+.8*max(0,1-abs((t%2.3)-.12)/.10)+.6*ease((b_(t)-2.5)/.4)*(1-ease((b_(t)-3.6)/.5)),cheek=.35,up=.3)
    liven([('Male_Adult_17',-9.2,-7.0,130,'h','m_gestic_talk_neutral_02',2.),('Female_Adult_08',-8.6,-6.7,40,'w','f_gestic_listen_accept_02',1.),('Male_Adult_08',.4,-9.6,120,'w'),('Female_Adult_14',-1.4,-8.4,200,'w')])
    area((-1.6,-1.6,2.6),(-3.9,-4.4,.8),135,(1,.72,.46),1.5);area((-6.9,-5.4,2.3),(-4.2,-4.8,.8),60,(1,.55,.25),.8);area((-2.2,-7.4,2.6),(-3.8,-4.7,1.0),45,(.55,.70,1.),1.2);s.expo=1.7;s.steady=.35
    def cam(t):
        b=b_(t);p=g.path(t)[0];k=ease((b-tn)/3.);return dict(loc=V((mix(-3.72,p[0]+.42,k*.85),mix(-1.95,p[1]+2.15,k*.9),mix(1.06,.92,k)))+shake(t,.005+.004*k),at=V((mix(-4.02,p[0]-.12,k*.8),mix(-4.8,p[1],k*.8),mix(.90,.86,k))),lens=mix(37,36,k),focus=mix(2.75,2.25,k),stop=2.0,roll=.6*noise(t*.5,3))
    s.cam=cam
def mildpath(fn,s=.09):
    """a way through the room without corners"""
    f=mild(lambda t:(lambda q:(*q[0],q[1]))(fn(t)),s);return lambda t:(lambda q:((q[0],q[1],q[2]),q[3]))(f(t))
def tvs2(s):
    """nobody blinks"""
    o=tvs_set(s);t0=bar(16);t1=bar(17);b_=lambda t:beat(t)-B(16);a=o['Business_Male_01'];R0=lambda x,f,u:V(a.where)+Q((0,0,1),a.yaw)@V((x,-f,u))
    bk=P.picture('pop',256,256,lambda g,i:[g.rectangle((x,0,x+31,256),fill=(200,20,18)) for x in range(0,256,64)],(245,240,230));n=24;Vs=[((.052+.016*z/.14)*math.cos(j/n*r360),(.052+.016*z/.14)*math.sin(j/n*r360),z) for z in(0,.14) for j in range(n)];Fc=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n))[::-1]];uv=[]
    for j in range(n):uv+=[(j/n*2,0),((j+1)/n*2,0),((j+1)/n*2,1),(j/n*2,1)]
    uv+=[(0,0)]*n;e=P.empty((0,0,0),0,'bucket');m=P.shown('pop_m',bk);m.node_tree.nodes['Image Texture'].extension='REPEAT';P.mesh('bk',Vs,Fc,m,e,uv=uv);r=random.Random(1);P.mesh('corn',*P.join(*[P.ellipsoid((.05*math.sqrt(r.random())*math.cos(i*2.4),.05*math.sqrt(r.random())*math.sin(i*2.4),.132+r.random()*.022),(.013,.012,.010),8) for i in range(44)]),P.M('corn',(.85,.74,.45),.8),e)
    at=lambda w:R0(.055,.235,1.045+.004*math.sin(b_(w)));s.every.append((e,lambda w:(tuple(at(w)),(D_(-10),D_(-5),a.yaw))));K=[(-1,0),(.2,0),(1.35,1),(2.0,1),(3.2,0),(4.5,0)];q=lambda b:keys(b,K);top=R0(.045,.235,1.20);mo=R0(.0,.125,1.545)
    hp=mild(lambda t:tuple(top.lerp(mo,q(b_(t)))+V((0,.05*math.sin(q(b_(t))*math.pi),0))),.09);pc=P.mesh('piece',*P.ellipsoid((0,0,0),(.011,.010,.009),8),P.M('corn',(.85,.74,.45),.8));s.every.append((pc,lambda w:((hp(w) if .3<b_(w)<1.75 else (0,0,-9)),(0,0,0))))
    arms_only(a,lambda t:dict(head=(0,0,-2+3*q(b_(t))),L=grip(a,'L',at(t)+V((0,0,.05)),along=(-.75,.6,.05),out=.055,fist=.42,el=(1,-.25,-.6),roll=6),R=grip(a,'R',V(hp(t)),along=(mix(.35,.25,q(b_(t))),mix(.55,.35,q(b_(t))),mix(-.65,.75,q(b_(t)))),out=.005,fist=.62,el=(1,-.1,-.45))));a.faces=lambda t:dict(blink=.02,wide=.4,squint=0,open=.5*max(0,1-abs(b_(t)-1.5)/.45)+.16*abs(math.sin(b_(t)*2.6))*(b_(t)>1.9),brow=.2)
    area((-.2,.75,2.1),(-.2,-2,1.45),70,(.85,.9,1.),3.6,1.6,'tvlight2');s.expo=1.5
    s.cam=lambda t:(lambda u:dict(loc=V((1.0-.8*u,.42,1.52))+shake(t,.003),at=(.25-.35*u,-2.1,1.44),lens=30,focus=2.45,stop=2.0))((t-t0)/(t1-t0))
def dusted(m):
    """the same cloth after an hour in the snow: white where it faces up"""
    if m is None or not m.node_tree:return m
    k=m.name+'_dust';q=bpy.data.materials.get(k)
    if q:return q
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if b is None or 'opacity' in m.name.lower() or 'gone' in m.name:return m
    q=m.copy();q.name=k;t=q.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');N=t.nodes.new;L=t.links.new;g=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],sp.inputs[0]);no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=16.;no.inputs['Detail'].default_value=5.;no.inputs['Roughness'].default_value=.72;L(g.outputs['Position'],no.inputs['Vector']);ad=N('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L(no.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.75;L(sp.outputs[2],ad.inputs[2]);r=N('ShaderNodeMapRange');L(ad.outputs[0],r.inputs[0]);r.inputs[1].default_value=1.08;r.inputs[2].default_value=1.26;mx=N('ShaderNodeMix');mx.data_type='RGBA';L(r.outputs[0],mx.inputs[0]);i=b.inputs['Base Color']
    if i.is_linked:L(i.links[0].from_socket,mx.inputs[6])
    else:mx.inputs[6].default_value=tuple(i.default_value)
    mx.inputs[7].default_value=(.80,.84,.90,1);L(mx.outputs[2],i);return q
def snowcap(a,seed=1,sh=True):
    """nobody has moved for a while: a dusting on hats, hair and shoulders"""
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.parent==a.arm and o.name.startswith(a.name) and not any(q in o.name for q in('screen','phone','eye')):
            if o.data.users>1:o.data=o.data.copy()
            for i,m in enumerate(o.data.materials):o.data.materials[i]=dusted(m)
def texters(L,k0,lowered=None,blue=5.2):
    """people and their phones. lowered(k, t): 0 is reading, 1 is arm down and eyes up"""
    o={}
    for k,(w_,x,y,yw,how) in enumerate(L):
        fem='Female' in A.CAST.get(w_,w_);a=A.Actor(w_,(x,y,gz(x,y)),D_(yw),('f' if fem else 'm')+'_cell_phone_textmessage',5.+2.7*k,own=True,smooth=True);S.dress(a,w_,how,k+k0);texting(a,at=bar(20));snowcap(a,k);a.gaze=lambda t,a=a:palmspot(a,t)[0]+V((0,0,.05));o[w_]=a
    return o
def phones(s):
    """nobody is looking up"""
    Z.park(extra=False);t0=bar(19);t1=bar(21)
    o=texters([('Female_Adult_14',-2.3,-1.85,14,'w'),('Male_Adult_12',-1.62,-1.5,-12,'w'),('Female_Adult_17',-.98,-1.95,16,'w'),('boy',-.36,-2.05,-6,'h'),('Male_Adult_08',.26,-1.55,8,'w'),('Female_Adult_08',.92,-1.92,-16,'w'),('Male_Adult_17',1.6,-1.5,6,'h'),('Female_Adult_05',2.25,-1.9,-10,'w'),('Male_Adult_02',2.95,-1.4,4,'w'),('Female_Adult_12',-3.0,-1.3,8,'w')],20)
    for k,(n,a) in enumerate(o.items()):a.faces=blinky(k,3.1,blink=.06,squint=.12,frown=.22);phonelight(s,a,5.2)
    crowd([('he',-4.6,1.6,190,'w'),('cop',5.9,.8,160,'')],k0=40);s.expo=1.75;s.steady=.3;area((-6,-6,4),(0,-1.6,1.2),25,(.5,.66,1.),3)
    def cam(t):
        u=(t-t0)/(t1-t0);x=-1.55+2.5*u;return dict(loc=V((x-.25,-4.55+.15*u,1.34))+shake(t,.003),at=(x+.10,-1.8,1.34),lens=50,focus=2.75,stop=3.2)
    s.cam=cam
def palmspot(a,t,s_='R',up=.12):
    """where the hand is"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);q,l,r,at,yaw=a.body(t);W,Pp=a.rig.fk(q,V(l),Q(r));h=Pp[a.rig.i[s_+' Hand']];z=Q((0,0,1),yaw);return V(at)+(z@h)*a.root.scale[0],z
def phonelight(s,a,e,k=None):
    """a phone lights the face that looks at it"""
    l=point((0,0,0),e,(.30,.52,1.),.05)
    def f(w,t):
        p,z=palmspot(a,w);q=k(w) if k else 1.;l.location=p+z@V((.04,-.10,.13));l.data.energy=e*q
    s.every.append(f);return l
def apart(s):
    """a bench, two people, and a dog who has had enough of this"""
    Z.park(extra=False);t0=bar(21);t1=bar(23);b_=lambda t:beat(t)-B(21);Z.bench((0,1.1,0),0,2.35)
    h=A.Actor('he',(-.83,1.02,0),D_(-30),'m_sit_chair_idle_neutral_01',4.,own=True,smooth=True);S.dress(h,'he','w',5);x=A.Actor('she',(.83,1.02,0),D_(30),'f_sit_chair_idle_neutral_02',7.,own=True,smooth=True);S.dress(x,'she','w',8)
    pk=lambda b:ease((b-3.2)/1.)*(1-ease((b-4.9)/1.));arms_only(x,lambda t:crossed(chest=(4,0,2),head=(18-34*pk(b_(t)+.0),-3,5+2*pk(b_(t)))));h.faces=blinky(2,2.4,frown=.4,blink=.2,squint=.2);x.faces=blinky(4,2.9,frown=.5,blink=.2,brow=.0,angry=.3)
    pk2=lambda b:ease((b-5.0)/1.)*(1-ease((b-6.7)/1.));arms_only(h,lambda t:dict(head=(-16+36*pk2(b_(t)),3,7),chest=(0,0,6)));h.gaze=lambda t:(headtop(x,t,.08),pk2(b_(t)));x.gaze=lambda t:(headtop(h,t,.08),pk(b_(t)));snowcap(h,1);snowcap(x,5)
    look=mild(lambda t:keys(b_(t),[(-1,46),(.6,46),(1.9,-48),(3.1,-48),(4.4,46),(5.6,46),(6.7,0),(9,0)]),.10)
    g=P.Animal('beagle',(0,.35,gz(0,.35)),0,pose=lambda t:(lambda y:{'Neck1':(2*math.sin(t*2.1),0,y*.35),'Head':(-4+7*ease((b_(t)-6.6)/.8),y*.10+7*ease((b_(t)-6.7)/.8),y*.75),'Tail':(38,0,13*math.sin(t*4.2)*(1-.8*ease((b_(t)-6)/1.)))})(look(t)),lift=lambda t:(.002*math.sin(t*5.),0,0))
    crowd([('Female_Adult_12',-4.4,2.4,178,'h'),('Male_Adult_10',4.9,2.5,186,'w'),('Female_Adult_04',5.5,2.4,170,'w')],k0=50);s.expo=1.7;s.steady=.3;area((-2.6,-4.4,3.0),(0,1,.8),130,(1,.68,.42),1.5)
    for o in list(bpy.data.objects):
        if o.name.startswith('cube') and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='snow' and abs(o.location.y-1.1)<.5 and o.location.z<.6 and abs(o.location.x)<1.6:bpy.data.objects.remove(o)
    s.cam=lambda t:dict(loc=V((0,-3.25+.55*(t-t0)/(t1-t0),.96))+shake(t,.0025),at=(0,1.1,.82),lens=40,focus=(0,.8,.8),stop=2.0)
def window(s):
    """the man on the third floor"""
    Z.street();shop_sign();t0=bar(23);t1=bar(25);b_=lambda t:beat(t)-B(23);x0,x1,z0,z1=-1.62,-.38,8.7,10.45
    Z.room(x0-1.3,x1+1.5,z0-.95,z1+.5,.32,3.6,(.24,.25,.22),16,(1,.66,.36),(-2.2,2.6,9.6));area((-.2,2.8,9.2),(-1,.4,9.4),40,(.45,.60,1.),.7);area((-2.6,-2.6,10.6),(-1,.8,9.9),34,(.60,.74,1.),1.2)
    a=A.Actor('man',(-1.0,.98,z0-.52),0,'m_idle_breathe_01',1.,own=True,smooth=True);a.free=True;k=mild(lambda t:ease((b_(t)-5.4)/2.7),.1);up_=lambda b:ease((b-3.9)/1.3)
    cx=lambda t,sg:-1.0+sg*(.66-.34*k(t));cs=lambda t:.42+.62*k(t);edge=lambda t,sg:V((cx(t,sg)-sg*.31*cs(t)*.96,.55,z0+.92))
    def act(t):
        b=b_(t);q=up_(b);o={}
        for sd,sg in(('L',1),('R',-1)):h=grip(a,sd,edge(t,sg),along=(-.05,.95,.15),out=.02,fist=.75,el=(1,-.3,-.7));r_=('r',.24,.06,.86);h['at']=('r',)+tuple(mix(u,v,q) for u,v in zip(r_[1:],h['at'][1:]));h['fist']=mix(.35,.75,q);o[sd]=h
        return dict(chest=(0,0,3+3*q),head=(9*math.sin(b*.62)*(1-q),0,13+4*q),**o)
    arms_only(a,act);a.faces=blinky(3,2.2,frown=.35,blink=.22,squint=.2,brow=0.)
    cu=P.M('hiscurtain',(.20,.055,.05),.9,sheen=.4);C=[Z.curtain(0,.46,z0-.1,z1+.12,.62,cu,6) for _ in range(2)]
    for sg,c in zip((-1,1),C):s.every.append((c,lambda w,sg=sg:((cx(w,sg)+.006*math.sin(w*3+sg),.46,z0-.1),(0,0,0),(cs(w),1-.35*k(w),1.))))
    s.hazeon=False;s.lamps=[(-5.7,-4.25,4.2)];s.expo=1.55;area((-4.5,-6.5,9.),(-1,0,9.4),60,(.5,.65,1.),2.5);s.steady=.35
    s.cam=lambda t:(lambda u:dict(loc=V((-1.75+.62*u,-5.0+1.5*u,spline([(0,3.6),(.42,9.1),(1,9.85)],u)[0]))+shake(t,.004),at=(-1.0,0,spline([(0,5.3),(.42,9.60),(1,9.92)],u)[0]),lens=38+20*ease(u*1.5),focus=(-1,.7,9.8),stop=2.4))((t-t0)/(t1-t0))
# ---- rhythm for people who clap
def clapfit(n,b0=0.):
    """from which second, and how fast, so that the hands meet on the beat"""
    if n in _cl:return _cl[n]
    c=A.clip(n);a=next(x for x in A.ALL if isinstance(x,A.Actor));a.rig=getattr(a,'rig',None) or D.Rig(a);T_=np.arange(.6,c.len-.6,1/30.);d=[]
    for t in T_:q,l,r=a.raw((0.,n,t,0.),0.);W,Pp=a.rig.fk(q,V(l),Q(r));d.append((Pp[a.rig.i['L Hand']]-Pp[a.rig.i['R Hand']]).length)
    d=np.array(d);best=(0,1.,.6)
    for sp in np.arange(.70,1.31,.04):
        P_=BEAT*sp
        for st in np.arange(.6,min(4.,c.len-3.5),.03):
            k=np.arange(st,min(st+3.4,c.len-.6),P_);i=((k-.6)*30).astype(int);j=((k+P_/2-.6)*30).astype(int);j=j[j<len(d)];sc_=(d[j].mean()-d[i].mean())-.05*abs(sp-1)
            if sc_>best[0]:best=(sc_,sp,st)
    _cl[n]=(best[2],best[1]);return _cl[n]
_cl={}
CHEERS_M=[('m_cheer_02',.3),('m_wave_02',.9),('m_cheer_05',.3),('m_cheer_02',10.),('m_wave_02',2.6)];CHEERS_F=[('f_cheer_01',1.),('f_cheer_02',5.),('f_cheer_02',.5),('f_cheer_01',3.6),('f_wave_02',.8)]
def cheer(a,k,b,then=None,gain=1.):
    """a recorded person going off, from beat b on"""
    fem='Female' in A.CAST.get(a.name,a.name) or 'Female' in a.me.name or a.play[0][1][0]=='f';c,st=(CHEERS_F if fem else CHEERS_M)[k%5];H_.Perform(a,[(b,c+('~' if k%2 else ''),st,.92+.05*(k%3))],late=.13*((k*7)%5),gain=gain)
def clap(a,k,b=-99):
    fem=a.play[0][1][0]=='f';n='f_claphands_02' if fem else 'm_claphands_01';st,sp=clapfit(n);b0=math.floor(b) if b>-50 else B(1);H_.Perform(a,[(b0 if b>-50 else -99,n,st if b>-50 else st+((-99-round(-99))*BEAT)*sp,sp)],late=.03*((k*5)%4));P_=a.dance
    if b<-50:
        L_=A.clip(n).len-1.4;q0=P_.pose
        def pose(kk,bb,base=None):S0=P_.S[kk];per=math.floor((L_-st)/(BEAT*sp)/4)*4;P_.S[kk]=(S0[0],S0[1],st,sp,S0[4],S0[5]);bb2=(bb-round(S0[0]))%max(4,per)+S0[0];return q0(kk,bb2,base)
        P_.pose=pose
# ---- 0:56, somebody has to start
def granny(s):
    """she tries it small. Then the coat has to go"""
    Z.park(extra=False,moon=420);t0=bar(33);t1=bar(35);b_=lambda t:beat(t)-B(33);T1=bar(34);SW=3.9
    a=A.Actor('granny',(0,-1.9,0),D_(5),'f_idle_neutral_02',2.,own=True,smooth=True,name='before');S.dress(a,'granny','g',2);c=A.Actor('granny',(0,-1.9,0),D_(5),'f_idle_neutral_02',2.,own=True,smooth=True,name='after');P.tracksuit(c);hires(c)
    seg=[(B(33)-3,'f_dancing_neutral',4.4,1.02),(B(34)-1.2,'m_dancing_cool',1.9,1.02),(B(34)+3.2,'f_dancing_silly',12.6,1.05)]
    for x in(a,c):x.always=True;H_.Perform(x,seg,fade=.8)
    a.faces=lambda t:dict(blink=.12+.88*max(0,1-abs(b_(t)-1.2)/.2),smile=.15+.5*ease((b_(t)-1.5)/2.),squint=.35,brow=.2+.3*ease((b_(t)-2.5)/1.));c.faces=blinky(1,smile=.95,open=.40,blink=.05,squint=.25,cheek=.4)
    A_=[o for o in bpy.data.objects if o.name.startswith('before') and o.type=='MESH'];C_=[o for o in bpy.data.objects if o.name.startswith('after') and o.type=='MESH']
    co=empty_coat((.10,.012,.02),'granny');co.data.materials.clear();co.data.materials.append(X.cloth('burgundy',(.10,.012,.02),'wool'))
    s.every.append((co,lambda w:(lambda q:((-1.25*q,-1.9-2.1*q,.05+2.1*q-1.35*q*q),(D_(50*q),D_(-80*q),D_(50*q)),1+.12*q) if q>0 else ((0,-1.9,-9),(0,0,0),1.))((b_(w)-SW)/2.1)))
    def swap(w,t):
        late=b_(t)>=SW
        for o in A_:o.hide_render=late
        for o in C_:o.hide_render=not late
    s.every.append(swap);tg=target((0,-1.9,1.45));o=liven([('dad',-1.75,-.9,20,'d','m_idle_waiting_02',2.),('mom',1.65,-.95,-24,'w','f_idle_neutral_04',2.),('cop',-2.95,.1,30,'','m_idle_look_around_02',2.),('driver',2.7,.2,-30,'h','m_idle_neutral_03',2.),('boy',-1.05,-.15,8,'h','m_idle_neutral_05',2.),('he',-3.9,1.2,40,'w','m_gestic_laugh_low',1.),('she',.95,.55,-14,'w','f_gestic_laugh_low',1.),('Male_Adult_17',3.75,1.1,-38,'h','m_idle_nervous_01',2.),('Female_Adult_04',-2.1,1.5,18,'w','f_idle_neutral_06',2.),('Male_Adult_12',2.0,1.7,-14,'w','m_idle_neutral_06',2.)],5,tg)
    for k,(n,p) in enumerate(o.items()):
        q=lambda t,k=k:ease((b_(t)-1.2-(k*.37)%1.)/1.);p.faces=lambda t,k=k,q=q:dict(blink=.1,open=.30*q(t)*((k%3)/2),brow=.6*q(t),wide=.3*q(t),smile=.65*ease((b_(t)-4.2-.2*(k%3))/1.4),squint=0)
        if k in(0,1,4,6,9):cheer(p,k,B(34)+1.4+.45*k*.5,gain=.85)
        elif k in(2,3,7):H_.Perform(p,[(B(34)+1.8+.3*k,'m_claphands_01',1.,1.)])
    s.sky=Sky([GOLD(bar(32)-.05,seed=9,big=.95),F.Shell(T1-.02,'chrys',(-52,240,112),'lemon','gold',seed=3,big=1.,rise=0),F.Shell(T1+2*BEAT,'willow',(60,260,120),'gold',seed=6,rise=0)],power=6.5e6);area((-2.6,-6.6,2.7),(0,-1.8,1.2),190,(1,.68,.42),1.4);area((3.4,-5.4,2.6),(0,-1.8,1.2),50,(.55,.70,1.),2);s.expo=1.5;s.steady=.25
    def cam(t):
        b=b_(t);q=ease((b-3.4)/2.6);return dict(loc=V((.60-.75*q,-6.0+.85*ease(b/3.8)*(1-q)-.35*q,1.20-.40*q))+shake(t,.004),at=(.04,-1.9,1.18-.02*q),lens=45-13*q,focus=(0,-1.95,1.4),stop=2.0,roll=-1.6*math.sin((b-4)*math.pi/8)*q)
    s.cam=cam
def one(s,who,how,P_fn,faces,cam,extra=None,fill=190,play=None):
    """a quick look at somebody who is losing the fight"""
    Z.park(extra=False,moon=420);a=A.Actor(who,(0,-1.6,0),D_(4),play or idle(who,1),2.,own=True,smooth=True);S.dress(a,who,how,3) if how is not None else None
    if P_fn:D.Act(a,P_fn)
    a.faces=faces;s.sky=Sky([F.Shell(bar(34)+2*BEAT,'willow',(70,270,122),'gold',seed=6,rise=0),F.Shell(bar(35)-.1,'kamuro',(-60,250,125),'gold',seed=12,big=.9,rise=0),F.Shell(bar(36)-.05,'chrys',(52,240,110),'red','gold',seed=14,rise=0)],power=6.e6);area((-2.4,-5.8,2.5),(0,-1.6,1.1),fill,(1,.68,.42),1.3);area((3.2,-4.8,2.6),(0,-1.6,1.2),45,(.55,.70,1.),2);s.expo=1.5;s.cam=cam;return a
def spread1(s):
    """the cop's shoulder goes"""
    t0=bar(35);b_=lambda t:beat(t)-B(35);sw=lambda b:math.sin((b-.25)*math.pi)*ease((b+.4)/1.2)
    a=one(s,'cop',None,lambda t:(lambda b:crossed(hips=(.022*sw(b),0,.006+.012*(.5-.5*math.cos(b*r360)),0,3*sw(b),0),chest=(3*sw(b),7*sw(b),-2),head=(3,-4*sw(b),2+2.5*math.cos(b*r360))))(b_(t)),lambda t:dict(blink=.12,angry=.35*(1-ease(b_(t)/1.6)),frown=.4*(1-ease(b_(t)/1.4)),brow=.5*ease((b_(t)-.4)/.9),smile=.30*ease((b_(t)-.8)/.9),squint=.2),lambda t:dict(loc=V((.45,-4.45+.05*(t-t0),1.42))+shake(t,.003),at=(0,-1.6,1.38),lens=50,focus=2.85,stop=1.8))
    liven([('Female_Adult_04',-1.3,.6,40,'w','f_gestic_laugh_low',2.),('Male_Adult_12',1.5,.9,-30,'w','m_claphands_01',1.)])
def spread2(s):
    """the delivery driver fights it, and loses"""
    t0=bar(35.375);b_=lambda t:beat(t)-B(35.375);sw=lambda b:math.sin((b-.1)*math.pi/1.5+.6)
    a=one(s,'driver',None,lambda t:(lambda b,h_:dict(hips=(.085*h_,0,.03+.015*math.cos(b*r360/1.5*2),-7*h_,-10*h_,3),chest=(6*h_,9*h_,3),head=(3*h_,5*h_,4),L=grip(a_[0],'L',bxat(t)+V((-.0,.0,0)) if 0 else V(bxw(t,1)),along=(-.05,.95,.1),out=.0,el=(1,-.35,-.6),fist=.30,roll=70),R=grip(a_[0],'R',V(bxw(t,-1)),along=(-.05,.95,.1),out=.0,el=(1,-.35,-.6),fist=.30,roll=70),fL=(W_,.02,0,14,22*max(0,-h_)),fR=(-W_,.02,0,-14,22*max(0,h_))))(b_(t),sw(b_(t))),lambda t:dict(blink=.15,squint=.3,brow=.5,open=.12,smile=.7*ease((b_(t)-.5)/.8),frown=.5*(1-ease((b_(t)-.4)/.6))),lambda t:dict(loc=V((-.35,-5.2+.08*(t-t0),1.05))+shake(t,.003),at=(0,-1.6,1.06),lens=44,focus=3.5,stop=2.0))
    a_.append(a);liven([('Female_Adult_12',-1.7,.9,30,'h','f_dancing_neutral',4.),('boy',1.5,.6,-20,'h','m_dancing_neutral',3.)])
    for i,(z,sz,c) in enumerate(((1.02,(.46,.36,.26),(.33,.19,.09)),(1.25,(.36,.30,.20),(.30,.02,.02)))):
        o=P.present((0,0,0),sz,c,(.75,.5,.12) if i else (.5,.36,.2));s.every.append((o,lambda w,i=i,z=z:(lambda h_,b:((.085*h_*(1+.10*i),-1.985,z-.012*(1-math.cos(b*r360/1.5*2))),(0,D_(-3-3*i)*h_,D_(3*i+4*h_))))(sw(b_(w)-.10*i),b_(w))))
    def bxw(t,g):h_=sw(b_(t));return (.085*h_+g*.185,-1.90,.905)
a_=[]
def spread3(s):
    """Santa's belly has its own opinion"""
    t0=bar(35.75);b_=lambda t:beat(t)-B(35.75);Z.park(back=True,extra=False,moon=420);yw=D_(176);a=A.Actor('santa',(0,-1.15,gz(0,-1.15)),yw,'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);S.camp_chair((0,-1.15,gz(0,-1.15)),yw,S.CL['red'],1.12);d=lambda b:.5+.5*math.cos(b*r360);sw=lambda b:math.sin(b*math.pi);R0=lambda x,f,u:V(a.where)+Q((0,0,1),yw)@V((x,-f,u))
    ck=P.M('cookie',(.42,.21,.07),.8,bump=(60,.8,.006));pl=P.lathe([(.001,0),(.07,.0),(.115,.016),(.118,.020),(.07,.006),(.001,.006)],P.M('plate',(.75,.75,.74),.2),n=34);pp=lambda w:R0(.10+.01*sw(b_(w)),.385,.815+.014*(1-d(b_(w))));s.every.append((pl,lambda w:(tuple(pp(w)),(D_(5),D_(-3+4*sw(b_(w))),yw))))
    for i in range(6):c=P.lathe([(.001,-.006),(.031,-.006),(.033,0),(.030,.006),(.001,.007)],ck,n=18);s.every.append((c,lambda w,i=i:(lambda u:(tuple(pp(w)+V((.052*math.cos(i*1.05),.052*math.sin(i*1.05),.018+.030*max(0,math.sin((u-.1*(i%2))*math.pi))*(.5+.25*(i%3))))),(D_(18*math.sin(u*math.pi)*((i%2)*2-1)),D_(12*math.sin(u*math.pi)),i)))((b_(w)+.25)%1)))
    D.Act(a,lambda t:(lambda b:dict(hips=(.015*sw(b),.10+.012*d(b),-.012*(1-d(b)),0,3.5*sw(b),-6),chest=(2*sw(b),-5*sw(b),-5+3*d(b)),head=(-3*sw(b),6*sw(b),-3+4*d(b)),L=onpalm(a,'L',pp(t)+Q((0,0,1),yw)@V((.035,.02,.0)),along=(-.72,.62,.10),face=(0,-.06,1),fist=.10,el=(1,-.35,-.75)),R=arm('w',.40,.22,.16+.18*(1-d(b)),(1.,-.1,-.5),1.)))(b_(t)));a.faces=lambda t:dict(blink=.35,smile=.9,open=.22,squint=.4,brow=.4,cheek=.5)
    g=A.Actor('mom',(-1.05,-1.0,gz(-1.05,-1.)),D_(192),'f_sit_chair_idle_neutral_02',2.,own=True);X.winter(g,4);S.camp_chair((-1.05,-1.0,gz(-1.05,-1.)),D_(192),S.CL['blue']);g.faces=blinky(1,smile=.6,brow=.4);arms_only(g,lambda t:dict(head=(34,0,8)))
    liven([('Female_Adult_14',2.0,-2.8,200,'w','f_claphands_02',1.),('Male_Adult_12',2.7,-3.2,165,'w','m_claphands_01',1.),('Male_Adult_08',-3.0,-3.0,176,'w','m_gestic_laugh_low',1.)],9);k=area((-1.8,3.4,3.2),(0,-1.1,.9),190,(1,.60,.28),1.5);s.every.append(lambda w,t:setattr(k.data,'energy',190+20*math.sin(t*13)*math.sin(t*5)));s.expo=1.5;s.light=(.2,.13,.08)
    s.cam=lambda t:dict(loc=V((.30,1.78-.06*(t-t0),1.06))+shake(t,.003),at=(0,-1.1,.92),lens=42,focus=2.45,stop=2.0)
def spread4(s):
    """not him"""
    t0=bar(36.25);b_=lambda t:beat(t)-B(36.25);tap=lambda b:20*(.5-.5*math.cos(b*r360))
    a=one(s,'teen',None,lambda t:crossed(hips=(.02,0,.012,8,2,-1),chest=(4,0,-2),head=(16*(1-ease(b_(t)/1.2))+8,-3,-1),fL=(.13,.0,0,10,0),fR=(-.15,.10,0,-22,0)),lambda t:dict(blink=.42,frown=.35,squint=.3,angry=.1),None,fill=170);a.rig=D.Rig(a);d0=a.dance
    def dance(q,l,r,t):
        q,l,r=d0(q,l,r,t);W,Pp=a.rig.fk(q,V(l),Q(r));k=a.rig.i['R Foot'];up_=Q((1,0,0),D_(-tap(b_(t))));p=a.rig.p[k];q[k]=tuple((W[p]@a.rig.R[k]).inverted()@(up_@W[k]));return q,l,r
    a.dance=dance;a.tap=1;liven([('Female_Adult_17',-1.5,.7,60,'w','f_dancing_neutral',4.),('Male_Adult_08',1.6,.9,-50,'w','m_dancing_neutral',4.)])
    s.steady=.10;s.cam=lambda t:(lambda u:dict(loc=V((.55-.45*u,-3.7+.55*u,1.42-1.12*u))+shake(t,.002),at=(-.02-.12*u,-1.6-.1*u,1.38-1.28*u),lens=44+8*u,focus=(-.05,-1.7,1.4-1.3*u),stop=2.0))(ease((b_(t)-.25)/1.5))
# ---- 1:19, everybody
def dance(s):
    """everybody, the same steps, and a hat that nobody can keep"""
    S.park();t0=bar(45);t1=bar(49);b_=lambda t:beat(t)-B(45);RT=[(B(45)-4,'egypt'),(B(46)+.5,'cabbage'),(B(47)+1,'twist'),(B(48)+.6,'fists')]
    M_=[('cop',-4.3,-2.0,-4,''),('granny',-2.95,-2.65,3,'n'),('dad',-1.6,-2.05,-3,'d'),('boy',-.25,-2.6,3,'b'),('mom',1.10,-2.1,-2,'c'),('driver',2.45,-2.6,4,'h'),('nurse',3.8,-2.1,4,'k'),('works1',5.1,-2.6,-2,''),('works2',6.4,-2.0,4,'')]
    L=M_+[('he',-5.6,-.7,-8,'w'),('she',-4.4,-.55,6,'c'),('Male_Adult_10',-3.0,-.6,-4,''),('Female_Adult_12',-1.7,-.45,3,'hs'),('Male_Adult_17',-.4,-.7,-2,'h'),('Female_Adult_04',.9,-.5,4,'w'),('Female_Adult_17',3.5,-.6,6,'w'),('Male_Adult_06',4.8,-.45,2,''),('Male_Adult_12',6.1,-.6,9,'w'),('Female_Adult_08',-3.6,1.0,-3,'w'),('Male_Adult_04',-2.2,1.2,3,'hs'),('Female_Adult_05',-.9,1.1,0,'w'),('Male_Adult_08',.4,1.2,-3,'w'),('Female_Adult_14',1.7,1.1,3,'w'),('Male_Adult_02',3.0,1.2,-2,'w'),('Business_Male_07',4.3,1.0,4,'')]
    o={}
    for k,(w_,x,y,yw,h) in enumerate(L):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=k<9,smooth=k<9);o[w_]=a
        if h=='n':P.tracksuit(a)
        elif h=='c':X.coat(a,(.012,.02,.05),'navy2','puffer',8,2.3) if w_=='mom' else X.coat(a,(.10,.012,.02),'burgundy','wool',16,1.5);X.scarf(a,(.11,.115,.125),'grey',seed=k)
        elif h in('b','k'):X.scarf(a,(.30,.018,.02) if h=='b' else (.01,.11,.12),'red' if h=='b' else 'teal',seed=k)
        else:S.dress(a,w_,h,k+5)
        D.Dancer(a,RT,late=.022*((k*7)%6),gain=.92+.05*((k*5)%4),seed=k);a.faces=lambda t,k=k:dict(smile=.55+.12*(k%4),open=.15+.22*(.5+.5*math.sin(beat(t)*math.pi/4+k)),blink=.06+.9*max(0,1-abs((t*1.1+k*.7)%2.9-.08)/.10),squint=.25,brow=.2)
    sa=A.Actor('santa',(2.2,-.75,0),D_(2),'m_idle_neutral_02',2.);P.santa_suit(sa);D.Dancer(sa,RT,gain=.95,late=.07)
    P.Animal('goose',(-4.95,-3.0,gz(-4.95,-3.)),D_(24),pose=lambda t:(lambda b:{'Neck1':(8*math.sin(b*math.pi),0,0),'Head':(-8*math.sin(b*math.pi),0,12*math.sin(b*math.pi/2)),'Spine1':(0,6*math.sin(b*math.pi),0),'L Thigh':(9*math.sin(b*math.pi),0,0),'R Thigh':(-9*math.sin(b*math.pi),0,0)})(beat(t)))
    P.Animal('beagle',(.45,-3.15,gz(.45,-3.15)),D_(-10),pose=lambda t:(lambda b:{'Head':(6*math.sin(b*math.pi),0,20*math.sin(b*math.pi/2)),'Neck1':(4*math.sin(b*math.pi),0,0),'Tail':(20,0,34*math.sin(b*r360)),'L UpperArm':(5*math.sin(b*math.pi),0,0),'R UpperArm':(-5*math.sin(b*math.pi),0,0)})(beat(t)),lift=lambda t:(.012*(1-D.down(beat(t)/2)),0,2*math.sin(beat(t)*math.pi/2)))
    # the hat: thrown, turning, caught by the next head
    seq=[o['granny'],o['boy'],o['mom'],o['nurse']];J=[(1.0,3.0),(4.0,5.9),(7.0,9.2)];hat=P.loose_hat(scale=.98,tilt=.95);rest=lambda k,w:headtop(seq[k],w,.128)
    def hatpos(w):
        b=b_(w);k=sum(b>=e for _,e in J)
        if k<3 and b>J[k][0]:
            u=(b-J[k][0])/(J[k][1]-J[k][0]);p0,p1=rest(k,t0+J[k][0]*BEAT),rest(k+1,t0+J[k][1]*BEAT);p=p0.lerp(p1,u);p.z+=1.05*4*u*(1-u);p.y-=.22*math.sin(u*math.pi);return p,u*r360,k,1.
        if b>10.4:u=(b-10.4)*BEAT;p0=rest(3,t0+10.4*BEAT);return p0+V((-1.5*u,.9*u,3.9*u-1.55*u*u)),u*3.1,k,1.
        la=J[k-1][1] if k else -9;q=1-.22*math.exp(-(b-la)*3.2)*max(0,math.cos((b-la)*7)) if b>la else 1.;return rest(k,w),0.,k,q
    def hp(w):p,sp,k,q=hatpos(w);yw=seq[min(k,3)].yaw;return (tuple(p),(D_(-7)+.35*math.sin(sp),.5*math.sin(sp)*.8,yw+D_(-35)+sp),(.0098,.0098,.0098*q))
    s.every.append((hat,hp));s.sky=Sky([F.Shell(bar(45)-.06,'kamuro',(-70,260,128),'gold',seed=31,big=.95,rise=0),F.Shell(bar(46)-.03,'chrys',(20,250,118),'red','gold',seed=32,rise=0),F.Shell(bar(47)-.03,'chrys',(84,270,124),'green','lemon',seed=33,rise=0),F.Shell(bar(48)-.03,'kamuro',(6,235,140),'gold',seed=34,big=1.15,rise=0)],power=6.e6)
    area((-6,-8.4,3.6),(-3,-1.5,1.2),330,(1,.67,.40),2.2);area((4.5,-8.4,3.4),(3,-1.5,1.2),330,(1,.67,.40),2.2);s.expo=1.45;s.steady=.35
    def cam(t):
        b=b_(t);x=spline([(-1,-3.0),(0,-2.85),(4,-.9),(8.5,1.9),(11,2.3),(16,1.0)],b)[0];u=ease((b-8.8)/6.6);return dict(loc=V((x+.35*(1-u),mix(-6.5,-11.2,u),mix(.95,2.05,u)))+shake(t,.005),at=(mix(x+.15,.8,u),mix(-2.0,2.5,u),mix(1.32,2.9,u)),lens=mix(28,24,u),focus=mix(4.0,9.0,u),stop=2.2,roll=1.6*math.sin(b*math.pi/8)*(1-u))
    s.cam=cam
# ---- two ways of moving, one after the other
def then(a,f0,f1,ts,fade=1.0):
    """from one movement over into another. Which way round each joint turns is settled once, in the middle, so that no arm changes its mind on the way"""
    M={}
    def f(q,l,r,t):
        e=ease((t-ts)/fade)
        if e<=0:return f0(q,l,r,t)
        x1=f1(q.copy(),l,r,t)
        if not M:
            tm=ts+.5*fade;i=max([j for j,g in enumerate(a.play) if g[0]<=tm] or [0]);b=a.raw(a.play[i],tm);a.rig=getattr(a,'rig',None) or D.Rig(a);x_=[g(b[0].copy(),b[1],b[2],tm) for g in(f0,f1)];p0,p1=[np.array(v[0]) for v in x_];M['r']=(p0,A.align(p1,p0));d=H_.facing(a,x_[0])-H_.facing(a,x_[1]);M['y']=(d+math.pi)%(2*math.pi)-math.pi
        d=M['y']*(1-H_.smooth((t-ts-.5*fade)/(1.0+abs(M['y'])/.95)))
        if abs(d)>1e-4:z=Q((0,0,1),d);x1=(x1[0],np.array(z@V([float(v) for v in x1[1]])),np.array(tuple(z@Q([float(v) for v in x1[2]]))))
        if e>=1:return x1
        x0=f0(q.copy(),l,r,t);return A.glide(np.array(x0[0]),np.array(x1[0]),e,*M['r']),np.array(x0[1])*(1-e)+np.array(x1[1])*e,A.slerp(np.array(tuple(x0[2])),np.array(tuple(x1[2])),e)
    a.dance=f
def hands(a,fn):
    """whatever the body does, the hands hold on to something"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);prev=a.dance;leg=[a.rig.i[n] for n in a.rig.n if any(k in n for k in('Thigh','Calf','Foot','Toe','Pelvis'))]
    def f(q,l,r,t):
        if prev:q,l,r=prev(q,l,r,t)
        q=np.array(q);P_=D.soft(fn,t,.08,D.LAG)
        if P_ is None:return q,l,r
        q0=q.copy();P_['hips']=(0,)*6;o,_,_=D.solve(a,q,l,r,P_);o=np.array(o);o[leg]=q0[leg];return o,l,r
    a.dance=f
def every(s,name):
    """the moving things of a scene that have this name, taken out"""
    k=[m for m in s.every if isinstance(m,tuple) and m[0].name.startswith(name)];s.every=[m for m in s.every if not (isinstance(m,tuple) and m[0].name.startswith(name))];return k
def cast(n):return next(a for a in A.ALL if a.name==n)
def slower(fn,t0,k):return lambda w:fn(t0+(w-t0)*k)
_waltz,_up,_desert,_coast,_harbour,_pole,_curtain2,_sling,_gifts,_stomp,_water,_climb,typo2_0,ember_0,tvs_0,sky_words_0,flower_0,dive_0=waltz,up,desert,coast,harbour,pole,curtain2,sling,gifts,stomp,water,climb,typo2,ember,tvs,sky_words,flower,dive
def waltz(s):
    """music playing low. His partner is a mop"""
    _waltz(s);t0=bar(49);b_=lambda t:beat(t)-B(49);c=cast('cleaner');mp=every(s,'mop')[0][0];c.path=None;c.where=(-.20,2.65,0);yw=lambda t:D_(-34+15*b_(t)+4*math.sin(b_(t)*math.pi/2));c.path=mildpath(lambda t:((-.22+.10*math.sin(b_(t)*math.pi/2),2.65,0),yw(t)),.1);H_.Perform(c,[(-99,'m_x55_02',.6+((B(49)+99)*0),1.)]);P_=c.dance;P_.S=[(B(49)-2,'m_x55_02',1.2,.92)+P_.S[0][4:]];sw=lambda t:math.sin(b_(t)*math.pi/2-.5)
    def body_(t):
        q,l,r=c.raw(c.play[0],t);p=P_(q,l,r,t);at,y=c.path(t);h=Q((0,0,1),y)@V((float(p[1][0]),float(p[1][1]),0))*c.root.scale[0];return at[0]+h.x,at[1]+h.y,at[2],y+H_.facing(c,p)
    body_=mild(body_,.08)
    def mop(w):
        x_,y_,z_,y=body_(w);at=(x_,y_,z_);R_=Q((0,0,1),y);return tuple(V(at)+R_@V((.135+.02*sw(w),-.235,.10))),(D_(1+3*math.sin(b_(w)*math.pi/2)),D_(7.5+3*sw(w)),y)
    s.every.append((mp,mop));pt=lambda t,z:V(mop(t)[0])+__import__('mathutils').Euler(mop(t)[1]).to_matrix()@V((0,0,z))
    hands(c,lambda t:dict(head=(8+5*sw(t),8+5*sw(t),2),L=grip(c,'L',pt(t,1.33),t,along=(-.35,.9,.2),out=.03,fist=.85,el=(1,-.2,-.35)),R=grip(c,'R',pt(t,.96),t,along=(.58,.80,.05),out=.03,fist=.85,el=(1,-.35,-.6))));c.faces=lambda t:dict(blink=.92,smile=.55,brow=.35)
    n=cast('nurse');n.play=[(0.,'f_gestic_laugh_low',1.,1.)];n.dance=None;H_.Perform(n,[(B(49)+.6,'f_claphands_02',1.2,.95)],fade=1.2);n.faces=lambda t:dict(smile=.35+.6*ease((b_(t)-.6)/1.8),brow=.35,blink=.12+.88*max(0,1-abs(b_(t)-1.7)/.2),squint=.2);s.steady=.3
def up(s):
    """up and away: town after town, all on the same beat"""
    _up(s);t0=bar(50);t1=bar(51);Hz=lambda t:.9*math.exp(4.30*ease((t-t0)/(t1-t0)*.80+.08));s.steady=.2
    s.cam=lambda t:(lambda h,u:dict(loc=(0+.6*u,-.55*h-.3*u,h),rot=Q((0,0,1),.30*u)@(V((0,.10*h,-h))-V((0,-.12*h,0))).to_track_quat('-Z','Y'),lens=24,focus=50,stop=11))(Hz(t),(t-t0)/(t1-t0))
def town(s,L,rt,gain=1.05,fl=0,stand=None):
    """the same steps, somewhere else"""
    o={}
    for k,(w_,x,y,yw) in enumerate(L):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=True);o[w_]=a;H_.Perform(a,rt,late=.025*((k*7)%5),gain=.95+.05*((k*5)%3));a.faces=lambda t,k=k:dict(smile=.5+.12*(k%4),open=.15+.2*(.5+.5*math.sin(beat(t)*math.pi/4+k)),blink=.08,squint=.25)
    return o
def desert(s):
    """cowboys, a petrol station, and a reindeer nobody can switch off"""
    global town;t0=bar(51);t1=bar(53);b_=lambda t:beat(t)-B(51);T0_=town;town=lambda s_,L,rt,**k:T0_(s_,L,[(B(51)-4,'m_dancing_sexy',7.9),(B(52)+.3,'m_x93_03',.45)],**k);_desert(s);town=T0_;(pv,fn),=every(s,'rig');s.every.append((pv,slower(fn,t0,.46)));ri=cast('Male_Adult_12');ri.free=True;f0=ri.dance.fn;ri.dance.fn=slower(f0,t0,.46);s.steady=.25
    def cam(t):b=b_(t);u=(t-t0)/(t1-t0);dv=(1-ease((b+1.2)/4.4));return dict(loc=V((-1.5+2.9*ease(u),-6.2-.3*u-1.2*dv,1.0+.35*u+3.6*dv))+shake(t,.005),at=(.3+1.2*ease(u),.8,1.42-.75*dv+.12*u),lens=25,focus=6.3+1.5*dv,stop=2.8,roll=1.2*math.sin(b*math.pi/8)+3*dv)
    s.cam=cam
def coast(s):
    """a snowman made of sand, and the tide coming in"""
    _coast(s);t0=bar(53);t1=bar(54);b_=lambda t:beat(t)-B(53);P0=[(-3.0,-.7),(-1.9,-1.5),(1.15,-1.75),(2.35,-1.0),(3.3,-.1),(-3.7,.5),(2.2,1.9),(-2.2,2.0)]
    for k,a in enumerate([a for a in A.ALL if isinstance(a,A.Actor)]):x,y=P0[k%8];a.path=None;a.where=(x,y,gz(x,y));a.yaw=D_(-x*6);H_.Perform(a,[(B(53)-2.2,'m_wave_02',.75,.98)],late=.03*((k*5)%4),gain=1.)
    s.steady=.25
    def cam(t):b=b_(t);u=b/4;d=1-ease((b+1.4)/3.6);return dict(loc=V((-1.3+1.9*u,-6.0-1.0*d,1.05+.20*u+3.2*d))+shake(t,.005),at=(.0,.8,1.38-.7*d),lens=25,focus=5.6+1.2*d,stop=2.8,roll=1.2*math.sin(b*math.pi/8)-3*d)
    s.cam=cam
def harbour(s):
    """a line of fishermen and one long swaying line of fish"""
    _harbour(s);t0=bar(54);t1=bar(56);b_=lambda t:beat(t)-B(54);F_=[m[0] for m in every(s,'fish')];dx=1.06;X0=-3.05+dx;yf=-.83;men=[(k-1,a) for k,a in enumerate([a for a in A.ALL if isinstance(a,A.Actor)][:6])];print('fish',len(F_),flush=True)
    for k,a in men:a.where=(X0+k*dx,-.36,0);a.yaw=0.;a.play=[(0.,'m_idle_neutral_0%d'%(2+k),(k+1)*1.7,1.)]
    def sw(k,b):
        """-1: turned to the one who gives, 1: turned to the one who takes"""
        h=math.floor(b/2);u=b/2-h;c=-math.cos(ease(u)*math.pi*.5+u*math.pi*.5);return c if (k+h)%2==0 else -c
    def at(k,b):
        x=sw(k,b);h=math.floor(b/2);full=(k+h)%2==0;return V((X0+k*dx+.5*dx*x,yf-.05*(1-x*x),1.05+(.07 if full else -.03)*(1-x*x)))
    BL=4.;last=4;rise=lambda b:ease((b-BL-.9)/2.2)
    def lastat(b):
        g=at(last-1,BL-1e-3);c=V((X0+last*dx,yf+.12,1.16));u=V((X0+last*dx,-.60,2.10));return g.lerp(c,ease((b-BL)/1.2)).lerp(u,rise(b))
    def fish(j):
        def f(w):
            b=b_(w);h=math.floor(b/2);k=h+2*j
            if j==JL and b>=BL:p=lastat(b);return (tuple(p),(D_(-8+4*math.sin(w*7)),D_(-10*rise(b)),D_(3*math.sin(w*2))),1.12)
            if k<-1 or k>=last:return ((0,0,-9),(0,0,0),1.)
            x=sw(k,b);return (tuple(at(k,b)-V((.10,0,.50))*((1-ease((b/2-h)/.30)) if k<0 else 0)),(D_(-6+5*math.sin(w*8+j)),D_(3*math.sin(w*3+j)),D_(16*x)),1.12)
        return f
    JL=1                                            # this one is between the last two when the music lifts
    for i,o in enumerate(F_):
        j=JL-i
        if i<7:s.every.append((o,fish(j)))
        else:o.location=(0,0,-9)
    for k,a in men:
        def hold_(t,k=k,a=a):
            b=b_(t);p=lastat(b) if k==last and b>=BL else at(k,b) if k<last else V((X0+last*dx-.42*ease((b-BL+1.7)/1.5),yf+.1,1.04));r_=rise(b) if k==last else 0;x=sw(k,b) if k<last else -ease((b-BL+1.7)/1.5)*(1-ease((b-BL)/1.2));al=(-.12,.90,.20) if r_<.5 else (0,.15,1.)
            return dict(hips=(.05*x,0,.02+.015*(1-x*x),13*x,-3*x,3-5*r_),chest=(20*x,3*x,3-9*r_),head=(16*x,0,5-22*r_),L=grip(a,'L',p+V((.13,.02,-.05)),along=al,out=.0,fist=.28,roll=70*(1-r_),el=(1,-.35,-.5)),R=grip(a,'R',p+V((-.13,.02,-.05)),along=al,out=.0,fist=.28,roll=70*(1-r_),el=(1,-.35,-.5)),fL=(W_+.03,.02,0,14,8*max(0,-x)),fR=(-W_-.03,.02,0,-14,8*max(0,x)))
        D.Act(a,hold_);a.faces=(lambda t:dict(smile=.4+1.0*rise(b_(t)),open=.12+.45*rise(b_(t)),brow=.3+.4*rise(b_(t)),blink=.1,squint=.2)) if k==last else (lambda t,k=k:dict(smile=.45+.12*(k%3),open=.12+.1*(k%2),blink=.10+.88*max(0,1-abs((t+k*.6)%2.7-.1)/.1),squint=.25))
    s.steady=.3
    def cam(t):
        b=b_(t);u=b/8;d=1-ease((b+1.3)/4.);q=ease((b-2.6)/3.4);return dict(loc=V((mix(-2.0+1.*u,X0+last*dx-.95,q),mix(-5.5,-3.9,q)-1.*d,mix(1.25,1.32,q)+3.2*d))+shake(t,.005),at=(mix(-1.0+.7*u,X0+last*dx-.30,q),-.35,mix(1.12,1.52,q)-.7*d),lens=mix(29,31,q),focus=mix(5.2,3.6,q)+1.*d,stop=2.4,roll=1.*math.sin(b*math.pi/8)+3*d)
    s.cam=cam
def pole(s):
    """two hundred penguins do it better"""
    _pole(s);t0=bar(56);t1=bar(57);b_=lambda t:beat(t)-B(56);s.every=[(m[0],slower(m[1],t0-4*BEAT*0,.5)) if isinstance(m,tuple) and m[0].name[:2] in('pg','fl') else m for m in s.every]
    for k,a in enumerate([a for a in A.ALL if isinstance(a,A.Actor)]):H_.Perform(a,[(B(56)-3,'m_x15_04',3.7,1.)],late=.03*k);a.where=(a.where[0]*1.25,a.where[1],gz(a.where[0]*1.25,a.where[1]))
    s.steady=.25
    def cam(t):b=b_(t);u=b/4;d=1-ease((b+1.4)/3.6);q=ease((b-1.2)/2.6);return dict(loc=V((.2+.5*u,-5.0-.6*q-1.*d,1.15+1.05*q+3.*d))+shake(t,.005),at=(.25+.4*q,2.0+1.5*q,1.2-.1*q-.6*d),lens=26,focus=mix(4.6,8.,q),stop=3.2,roll=1.*math.sin(b*math.pi/8)-3*d)
    s.cam=cam
def curtain2(s):
    """he opens it. It surprises him"""
    _curtain2(s);t0=bar(58);b_=lambda t:beat(t)-B(58);a=cast('man');a.free=True;a.where=(-1.0,.98,a.where[2]);a.play=[(0.,'m_idle_breathe_01',1.,1.)];z0=8.7;op=mild(lambda t:ease((b_(t)-.25)/1.7),.08);C=[m[0] for m in s.every if isinstance(m,tuple)];s.every=[m for m in s.every if not isinstance(m,tuple)];cx=lambda t,sg:-1.0+sg*(.32+.30*op(t));cs=lambda t:1.04-.62*op(t)
    for sg,c in zip((-1,1),C):s.every.append((c,lambda w,sg=sg:((cx(w,sg),.46+.006*math.sin(w*2.4),z0-.1),(0,0,0),(cs(w),1+.8*op(w),1.))))
    edge=lambda t,sg:V((cx(t,sg)-sg*.31*cs(t)*.92,.56,z0+.86));down_q=lambda b:ease((b-2.3)/1.5)
    def act(t):
        b=b_(t);q=down_q(b);o={}
        for sd,sg in(('L',1),('R',-1)):h=grip(a,sd,edge(t,sg),along=(-.05,.95,.15),out=.02,fist=.75,el=(1,-.3,-.7));h['at']=('r',)+tuple(mix(u,v,q) for u,v in zip(h['at'][1:],(.24,.08,.86)));h['fist']=mix(.75,.3,q);o[sd]=h
        return dict(chest=(0,0,5-8*op(t)),head=(3*math.sin(t*.9)*(1-q),0,10-15*op(t)),**o)
    arms_only(a,act);s.steady=.25
def then_cheer(a,k,ts,seg=None):
    """whatever they were doing, they stop and cheer"""
    f0=a.dance or (lambda q,l,r,t:(q,l,r));c=seg or CHEERS_M[k%5];H_.Perform(a,[(beat(ts)-.6,c[0]+('~' if k%2 else ''),c[1],1.)],fade=.01);f1=a.dance;then(a,f0,f1,ts,.75)
def sling(s):
    """presents, by air. Eight people and one good idea"""
    _sling(s);t0=bar(59);b_=lambda t:beat(t)-B(59);tr=t0+5.7*BEAT;rel=t0+(tr-t0)*.42;pc,pf=next(m for m in s.every if isinstance(m,tuple) and m[0].name.startswith('pouch'));py=lambda w:pf(min(w,rel))[0][1];PL={'Fire_Male_06':(-.525,.36,None),'Fire_Male_01':(.525,.36,None),'boy':(.0,.52,None),'driver':(-.68,1.05,'Fire_Male_06'),'works1':(.68,1.05,'Fire_Male_01'),'girl':(.02,1.10,'boy'),'cop':(-.60,1.70,'driver'),'dad':(.60,1.72,'works1')};back=lambda w:.42*ease((w-rel)/.55)
    for k,(n,(x,dy,fr)) in enumerate(PL.items()):
        a=cast(n);kid=n in('boy','girl');h=a.leg/.895;a.path=mildpath(lambda t,x=x,dy=dy,k=k:((x,py(t)-dy-back(t)*(1+.12*(k%3)),gz(x,py(t)-dy)),D_(180+(5 if x<0 else -5 if x>.1 else 0))),.05)
        def act(t,a=a,k=k,h=h,kid=kid,fr=fr,x=x):
            f=ease((t-rel)/.25);st=math.sin((t-t0)*5.5+k*1.3);g=1-f;o={}
            for sd,sg in(('L',-1),('R',1)):      # they face us: their left is on the other side
                if fr:q=cast(fr).path(t)[0];p=V((q[0]+sg*.155,q[1]-.02,q[2]+(1.02 if fr!='boy' else .80)));al=(-.10,.97,.05)
                elif n=='boy' or kid:p=V((sg*.10,py(t)-.03,.70));al=(-.1,.95,.2)
                else:s_=-1 if x<0 else 1;p=V((s_*.325,py(t)-.030,.90+(.15 if sg*s_<0 else -.13)))
                if not fr and not kid:o[sd]=onpalm(a,sd,p,t,along=(s_*.80,.60,.0),face=(0,-1,0),fist=.34,el=(1,-.35,-.6));continue
                o[sd]=grip(a,sd,p,t,along=al,out=.0,fist=.9,el=(1,-.35,-.6))
            D0=a.path(t0)[0][1]-a.path(t)[0][1];ft={}
            for sd,sg,ph in(('L',1,0.),('R',-1,.5)):      # each foot stays where it is until it is time for the next step back
                u=(D0/.46+ph+.13*k)%1;q=u/.62 if u<.62 else 1-ease((u-.62)/.38);ft['f'+sd]=(sg*.17,.09+(-.143+.286*q),.075*math.sin((u-.62)/.38*math.pi) if u>=.62 else 0.,sg*10,0)
            return dict(hips=(.015*st,-.15,.13*h,0,1.5*st,-15),chest=(2*st,0,6),head=(3*st,0,11),**ft,**o)
        D.Act(a,act);a.soft=.05;then_cheer(a,k,rel+.02);a.faces=lambda t,k=k:(lambda f:dict(angry=.45*(1-f),frown=.35*(1-f),squint=.5*(1-f)+.2,open=.18+.5*f,wide=.5*f,brow=.7*f,blink=.12*(1-f),smile=.3+.5*f))(ease((t-rel)/.3))
    for k,n in enumerate(('mom','Female_Adult_04','Male_Adult_12')):a=cast(n);a.dance=None;clap(a,k);then_cheer(a,k,rel+.1,(CHEERS_F if n!='Male_Adult_12' else CHEERS_M)[k])
    f0=s.cam;s.steady=.25;s.cam=lambda t:{**f0(t),'roll':0.}
def gifts(s):
    """what everybody wanted"""
    _gifts(s);t0=bar(61);b_=lambda t:beat(t)-B(61);wh={'dad':(.9,('m_cheer_02',.3)),'boy':(2.6,('m_wave_02',.7)),'girl':(4.4,('f_cheer_02',.35)),'mom':(4.9,('f_claphands_02',1.)),'granny':(1.6,('f_cheer_01',1.)),'driver':(3.0,('m_cheer_05',.3)),'Male_Adult_12':(3.3,('m_claphands_01',1.)),'Female_Adult_14':(1.3,('f_gestic_listen_excited_01',1.2)),'Female_Adult_17':(2.9,('f_cheer_02',5.2)),'Male_Adult_08':(5.0,('m_cheer_02~',10.)),'Female_Adult_04':(4.6,('f_wave_02',.8)),'Male_Adult_17':(2.2,('m_cheer_01',11.))}
    for k,a in enumerate([a for a in A.ALL if isinstance(a,A.Actor)]):
        if a.name in wh:b,(c,st)=wh[a.name];a.dance=None;H_.Perform(a,[(B(61)+b+.1*(k%3),c,st,.95)],fade=1.)
    s.steady=.3
SOLO2=[(B(64)-1.5,'m_x15_04',3.75),(B(64)+3.4,'m_x90_31',2.15,1.02),(B(66)+2.3,'m_cheer_02',9.75)]
def circle(s,b0,b1):
    """everybody round him"""
    S.park();t0=bar(b0);b_=lambda t:beat(t)-B(64);Z.area((0,-3,15),(0,-3,0),300,(.46,.62,1.),16,name='moon')
    a=A.Actor('teen',(0,-1.5,0),D_(4),'m_idle_neutral_02',1.,own=True,smooth=True);hires(a)
    if b0==63:
        c=lambda t:beat(t)-B(63);arms_only(a,lambda t:crossed(hips=(.012*math.sin(c(t)*math.pi/2),0,.008,0,2*math.sin(c(t)*math.pi/2),0),chest=(0,2*math.sin(c(t)*math.pi/2),-2),head=(22*math.sin(c(t)*1.1),-3,1)));f0=a.dance;H_.Perform(a,[(-99,'m_dancing_neutral',3.)]);P_=a.dance;P_.S=[(B(63)-1,'m_dancing_neutral',3.2,1.)+P_.S[0][4:]];then(a,f0,P_,bar(63)+1.5*BEAT,1.1);a.faces=lambda t:dict(blink=.35-.25*ease((c(t)-1.6)/1.4),frown=.3*(1-ease((c(t)-1.6)/1.4)),smile=.45*ease((c(t)-2.2)/1.5),squint=.3)
    else:H_.Perform(a,SOLO2,fade=.8,stay=.55);a.faces=lambda t:dict(smile=.8,open=.20+.10*math.sin(t*3),blink=.10,squint=.35,brow=.3)
    W=[('granny','n'),('dad','d'),('mom','w'),('boy','h'),('girl',''),('cop',''),('driver','h'),('he','w'),('she','w'),('works1',''),('works2',''),('nurse','hs'),('Male_Adult_10',''),('Female_Adult_12','hs'),('Male_Adult_17','h'),('Female_Adult_04','w'),('Female_Adult_17','w'),('Male_Adult_06',''),('Male_Adult_12','w'),('Female_Adult_08','w'),('Fire_Male_06',''),('Male_Adult_08','w'),('Female_Adult_14','w')]
    for k,(w_,h) in enumerate(W):
        n=12 if k<12 else 11;j=k if k<12 else k-12;an=(j+.5*(k>=12))/n*r360+.12*math.sin(k*2.3)+.26;q=(3.75 if k<12 else 5.0)+.18*math.sin(k*1.9);x,y=q*math.sin(an)*1.1,-1.5+q*math.cos(an)*.98
        if y>2.6:y=2.6
        yw=math.atan2(0-x,-( -1.5-y));p=A.Actor(w_,(x,y,0),yw+D_(8*math.sin(k)),idle(w_,k),k*1.7%9,own=True);P.tracksuit(p) if h=='n' else S.dress(p,w_,h,k+3);st=k%4
        if st in(0,2):clap(p,k)
        elif st==1 or b0==63:D.Dancer(p,[(-99,('cool','fsilly','hips','silly')[k%4])],late=.05*(k%4),gain=.9,flip=k%3==1);P_=p.dance;P_.S=[(B(63)-3.-.5*(k%3),)+P_.S[0][1:]]
        else:H_.Perform(p,[(B(63)-1,'m_claphands_01' if p.play[0][1][0]=='m' else 'f_claphands_02',1.,1.),(B(64)+1.5+.7*(k%5),*(CHEERS_M if p.play[0][1][0]=='m' else CHEERS_F)[k%5]),(B(65)+2+.5*(k%4),*(CHEERS_M if p.play[0][1][0]=='m' else CHEERS_F)[(k+2)%5])],fade=.8)
        p.faces=lambda t,k=k:dict(smile=.7,open=.25+.25*(.5+.5*math.sin(beat(t)*math.pi/4+k)),blink=.08,squint=.2,brow=.4)
    s.sky=Sky([F.Shell(bar(61.2),'willow',(-20,250,130),'gold',seed=90,rise=0),F.Shell(bar(63)-.04,'chrys',(-60,250,122),'pink','gold',seed=91,rise=0),F.Shell(bar(64)-.04,'kamuro',(40,250,130),'gold',seed=92,rise=0),F.Shell(bar(65)-.04,'chrys',(-80,250,124),'blue','silver',seed=93,rise=0),F.Shell(bar(65.5)-.04,'chrys',(70,260,118),'violet','gold',seed=94,rise=0),F.Shell(bar(66)-.04,'palm',(-10,240,126),'gold',seed=95,rise=0),F.Shell(bar(66.5)-.04,'chrys',(-90,260,116),'red','gold',seed=96,rise=0)],power=6e6);area((-2.4,-5.6,4.2),(0,-1.5,1.),380,(1,.70,.44),1.2);area((2.8,-5.0,3.6),(0,-1.5,1.),130,(.55,.68,1.),1.6);area((0,1.4,5.2),(0,-1.5,.8),420,(1,.78,.55),.7);s.expo=1.4;s.steady=.35
def party(s):
    """the circle opens"""
    t0=bar(63);t1=bar(64);circle(s,63,64);b_=lambda t:beat(t)-B(63);s.cam=lambda t:(lambda b,u:dict(loc=V((mix(2.6,.55,ease(u)),mix(-6.6,-4.3,ease(u)),mix(3.2,1.32,ease(u))))+shake(t,.006),at=(0,-1.2,mix(.95,1.24,ease(u))),lens=mix(24,27,u),focus=(0,-1.4,1.3),stop=2.2))(b_(t),(t-t0)/(t1-t0))
def teen(s):
    """he is extraordinary"""
    t0=bar(64);t1=bar(67);circle(s,64,67);b_=lambda t:beat(t)-B(64)
    def cam(t):b=b_(t);a=D_(14-62*(b/12));lo=ease((b-3.)/2.)*(1-ease((b-9.8)/2.));d=3.05+.10*lo;return dict(loc=V((d*math.sin(a),-1.5-d*math.cos(a),1.05-.50*lo))+shake(t,.006),at=(0,-1.5,1.10-.32*lo),lens=25,focus=(0,-1.5,1.),stop=2.2,roll=1.5*math.sin(b*math.pi/8))
    s.cam=cam
def headpoint(a,p,t):
    """where a point of the head is in the room. p: centimetres, in the space hats are cut in"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);q,l,r,at,yaw=a.body(t);W,Pp=a.rig.fk(q,V(l),Q(r));i=a.rig.i['Head'];b=a.arm.data.bones['Bip01 Head'];B_=a.me.matrix_parent_inverse@a.me.matrix_basis;rel=(B_@V(tuple(p))-b.head_local)*.01;w=W[i]@(b.matrix_local.to_quaternion().inverted()@rel)+Pp[i];return V(at)+(Q((0,0,1),yaw)@w)*a.root.scale[0]
def floating(a,objs,off):
    """something worn that is not on yet. off(t): centimetres right, back, up from where it belongs, and a tilt"""
    out=[]
    for o in objs:
        PI_=o.matrix_parent_inverse.copy();B0=o.matrix_basis.copy();o.rotation_mode='XYZ'
        def f(w,o=o,PI_=PI_,B0=B0):
            x,y,z,tilt=off(w);c=V(X.skull(a)[0])+V((0,0,3));T_=Matrix.Translation(V((x,y,z))+c)@Matrix.Rotation(D_(tilt),4,'Y')@Matrix.Translation(-c);A_=PI_@B0      # clothes space to armature space
            Bn=PI_.inverted()@A_@T_@A_.inverted()@A_;l,q,sc=Bn.decompose();return tuple(l),tuple(q.to_euler()),tuple(sc)
        out.append((o,f))
    return out
def warm(s):
    """the coat is on. Then so is mom"""
    t0=bar(70);t1=bar(71);b_=lambda t:beat(t)-B(70);Z.park(back=True,extra=False,moon=260);gx,gy=3.35,2.78;g=A.Actor('girl',(gx,gy,gz(gx,gy)),D_(182),'f_idle_breathe_01',3.,own=True,smooth=True,name='girl');yellow(g);hires(g);m=A.Actor('mom',(gx+.05,gy-.34,gz(gx,gy-.34)),D_(178),'f_idle_breathe_02',2.,own=True,smooth=True);X.winter(m,4);k=mild(lambda t:ease((b_(t)-.7)/1.8),.08);lean=mild(lambda t:ease((b_(t)-1.4)/1.8),.08);zz=gz(gx,gy)
    # first both hands at the collar, then all the way round
    def her(t):
        q,l=k(t),lean(t);o={}
        for sd,sg in(('L',-1),('R',1)):
            v=-sg;p0=V((gx+sg*.105,gy+.060,zz+1.150));p1=V((gx-sg*(.120 if sd=='L' else .150),gy+(.205 if sd=='L' else .180),zz+(1.035 if sd=='L' else .955)));p=p0.lerp(p1,q)+V((sg*.05,.05,0))*math.sin(q*math.pi)
            o[sd]=onpalm(m,sd,p,along=(mix(-.35*v,-.93*v,q),mix(.90,-.10,q),mix(-.25,-.34,q)),face=(mix(-.55*v,-.10*v,q),mix(-.10,-1.,q),mix(-.80,-.05,q)),fist=mix(.45,.36,q),el=(1.,-.05,-.35))
        return dict(hips=(-.02*q,.06+.05*q,.085+.055*q,0,-2*q,10+5*q),chest=(-3*q,-3*q,10+4*q),head=(-3*l,-10*l,14-7*l),fL=(.17,-.12,0,10,0),fR=(-.15,.02,0,-10,0),**o)
    m.gaze=lambda t:headtop(g,t,.06);D.Act(m,her);m.faces=lambda t:dict(blink=.12+.72*lean(t),smile=.35+.45*lean(t),squint=.2,brow=.15)
    def child(t):
        q,l=k(t),lean(t);return dict(hips=(0,-.02*l,0,0,0,-2*l),chest=(0,1.5*l,5-8*l),head=(5*l,8*l,15-22*l),L=dict(at=('r',mix(.17,-.02,q),mix(.10,.235,q),mix(.66,.985,q)),el=(1,-.3,-.6),fist=.35,roll=0),R=dict(at=('r',mix(.17,.02,q),mix(.10,.225,q),mix(.66,.945,q)),el=(1,-.3,-.6),fist=.35,roll=0))
    arms_only(g,child);g.faces=lambda t:(lambda q,l:dict(blink=max(.18+.0*q,.90*ease((b_(t)-1.9)/.9)),brow=.35*q*(1-l)+.2,smile=.10*q+.65*l,frown=.40*(1-q),squint=.1+.2*l,cheek=.5*l))(k(t),lean(t))
    key=area((2.2,5.6,2.6),(3.35,2.7,1.25),40,(1,.64,.34),1.1);area((3.45,4.35,.75),(3.36,2.9,1.36),7.5,(1,.70,.46),.7);area((5.4,2.0,2.2),(3.35,2.8,1.3),12,(.45,.60,1.),.6);s.light=(.14,.10,.07);s.expo=1.45;s.warm=lambda t:-.01+.04*k(t);s.snow=dict(n=5200,box=9.);s.every.append(lambda w,t:setattr(key.data,'energy',mix(36,72,k(t))));s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((3.06+.12*u,4.74-.16*u,1.36))+shake(t,.002),at=(3.38,2.72,1.245),lens=53,focus=(3.36,2.92,1.28),stop=2.2))((t-t0)/(t1-t0))
def chair(s):
    """the chair opens at the first try. It is not for him"""
    t0=bar(71);t1=bar(72);b_=lambda t:beat(t)-B(71);Z.park(back=True,extra=False,moon=430);cx,cy=-.15,-1.35;cz=gz(cx,cy);yaw=D_(176)
    o=mild(lambda t:keys(b_(t),[(-1,.10),(.05,.12),(1.05,1.06),(1.4,1.),(9,1.)]),.07);place=mild(lambda t:(cx,cy,cz+.07*(1-ease((b_(t)-.5)/.6))*ease((b_(t)+.8)/.8)),.07);turn=lambda t:(0,0,yaw);ch=P.Chair((cx,cy,cz),yaw,open=o,path=lambda t:(place(t),turn(t)));s.every.append(ch)
    a=A.Actor('dad',(cx-.04,cy-.72,gz(cx,cy-.72)),D_(178),'m_idle_neutral_02',3.,own=True,smooth=True);S.dress(a,'dad','d',1);turnq=mild(lambda t:ease((b_(t)-1.3)/1.1),.08);inv=mild(lambda t:ease((b_(t)-1.9)/1.2),.08);mx,my=1.75,-2.55
    def act(t):
        b=b_(t);q,i=turnq(t),inv(t);st=1-ease((b-.4)/1.0);o_={}
        for sd,g in(('L',1),('R',-1)):
            h=grip(a,sd,chairtops(o(t),place(t),turn(t),g)+V((0,-.02,.02)),along=(0,.9,-.35),out=.012,fist=.9,el=(1.,-.35,-.25),wrist=-14)
            if sd=='R':h['at']=('r',)+tuple(mix(u,v,i) for u,v in zip(h['at'][1:],(.44,.40,1.02)));h['fist']=mix(.9,.05,i);h['wrist']=mix(-14,0,i);h['roll']=-80*i;h['el']=tuple(mix(u,v,i) for u,v in zip((1.,-.35,-.25),(.7,-.5,-.6)))
            o_[sd]=h
        return dict(hips=(0,-.02,.045*st+.01,-6*q,0,9*st+2),chest=(-14*q,0,10*st+2-3*q),head=(-38*q,-4*i,16*st+3-5*q),fL=(.16,-.05,0,14,0),fR=(-.17,.05,0,-16,0),**o_)
    D.Act(a,act);a.faces=lambda t:dict(wide=.45*max(0,1-abs(b_(t)-1.2)/.7),brow=.5*max(0,1-abs(b_(t)-1.2)/.8)+.35*inv(t),smile=.15+.65*turnq(t),open=.12*max(0,1-abs(b_(t)-1.2)/.6)+.10*inv(t),blink=.1+.85*max(0,1-abs(b_(t)-1.75)/.2),cheek=.4*inv(t))
    m=A.Actor('man',(mx,my,gz(mx,my)),D_(-62),'m_walk_slow_01',0.,own=True,smooth=True);hires(m);X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);c1=A.clip('m_walk_slow_01');v=c1.v*m.leg/.895;m.play=[(0.,'m_idle_breathe_02',2.,1.)]
    far=lambda t:(lambda w:(w-.45*(1-math.exp(-w/.45)))*v)(max(0,(b_(t)-1.75))*BEAT)
    def way(t):
        d=far(t);y_=D_(-62);x,y=mx+math.sin(y_)*d,my-math.cos(y_)*d;return ((x,y,gz(x,y)),y_)
    a.gaze=lambda t:((V((cx,cy,cz+.70)),1.) if b_(t)<1.55 else (headtop(m,t,.08),ease((b_(t)-1.6)/.6)));m.gaze=lambda t:((V((cx,cy,cz+.55)),1.) if b_(t)<2.9 else (headtop(a,t,.08),ease((b_(t)-2.9)/.5)))
    m.path=mildpath(way);up_=mild(lambda t:ease((b_(t)-1.5)/1.3),.08);stand=lambda q,l,r,t:(q,l,r);stroll=lambda q,l,r,t:m.raw((0.,'m_walk_slow_01',.1+far(t)/v,0.),0.);then(m,stand,stroll,t0+1.45*BEAT,.75);hands(m,lambda t:dict(chest=(0,0,5*(1-up_(t))),head=(3*(1-up_(t)),0,18-19*up_(t))));m.faces=lambda t:dict(brow=.6*up_(t),smile=.55*ease((b_(t)-2.5)/1.3),blink=max(.15,.92*max(0,1-abs(b_(t)-1.6)/.25)),open=.08*up_(t))
    E.lamp(2.6,-3.4,3.5,42);area((-1.6,1.4,2.6),(-.3,-1.6,1.),70,(1,.66,.38),1.2);area((2.6,.6,2.8),(1.4,-2.4,1.3),60,(1,.68,.42),1.);area((0,-5.2,3.),(0,-1.8,1.2),60,(.50,.66,1.),1.6);s.expo=1.5;s.lamps=[(2.6,-3.4,3.5)];s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((.62-.10*u,2.15-.22*u,1.22))+shake(t,.003),at=(.50+.05*u,-1.9,1.0),lens=36,focus=mix(3.75,4.2,ease((b_(t)-1.6)/1.2)),stop=2.2))((t-t0)/(t1-t0))
def hat(s):
    """she gives him back his hat"""
    t0=bar(72);t1=bar(73);b_=lambda t:beat(t)-B(72);Z.park(back=True,extra=False,moon=420);yw=D_(178);g0=gz(0,-1.15);a=A.Actor('santa',(0,-1.15,g0),yw,'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);H3=P.santa_hat(a,tilt=-1.);S.camp_chair((0,-1.15,g0),yw,S.CL['red'],1.12);on=mild(lambda t:ease((b_(t)-.1)/1.9),.10);R0=lambda x,f,u:V(a.where)+Q((0,0,1),yw)@V((x,-f,u))
    D.Act(a,lambda t:(lambda q:dict(hips=(0,.10,0,0,0,-6),chest=(0,0,-2+2*q),head=(4*(1-q),-2*q,-7+11*q),L=dict(at=('r',.17,.37,.835),el=(1,-.25,-.5),fist=.35,roll=20),R=dict(at=('r',.17,.35,.835),el=(1,-.25,-.5),fist=.35,roll=20)))(ease((b_(t)-1.2)/1.2)));a.faces=lambda t:(lambda b:dict(blink=max(.15,.95*ease((b-1.5)/.6)*(1-ease((b-3.1)/.5))),smile=.3+.6*ease((b-1.6)/1.),brow=.45*(1-ease((b-1.8)/1.)),squint=.2,up=.5*(1-ease((b-1.)/.6)),cheek=.5*ease((b-1.8)/1.)))(b_(t))
    off=lambda t:(7*(1-on(t)),1.5*(1-on(t)),30*(1-on(t))**1.15,-16*(1-on(t)))
    for m_ in floating(a,H3,off):s.every.append(m_)
    ce=X.skull(a)[0];brim=lambda t,sg:headpoint(a,V(ce)+V((off(t)[0]+sg*9.5,off(t)[1]-1.,off(t)[2]+3.0+sg*2.6*(1-on(t)))),t)
    bx=P.M('cooler',(.03,.16,.36),.35);P.box((-.66,-1.42,g0+.20),(.56,.40,.40),bx,bev=.04);P.box((-.66,-1.42,g0+.42),(.60,.44,.07),P.M('coolertop',(.75,.76,.78),.35),bev=.03);g=A.Actor('girl',(-.60,-1.38,g0+.455),D_(178-74),'f_idle_breathe_01',2.,own=True,smooth=True);g.free=True;yellow(g);hires(g);letgo=mild(lambda t:ease((b_(t)-2.15)/1.1),.08)
    def give(t):
        q=letgo(t);o={}
        for sd,sg in(('L',-1),('R',1)):      # he faces us, she stands at his side: her left hand is behind, her right in front
            p=brim(t,-1)+V((.05,(.11 if sd=='R' else -.11),0));h=grip(g,sd,p,along=(-.10,.95,.12),out=.0,fist=.6,el=(1,-.2,-.5));h['at']=('r',)+tuple(mix(u,v,q) for u,v in zip(h['at'][1:],(.155,.19,.93) if 1 else 0));h['fist']=mix(.6,.35,q);o[sd]=h
        return dict(hips=(0,.03*(1-q),0,0,0,5*(1-q)),chest=(0,0,6*(1-q)-2*q),head=(0,5*q,7+3*q),**o)
    g.gaze=lambda t:headtop(a,t,.12);a.gaze=lambda t:(headtop(g,t,.08),ease((b_(t)-2.7)/.7))
    arms_only(g,give);g.faces=lambda t:dict(smile=.55+.4*letgo(t),open=.12,blink=max(.12,max(0,1-abs(b_(t)-2.6)/.2)),brow=.3,squint=.2,cheek=.3+.3*letgo(t))
    gr=A.Actor('granny',(1.05,-1.05,gz(1.05,-1.05)),D_(168),'f_sit_chair_idle_neutral_01',2.,own=True);P.tracksuit(gr);S.camp_chair((1.05,-1.05,gz(1.05,-1.05)),D_(168),S.CL['green']);gr.faces=blinky(2,smile=.7,squint=.3);arms_only(gr,lambda t:dict(head=(-30-6*ease(b_(t)/2.),0,2)))
    liven([('he',2.35,-2.5,196,'w'),('she',2.78,-2.42,186,'w'),('Male_Adult_08',-3.0,-3.0,176,'w'),('Female_Adult_04',-3.6,-2.9,190,'w')],9);P.Animal('goose',(-1.45,-.35,gz(-1.45,-.35)),D_(150),pose=lambda t:{'Head':(4*math.sin(t*1.3),0,-20+10*math.sin(t*1.6)),'Neck1':(3*math.sin(t*1.3),0,0)})
    area((-1.6,3.2,2.7),(-.1,-1.1,1.05),105,(1,.66,.38),1.2);area((3.2,.8,2.8),(0,-1.1,1.1),32,(.5,.64,1.),1.2);s.light=(.13,.10,.07);s.expo=1.5;s.steady=.3;s.cam=lambda t:(lambda u:dict(loc=V((.02+.08*u,1.78-.24*u,1.32))+shake(t,.003),at=(-.20,-1.2,1.22),lens=33,focus=(0,-1.05,1.15),stop=2.2))((t-t0)/(t1-t0))
def crowdcheer(o,b,skip=()):
    for k,(n,a) in enumerate(o.items()):
        if n in skip or 'sit' in a.play[0][1]:continue
        c=[('m_wave_02',.7),('m_cheer_02',.2),('f_cheer_02',4.9),('m_cheer_05',.3),('f_wave_02',.8),('m_claphands_01',1.)][k%6];H_.Perform(a,[(b+.18*(k%5),c[0]+('~' if k%2 else ''),c[1],.95)],fade=.9)
def sky(s):
    """everything"""
    t0=bar(73);t1=bar(74.25);S.park();tg=target((0,240,150),'up');o=line(s,tg);s.sky=Sky(finale(),centre=(0,265,140),half=235,power=4.6e6,cardgain=11,gain=3.0);s.expo=lambda t:1.05+.25*math.exp(-(t-t0)*6);s.warm=.03;crowdcheer(o,B(73)+.4,('man','santa'));s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((.15,-7.2-1.7*ease(u),1.25+1.4*ease(u)))+shake(t,.005),at=(0,240,68+12*u),lens=21,focus=8.4,stop=3.2))((t-t0)/(t1-t0))
def sky2(s):
    """arm in arm, and nobody looks at a phone"""
    t0=bar(74.25);t1=bar(75);b_=lambda t:beat(t)-B(74.25);Z.park(back=True,extra=False,moon=200);sy=lambda t:math.sin((beat(t)-B(74.25))*math.pi/2+.4);Y0=.45;X3={'granny':.58,'man':.10,'dad':-.62}
    m=A.Actor('man',(X3['man'],Y0,gz(X3['man'],Y0)),D_(180),'m_idle_breathe_01',3.,own=True,smooth=True);X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);g=A.Actor('granny',(X3['granny'],Y0-.02,gz(X3['granny'],Y0)),D_(184),'f_idle_breathe_01',1.,own=True,smooth=True);P.tracksuit(g);d=A.Actor('dad',(X3['dad'],Y0-.06,gz(X3['dad'],Y0)),D_(168),'m_idle_breathe_02',2.,own=True,smooth=True);S.dress(d,'dad','d',1);[hires(x) for x in(m,g,d)];zt=lambda a:a.where[2]+1.40*a.leg/.895
    base=lambda t,k:dict(hips=(-.040*sy(t),0,.012+.010*(.5-.5*math.cos(beat(t)*math.pi)),0,3.5*sy(t),0),chest=(0,2.5*sy(t),-3),fL=(W_*.8,0,0,10,0),fR=(-W_*.8,0,0,-10,0))
    D.Act(m,lambda t:dict(base(t,2),head=(10*math.sin(b_(t)*.9-.6),4*sy(t),-9-5*ease(b_(t)/1.5)),R=dict(at=('p',.055,.215,.115),el=(1.,-.35,-.75),fist=.42,wrist=8,roll=20)))
    # dad's hand lies on his shoulder, granny has taken his arm
    shd=lambda t:joint(m,t,'L UpperArm')+V((.015,-.012,.062));elb=lambda t:joint(m,t,'R Forearm')
    D.Act(d,lambda t:dict(base(t,1),head=(12+6*math.sin(b_(t)*.7+1),4*sy(t),-13),R=onpalm(d,'R',shd(t),along=(.72,.62,-.30),face=(.10,.12,-1.),fist=.26,el=(.75,-.95,-.15))))
    D.Act(g,lambda t:dict(base(t,0),head=(-10+6*math.sin(b_(t)*.8),4*sy(t)-7*ease(b_(t)/1.6),-13),R=onpalm(g,'R',elb(t)+V((-.012,.045,.075)),along=(.86,.18,.22),face=(.25,-1.,-.12),fist=.30,el=(1.,.05,-.80)),L=onpalm(g,'L',elb(t)+V((.02,.052,-.035)),along=(-.20,.90,.10),face=(-.9,-.2,.3),fist=.45,el=(.8,-.6,-.7))))
    for q in(m,g,d):q.gaze=lambda t:V((0,60,32))
    m.faces=lambda t:dict(smile=.55+.9*ease(b_(t)/1.6),open=.08+.14*ease((b_(t)-1.)/1.),squint=.30,cheek=.6*ease(b_(t)/1.5),blink=.10+.88*max(0,1-abs(b_(t)-1.1)/.18),brow=.5);g.faces=lambda t:dict(smile=1.,open=.30+.08*math.sin(t*4),squint=.35,brow=.5,blink=.05);d.faces=lambda t:dict(smile=.9,open=.22,brow=.45,blink=.06+.9*max(0,1-abs(b_(t)-2.1)/.18),squint=.25)
    o=liven([('mom',-1.45,-.55,176,'w'),('cop',1.75,-.5,186,''),('teen',-2.2,-.2,170,''),('Female_Adult_04',2.5,-.3,190,'w')],5)
    for k,(n,p) in enumerate(o.items()):H_.Perform(p,[(-99,('f_claphands_02','m_claphands_01','m_cheer_01','f_cheer_01')[k],1.,1.)]);P_=p.dance;P_.S=[(B(74),)+P_.S[0][1:]]
    k=[area((x,5.4,3.6),(.1,.4,1.2),0,(1,.6,.25),1.4) for x in(-2.4,1.0,3.4)]
    def fl(w,t):
        for i,l in enumerate(k):q=t*2.2+i*.37;j=int(q);u=q%1;l.data.color=((1,.58,.22),(1,.30,.20),(1,.72,.40),(.45,.95,.55),(1,.55,.20),(.55,.62,1.))[(j*2+i)%6];l.data.energy=150*(.50+.9*ease(u/.18)*math.exp(-2.2*u))
    s.every.append(fl);s.light=(.30,.20,.11);s.expo=1.35;s.warm=.02;s.snow=dict(n=5200,box=10.);s.steady=.3;s.cam=lambda t:(lambda u:dict(loc=V((.06+.05*u,2.95-.24*u,1.40))+shake(t,.003),at=(.08,.40,1.38),lens=47,focus=(.10,.58,1.4),stop=2.8))((t-t0)/(t1-t0))
def caption(s,ta,tb,lines,side=-1,size=.098,col=(255,226,40)):
    """the picture slows to a stop, and an 80s caption comes up"""
    fz=ta;SL=.42;s.clock=lambda t:t if t<fz-SL else fz-SL/2-(SL/2)*(1-min(1,(t-fz+SL)/SL))**2
    def fl(sh,o,t,M,z):
        u=t-(fz-.30)
        if u<0:return o
        from PIL import Image,ImageDraw
        H,W=o.shape[:2];e=ease(u/.35);g=o.astype(np.float32);l=g.mean(-1,keepdims=True);g=g*(1-e)+(l+(g-l)*.66)*np.array([1.05,.98,.93],np.float32)*.86*e;zm=1+.030*min(1.6,max(0,t-fz+.2));Mx=np.array([[zm,0,W/2*(1-zm)],[0,zm,H/2*(1-zm)]],np.float32);g=T.cv2.warpAffine(np.clip(g,0,255).astype(np.uint8),Mx,(W,H),flags=T.cv2.INTER_CUBIC,borderMode=T.cv2.BORDER_REFLECT);im=Image.fromarray(g).convert('RGBA');q=2;y=H*(.795 if len(lines)>1 else .84)
        for i,ln in enumerate(lines):
            v=u-.06-.10*i
            if v<=0:continue
            k=1+.30*math.exp(-v*9)*math.cos(v*9);al=ease(v/.16);f=P.font('Anton-Regular',int(size*H*q*(1.0 if i==0 else .62)));w=f.getlength(ln);h=int(size*H*q*1.7);t_=Image.new('RGBA',(int(w)+90*q,h),(0,0,0,0));d=ImageDraw.Draw(t_)
            for a,c in((int(.0065*H*q),(190,18,60,255)),(0,col+(255,))):d.text((45*q+a,h*.5+a),ln,font=f,fill=c,anchor='lm',stroke_width=int(.0035*H*q),stroke_fill=(12,8,18,255))
            sc=k/q;t_=t_.resize((max(1,int(t_.width*sc)),max(1,int(t_.height*sc))),Image.LANCZOS).rotate(2.6,resample=Image.BICUBIC,expand=True)
            if al<1:t_.putalpha(t_.getchannel('A').point(lambda p:int(p*al)))
            lay=Image.new('RGBA',(W,H),(0,0,0,0));lay.paste(t_,(int(W*.5-t_.width/2),int(y+size*H*.86*i-t_.height/2)));im=Image.alpha_composite(im,lay)
        return np.asarray(im.convert('RGB'))
    s.flat=fl
def fz(s,k0,lines,at=1.2):
    s.t0=bar(k0);caption(s,s.t0+at*BEAT,None,lines);area((-2.4,-5.9,2.9),(0,-1.6,1.1),270,(1,.68,.42),1.5);area((3.2,-5.0,2.8),(0,-1.6,1.2),80,(.55,.70,1.),2);s.expo=1.45;s.steady=.25;s.sky=Sky([F.Shell(s.t0-1.1,'kamuro',(-46,250,126),'gold',seed=300,rise=0),F.Shell(s.t0-.35,'chrys',(62,250,118),'red','gold',seed=301,rise=0)],power=6e6)
def behind(L,seed=3):
    """friends in the background who enjoy this"""
    o=liven(L,seed)
    for k,(n,p) in enumerate(o.items()):
        fem=p.play[0][1][0]=='f'
        if k%3==0:clap(p,k)
        elif k%3==1:H_.Perform(p,[(-99,'f_gestic_laugh_extreme' if fem else 'm_gestic_laugh_extreme',1.,1.)]);p.dance.S=[(B(75)-3,)+p.dance.S[0][1:]]
        else:c=(CHEERS_F if fem else CHEERS_M)[k%5];H_.Perform(p,[(-99,c[0],c[1],1.)]);p.dance.S=[(B(75)-1.5,)+p.dance.S[0][1:]]
        p.faces=lambda t,k=k:dict(smile=.8,open=.25+.15*(k%3),blink=.08,squint=.25,brow=.3)
    return o
def fz1(s):
    """DAD. The chair has won"""
    Z.park(extra=False,moon=420);fz(s,75,['DAD','STILL CAN\'T FOLD IT BACK UP'],1.35);b_=lambda t:beat(t)-B(75);cx,cy=0.,-1.7;cz=gz(cx,cy);tip=mild(lambda t:-8-34*ease((b_(t)+.1)/1.3),.07);o=mild(lambda t:1.-.42*ease((b_(t)+.1)/1.2),.07);kick_=lambda t,k:math.sin(b_(t)*3.6+k)
    a=A.Actor('dad',(cx,cy,cz),0,'m_sit_chair_idle_neutral_01',3.,own=True,smooth=True);a.free=True;S.dress(a,'dad','d',1);rig_=P.empty((cx,cy,cz),0,'tipper');piv=V((0,.20,.0))
    def tipat(w):an=D_(tip(w));R_=Q((1,0,0),an);p=V((cx,cy,cz))+piv-R_@piv;return tuple(p),(an,D_(3*math.sin(b_(w)*2)),0),1.
    s.every.append((rig_,tipat));ch=P.Chair((0,0,0),0,open=o);ch.root.parent=rig_;s.every.append(ch);a.root.parent=rig_;a.where=(0,-.02,0)
    D.Act(a,lambda t:(lambda b,q:dict(hips=(0,-.03*q,-.0,0,3*math.sin(b*3),-4*q),chest=(5*math.sin(b*3),4*math.sin(b*2.6),16*q-4),head=(6*math.sin(b*2.2),0,8*q-2),L=dict(at=('r',.40+.05*math.sin(b*3.4),.30,.92+.10*math.sin(b*3.4)),el=(1,-.2,-.3),fist=.15),R=dict(at=('r',.40+.05*math.sin(b*3.4+2),.30,.92+.10*math.sin(b*3.4+2)),el=(1,-.2,-.3),fist=.15),fL=(.14,.62+.06*kick_(t,0),.24*q+.10*kick_(t,0)*q,10,-24*q),fR=(-.14,.62+.06*kick_(t,2.2),.24*q+.10*kick_(t,2.2)*q,-10,-24*q)))(b_(t),ease((b_(t)+.1)/1.3)));a.faces=lambda t:dict(open=.40,wide=.6,brow=.75,frown=.2,smile=.15,blink=0,squint=0)
    behind([('mom',1.65,-.75,-24,'w'),('boy',-1.6,-.6,22,'h'),('Male_Adult_17',2.7,.5,-24,'h'),('Female_Adult_17',-2.7,.45,20,'w'),('cop',-3.6,.9,24,'')]);s.cam=lambda t:dict(loc=V((.35,-5.1,1.05))+shake(t,.003),at=(.05,-1.5,.88),lens=37,focus=3.35,stop=2.6)
def fz2(s):
    """GRANDMA"""
    Z.park(extra=False,moon=420);fz(s,75.75,['GRANDMA','BANNED FROM THREE OTHER PARTIES'],1.15);b_=lambda t:beat(t)-B(75.75);a=A.Actor('granny',(0,-1.7,gz(0,-1.7)),D_(-8),'f_idle_neutral_02',2.,own=True,smooth=True);a.free=True;P.tracksuit(a);hires(a);j=mild(lambda t:max(0,math.sin(max(0,min(1,(b_(t)+.35)/3.0))*math.pi)),.05)
    D.Act(a,lambda t:(lambda q:dict(hips=(0,0,.10-.58*q,10*q,-4*q,4),chest=(8*q,6*q,-8*q),head=(0,-8*q,-14*q),L=arm('w',.42*q+.1,.05,-.2+1.05*q,(.8,.0,-.2),.1),R=arm('w',.42*q+.1,.05,-.2+1.05*q,(.8,.0,-.2),.1),fL=(.15+.40*q,.12*q,.48*q,30,-20*q),fR=(-.15-.40*q,.12*q,.48*q,-30,-20*q)))(j(t)));a.faces=lambda t:dict(open=.55,smile=1.,wide=.4,brow=.6,blink=0,squint=.1)
    behind([('cop',-2.1,-.3,18,''),('driver',2.0,-.2,-20,'h'),('Female_Adult_04',-3.2,.8,14,'w'),('Male_Adult_08',3.2,.9,-16,'w'),('nurse',.9,1.2,-6,'hs')],4);s.cam=lambda t:dict(loc=V((-.2,-5.2,.74))+shake(t,.003),at=(0,-1.7,1.20),lens=32,focus=3.4,stop=2.4)
def fz3(s):
    """THE WATER WORKS"""
    Z.street(shop=False);T0_=bar(76.25);b_=lambda t:beat(t)-B(76.25);caption(s,T0_+1.3*BEAT,None,['THE WATER WORKS','ARE HELPING POLICE WITH THEIR ENQUIRIES'],size=.088);s.steady=.25
    for k,(w_,x) in enumerate((('works1',-.62),('works2',.62))):
        a=A.Actor(w_,(x,-1.2,0),D_(6-12*k),'m_idle_nervous_0%d'%(1+k),2.,own=True,smooth=True);up=mild(lambda t,k=k:ease((b_(t)+.7-.30*k)/1.9),.07);arms_only(a,lambda t,k=k,up=up:(lambda q:dict(chest=(0,0,-1),head=(14*math.sin(b_(t)*1.2+k*2)*(1-.5*q),3-6*k,-2+4*q),**{sd:arm('w',.26+.05*q+.34*math.sin(q*math.pi),.10+.05*q+.30*math.sin(q*math.pi),mix(-.80,.50,q),(.9,.0,-.7),.08) for sd in 'LR'}))(up(t)));a.faces=lambda t,k=k:dict(smile=.7-.55*k,brow=.75,wide=.3+.35*k,blink=.05,squint=0)
    c=A.Actor('cop',(1.72,-1.55,0),D_(58),'m_documents_note',3.,own=True,smooth=True);P.hold(c,'L','pad',P.cuboid((0,3,1.8),(8,12,.8)),P.M('pad',(.85,.82,.70),.8));P.hold(c,'R','pen',P.cyl(.35,.35,-3,10,8),P.M('pen',(.02,.05,.3),.3),(3,3,2.),Q((0,1,0),D_(60)))
    P.lathe([(.001,0),(.28,0),(.285,.45),(.285,.88),(.001,.88)],P.M('barrel',(.05,.13,.30),.35,.2),(-1.72,-1.0,0),36);P.lathe([(.29,.28),(.29,.60)],P.M('band_',(.80,.70,.45),.6),(-1.72,-1.0,0),36,cap=False)
    r_=area((-4.6,-4.2,1.9),(0,-1.2,1.2),0,(1,.05,.05),.5);bl=area((4.6,-4.0,1.9),(0,-1.2,1.2),0,(.08,.16,1.),.5);s.every.append(lambda w,t:[setattr(r_.data,'energy',600*(.12+(.5+.5*math.sin(t*7.5))**2)),setattr(bl.data,'energy',950*(.12+(.5-.5*math.sin(t*7.5))**2))]);area((0,-5.6,3.4),(0,-1.2,1.2),95,(1,.80,.62),1.4);s.hazeon=False;s.lamps=[];s.expo=1.4;s.cam=lambda t:dict(loc=V((0,-4.9,1.34))+shake(t,.003),at=(.10,-1.2,1.12),lens=34,focus=3.6,stop=2.6)
def fz4(s):
    """HE HAS A CHAIR NOW"""
    Z.park(back=True,extra=False,moon=360);T0_=bar(77);b_=lambda t:beat(t)-B(77);caption(s,T0_+2.2*BEAT,None,['HE HAS A CHAIR NOW'],size=.120);s.steady=.3;g0=gz(0,-1.2);m=A.Actor('man',(0,-1.2,g0),D_(178),'m_sit_chair_idle_neutral_01',3.,own=True,smooth=True);hires(m);X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);c=P.Chair((0,-1.2,g0),D_(178));up_=mild(lambda t:ease((b_(t)-.1)/1.5),.09)
    arms_only(m,lambda t:(lambda q:dict(chest=(4*math.sin(b_(t)*1.8)*q,3*math.sin(b_(t)*1.8)*q,-5*q),head=(5*math.sin(b_(t)*1.3),4*math.sin(b_(t)*1.8)*q,-8*q),L=arm('w',mix(.12,.34,q),mix(.40,.14,q),mix(-.66,.66,q),(.9,.0,-.5),mix(.4,1.,q)),R=arm('w',mix(.12,.30,q),mix(.40,.14,q),mix(-.66,.72,q),(.9,.0,-.5),mix(.4,1.,q))))(up_(t)));m.faces=lambda t:dict(smile=.5+.7*up_(t),open=.10+.32*up_(t),squint=.35,cheek=.6*up_(t),brow=.5,blink=.06)
    for k,(w_,x,y,yw,h,c_,st) in enumerate((('dad',-1.05,-1.55,168,'d','m_wave_02',.5),('granny',1.0,-1.6,192,'n','f_cheer_02',4.7),('girl',-1.75,-1.0,162,'y','f_cheer_02',.45),('mom',-2.15,-1.85,168,'w','f_claphands_02',1.),('teen',1.9,-1.75,196,'','m_cheer_02',.2),('boy',1.65,-.95,198,'h','m_wave_02~',.6),('cop',-.45,-2.5,176,'','m_claphands_01',1.),('driver',.60,-2.55,184,'h','m_cheer_05',.3))):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,1),2.,own=True);P.tracksuit(a) if h=='n' else yellow(a) if h=='y' else S.dress(a,w_,h,3);H_.Perform(a,[(B(77)-.9+.12*(k%4),c_,st,.95)],fade=.7);a.faces=lambda t,k=k:dict(smile=.9,open=.30+.1*(k%2),brow=.4,blink=.05,squint=.25)
    area((-1.8,3.4,3.),(0,-1.2,1.),190,(1,.64,.34),1.4);area((3.,1.8,2.8),(0,-1.2,1.),60,(.55,.70,1.),1.5);s.light=(.2,.14,.09);s.expo=1.45;s.cam=lambda t:dict(loc=V((0,2.45-.05*b_(t),1.20))+shake(t,.003),at=(0,-1.2,1.0),lens=33,focus=3.55,stop=2.6)
def stomp(s):
    """the last flower"""
    _stomp(s);a=cast('Construction_Male_04');a.free=True;a.soft=.045;s.steady=.12;workboot(a,'R');workboot(a,'L')
def hull2(P_):
    """the outline of a cloud of points"""
    Q_=sorted(set((round(float(x),3),round(float(y),3)) for x,y in P_));cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);o=[]
    for R in(Q_,Q_[::-1]):
        h=[]
        for p in R:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        o+=h[:-1]
    return np.array(o)
def pipe(pts,r,n=7):
    """a round cord along some points"""
    V_,F_=[],[];pts=[V(p) for p in pts]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();x=d.cross(V((.31,.17,.93))).normalized();y=d.cross(x);V_+=[tuple(p+(x*math.cos(j/n*r360)+y*math.sin(j/n*r360))*r) for j in range(n)]
    for i in range(len(pts)-1):F_+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    return V_,F_+[tuple(range(n))[::-1],tuple(range((len(pts)-1)*n,len(pts)*n))]
def workboot(a,s_='R'):
    """a boot that has seen some work: a rubber sole with treads, a stitched welt, a toe cap, eyelets and real laces"""
    from mathutils.bvhtree import BVHTree
    P_,W=X.body(a);w=W[s_+' Foot']+W[s_+' Toe0'];near=lambda P0,W0:(W0[s_+' Foot']+W0[s_+' Toe0']>.5);I=np.flatnonzero(w>.5);B_=P_[I];an=V(X.spot(a,s_+' Foot'));to=V(X.spot(a,s_+' Toe0'));d=V((to.x-an.x,to.y-an.y,0)).normalized();c=V((-d.y,d.x,0))
    h=hull2(B_[B_[:,2]<5.][:,:2]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[h,h[:1]],axis=0),axis=1))];n=72;u=np.linspace(0,L[-1],n,endpoint=False);H=np.stack([np.interp(u,L,np.r_[h[:,i],h[:1,i]]) for i in(0,1)],1)
    for _ in range(3):H=(np.roll(H,1,0)+2*H+np.roll(H,-1,0))/4
    T_=np.roll(H,-1,0)-np.roll(H,1,0);N_=np.stack([T_[:,1],-T_[:,0]],1);N_/=np.linalg.norm(N_,axis=1,keepdims=True);N_*=np.sign((N_*(H-H.mean(0))).sum())
    lug=lambda j:.75 if j%6 in(0,1) else -.12
    R=[(-.5,2.7,0),(.50,2.7,0),(.66,2.5,0),(.66,1.75,0),(.50,1.65,0),(.50,1.45,0),(.70,1.35,0),(.70,None,0),(-.6,None,0)];V_=[];F_=[]
    for q,z,_ in R:V_+=[(H[j,0]+N_[j,0]*q,H[j,1]+N_[j,1]*q,lug(j) if z is None else z) for j in range(n)]
    for k in range(len(R)-1):F_+=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for j in range(n)]
    V_.append((*H.mean(0),.4));F_+=[((len(R)-1)*n+j,(len(R)-1)*n+(j+1)%n,len(R)*n) for j in range(n)]
    o=X.attach(a,'sole'+s_,V_,F_,P.M('rubber',(.020,.017,.015),.55,bump=(30,.25,.02)));X.follow(a,o,V_,near=near)
    st=[P.ellipsoid((H[j,0]+N_[j,0]*.28,H[j,1]+N_[j,1]*.28,2.76),(.20,.20,.10),6) for j in range(n)];g=P.join(*st);o=X.attach(a,'stitch'+s_,g[0],g[1],P.M('thread',(.70,.55,.28),.7));X.follow(a,o,g[0],near=near)
    tree=BVHTree.FromPolygons([tuple(p) for p in P_],[tuple(f.vertices) for f in a.me.data.polygons if all(w[i]>.05 or P_[i][2]<24 for i in f.vertices)]);sd=1 if an.x>0 else -1
    def touch(o_,r_):
        q=tree.ray_cast(V(o_),V(r_).normalized());return (q[0],q[1]) if q[0] is not None else None
    # the seam of the toe cap, twice
    tip=max((V((p[0],p[1],0))-an).dot(d) for p in B_);S_=[]
    for off in(6.3,6.8):
        p=[]
        for k in range(25):
            v=(k/24*2-1)*5.6;q=touch(an+d*(tip-off+.10*v*v*.5)+c*v+V((0,0,30-an.z)),(0,0,-1))
            if q and q[0].z>1.8:p.append(q[0]+q[1]*.05)
        if len(p)>4:S_.append(pipe(p,.075))
    if S_:g=P.join(*S_);o=X.attach(a,'seam'+s_,g[0],g[1],bpy.data.materials['thread']);X.follow(a,o,g[0],near=near)
    # laces from eyelet to eyelet
    E_=[];ax=(d*.60+V((0,0,.80))).normalized()
    for i in range(3):
        m=an+V((0,0,-5.8+1.45*i))+d*(9.4-1.75*i);r=[]
        for sg in(-1,1):q=touch(m+c*(sg*1.75)+ax*25,-ax);r.append((q[0]+q[1]*.12,q[1]) if q else None)
        if all(r):E_.append(r)
    if len(E_)>1:
        g=P.join(*[P.ellipsoid(tuple(p),(.30,.30,.30),10) for r in E_ for p,_ in r]);o=X.attach(a,'eyelet'+s_,g[0],g[1],P.M('brass',(.55,.38,.12),.25,1.));X.follow(a,o,g[0],near=lambda P0,W0:np.linalg.norm(P0-np.array(an),axis=1)<24)
        C_=[]
        for i,r in enumerate(E_):
            for sg in(0,1):
                for tgt in((E_[i+1][1-sg],) if i+1<len(E_) else ()):
                    p,q=r[sg],tgt;nn=(p[1]+q[1]).normalized();C_.append(pipe([p[0].lerp(q[0],k/8)+nn*(.10+(.42+.14*sg)*math.sin(k/8*math.pi)) for k in range(9)],.17))
        r=E_[0];nn=(r[0][1]+r[1][1]).normalized();C_.append(pipe([r[0][0].lerp(r[1][0],k/8)+nn*(.1+.4*math.sin(k/8*math.pi)) for k in range(9)],.17))
        g=P.join(*C_);o=X.attach(a,'lace'+s_,g[0],g[1],P.M('lace',(.42,.26,.10),.8));X.follow(a,o,g[0],near=lambda P0,W0:np.linalg.norm(P0-np.array(an),axis=1)<24)
def climb(s):
    """up, past everybody's windows, without a cut. Slow enough to look in"""
    _climb(s);t0=bar(26.5);b_=lambda t:beat(t)-B(26.5);bt=lambda b:float(spline([(-2,-.6),(0,.74),(5.9,4.72),(7.6,6.75),(10,9.2),(12,10.2)],b)[0]);ck=lambda t:t0+bt(b_(t))*BEAT;s.clock=ck;c0,m0=s.cam,s.mid;s.cam=lambda t:c0(ck(t));s.mid=lambda sh,im,z,M,ppm,t,w:m0(sh,im,z,M,ppm,ck(t),w);s.steady=.10;go=next(a for a in A.ALL if isinstance(a,P.Animal));go.path=mildpath(go.path,.11)
    s.every=[(lambda w,t,m=m:m(w,w)) if callable(m) else m for m in s.every]      # our own light climbs with us
    for a in A.ALL:
        if a.name.startswith('Construction_Male'):a.free=True
    f0=4.2;fh=3.05;cu=[P.M('cu%d'%i,c,.9,sheen=.3) for i,c in enumerate(((.42,.05,.05),(.75,.72,.62),(.06,.22,.26),(.50,.30,.34),(.30,.20,.05)))];fr=P.M('frame',(.20,.11,.05),.45);pics=((.55,.30,.12),(.10,.25,.45),(.45,.12,.10),(.15,.35,.18),(.60,.48,.20))
    for i in range(5):
        z0,z1=f0+i*fh,f0+i*fh+2.05;zf=z0-.57
        for sg in(-1,1):Z.curtain(sg*1.36,.34,z0-.05,z1+.05,.40,cu[i],5)
        E.bulbs((-1.52,.02,z1-.02),(1.52,.02,z1-.02),.16,18,.030,14)
        x=(1.55,-1.55,-1.45,1.5,1.5)[i];y=2.15
        for k in range(4):P.lathe([(.001,.42),(.12,.24),(.40-.075*k,0),(.001,.05)],P.M('fir',(.02,.10,.03),.8),(x,y,zf+.35+.27*k),16)
        P.lathe([(.001,0),(.05,0),(.05,.4),(.001,.4)],P.M('trunk',(.10,.06,.03),.8),(x,y,zf),10);r=random.Random(i)
        for k in range(34):a=k*2.4;u=k/34;q=.38*(1-u*.88)+.02;E.ball((x+q*math.cos(a),y+q*math.sin(a),zf+.42+1.08*u),.022,P.M('tl%d'%(k%4),(.1,.1,.1),.3,emit=((1,.6,.2),(1,.15,.1),(.2,1,.35),(.3,.5,1))[k%4],es=10),6)
        E.ball((x,y,zf+1.62),.055,P.M('star',(.9,.7,.2),.3,emit=(1,.75,.3),es=6),8)
        for k,(px,w_,h_) in enumerate(((-.62,.62,.46),(.28,.40,.52))):px=px if i%2 else -px;P.box((px,2.78,zf+1.62),(w_,.04,h_),fr,bev=.01);P.box((px,2.755,zf+1.62),(w_-.09,.02,h_-.09),P.M('pic%d%d'%(i,k),pics[(i+k*2)%5],.6))
        P.box((0,1.6,zf+.012),(2.6,1.7,.02),P.M('rug%d'%i,pics[(i+3)%5],.95))
def water(s):
    """something in the water supply"""
    _water(s);hx,hy=2.2,-7.0
    def d(g,i):
        for k in range(60,0,-1):r=k/60*250;c=max(0,1-k/60);g.ellipse((256-r,256-r,256+r,256+r),fill=(int(255*(.02+.98*c**1.3)),int(150*(.01+.99*c**1.7)),int(50*c**2.4)))
    im=P.picture('deep',512,512,d,(4,3,2));n=48;R_=.365;E.mesh_obj('deep',[(R_*math.cos(j/n*r360),R_*math.sin(j/n*r360),0) for j in range(n)],[tuple(range(n))],P.shown('deep_m',im,1.6),uv=[(.5+.5*math.cos(j/n*r360),.5+.5*math.sin(j/n*r360)) for j in range(n)]).location=(hx,hy,-.045);s.steady=.3
def thumbmesh(P_,R_,nail=True):
    """a thumb that goes on into a hand. P_: points along it, tip first"""
    n=18;C=[V(p) for p in P_];Vs,Fc=[],[];m=len(C)
    for i,c in enumerate(C):
        d=(C[min(m-1,i+1)]-C[max(0,i-1)]).normalized();x_=d.cross(V((0,0,1))).normalized();z_=x_.cross(d)
        for j in range(n):a=j/n*r360;Vs.append(tuple(c+x_*R_[i]*1.10*math.cos(a)+z_*R_[i]*.88*math.sin(a)*(1.-.15*(math.sin(a)<0))))
    for i in range(m-1):
        for j in range(n):Fc.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    Fc.append(tuple(range(n)));Fc.append(tuple((m-1)*n+j for j in range(n))[::-1]);return Vs,Fc
def feed(s):
    """the thumb"""
    t0=0.;t1=bar(3);S.park(trees=False);a=A.Actor('teen',(0,-1.2,0),D_(14),'m_idle_neutral_02',2.,own=True,smooth=True);hires(a);a.free=True;o,im=bigphone(s);b_=lambda t:beat(t);SW=(1.1,3.0,5.1,6.7);fl=lambda b:sum(1-math.exp(-2.1*max(0,b-k)) if b>k else 0 for k in SW)
    s.every.append(lambda w,t:show_on(im,feed_at(fl(b_(t)))));ph=V((0.02,-1.60,1.235));s.every.append((o,lambda w:(tuple(ph+V((0,0,.0012*math.sin(w*1.4)))),(D_(52),0,D_(14)),1.)))
    arms_only(a,lambda t:dict(chest=(0,0,8),head=(0,2,24),L=dict(at=('r',.075,.375,1.120),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12),R=dict(at=('r',.12,.345,1.09),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12)));a.faces=blinky(0,2.6,blink=.42,squint=.1)
    sk=P.M('thumbskin',(.10,.045,.026),.42,sss=.12,bump=(900,.25,.0004));th=P.empty((0,0,0),0,'thumb');R0=Q((0,0,1),D_(14))@Q((1,0,0),D_(52))
    PT=[(0,.0790,.0008),(0,.0772,.0004),(0,.0722,0),(0,.0650,0),(.0003,.0560,.0002),(.0008,.0460,.0008),(.0012,.0350,.0012),(.0012,.0240,.0008),(.0006,.0120,-.0004),(0,-.002,-.003),(-.001,-.018,-.008),(-.002,-.034,-.014)];RD=[.0008,.0042,.0078,.0099,.0110,.0104,.0100,.0106,.0118,.0132,.0142,.0140]
    v,f=thumbmesh(PT,RD);P.mesh('thumb_',v,f,sk,th,sub=1);nl=P.M('nail',(.36,.22,.17),.18);P.mesh('nail_',*P.ellipsoid((0,.0685,.0070),(.0068,.0086,.0024),18),nl,th)
    # the rest of the hand holds the phone from behind
    hd=P.empty((0,0,0),0,'palm');P.mesh('ball_',*P.ellipsoid((.052,-.094,-.018),(.020,.040,.016),20),sk,hd)
    for i,y in enumerate((.004,-.019,-.042)):P.mesh('fing',*P.ellipsoid((-.0405+.0012*i,y,-.0015),(.0066,.0088,.0080),16),sk,hd);P.mesh('fing2',*P.ellipsoid((-.030,y-.002,-.0125),(.018,.0088,.0070),16),sk,hd)
    s.every.append((hd,lambda w:(tuple(ph+V((0,0,.0012*math.sin(w*1.4)))),tuple(R0.to_euler()),1.)))
    # a slow reading thumb: it waits below, sweeps up and takes the picture with it, drifts back
    def wave_(b):
        e=0.;lf=0.
        for k in SW:
            u=b-k
            if -.12<u<.62:e=ease((u+.12)/.74)
            elif .62<=u<2.05:q=ease((u-.62)/1.35);e=1-q;lf=math.sin(min(1,(u-.62)/1.35)*math.pi)
        return e,lf
    wy=mild(lambda t:wave_(b_(t)),.035)
    def thumb(w):e,lf=wy(w);p=ph+R0@V((.0415,-.066,.0015));q=R0@Q((0,0,1),D_(mix(56,20,e)))@Q((1,0,0),D_(8.5+5.5*lf));return (tuple(p),tuple(q.to_euler()),1.)
    s.every.append((th,thumb));area(tuple(ph+R0@V((0,0,.02))),tuple(ph+R0@V((0,0,.4))),.9,(.62,.78,1.),.07);area((-.5,-2.6,2.0),(0,-1.6,1.2),3.2,(1,.7,.44),.5);area((.6,-1.4,1.7),(0,-1.6,1.2),1.0,(.5,.66,1.),.3);s.expo=1.25;s.snow=dict(n=2600,box=5.);s.vig=.4;s.steady=.3
    def cam(t):u=(t-t0)/(t1-t0);n_=R0@V((0,0,1));up_=R0@V((0,1,0));L_=ph+n_*(.225+.05*u)-up_*(.060-.035*u)+V((.028-.02*u,0,0));return dict(loc=L_+shake(t,.0006,1.),rot=((ph+up_*(-.004+.020*u))-L_).to_track_quat('-Z','Y'),lens=36,focus=.232+.05*u,stop=5.6)
    s.cam=cam
def typo2(s):
    """the clipboard, the sky, the clipboard"""
    t0=bar(67.75);b_=lambda t:beat(t)-B(67.75);typo2_0(s);a=cast('pyro');a.free=True;lk=mild(lambda t:keys(b_(t),[(-1,0),(.15,0),(1.0,1),(1.65,1),(2.5,0),(4,0)]),.05);R0=lambda x,f,u:V(a.where)+Q((0,0,1),a.yaw)@V((x,-f,u))
    for o in list(bpy.data.objects):
        if o.name.startswith('pyro_board') or o.name.startswith('pyro_sheet'):bpy.data.objects.remove(o)
    e=P.empty((0,0,0),0,'clipb');P.box((0,0,0),(.23,.32,.007),P.M('clip',(.22,.11,.05),.6),parent=e,bev=.003);P.box((0,-.008,.0045),(.205,.28,.002),P.M('sheet',(.8,.8,.78),.8),parent=e);P.box((0,.145,.009),(.09,.03,.014),P.M('steel',(.5,.5,.52),.25,1.),parent=e,bev=.003)
    for i in range(7):P.box((-.005,.085-.030*i,.006),(.15-.02*(i%3),.004,.0006),P.M('ink',(.05,.05,.12),.7),parent=e)
    at=lambda w:R0(.02,.285,1.13+.004*math.sin(w*1.7));s.every.append((e,lambda w:(tuple(at(w)),(D_(48),0,a.yaw+math.pi),1.)));edge=lambda sg:lambda t:V(at(t))+Q((0,0,1),a.yaw)@V((sg*.118,.055,-.06))
    arms_only(a,lambda t:(lambda q:dict(head=(-16*q,0,22-46*q),chest=(-3*q,0,6-7*q),L=grip(a,'L',edge(1)(t),along=(-.12,.80,.35),out=.02,fist=.55,el=(1,-.3,-.6),roll=30),R=grip(a,'R',edge(-1)(t),along=(-.12,.80,.35),out=.02,fist=.55,el=(1,-.3,-.6),roll=30)))(lk(t)));a.gaze=lambda t:(V(at(t)),1-lk(t));a.faces=lambda t:dict(blink=.06+.85*max(0,1-abs(b_(t)-1.85)/.2),wide=.5*lk(t),brow=.7*lk(t),open=.22*lk(t),frown=.5*(1-lk(t)),squint=.3*(1-lk(t)));s.steady=.3
def end(s):
    """silence. And then: up next"""
    t0=bar(78);b_=lambda t:beat(t)-B(78);S.park(trees=False);fx,fy=0.,-3.;sink(fx,fy);g,za,zb=ground_snow(1.52,.0125,(-.42,.30,.5),name='near');g.location=(fx,fy,0);area((-4,6,3.),(0,-3,0),160,(1,.50,.36),3);area((3,-6,5),(0,-3,0),110,(.42,.56,1.),4);[P.Chair((x,y,0),D_(yw),S.CL[c]) for x,y,yw,c in((-.9,1.0,170,'red'),(.35,1.25,186,'green'),(1.35,.85,200,'blue'))]
    o,im=bigphone(s);o.location=(fx,fy-.02,.034);o.rotation_euler=(D_(17),D_(-4),D_(13))
    from PIL import Image,ImageDraw
    w,h=540,1170;i_=Image.fromarray((np.asarray(P.Image_open('tex/1024_ai0.jpg').resize((w,h)),np.float32)*.30).astype(np.uint8));d=ImageDraw.Draw(i_);d.text((w/2,h*.30),'Up next',font=P.font('Poppins-Medium',44),fill=(255,255,255),anchor='mm');d.rounded_rectangle((w*.5-150,h*.36,w*.5+150,h*.36+300),24,fill=(150,18,30));d.text((w*.5,h*.36+120),'Christmas',font=P.font('CrimsonText-SemiBold',58),fill=(255,232,190),anchor='mm');d.text((w*.5,h*.36+182),'Lights',font=P.font('CrimsonText-SemiBold',58),fill=(255,232,190),anchor='mm');d.text((w/2,h*.67),'that same song',font=P.font('Poppins-Medium',36),fill=(255,255,255),anchor='mm');d.text((w/2,h*.715),'again',font=P.font('DMSans',30),fill=(200,200,200),anchor='mm');d.rounded_rectangle((70,h*.77,w-70,h*.77+8),4,fill=(110,110,110));d.rounded_rectangle((70,h*.77,120,h*.77+8),4,fill=(255,255,255));d.polygon([(w/2-22,h*.83-30),(w/2-22,h*.83+30),(w/2+32,h*.83)],fill=(255,255,255));show_on(im,np.asarray(i_));sl=point((fx,fy-.05,.16),.10,(.70,.82,1.),.05,'scr')
    ht=P.loose_hat(scale=.70,tilt=.95);dn=mild(lambda t:ease((b_(t)-1.7)/2.0),.10);HP=lambda t:V((fx+.010,fy+.012+.05*(1-dn(t)),.046+.40*(1-dn(t))));sq=lambda t:1-.10*ease((b_(t)-3.4)/.35)*(1-ease((b_(t)-3.8)/.8));s.every.append((ht,lambda w:(tuple(HP(w)),(D_(-14*(1-dn(w))+4),D_(8*(1-dn(w))),D_(205)),(.0075,.0075,.0075*sq(w)))));s.every.append(lambda w,t:setattr(sl.data,'energy',.10*(1-.96*ease((dn(t)-.55)/.45))))
    a=A.Actor('girl',(fx+.02,fy+.64,gz(fx,fy+.64)),D_(2),'f_crouch_idle',2.,own=True,smooth=True);a.free=True;yellow(a);off=mild(lambda t:ease((b_(t)-3.9)/1.3),.08)
    def give(t):
        q=off(t);p=HP(t);o_={}
        for sd,sg in(('L',1),('R',-1)):H=grip(a,sd,p+V((sg*.078,.0,.018)),along=(-.12,.80,-.45),out=.004,fist=.45,el=(1,-.1,.1));H['at']=('r',)+tuple(mix(u,v,q) for u,v in zip(H['at'][1:],(.17,.16,.42)));o_[sd]=H
        return dict(chest=(0,0,16-8*q),head=(0,0,12),**o_)
    arms_only(a,give);s.expo=1.45;s.snow=dict(n=2600,box=5.);bk=lambda t:ease((t-(t0+5.0*BEAT))/1.0)
    def flat(sh,o,t,M,z):
        k=bk(t);o=o.astype(np.float32)*(1-k);H,W=o.shape[:2];e=ease((t-(t0+7.2*BEAT))/1.1)*(1-ease((t-(END/24-.7))/.65))
        if e>0:m=letters('Merry Christmas',W,H,.105,track=.02,y=.54);gl=T.cv2.GaussianBlur(m,(0,0),H*.012);o=o+((m+gl*.25)*e)[...,None]*np.array([255.,232.,196.])
        return np.clip(o,0,255).astype(np.uint8)
    s.flat=flat;s.steady=.3;s.cam=lambda t:(lambda u:dict(loc=V((fx-.05+.03*u,fy-.40+.03*u,.42-.02*u))+shake(t,.0004,1.),at=(fx+.005,fy+.0,.040),lens=56,focus=.56,stop=6.))(min(1.2,(t-t0)/2.6));s.black=lambda f:bk(f/24)>=1.
def ember(s):
    """one spark, coming down"""
    ember_0(s);g=cast('girl');g.dance=None;g.where=(3.35,2.90,gz(3.35,2.90));arms_only(g,lambda t:crossed(hips=(.003*math.sin(t*33),.003*math.sin(t*29),0,0,0,0),chest=(0,0,6),head=(0,0,8-12*ease((beat(t)-B(69)-2.2)/1.4))));s.steady=.2

def idle_of(a,ts,clip,start):
    """a recorded wait, as something to go over into"""
    keep=a.dance;H_.Perform(a,[(beat(ts)-1.5,clip,start,1.)],fade=.01);f=a.dance;a.dance=keep;return f
def lookup(s,a,tg,k,neck=.3,head=.6):
    """the head finds the sky, not all at once"""
    a.look(tg,neck,head);C=[c for bn in('Bip01 Neck','Bip01 Head') for c in a.arm.pose.bones[bn].constraints][-2:];s.every.append(lambda w,t:[setattr(c,'influence',v*k(t)) for c,v in zip(C,(neck,head))])
def down(s):
    """one by one the blue faces turn warm"""
    Z.park(extra=False,back=True,moon=240);t0=bar(32);t1=bar(33);b_=lambda t:beat(t)-B(32);tg=target((0,60,34))
    L=[('Male_Adult_12',-1.55,.75,176,'w'),('Female_Adult_17',-.86,.40,190,'w'),('boy',-.20,.95,182,'h'),('Male_Adult_17',.47,.35,172,'h'),('Female_Adult_08',1.12,.72,186,'w'),('Male_Adult_08',-2.3,.35,184,'w'),('Female_Adult_12',1.9,.3,176,'w')];o=texters(L,24);dl={'boy':.0,'Female_Adult_17':.55,'Male_Adult_17':1.25,'Male_Adult_12':.95,'Female_Adult_08':1.6,'Male_Adult_08':2.0,'Female_Adult_12':1.4}
    for k,(n,a) in enumerate(o.items()):
        ts=t0+dl[n]*BEAT;fem='Female' in n;f1=idle_of(a,ts,('f_idle_neutral_02','f_idle_breathe_02')[k%2] if fem else ('m_idle_neutral_02','m_idle_breathe_02')[k%2],1.5+k*.6);then(a,lambda q,l,r,t:(q,l,r),f1,ts+.10,1.15)
        q=mild(lambda t,ts=ts:ease((t-ts)/.75),.06);lookup(s,a,tg,q);a.gaze=lambda t,a=a,q=q:(palmspot(a,t)[0]+V((0,0,.05)),1-q(t));phonelight(s,a,5.2,lambda w,q=q:1-q(w))
        a.faces=lambda t,k=k,q=q,ts=ts:(lambda e,u:dict(blink=max(.05,.9*max(0,1-abs(u-.28)/.10)),open=.40*ease((u-.65)/.7),wide=.45*e,brow=.6*e,smile=.65*ease((u-.95)/.9),cheek=.4*ease((u-1.)/.9),frown=.22*(1-e),squint=.2*(1-e)))(q(t),t-ts)
    s.sky=Sky([GOLD(t0-.05,seed=9,big=.95)],power=7e6,card=False);k=area((-1.5,6.2,4.2),(-.2,.6,1.3),0,(1,.60,.24),1.6);s.every.append(lambda w,t:setattr(k.data,'energy',150*ease((b_(t)+.15)/.5)*(1+.08*math.sin(t*13)*math.sin(t*5))));s.light=(.18,.12,.08);s.expo=1.4;s.warm=.02;s.steady=.3
    s.cam=lambda t:(lambda u:dict(loc=V((.55-.75*u,3.55-.15*u,1.38))+shake(t,.003),at=(-.05-.25*u,.6,1.33),lens=44,focus=2.9,stop=2.8))((t-t0)/(t1-t0))
def tvs(s):
    """other people are having a party"""
    tvs_0(s);g=cast('girl');sh=lambda t,k:.0045*math.sin(t*34+k);arms_only(g,lambda t:crossed(hips=(sh(t,0),sh(t,1),0,0,0,2),chest=(0,0,6),head=(0,sh(t,2)*200,10)));s.steady=.25
def sky_words(s,b0,b1):
    """they stand and look at it the way one looks at a parking ticket. Then it is right, and they are ten years old again"""
    sky_words_0(s,b0,b1);ts=bar(68.25)+1.15*BEAT;P0=[a for a in A.ALL if isinstance(a,A.Actor)]
    for k,a in enumerate(P0):
        fem=a.name in('mom','girl','granny','he_') or 'Female' in getattr(a,'who',a.name);st=(8.7+.45*(k%4)) if fem else 13.0+.14*(k%5);f0=idle_of(a,bar(67),('f' if fem else 'm')+'_idle_angry_01'+('~' if k%2 else ''),st);a.dance=f0
        tilt=mild(lambda t,k=k:ease((beat(t)-B(67)-1.7-.22*(k%4))/1.1)*(1-ease((t-ts)/.5)),.08);hands(a,lambda t,k=k,tilt=tilt:dict(head=(0,(13 if k%2 else -12)*tilt(t),0)));then_cheer(a,k,ts+.07*(k%5),(CHEERS_F if fem else CHEERS_M)[k%5])
def typo(s):
    """the sky can't spell"""
    sky_words(s,67,67.75)
def typo3(s):
    """nobody say anything"""
    sky_words(s,68.4,69)

def flower(s):
    """it is ticklish. The snow around it has softened a little"""
    global PRINT
    keep=PRINT;PRINT=(8.,-.022,.008)
    try:flower_0(s)
    finally:PRINT=keep
    s.steady=.42
def crystals(n,seed,r0,z0,z1,m):
    """an ice cave: six-sided crystals that grow out of the walls, thick at the foot, with a point"""
    r=random.Random(seed);V_=[];F_=[]
    for i in range(n):
        z=z0+(z1-z0)*(i+r.random())/n;a=i*2.39996+r.uniform(-.25,.25);far=(z0-z)/(z0-z1);L=r.uniform(1.6,4.6)*(1+.25*far);R=r.uniform(.16,.50)*(.7+.12*L);out=V((math.cos(a),math.sin(a),0));up=V((0,0,1));tn=out.cross(up);d=(-out*1.+up*r.uniform(-.15,.75)+tn*r.uniform(-.45,.45)).normalized();b=out*(r0+.35*r.random())+up*z
        while (b+d*L).xy.length<2.7 and L>.8:L*=.92
        x=d.cross(V((.3,.2,.9))).normalized();y=d.cross(x);n0=len(V_);tip=b+d*L+x*R*r.uniform(-.3,.3)
        for q,k in((-.4,1.),(L*.66,.86)):V_+=[tuple(b+d*(q+(k<1)*R*.55*math.sin(j*2.1+i))+(x*math.cos(j/6*r360)+y*math.sin(j/6*r360))*R*k) for j in range(6)]
        V_.append(tuple(tip));F_+=[(n0+j,n0+(j+1)%6,n0+6+(j+1)%6,n0+6+j) for j in range(6)]+[(n0+6+j,n0+6+(j+1)%6,n0+12) for j in range(6)]
    return P.mesh('crystal',V_,F_,m,smooth=False)
def frost(n='frost',c=(.30,.52,.88),e=(.55,.80,1.),es=.40):
    """ice that has been in the snow for a while: milky inside, with an edge that catches the light"""
    m=bpy.data.materials.get(n)
    if m:return m
    g=E.G(n);b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.12;b.inputs['Specular IOR Level'].default_value=1.;t=g.n('BsdfTranslucent');t.inputs[0].default_value=(*e,1);w=g.n('MixShader');w.inputs[0].default_value=.40;g.t.links.new(b.outputs[0],w.inputs[1]);g.t.links.new(t.outputs[0],w.inputs[2])
    f=g.n('LayerWeight',i_Blend=.5);em=g.n('Emission');em.inputs[0].default_value=(*e,1);g.set(em.inputs[1],g.math('MULTIPLY',g.math('POWER',f.outputs['Facing'],2.6),es));ad=g.n('AddShader');g.t.links.new(w.outputs[0],ad.inputs[0]);g.t.links.new(em.outputs[0],ad.inputs[1]);return g.surf(ad.outputs[0])
def dive(s):
    """down through the print: snowflakes as big as chandeliers, in a cathedral nobody has ever seen, and somebody down there has the lights on"""
    s.bounce=3;t0=bar(38.5);t1=bar(41);E.world((.030,.055,.12),(.004,.006,.016),(.008,.016,.040),clouds=.3);r=random.Random(3);dep=lambda u:26*ease(u*.98)*.55+30*max(0.,u)**2.4*.98
    for i in range(96):
        z=-r.random()**.95*60-1.5;a=r.random()*r360;R=r.uniform(.45,1.25)*(1+(-z)/34);q=r.uniform(1.5+R*.75,6.4);o=E.link(bpy.data.objects.new('fl',flake(r.randrange(7))));o.scale=(R,)*3;f0=r.random()*6;sp=r.uniform(.12,.34)*r.choice((-1,1));ax=(r.uniform(-1,1),r.uniform(-1,1));s.every.append((o,lambda w,p=(q*math.cos(a),q*math.sin(a),z),f0=f0,sp=sp,ax=ax:((p[0],p[1],p[2]-.12*(w-t0)),(ax[0]*.9+sp*.5*(w-t0),ax[1]*.9,f0+sp*(w-t0)))))
    # the walls: blown snow, and what grew on them
    n,h=64,90;V_=[];rr=np.random.default_rng(4);ph=rr.random((7,3))*6.28
    for k in range(h):
        z=5-k*.92
        for j in range(n):
            a=j/n*r360;q=8.3+sum(.42/(m+1)*math.sin((m+1)*a+ph[m,0]+z*(.22+.11*m)) for m in range(5))+.22*math.sin(9*a+z*1.3)+.10*rr.normal();V_.append((q*math.cos(a),q*math.sin(a),z))
    P.mesh('cavewall',V_,[(k*n+j,(k+1)*n+j,(k+1)*n+(j+1)%n,k*n+(j+1)%n) for k in range(h-1) for j in range(n)],P.M('cavesnow',(.10,.17,.33),.80,0,bump=(1.6,.8,.12)),smooth=True)
    crystals(150,5,8.0,1.,-44,frost());crystals(110,6,8.0,-34,-70,frost('frostwarm',(.62,.44,.36),(1.,.62,.30),.6));[crystals(170,9+k,8.2,z0,z1,m_).scale.__setitem__(2,1.) for k,(z0,z1,m_) in enumerate(((1.,-40,frost()),(-34,-70,frost('frostwarm'))))]
    L=[(z,point((r.uniform(-1.6,1.6),r.uniform(-1.6,1.6),z),e,c,.9,'cave',True)) for z,e,c in((7,700,(.42,.62,1.)),(-9,420,(.42,.60,1.)),(-22,520,(.46,.60,1.)),(-36,900,(.98,.62,.42)),(-50,2300,(1,.58,.22)),(-63,4200,(1,.50,.16)))]
    P.lathe([(.001,0),(9.,0)],P.M('deep',(0,0,0),.9,emit=(1.,.42,.10),es=1.6),(0,0,-70),40,cap=False);s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.5;s.glare=.16
    def fog(sh,im,z,M,ppm,t,w):
        u=(t-t0)/(t1-t0);H,W=im.shape[:2];d=T.cv2.GaussianBlur(np.minimum(np.nan_to_num(z,nan=90.,posinf=90.),90.).astype(np.float32),(0,0),H/150);f=np.clip(1-np.exp(-(d/27.)**1.25),0,1)[...,None];c2,_=F.project(M,np.array([[0.,0.,-68.]]),W,H);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);rd=np.sqrt((xx-c2[0,0])**2+(yy-c2[0,1])**2)/H;k=ease(u*1.05);gl=(np.exp(-rd/(.10+.55*k))*(.10+.60*k*k))[...,None]*np.array([1.,.42,.10],np.float32);c=np.array([.004,.012,.040],np.float32)*(1-k)+np.array([.034,.010,.004],np.float32)*k;im=im*(1-f*.80)+(c+gl*.60)*f+gl*.08
        # diamond dust: tiny flakes that turn, and flash when they face the light
        rg=np.random.default_rng(8);N=900;a=rg.random(N)*6.283;q=.5+5.2*rg.random(N)**.6;zz=2.-(rg.random(N)*66.);p=np.stack([q*np.cos(a+.05*w),q*np.sin(a+.05*w),zz-.25*(w-t0)],1);tw=np.maximum(0,np.sin(w*(1.4+2.2*rg.random(N))+rg.random(N)*6.28))**9;cl=np.stack([.55+.45*k*np.ones(N),.62-.10*k*np.ones(N),1.-.55*k*np.ones(N)],1)*(tw*(1.6+3.*rg.random(N)))[:,None]
        ok=tw>.03;return im+F.paint([(p[ok],p[ok]+np.array([[0,0,.004]]),(.010+.012*rg.random(N))[ok],cl[ok])],M,W,H,z,1.,ppm,0)
    s.mid=fog
    def cam(t):u=max(0.,(t-t0)/(t1-t0));z=2.2-dep(u);tw=.55*ease(u)+.16*math.sin(u*2.6);p=V((.85*math.sin(u*3.4),.80*math.cos(u*2.9)-.80,z));return dict(loc=p,rot=Q((0,0,1),tw)@Q((1,0,0),.13*math.sin(u*4.2))@Q((0,1,0),.09*math.sin(u*3.1+1.)),lens=20,focus=7,stop=5.6)
    s.cam=cam;s.steady=.25
