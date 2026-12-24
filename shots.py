# shots.py : the film, shot by shot
import math,random,bmesh
from film import *
import props as P,sets as Z,perform as H_
from sets import area,point
from dance80 import arm,HIP,W_
D_=math.radians;r360=math.tau
B=lambda k:(k-1)*4                                    # beat number on which bar k starts
CUT=[('feed',None),('knows',3),('walk',5),('dad',7),('snow',9),('santa',11),('coat',13),('tvs',15),('tvs2',16),('water',17),('phones',19),('apart',21),('window',23),('tube',25),('climb',26.5),('burst',29),('face',31),('down',32),('granny',33),('spread1',35),('spread2',35.375),('spread3',35.75),('spread4',36.25),('stomp',36.75),('dive',38.5),('ants',41),('flower',44),('dance',45),('waltz',49),('up',50),('desert',51),('coast',53),('harbour',54),('pole',56),('curtain',57),('curtain2',58),('sling',59),('gifts',61),('party',63),('teen',64),('typo',67),('typo2',67.75),('typo3',68.4),('ember',69),('warm',70),('chair',71),('hat',72),('sky',73),('sky2',74.25),('fz1',75),('fz2',75.75),('fz3',76.25),('fz4',77),('end',78)]
END=3464
RANGE={}
for (n_,b_),(m_,c_) in zip(CUT,CUT[1:]+[('x',None)]):RANGE[n_]=(0 if b_ is None else int(round(bar(b_)*24)),END if c_ is None else int(round(bar(c_)*24)))
SPAN.update(RANGE)
def keys(b,K,p=ease):
    """K: [(beat, value), ...] moves between values and rests on them"""
    if b<=K[0][0]:return K[0][1]
    for (a,x),(c,y) in zip(K,K[1:]):
        if b<c:
            e=p((b-a)/(c-a));return x+(y-x)*e if np.isscalar(x) else tuple(q+(w-q)*e for q,w in zip(x,y))
    return K[-1][1]
def shake(t,n=.01,f=2.,s=0):return V((n*noise(t*f,1+s),n*noise(t*f,2+s),n*noise(t*f,3+s)))
def idle(who,k=0,kind='neutral'):
    f='Female' in A.CAST.get(who,who);return ('f' if f else 'm')+'_idle_%s_0%d'%(kind,1+k%6)
def crowd(L,look=None,k0=0):
    """L: (who, x, y, facing, clothes[, movement[, start]])"""
    o={}
    for k,q in enumerate(L):
        who,x,y,yaw,how=q[:5];mv=q[5] if len(q)>5 and q[5] else idle(who,k+k0);a=A.Actor(who,(x,y,0),D_(yaw),mv,q[6] if len(q)>6 else 1.7*(k+k0)%11);S.dress(a,who,how,k+k0);o[who]=a
        if look:a.look(look,.3,.6)
        if 'sit_chair' in mv:S.camp_chair((x,y,0),D_(yaw),S.CL[('green','red','blue','grey')[k%4]])
    return o
def target(p,name='target'):o=E.link(bpy.data.objects.new(name,None));o.location=p;return o
def blinky(seed=0,every=2.7,**base):
    """a face that blinks"""
    def f(t):
        k=(t+seed*.77)%every;b=max(0,1-abs(k-.09)/.09);return {**base,'blink':max(base.get('blink',.10),b)}
    return f
def group(L,moves=None,look=None):
    """L: (who, x, y, facing, clothes, routine, late, gain, flip)"""
    o={}
    for k,(who,x,y,yaw,how,rt,late,gain,flip) in enumerate(L):
        fem='Female' in A.CAST.get(who,who);a=A.Actor(who,(x,y,0),D_(yaw),('f' if fem else 'm')+'_idle_neutral_0%d'%(1+k%6),start=k*1.7);o[who]=a;S.dress(a,who,how,k)
        if isinstance(rt,str):a.play=[(0.,rt,k*2.3,1.)]
        elif rt:D.Dancer(a,rt,late=late,gain=gain,flip=flip,seed=k);a.face(smile=.35+.4*((k*7)%5)/4,open=.12+.4*((k*3)%4)/3)
        if look:a.look(look,.2,.4)
    return o
R1=[(-99,'fists'),(B(42),'hips'),(B(43),'fistR'),(B(44),'fever'),(B(45),'rolling'),(B(46),'hips'),(B(47),'running'),(B(48),'fists')]
PARTY=[('granny',.10,-1.9,4,'g',R1,0,1.12,False),('dad',-1.35,-1.35,-10,'d',R1,.10,1.0,False),('mom',1.45,-1.25,14,'w',R1,.03,.95,True),('cop',-2.75,-.55,-16,'',R1,.04,.85,False),('driver',2.75,-.45,20,'h',R1,.07,1.05,False),('boy',.75,-2.75,8,'h',R1,-.02,1.2,True),
 ('he',-.75,-.05,-4,'w',R1,.05,.9,True),('she',.55,.10,8,'w',R1,.02,1.,True),('Male_Adult_10',-3.9,.55,-22,'',R1,.06,1.1,False),('Female_Adult_12',3.95,.65,24,'hs',R1,.0,1.0,False),('Male_Adult_17',-2.0,1.0,-8,'h',R1,.09,.9,False),('Female_Adult_04',1.95,1.05,12,'w',R1,.02,1.,False),
 ('works1',-5.2,-.35,-28,'',R1,.05,1.,True),('works2',-5.9,.75,-26,'',R1,.03,1.,True),('Female_Adult_17',.05,1.35,0,'w',R1,.04,1.,False),('Male_Adult_06',5.2,-.25,30,'',R1,.02,1.05,True),('nurse',5.95,.95,26,'hs',R1,.05,.95,False),('Male_Adult_12',3.2,1.75,16,'w',R1,.08,.9,False),('Female_Adult_08',-3.3,1.95,-14,'w',R1,.03,1.,True)]
def dance_test(s):
    S.park();group(PARTY);s.sky=Sky([F.Shell(bar(41)-1.1,'kamuro',(-46,250,128),'gold',seed=5,big=.95),F.Shell(bar(42)-.25,'chrys',(74,280,104),'red','gold',seed=8,big=1.05)],power=6.5e6)
    area((-3.6,-7.6,3.9),(0,-.6,1.3),260,(1,.64,.36),2.2);area((5.5,-5.2,3.2),(0,0,1.2),70,(.55,.70,1.),2.5)
    def cam(t):
        b=beat(t)-B(41);k=kick(b)*.16;a=D_(-13+3.1*b);d=4.55-k*.8;n=.012
        return dict(loc=(math.sin(a)*d+n*noise(t*2,1),-1.6-math.cos(a)*d*.92+n*noise(t*2,2),.62+.045*kick(b)+n*noise(t*2,3)),at=(.1+.25*math.sin(a),-.9,1.40+.02*kick(b)),lens=25,focus=4.3-k*.8,stop=1.8,roll=1.2*noise(t,4)+2.2*math.sin(b*math.pi/4))
    s.cam=cam;s.snow=dict(n=5200,box=30.);s.expo=1.5

# ============ 0:07 to 0:43, the longest wait ================================================
def walk(s):
    """knee height, through boots and folding chairs, until the river opens up"""
    Z.park();t0=bar(5)
    crowd([('Female_Adult_04',-4.6,-2.9,60,'w'),('Male_Adult_12',-3.9,-2.6,-60,'w'),('Male_Adult_04',-2.4,-1.2,150,'h'),('Female_Adult_14',-1.7,-1.5,215,'w'),('Female_Adult_05',1.6,-.6,190,'w'),('Male_Adult_08',2.3,-.8,160,'w'),('granny',4.2,-1.8,170,'g','f_sit_chair_idle_neutral_01'),('cop',-6.4,.9,120,''),('Male_Adult_02',3.4,1.9,185,'w'),('Female_Adult_08',-.4,2.3,176,'w')])
    for i,(who,mv,p,yaw,how,b) in enumerate((('Male_Adult_10','m_walk_neutral',(-5.4,-4.1,0),100,'w',2),('Female_Adult_12','f_walk_neutral_01',(-1.2,-3.3,0),-84,'h',2),('driver','m_walk_fast_01',(1.9,-3.5,0),-78,'h',2),('Female_Adult_17','f_walk_neutral',(-8.2,-3.2,0),92,'w',2),('boy','m_walk_fast_02',(-3.9,-4.7,0),84,'h',2))):
        a=A.Actor(who,p,D_(yaw));S.dress(a,who,how,i+30);a.walk(mv,p,D_(yaw),t0+.6,b,start=i*.37)
        if i in(0,2,3):
            c=P.Chair(p,0,S.CL[('red','grey','blue','green')[i]],open=.0);D.Act(a,lambda t:dict(R=dict(at=('r',.27,.02,.93),el=(.5,-.6,-.2),fist=.9)))
            s.every.append((c.root,lambda w,a=a:(lambda pq:(V(pq[0])+Q((0,0,1),pq[1])@V((-.36,.02,.26)),(D_(8),D_(4),pq[1])))(a.path(w))))
    g=P.Animal('beagle',pose=lambda t:{'L UpperArm':(24*math.sin(t*9),0,0),'R UpperArm':(-24*math.sin(t*9),0,0),'L Thigh':(-22*math.sin(t*9),0,0),'R Thigh':(22*math.sin(t*9),0,0),'Tail':(0,0,20*math.sin(t*14)),'Neck1':(6*math.sin(t*18),0,0)},path=lambda t:((-7.6+1.5*(t-t0),-4.35,0),D_(90)))
    area((-7,-9,3.5),(-2,-2,.6),240,(1,.66,.40),2.2);area((2,-9,3.),(0,-2,.6),160,(1,.66,.40),2.2);s.expo=1.9
    def cam(t):
        u=(t-t0)/(bar(7)-t0);p=spline([(0,(-9.6,-5.9,.36)),(.45,(-5.2,-5.5,.44)),(1,(-.3,-5.0,.92))],u);a=spline([(0,(-4.6,-3.2,.52)),(.45,(-.8,-.2,.72)),(1,(1.6,40,8.5))],u)
        return dict(loc=V(p)+shake(t,.008),at=a,lens=24+4*u,focus=float(mix(4.2,9.,ease(u*1.2))),stop=2.2,roll=1.5*noise(t,2))
    s.cam=cam
def dad(s):
    """a man, a chair, a grudge"""
    Z.park(extra=False);t0=bar(7);b_=lambda t:beat(t)-B(7)
    crowd([('he',-3.1,.7,160,'w'),('she',-2.5,.9,200,'w'),('Male_Adult_17',3.6,1.4,172,'h'),('Female_Adult_05',4.2,1.1,196,'w'),('Male_Adult_02',5.6,.2,150,'w'),('Female_Adult_12',-5.2,.4,175,'h')])
    K=[(0,.12),(.7,.55),(1.1,.22),(1.75,.60),(2.0,1.06),(2.25,1.),(3.9,1.),(4.0,.9),(4.16,-.02),(4.4,.06),(5.0,.42),(5.4,.12),(5.8,.5),(6.0,1.08),(6.25,1.),(7.25,1.),(7.42,-.02),(8,.05)]
    o=lambda t:keys(b_(t),K);ch=P.Chair((-.30,-2.15,0),D_(4),open=o,path=lambda t:((-.30+.02*math.sin(b_(t)*9)*(o(t)<.9),-2.15,.03*max(0,math.sin(b_(t)*7))*(o(t)<.9)),(D_(6)*math.sin(b_(t)*5)*(o(t)<.9),D_(9)*math.sin(b_(t)*6.3)*(o(t)<.9),D_(4+10*math.sin(b_(t)*3)*(o(t)<.9)))));s.every.append(ch)
    a=A.Actor('dad',(-.30,-1.45,0),D_(3),'m_idle_neutral_02',3.,own=True,smooth=True);S.dress(a,'dad','d',1)
    proud=lambda b:max(ease((b-2.3)/.5)*(1-ease((b-3.95)/.22)),ease((b-6.3)/.4)*(1-ease((b-7.2)/.2)))
    def act(t):
        b=b_(t);p=proud(b);k=o(t);w=.27*(.16+.84*max(0,min(1,k)));h=1+.32*(1-k);j=math.sin(b*9)*(1-p);H=dict(at=('r',w*.96+.17*p,.70-.36+.05*j-.18*p,.90*h+.03*j+.06*p),el=(1.,-.35,-.1),fist=.85-.6*p,wrist=-20)
        if p>.5:H=dict(at=('p',.205,-.015,.115),el=(1.,-.45,.05),fist=.25,wrist=-38)
        snap=max(0,1-abs(b-4.2)/.35)+max(0,1-abs(b-7.5)/.35);return dict(hips=(.03*j,-.05*p-.06*snap,.05*(1-p)+.05*snap,6*j,3*j,16*(1-p)-7*p-14*snap),chest=(8*j,4*j,16*(1-p)-8*p-10*snap),head=(5*j,4*j,16*(1-p)-14*p-6*snap),L=H,R=H,fL=(.17,-.10+.02*j,0,16,0),fR=(-.17,.10,0,-16,0))
    D.Act(a,act);a.faces=lambda t:(lambda p,sn:dict(smile=.85*p,open=.10*p+.5*sn,brow=.5*p+.8*sn,wide=.7*sn,angry=.55*(1-p)*(1-sn),squint=.35,blink=.12))(proud(b_(t)),min(1,max(0,1-abs(b_(t)-4.4)/.6)+max(0,1-abs(b_(t)-7.6)/.6)))
    m=A.Actor('mom',(.86,-1.55,0),D_(-14),'f_idle_neutral_02',2.,own=True);X.winter(m,4);P.mug(m,'L',(.6,.05,.04));th=P.hold(m,'R','thermos',P.cyl(3.4,3.4,-9,12),P.M('steel',(.5,.5,.52),.25,1.),(0,1.5,4.4),Q((0,1,0),math.radians(90)))
    pour=lambda b:ease((b-.6)/.6)*(1-ease((b-6.6)/.8));D.Act(m,lambda t:dict(hips=(0,0,.01,0,2,3),chest=(4,0,6),head=(6,3,13),L=dict(at=('r',.10,.36,1.02),el=(.8,-.4,-.6),fist=.55,roll=0),R=dict(at=('r',.05,.34,1.20+.05*pour(b_(t))),el=(1.,-.1,.15),fist=.6,roll=-70*pour(b_(t)))))
    area((-1.9,-6.0,2.3),(-.2,-1.6,1.),210,(1,.67,.40),1.6);area((3.5,-4.5,2.6),(0,-1.5,1.),40,(.55,.70,1),2);s.expo=1.6
    s.cam=lambda t:(lambda u:dict(loc=V((.62-.30*u,-6.15+.55*u,1.02))+shake(t,.006),at=(.16,-1.6,.92),lens=43,focus=(-.2,-1.7,1.),stop=2.0))((t-t0)/(bar(9)-t0))
def santa(s):
    """on his break"""
    Z.park(back=True);t0=bar(11);b_=lambda t:beat(t)-B(11)
    a=A.Actor('santa',(0,-1.15,0),D_(180-8),'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);S.camp_chair((0,-1.15,0),D_(180-8),S.CL['red'],1.12)
    # bites: down to the plate, up to the mouth
    bite=lambda b:keys(b%4,[(0,0),(.9,0),(1.8,1),(2.7,1),(3.5,0),(4,0)])
    ck=P.M('cookie',(.42,.21,.07),.8,bump=(60,.8,.006));ch=P.M('choc',(.05,.02,.01),.5)
    def disc(r=3.1,h=.5):return P.join(P.cyl(r,r*.96,-h,h,18),*[P.ellipsoid((r*.6*math.cos(i*2.4)*(.4+.6*(i%3)/2),r*.6*math.sin(i*2.4)*(.4+.6*(i%3)/2),h),(.45,.45,.35),8) for i in range(6)])
    P.hold(a,'R','cookie',disc(),ck,(1.5,8.5,1.6),Q((1,0,0),D_(80)))
    pl=P.lathe([(.001,0),(.07,.0),(.115,.016),(.118,.020),(.07,.006),(.001,.006)],P.M('plate',(.75,.75,.74),.2),n=30);pl.name='plate'
    C=[P.lathe([(.001,-.006),(.031,-.006),(.033,0),(.030,.006),(.001,.007)],ck,n=16,parent=pl,p=(.052*math.cos(i*1.26)*(i<5),.052*math.sin(i*1.26)*(i<5),.022+.013*(i//5)+.004*(i%2)),rot=(D_(6*(i%3-1)),D_(8*(i%2)),0)) for i in range(7)]
    look=lambda b:keys(b,[(0,0),(4.4,0),(5.0,1),(8,1)])
    D.Act(a,lambda t:(lambda b,k:dict(hips=(0,.10,0,0,0,-6),chest=(0,2*math.sin(b),-4+5*k-6*look(b)),head=(-26*look(b)*(1-.0) if b<5.2 else -26+42*ease((b-5.2)/2.2),3*math.sin(b*1.57),6*k-3+8*look(b)),L=dict(at=('r',.17,.40,.86),el=(1,-.2,-.4),fist=.3,roll=60),R=dict(at=('r',.02+.03*(1-k)+.12*look(b),.40-.09*k+.18*look(b),.90+.235*k-.12*look(b)),el=(1,-.1,-.45),fist=.5,roll=30-40*k,wrist=20*k)))(b_(t),bite(b_(t))*(1-look(b_(t)))))
    pl.location=(0.03,-1.15+.42,.875);pl.rotation_euler=(D_(-7),0,0)
    a.faces=lambda t:(lambda b,k:dict(smile=.5*(1-look(b)),open=max(0,.55*k*(1-abs((b%4)-1.75)*1.2))+.20*abs(math.sin(b*math.pi*1.0))*(2.0<b%4<3.9)+.35*look(b),blink=.12+.88*(1.95<b<3.1),brow=.7*look(b),wide=.6*look(b),squint=.2))(b_(t),bite(b_(t)))
    g=A.Actor('granny',(-1.05,-1.05,0),D_(180+10),'f_sit_chair_idle_neutral_01',2.,own=True);S.dress(g,'granny','g',2);S.camp_chair((-1.05,-1.05,0),D_(190),S.CL['green']);g.faces=blinky(1,blink=.2,smile=.1);D.Act(g,lambda t:dict(head=(30*look(b_(t))-12*bite(b_(t)),0,2),hips=(0,.02,0,0,0,0)))
    crowd([('Female_Adult_14',2.0,-2.8,200,'w'),('Male_Adult_12',2.7,-3.2,165,'w'),('Male_Adult_08',-3.0,-3.0,176,'w'),('Female_Adult_04',-3.7,-3.4,196,'w'),('Male_Adult_17',4.4,-4.5,190,'h'),('Female_Adult_17',-5.6,-5.2,170,'w')],k0=9)
    go=P.Animal('goose',pose=P.waddle(2.23*1.,1.1),path=lambda t:((1.42-.46*(b_(t)-2.4),-.16,0),D_(-90)));P.on_bone(go,P.loose_hat(scale=.46,tilt=.8,rot=(0,0,D_(160))),'Head',(0,.01,.045))
    area((-2.2,2.6,3.0),(-.2,-1.1,.9),120,(1,.68,.42),1.4);area((3.2,-3.5,3.2),(0,-1.1,1.1),90,(1,.55,.25),1.);s.expo=1.6
    s.cam=lambda t:(lambda u:dict(loc=V((.42-.24*u,2.05-.34*u,1.10))+shake(t,.005),at=(-.12,-1.1,.93),lens=40,focus=(-.05,-1.0,1.05),stop=1.8))((t-t0)/(bar(13)-t0))

def letters(txt,W,H,size,font='CrimsonText-SemiBold',track=.30,y=.33,blur=0):
    """words as a mask, letter by letter, so that they can stand far apart"""
    from PIL import Image,ImageDraw
    f=P.font(font,int(size*H));im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);w=[f.getlength(c)+track*size*H for c in txt];x=(W-sum(w)+track*size*H)/2
    for c,k in zip(txt,w):d.text((x,y*H),c,font=f,fill=255,anchor='ls');x+=k
    m=np.asarray(im,np.float32)/255.;return T.cv2.GaussianBlur(m,(0,0),blur) if blur else m
def snow(s):
    """snow is falling down: we come down with it"""
    Z.park();Z.behind(trees=True);t0=bar(9);t1=bar(11)
    S.people(skip=('works1','cop'));area((0,-14,20),(0,-4,0),1500,(.5,.66,1.),14)
    def cam(t):
        u=ease((t-t0)/(t1-t0)*.94+.03);e=(t-t0)/(t1-t0);return dict(loc=(26-15*e,-64+24*e,47-21*e),at=spline([(0,(4,300,128)),(.50,(3,280,112)),(.74,(1,150,34)),(1,(0,-2,1.5))],e),lens=27+5*e,focus=60,stop=8)
    s.cam=cam;s.snow=dict(n=9000,box=26.);s.expo=1.75;s.haze=(.016,.017,.024)
    def title(sh,im,z,M,ppm,t,w):
        H,W=im.shape[:2];b=(t-t0)/BEAT;k=ease((b-.3)/1.2)*(1-ease((b-5.6)/1.))
        if k<=0:return im
        c2,_=F.project(M,np.array([[8,1800,640],[8,1800,640+225]]),W,H);sc=abs(c2[1,1]-c2[0,1])/H/.16;oy=(c2[0,1]/H-.285);m=letters('FIREWORKS',W,H,.120*sc,track=.34,y=.235+oy+.05)+letters('FOR CHRISTMAS',W,H,.048*sc,track=.62,y=.235+oy+.05+.082*sc);g=T.cv2.GaussianBlur(m,(0,0),H*.012);sky=(z>1500).astype(np.float32);sky=T.cv2.GaussianBlur(sky,(0,0),.7);return im+((m*1.5+g*.35)*k*sky)[...,None]*np.array([1.,.80,.55],np.float32)
    s.mid=title
def coat(s):
    """she is not cold"""
    Z.park(back=True,extra=False);Z.kiosk((-6.6,-9.4,0),math.pi-.25);t0=bar(13);b_=lambda t:beat(t)-B(13)
    m=A.Actor('mom',(-4.35,-5.75,0),D_(168),'f_crouch_idle',1.,own=True);X.winter(m,4);yl=(.62,.36,.02)
    D.Act(m,lambda t:dict(R=dict(at=('r',.27,.50,.92),el=(1,-.1,-.5),fist=.8),L=dict(at=('r',.27,.50,.92),el=(1,-.1,-.5),fist=.8),head=(0,0,-10)))
    # the coat, held open by its shoulders: cut on the girl, then taken off her
    c=empty_coat(yl);c.location=(-4.27,-5.22,.22);c.rotation_euler=(0,0,D_(-12))
    g=A.Actor('girl',(0,0,0),0,'f_idle_nervous_01',2.,own=True,smooth=True);turn=2.6;c1=A.clip('f_walk_fast_01');sp=c1.len/(2*BEAT);v=c1.v*sp*g.leg/.923;g.play=[(0.,'f_idle_nervous_01',2.,1.),(t0+turn*BEAT,'f_walk_fast_01',-(t0+turn*BEAT-D.T0)*0+0.,sp)]
    y0,y1=18,163
    def path(t):
        b=b_(t);k=ease((b-turn+.5)/.9);yaw=D_(y0+(y1-y0)*k);d=max(0,(b-turn-.15))*BEAT*v*ease((b-turn)/.8);a=D_(y1);return ((-3.95+math.sin(a)*d,-4.55-math.cos(a)*d,0),yaw)
    g.path=path;sh=lambda t,k:.010*math.sin(t*61+k)*(.6+.4*math.sin(t*7))
    def act(t):
        b=b_(t);no=24*math.sin((b-.2)*math.pi*1.)*(1-ease((b-turn+.4)/.4));w=ease((b-turn)/.5);X_=lambda q:dict(at=('t',-.27,.27+.03*q,-.24-.07*q),el=(.95,.05,-.75),fist=.8,roll=20);return None if False else (dict(hips=(sh(t,0),sh(t,1),0,0,0,2),chest=(0,0,5),head=(no,sh(t,2)*200,8),L=X_(0),R=X_(1)))
    arms_only(g,act);g.faces=lambda t:dict(angry=.9,frown=.8,squint=.45,blink=.16+.8*max(0,1-abs((t%2.1)-.1)/.08),cheek=.3)
    crowd([('Male_Adult_17',-9.2,-7.0,130,'h'),('Female_Adult_08',-8.6,-6.7,40,'w'),('Male_Adult_08',.4,-9.6,120,'w'),('Female_Adult_14',-6.9,-6.9,20,'w')])
    area((-1.2,-1.2,2.6),(-3.6,-3.6,.8),130,(1,.72,.46),1.5);area((-6.8,-6.6,2.3),(-4,-5,.8),70,(1,.55,.25),.8);s.expo=1.7
    def cam(t):
        b=b_(t);p=path(t)[0];k=ease((b-turn)/1.4);d=2.75-.15*k;return dict(loc=V((p[0]+.85+.12*k,p[1]+d+.14,.86-.16*k))+shake(t,.010+.006*k)+V((0,0,.012*k*abs(math.sin(b*math.pi)))),at=V((p[0]-.10*(1-k),p[1],.80+.0*k)),lens=36,focus=2.85,stop=2.0,roll=1.*noise(t,3))
    s.cam=cam
def arms_only(a,fn):
    """crosses arms and shakes heads, and leaves the legs to the recorded movement"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);leg=[a.rig.i[n] for n in a.rig.n if any(k in n for k in('Thigh','Calf','Foot','Toe'))]
    def f(q,l,r,t):
        P_=fn(t)
        if P_ is None:return q,l,r
        q0=q.copy();h=P_.get('hips',(0,)*6);P_=dict(P_);P_['hips']=(0,0,0,0,0,0);o,_,_=D.solve(a,q,l,r,P_);o=np.array(o);o[leg]=q0[leg];return o,np.array(l)+np.array([h[0],-h[1],0]),r
    a.dance=f
_coat=None
def empty_coat(c,who='girl',scale=1.):
    """a small coat with nobody in it"""
    n=len(A.ALL);a=A.Actor(who,(0,0,0),0,'f_idle_neutral_01',own=True,name='coatform');o=X.coat(a,c,'yellow','puffer',14,2.6);dg=bpy.context.evaluated_depsgraph_get()
    # arms hang down a little and forward
    q=a.arm.pose.bones
    a.pose(1.);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));P0=np.array([tuple(o.matrix_world@v.co) for v in me.vertices],np.float32);me.vertices.foreach_set('co',P0.ravel());me.update();e=E.link(bpy.data.objects.new('emptycoat',me));me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    A.ALL.pop();
    for x in [x for x in bpy.data.objects if x.name.startswith('coatform')]:bpy.data.objects.remove(x)
    z=P0[:,2].min();e.location=(0,0,0);return e
def snowcap(a,seed=1,sh=True):
    """nobody has moved for a while"""
    sn=bpy.data.materials['snow'];ce,Mp,nu,nv,lo=X.headmap(a);hat=any(o.name.startswith(a.name+'_beanie') for o in bpy.data.objects);r=random.Random(seed);X.ball(a,'cap',ce+np.array([0,1.2,Mp[-1].mean()*(1.05 if hat else .93)-.9]),6.0,sn,'Head',lump=.22,seed=seed,sq=(1,1.05,.42))
    if sh:
        for k in 'LR':
            p=X.spot(a,k+' UpperArm');q=X.spot(a,k+' Clavicle')
            for i in range(3):X.ball(a,'shoulder%s%d'%(k,i),(p*(.88-.25*i)+q*(.12+.25*i))+np.array([0,r.uniform(-1,1),4.6+1.0*i]),3.9-.5*i,sn,k+' Clavicle',N=14,lump=.30,seed=seed+3+i,sq=(1.05,.95,.50))
def crossed(d=0.,tight=0.,**k):
    """arms folded, the way people do it: one hand tucked in, one on top"""
    return dict(L=dict(at=('t',-.50+.02*tight,.36,-.36-.01*d),el=(.75,.35,-.9),fist=.35,roll=10,wrist=0),R=dict(at=('t',-.44,.47,-.27+.01*d),el=(.8,.45,-.8),fist=.22,roll=-10,wrist=0),**k)
def texting(a,s_='R',screen=None,es=2.2,at=1.):
    """a recorded person texting, and a phone that really lies in the hand and looks at the face"""
    a.rig=getattr(a,'rig',None) or D.Rig(a);q,l,r,_,_=a.compute(at);W,Pp=a.rig.fk(q,V(l),Q(r));i=a.rig.i;h=i[s_+' Hand'];M0=a.arm.data.bones['Bip01 '+s_+' Hand'].matrix_local;c,ac,al,n=P.handframe(a,s_)
    B_=(a.me.matrix_parent_inverse@a.me.matrix_basis);toarm=lambda v:(B_@V(tuple(v))-B_@V((0,0,0))).normalized()      # clothes space to armature space
    R_=W[h]@M0.to_quaternion().inverted();ac,al,n=[R_@toarm(v) for v in(ac,al,n)]                                   # now in the room
    eye=Pp[i['Head']]+V((0,-.09,.09));pc=Pp[h]+R_@((B_@V(tuple(c))-M0.to_translation())*.01);f=(eye-pc).normalized();up=(V((0,0,1))-f*f.z).normalized();sd=up.cross(f).normalized()
    # the same three directions, seen from the hand
    X3=Matrix((ac,al,n));T3=Matrix((X3@sd,X3@up,X3@f)).transposed();q_=T3.to_quaternion();off=X3@(up*4.2+f*.6)+V((0,1.2,1.6));return P.phone(a,s_,tuple(off),q_,screen,es)
def onphone(a,k=0,both=True,at=(.03,.36,1.16)):
    """looks at a phone the way people do"""
    P.phone(a,'R',(0,1.5,2.6));h=a.leg/.895;at=(at[0],at[1],at[2]*h)
    def f(t):
        w=.5+.5*math.sin(t*1.3+k);return dict(hips=(.01*math.sin(t*.7+k),0,.004,0,1.5*math.sin(t*.5+k),0),chest=(0,0,7),head=(3*math.sin(t*.31+k),2*math.sin(t*.43+k),27+2*math.sin(t*.9+k)),R=dict(at=('r',at[0],at[1],at[2]),el=(.8,-.3,-.7),fist=.42,roll=95,wrist=-12),**(dict(L=dict(at=('r',.05,at[1]-.02,at[2]-.05),el=(.8,-.3,-.7),fist=.5+.2*max(0,math.sin(t*9+k)),roll=60)) if both else {}))
    arms_only(a,f);return a
def phones(s):
    """nobody is looking up"""
    Z.park(extra=False);t0=bar(19);t1=bar(21)
    L=[('Female_Adult_14',-2.3,-1.85,14,'w'),('Male_Adult_12',-1.62,-1.5,-12,'w'),('Female_Adult_17',-.98,-1.95,16,'w'),('boy',-.36,-2.05,-6,'h'),('Male_Adult_08',.26,-1.55,8,'w'),('Female_Adult_08',.92,-1.92,-16,'w'),('Male_Adult_17',1.6,-1.5,6,'h'),('Female_Adult_05',2.25,-1.9,-10,'w'),('Male_Adult_02',2.95,-1.4,4,'w'),('Female_Adult_12',-3.0,-1.3,8,'w')]
    o=crowd(L,k0=20)
    for k,(n,a) in enumerate(o.items()):
        onphone(a,k*1.7,both=k%2==0,at=(.02,.34,1.19 if n!='boy' else 1.10));snowcap(a,k);a.faces=blinky(k,3.1,blink=.34,squint=.2,frown=.25);x,y=a.where[0],a.where[1];h=a.leg/.895;l=point((x+.02,y-.34,1.27*h),5.2,(.30,.52,1.),.05)
    crowd([('he',-4.6,1.6,190,'w'),('cop',5.9,.8,160,'')],k0=40)
    s.expo=1.75;area((-6,-6,4),(0,-1.6,1.2),25,(.5,.66,1.),3)
    def cam(t):
        u=(t-t0)/(t1-t0);x=-1.55+2.5*u;return dict(loc=V((x-.25,-4.55+.15*u,1.34))+shake(t,.004),at=(x+.10,-1.8,1.36),lens=50,focus=2.75,stop=3.2)
    s.cam=cam
SIT={'Pelvis':(0,0,0)}
def apart(s):
    """a bench, two people, and a dog who has had enough of this"""
    Z.park(extra=False);t0=bar(21);t1=bar(23);b_=lambda t:beat(t)-B(21);Z.bench((0,1.1,0),0,2.35)
    h=A.Actor('he',(-.83,1.02,0),D_(-34),'m_sit_chair_idle_neutral_01',4.,own=True,smooth=True);S.dress(h,'he','w',5);x=A.Actor('she',(.83,1.02,0),D_(36),'f_sit_chair_idle_neutral_02',7.,own=True,smooth=True);S.dress(x,'she','w',8)
    cross=lambda q:dict(at=('t',-.27,.30+.03*q,-.24-.07*q),el=(.95,.05,-.75),fist=.8,roll=20);arms_only(x,lambda t:dict(chest=(4,0,2),head=(16,-3,5),L=cross(0),R=cross(1)));h.faces=blinky(2,2.4,frown=.4,blink=.2,squint=.2);x.faces=blinky(4,2.9,frown=.5,blink=.2,brow=.0,angry=.3)
    arms_only(h,lambda t:dict(head=(-14,3,7),chest=(0,0,6)));snowcap(h,1);snowcap(x,5)
    g=P.Animal('beagle',(0,.35,0),0,pose=lambda t:(lambda y:{'Neck1':(0,0,y*.35),'Head':(-4,y*.10,y*.75),'Tail':(0,0,14*math.sin(t*3)),'EarR':(0,0,0)})(D.hit(b_(t)/1.,[52,-52],.62,.10) if b_(t)<6 else keys(b_(t),[(6,52),(6.6,0),(8,0)])))
    crowd([('Female_Adult_12',-4.4,2.4,178,'h'),('Male_Adult_10',4.9,2.5,186,'w'),('Female_Adult_04',5.5,2.4,170,'w')],k0=50)
    s.expo=1.7;area((-2.6,-4.4,3.0),(0,1,.8),130,(1,.68,.42),1.5)
    s.cam=lambda t:dict(loc=V((0,-3.25+.55*(t-t0)/(t1-t0),.96))+shake(t,.003),at=(0,1.1,.82),lens=40,focus=(0,.8,.8),stop=2.0)
def shop_sign():
    im=P.picture('sign',1400,190,lambda g,i:(g.rectangle((0,0,1400,190),fill=(150,14,12)),g.text((700,92),'BIG BOX OFFICE SUPPLY',font=P.font('ArchivoBlack-Regular',98),fill=(255,250,240),anchor='mm')),(150,14,12));P.box((-.5,-.02,3.86),(8.0,.22,1.02),P.M('signbox',(.05,.05,.05),.5));P.panel((-.5,-.14,3.86),7.8,.95,P.shown('sign_m',im,1.9))
    sale=P.picture('sale',420,300,lambda g,i:(g.text((210,90),'TV SALE',font=P.font('Anton-Regular',110),fill=(255,230,40),anchor='mm'),g.text((210,215),'JUST LOOKING IS FREE',font=P.font('ArchivoBlack-Regular',31),fill=(255,255,255),anchor='mm')),(170,12,12));P.panel((2.75,.12,2.85),.86,.60,P.shown('sale_m',sale,.5))
STARE=[('Male_Adult_08',-3.4,-2.1,184,'w'),('Female_Adult_14',-2.75,-1.75,176,'w'),('Male_Adult_12',-2.05,-2.15,180,'w'),('Female_Adult_05',-1.4,-1.8,184,'w'),('Male_Adult_02',-.75,-2.1,178,'w'),('boy',-.25,-1.35,180,'h'),('Business_Male_01',.40,-1.95,182,'w'),('Female_Adult_17',1.0,-1.7,178,'w'),('Male_Adult_17',1.65,-2.1,184,'h'),('Female_Adult_08',2.3,-1.75,180,'w'),('Male_Adult_10',2.95,-2.1,176,'w'),('Female_Adult_12',-3.05,-3.0,180,'w'),('Male_Adult_04',-1.1,-2.95,182,'hs'),('Female_Adult_04',.75,-2.9,180,'w'),('Male_Adult_20',2.0,-2.95,178,'w')]
def tvs_set(s,storm=True):
    Z.street();shop_sign();ch=Z.televisions();s.every.append(ch);Z.room(-4.4,3.4,.0,3.3,.3,3.2,(.30,.31,.33),25,(.9,.95,1.),floor=(.2,.2,.2));o=crowd(STARE,k0=60)
    for k,(n,a) in enumerate(o.items()):
        a.faces=lambda t,k=k:dict(blink=.02,wide=.35,open=.10+.05*(k%3),squint=0,brow=.15)
        arms_only(a,lambda t,k=k:dict(head=(1.5*math.sin(t*.4+k),1.5*math.sin(t*.3+k),-3)));snowcap(a,k)
        if n=='Male_Adult_04' or n=='Business_Male_01':pass
    Z.car((-8.5,-5.9,-.13),0,(.03,.05,.10));Z.car((7.6,-5.95,-.13),math.pi,(.12,.02,.02));s.lamps=[(-12,-4.25,4.2),(-5.7,-4.25,4.2),(11.5,-4.25,4.2)];s.hazeon=False;return o
def tvs(s):
    """other people are having a party"""
    o=tvs_set(s);t0=bar(15);t1=bar(16)
    g=A.Actor('girl',(0,0,0),0,'f_idle_nervous_01',2.,own=True);g.walk('f_walk_fast_01',(-1.35,-4.35,0),D_(92),t0,2);sh=lambda t,k:.005*math.sin(t*34+k)
    arms_only(g,lambda t:dict(hips=(sh(t,0),sh(t,1),0,0,0,2),chest=(0,0,6),head=(0,sh(t,2)*200,10),L=dict(at=('t',-.27,.27,-.24),el=(.95,.05,-.75),fist=.8,roll=20),R=dict(at=('t',-.27,.30,-.31),el=(.95,.05,-.75),fist=.8,roll=20)))
    s.expo=1.35;s.cam=lambda t:(lambda u:dict(loc=V((-1.0+1.0*u,-8.3+.5*u,1.30))+shake(t,.006),at=(-.45+.35*u,0,1.95),lens=30,focus=(0,-2,1.5),stop=2.8))((t-t0)/(t1-t0))
def tvs2(s):
    """nobody blinks"""
    o=tvs_set(s);t0=bar(16);t1=bar(17);b_=lambda t:beat(t)-B(16);a=o['Business_Male_01']
    bk=P.picture('pop',256,256,lambda g,i:[g.rectangle((x,0,x+31,256),fill=(200,20,18)) for x in range(0,256,64)],(245,240,230));n=20;Vs=[((5.2+1.6*z/13)*math.cos(j/n*r360),(5.2+1.6*z/13)*math.sin(j/n*r360),z-6) for z in(0,13) for j in range(n)];Fc=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n))[::-1]];uv=[]
    for j in range(n):uv+=[(j/n*2,0),((j+1)/n*2,0),((j+1)/n*2,1),(j/n*2,1)]
    uv+=[(0,0)]*n;T_=Q((0,1,0),D_(90));m=P.shown('pop_m',bk);m.node_tree.nodes['Image Texture'].extension='REPEAT';P.hold(a,'L','bucket',(Vs,Fc),m,(0,2,7.4),T_,uv=uv);r=random.Random(1);P.hold(a,'L','popcorn',P.join(*[P.ellipsoid((r.uniform(-4.6,4.6),r.uniform(-4.6,4.6),7.4+r.random()*1.6),(1.3,1.2,1.),8) for _ in range(26)]),P.M('corn',(.85,.74,.45),.8),(0,2,7.4),T_)
    k=lambda b:max(0,math.sin((b%2)/2*r360-1.2))**.7 if math.sin((b%2)/2*r360-1.2)>0 else 0
    arms_only(a,lambda t:dict(head=(0,0,-2),L=dict(at=('r',.05,.30,1.12),el=(1,-.1,-.5),fist=.5),R=dict(at=('r',-.02+.02*k(b_(t)),.34-.12*k(b_(t)),1.22+.30*k(b_(t))),el=(1,-.1,-.4),fist=.7)));a.faces=lambda t:dict(blink=.02,wide=.4,squint=0,open=.55*k(b_(t))+.12*abs(math.sin(b_(t)*7)),brow=.2)
    area((-.2,.75,2.1),(-.2,-2,1.45),70,(.85,.9,1.),3.6,1.6,'tvlight2');s.expo=1.5
    s.cam=lambda t:(lambda u:dict(loc=V((1.0-.8*u,.42,1.52))+shake(t,.003),at=(.25-.35*u,-2.1,1.46),lens=30,focus=2.45,stop=2.0))((t-t0)/(t1-t0))
def water(s):
    """something in the water supply"""
    Z.street(shop=False);t0=bar(17);t1=bar(19);b_=lambda t:beat(t)-B(17);hx,hy=2.2,-7.0;iron=bpy.data.materials['iron']
    P.lathe([(.36,-.08),(.36,-.10),(.52,-.10),(.52,-.075)],iron,(hx,hy,.0),40,cap=False);P.lathe([(.36,-2.),(.36,-.085)],P.M('shaft',(.03,.03,.03),.9),(hx,hy,0),40,cap=False);P.lathe([(.001,-1.2),(.36,-1.2)],P.M('glowdown',(.0,.0,.0),.9,emit=(1.,.55,.14),es=5),(hx,hy,0),30,cap=False);P.lathe([(.001,.0),(.40,.0),(.40,.05),(.001,.055)],iron,(hx+1.05,hy-.35,-.08),36,rot=(D_(5),0,0))
    lb=P.picture('label',900,620,lambda g,i:(g.rectangle((14,14,886,606),outline=(90,20,12),width=12),g.text((450,120),'CHRISTMAS',font=P.font('Anton-Regular',150),fill=(150,18,12),anchor='mm'),g.text((450,292),'SPIRIT',font=P.font('Anton-Regular',190),fill=(20,84,40),anchor='mm'),g.text((450,440),'EXTRA STRENGTH',font=P.font('ArchivoBlack-Regular',76),fill=(150,18,12),anchor='mm'),g.text((450,540),'DO NOT EXCEED ONE TOWN',font=P.font('Poppins-SemiBold' if os.path.exists(P.HERE+'fonts/Poppins-SemiBold.ttf') else 'ArchivoBlack-Regular',38),fill=(60,40,30),anchor='mm')),(232,206,150))
    def barrel(p,rot,parent=None):
        o=P.empty(p,rot,'barrel',parent);bl=P.M('barrel',(.05,.13,.30),.35,.2);prof=[(.001,0),(.27,0),(.285,.01)]
        for i in range(25):z=.02+.86*i/24;prof.append((.285+.010*(abs(math.sin(z*7.3*math.pi/2))>.93),z))
        prof+=[(.285,.89),(.26,.89),(.255,.86),(.001,.86)];P.lathe(prof,bl,(0,0,0),40,o);n=16;Vs,Fc,uv=[],[],[]
        for i in range(n+1):a=-math.pi/2+(i/n-.5)*2.15;Vs+=[(.292*math.cos(a),.292*math.sin(a),.20),(.292*math.cos(a),.292*math.sin(a),.72)]
        for i in range(n):Fc.append((2*i,2*i+2,2*i+3,2*i+1));uv+=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
        P.mesh('label',Vs,Fc,P.shown('label_m',lb,0,.6),o,uv=uv);return o
    piv=P.empty((hx-.36,hy,.02),0,'pivot');bar_=barrel((0,0,0),(0,0,0),piv);tilt=lambda t:keys(b_(t),[(0,10),(1.6,62),(2.0,58),(8,66)]);s.every.append((piv,lambda w:((hx-.90,hy,.05+.10*ease((b_(w))/2)),(0,D_(tilt(w)),0))))
    barrel((hx-2.35,hy+1.1,-.12),(0,0,.5));barrel((hx-2.95,hy+.75,-.12),(0,0,-.35))
    glow=P.M('spirit',(1.,.42,.06),.08,emit=(1.,.40,.07),es=1.5);NR=22;st=P.mesh('stream',[(.026*math.cos(j/12*r360),.026*math.sin(j/12*r360),i/(NR-1)) for i in range(NR) for j in range(12)],[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(NR-1) for j in range(12)],glow);G0=np.array([tuple(v.co) for v in st.data.vertices])
    def pour(w,t):
        th=D_(tilt(w));m=V((hx-.90,hy,.05+.10*ease(b_(w)/2)))+V((math.sin(th)*.89+math.cos(th)*.22,0,math.cos(th)*.89-math.sin(th)*.22));on=b_(w)>1.35;N_=len(G0)//2;P_=[]
        for i,(x,y,z) in enumerate(G0):T_=z*.62;f_=1+.35*math.sin(w*23+z*9)+.2*math.sin(w*37-z*17);P_.append((m.x-.02+.34*T_+x*f_*(1.5-.8*z),m.y+y*f_*(2.6-1.7*z)+.012*math.sin(w*11+z*7),(m.z-.02+.12*T_-4.9*T_*T_) if on else -3-z))
        st.data.vertices.foreach_set('co',np.array(P_,np.float32).ravel());st.data.update();L.data.energy=(26+5*math.sin(w*23))*(1 if on else 0)
    L=point((hx,hy,-.35),0,(1,.55,.16),.25,'spiritlight');L2=point((hx+.15,hy-.4,.55),16,(1,.55,.16),.2,'spiritlight2');s.every.append(pour)
    a=A.Actor('works1',(hx-1.52,hy+.02,-.12),D_(88),'m_idle_neutral_02',2.,own=True);D.Act(a,lambda t:(lambda q:dict(hips=(0,.02,.12+.04*q,0,0,24+8*q),chest=(0,0,12+8*q),head=(0,0,-6*q+8),L=dict(at=('r',.21,.60+.10*q,.86-.26*q),el=(1,-.4,-.3),fist=.35),R=dict(at=('r',.21,.60+.10*q,.86-.26*q),el=(1,-.4,-.3),fist=.35),fL=(.15,.24,0,8,0),fR=(-.16,-.22,0,-20,14)))(ease(b_(t)/2)))
    c=A.Actor('works2',(hx+.35,hy+1.35,-.12),D_(-22),'m_idle_neutral_03',4.,own=True);P.hold(c,'L','board',P.cuboid((0,0,0),(23,31,.7)),P.M('clip',(.22,.11,.05),.6),(2,6,2.2));P.hold(c,'L','sheet',P.cuboid((0,-1,.5),(20.5,27,.2)),P.M('sheet',(.8,.8,.78),.8),(2,6,2.2));P.hold(c,'R','pen',P.cyl(.4,.4,-6,7,8),P.M('pen',(.02,.05,.3),.3),(3,3,2.),Q((0,1,0),D_(60)))
    tick=lambda b:abs(math.sin(b*math.pi))**3;D.Act(c,lambda t:dict(hips=(0,0,.004,0,1.5,0),chest=(0,0,6),head=(4+16*(b_(t)>5.5),2,20-10*tick(b_(t)/2)),L=dict(at=('r',.10,.36,1.10),el=(1,-.2,-.6),fist=.45,roll=70),R=dict(at=('r',.0+.03*tick(b_(t)),.40,1.18+.03*tick(b_(t))),el=(1,-.1,-.4),fist=.75)))
    for x,y in((hx+1.5,hy+.9),(hx+1.2,hy-1.35),(hx-1.2,hy-1.3)):
        o=P.lathe([(.20,0),(.20,.03),(.135,.035),(.095,.25),(.090,.26),(.06,.46),(.055,.47),(.025,.68),(.001,.69)],P.M('cone',(.90,.17,.02),.5),(x,y,-.12),24);P.lathe([(.118,.13),(.097,.235)],P.M('conewhite',(.85,.85,.85),.35),(x,y,-.115),24,cap=False)
    cp=A.Actor('cop',(hx-3.7,-3.0,0),D_(40),'m_drink_idle',5.);van(5.6,-5.75);s.lamps=[(-12,-4.25,4.2),(-5.7,-4.25,4.2),(11.5,-4.25,4.2)];s.hazeon=False
    area((3.2,-11.5,3.2),(hx-.3,hy,.7),140,(1,.72,.46),1.5);s.expo=1.5
    def sparkle(sh,im,z,M,ppm,t,w):
        r=np.random.default_rng(int(t*24));n=120;b=b_(w)
        if b<1.35:return im
        a_=r.random(n);p=np.stack([hx+r.normal(0,.05+.16*a_,n),hy+r.normal(0,.05+.14*a_,n),a_**1.5*1.25-.15],1);c=np.array([[1.,.62,.2],[1.,.25,.3],[.35,1.,.45],[1.,.9,.6]])[r.integers(0,4,n)]*(.4+4*r.random(n)[:,None]**4)*(1-a_)[:,None];return im+F.paint([(p,p+np.array([0,0,.012]),np.full(n,.0026),c)],M,im.shape[1],im.shape[0],z,1.,ppm)
    s.mid=sparkle;s.cam=lambda t:(lambda u:dict(loc=V((hx+.45-.25*u,hy-4.6+1.15*u,1.22-.12*u))+shake(t,.005),at=(hx-.42+.06*u,hy,.70),lens=33+7*u,focus=(hx-.45,hy-.3,.6),stop=2.8))((t-t0)/(t1-t0))
def van(x,y,yaw=0):
    im=P.picture('van',900,260,lambda g,i:(g.text((450,95),'CITY WATER WORKS',font=P.font('ArchivoBlack-Regular',72),fill=(20,60,120),anchor='mm'),g.text((450,185),'you are welcome',font=P.font('CrimsonText-SemiBold',62),fill=(60,90,130),anchor='mm')),(225,228,230));o=P.empty((x,y,-.13),yaw,'van');w=P.M('van',(.72,.74,.76),.3);P.box((0,0,1.28),(4.3,1.9,1.9),w,bev=.12,parent=o);P.box((2.55,0,.92),(1.1,1.82,1.15),w,bev=.16,parent=o);P.box((2.55,0,1.62),(.7,1.7,.55),P.M('carglass',(.01,.012,.015),.08),bev=.1,parent=o);P.box((0,0,2.32),(4.2,1.8,.2),bpy.data.materials['snow'],bev=.09,parent=o);k=P.M('tyre',(.012,.012,.013),.8)
    for a in(-1.4,1.9):
        for b in(-.86,.86):P.lathe([(.05,-.12),(.36,-.12),(.38,0),(.36,.12),(.05,.12)],k,(a,b,.38),20,o,(D_(90),0,0))
    P.panel((0,-.96,1.45),3.6,1.04,P.shown('van_m',im,0,.35),parent=o);l=P.lathe([(.001,0),(.10,0),(.10,.12),(.001,.14)],P.M('beacon',(.9,.35,.02),.3,emit=(1,.40,.04),es=9),(2.1,0,2.1),16,o);return o
def window(s):
    """the man on the third floor"""
    Z.street();shop_sign();t0=bar(23);t1=bar(25);b_=lambda t:beat(t)-B(23);x0,x1,z0,z1=-1.62,-.38,8.7,10.45
    Z.room(x0-1.3,x1+1.5,z0-.95,z1+.5,.32,3.6,(.24,.25,.22),16,(1,.66,.36),(-2.2,2.6,9.6));area((-.2,2.8,9.2),(-1,.4,9.4),40,(.45,.60,1.),.7);area((-2.6,-2.6,10.6),(-1,.8,9.9),34,(.60,.74,1.),1.2)
    a=A.Actor('man',(-1.0,.86,z0-.52),0,'m_idle_neutral_02',1.,own=True,smooth=True);k=lambda b:ease((b-6.0)/1.7)
    arms_only(a,lambda t:(lambda q:dict(chest=(0,0,4),head=(6*math.sin(t*.8)*(1-q),0,15),L=dict(at=('r',.50-.30*q,.33,1.42),el=(1,-.3,-.6),fist=.8),R=dict(at=('r',.50-.30*q,.33,1.42),el=(1,-.3,-.6),fist=.8)) if b_(t)>4.6 else dict(chest=(0,0,4),head=(8*math.sin(t*.8),0,15)))(k(b_(t))));a.faces=blinky(3,2.2,frown=.35,blink=.22,squint=.2,brow=0.)
    cu=P.M('hiscurtain',(.20,.055,.05),.9,sheen=.4);C=[Z.curtain(0,.46,z0-.1,z1+.12,.62,cu,6) for _ in range(2)]
    for sg,c in zip((-1,1),C):s.every.append((c,lambda w,sg=sg:((-1.0+sg*(.66-.34*k(b_(w))),.46,z0-.1),(0,0,0),(.42+.62*k(b_(w)),1-.35*k(b_(w)),1.))))
    s.hazeon=False;s.lamps=[(-5.7,-4.25,4.2)];s.expo=1.55;area((-4.5,-6.5,9.),(-1,0,9.4),60,(.5,.65,1.),2.5)
    s.cam=lambda t:(lambda u:dict(loc=V((-1.75+.62*u,-5.0+1.1*u,spline([(0,3.6),(.36,9.2),(1,9.75)],u)[0]))+shake(t,.005),at=(-1.0,0,spline([(0,5.3),(.36,9.62),(1,9.80)],u)[0]),lens=38+18*ease(u*1.6),focus=(-1,.7,9.8),stop=2.4))((t-t0)/(t1-t0))
# ============ 0:43 to 0:50, hush, and up =====================================================
def tube(s):
    """inside, looking up"""
    t0=bar(25);t1=bar(26.5);b_=lambda t:beat(t)-B(25);E.world((.010,.016,.040),(.03,.03,.04),clouds=.25);R=.165;L=.54;point((0,0,L*.62),.16,(.5,.62,1.),.05,'inner')
    g=E.G('card_');b=g.n('BsdfPrincipled');tc=g.n('TexCoord');sp=g.n('SeparateXYZ');g.set(sp.inputs[0],tc.outputs['Object']);an=g.math('ARCTAN2',sp.outputs[0],sp.outputs[1]);w_=g.math('SINE',g.math('ADD',g.math('MULTIPLY',sp.outputs[2],150.),g.math('MULTIPLY',an,1.)));n=g.n('TexNoise',i_Scale=30.,i_Detail=6.);g.set(n.inputs['Vector'],tc.outputs['Object']);c=g.mix(n.outputs[0],(.10,.058,.032,1),(.20,.125,.07,1));g.set(b.inputs['Base Color'],c);b.inputs['Roughness'].default_value=.85;k=g.n('Bump',i_Strength=.5,i_Distance=.004);g.set(k.inputs['Height'],g.math('ADD',w_,g.math('MULTIPLY',n.outputs[0],1.5)));g.set(b.inputs['Normal'],k.outputs[0]);mt=g.surf(b.outputs[0])
    P.lathe([(R,0),(R,L*.5),(R,L),(R+.012,L+.002),(R+.014,L-.05)],mt,n=64,cap=False);P.lathe([(R+.013,L-.012),(R+.024,L-.004),(R+.024,L+.004),(R+.013,L+.008)],bpy.data.materials.get('snow') or E.snow_mat(),n=48,cap=False)
    a=A.Actor('pyro',(.05,.66,L-1.03),0,'f_idle_neutral_02',2.,own=True,smooth=True);lean=lambda b:ease((b-.5)/1.2)*(1-ease((b-4.15)/.9));pat=lambda b:max(0,1-abs(b-2.55)/.22)+max(0,1-abs(b-3.25)/.22)
    D.Act(a,lambda t:(lambda q,p:dict(hips=(0,-.02-.05*(1-q),.02,0,0,6+30*q),chest=(3,2,8+22*q),head=(4*math.sin(t),9*q,6+18*q),R=dict(at=('r',.20,.42+.02*p,1.50-.07*p),el=(1,-.1,.2),fist=.15),L=dict(at=('r',.16,.30,1.20),el=(1,-.3,-.4),fist=.5)))(lean(b_(t)),pat(b_(t))));a.faces=lambda t:dict(smile=.55*ease((b_(t)-1.6)/1.),blink=.10+.9*max(0,1-abs(b_(t)-2.1)/.16),squint=.25,brow=.25)
    hl=area((-.5,-.25,L+.62),(.05,.35,L+.35),16,(1,.70,.42),.25);area((.8,.5,L+.9),(0,.3,L+.4),7,(.5,.65,1.),.4);fuse=point((0,-R*.55,-.01),0,(1,.52,.16),.02,'fuse')
    def light(w,t):b=b_(t);fuse.data.energy=(0 if b<4.5 else (.10+.05*math.sin(t*90)*math.sin(t*37)+3.5*max(0,(b-5.3)/.7)**3))
    s.every.append(light);s.snow=None;s.hazeon=False;s.lamps=[];s.expo=lambda t:2.2+1.2*max(0,(b_(t)-5.4)/.6)**2;s.vig=.45
    def flakes(sh,im,z,M,ppm,t,w):
        r=np.random.default_rng(3);n=70;p=np.stack([r.uniform(-.5,.5,n),r.uniform(-.5,.5,n),r.random(n)*3.2],1);v=.16+.10*r.random(n);p[:,2]=(p[:,2]-w*v)%3.2+.10;rr=np.hypot(p[:,0],p[:,1]);ok=(p[:,2]>L)|(rr<R*.8);ins=(r.random(n)<.30);p[ins,:2]*=.26;ok|=ins;p=p[ok];q=p.copy();q[:,2]+=.004;W_=.0011+.0012*r.random(n)[ok];d=np.abs(p[:,2]-.02);coc=.0016*np.abs(d-(L+.5))/d;c2,dz=F.project(M,p,im.shape[1],im.shape[0]);rad=np.sqrt((W_*ppm/dz)**2+(coc*ppm/(L+.5))**2);a_=np.ascontiguousarray(np.c_[c2,np.minimum(rad*1.3,30),np.tile(np.array([[.55,.60,.72]]),(len(p),1))*np.minimum(1,(W_*ppm/dz/rad)[:,None]**1.2)*1.5,dz].astype(np.float32));F._l.discs(im,z.ctypes.data,im.shape[1],im.shape[0],a_,len(a_))
        b=b_(t)
        if b>4.5:
            e=min(1,(b-4.5)/.3);r=np.random.default_rng(int(t*24));m=int(60+240*max(0,b-5.)**2);p=np.stack([r.normal(0,.02,m),-R*.5+r.normal(0,.02,m),.04+r.random(m)**2*.35*(1+max(0,b-5.2)*2)],1);im=im+F.paint([(p,p+np.array([[0,0,.01]]),np.full(m,.0007),np.array([[1.,.52,.16]])*(1+3*r.random(m)[:,None]**2)*e)],M,im.shape[1],im.shape[0],z,1.,ppm)
        if b>5.55:im=im+np.array([1.,.55,.18],np.float32)*4*max(0,(b-5.55)/.45)**3
        return im
    s.mid=flakes;s.cam=lambda t:dict(loc=(0,0,.02),rot=Q((0,0,1),math.radians(4*math.sin(t*.8)))@Q((1,0,0),math.pi),lens=21,focus=L+.42,stop=1.6)
FLOORS=[('choir',3.),('nurse',3.),('teeth',3.),('baby',3.),('work',3.),('cat',3.)]
def climb(s):
    """up, past everybody's windows, without a cut"""
    t0=bar(26.5);t1=bar(29);b_=lambda t:beat(t)-B(26.5)
    # the park and everybody in it, further away than usual
    Z.park(moon=1400);Z.kiosk((8,-9,0),2.6);S.people();E.flush_tubes();sh_=50.
    for o in bpy.data.objects:
        if not o.parent:o.location.y+=sh_
    for a in A.ALL:a.where=(a.where[0],a.where[1]+sh_,a.where[2])
    for c in [o for o in bpy.data.objects if o.name.startswith('seat')]:pass
    s.lamps=[(x,2.6+sh_,3.7) for x in(-15,-5.4,5.8,15.5)];sn=bpy.data.materials['snow'];br=Z.brick();f0=4.2;fh=3.05;y=0.;NF=5
    def Hf(b):
        """thrown up, a little slower at every window, slower and slower, and then it hangs there"""
        if b<1:return spline([(-.2,-6.),(1.,f0+1.0),(1.4,f0+1.0+fh*.25)],b)[0]
        if b<=NF:u=b-1;return f0+1.0+fh*(u-.52*math.sin(u*r360)/r360)
        return spline([(NF-.02,f0+1.0+fh*(NF-1.02)),(NF,f0+1.0+fh*(NF-1)),(6.05,zt+3.1),(7.1,zt+20),(8.4,zt+35),(9.3,zt+38.4),(10,zt+39.)],b)[0]
    zt=f0+NF*fh+1.2;cy=lambda b:spline([(0,-3.75),(5.3,-3.75),(6.2,-4.6),(7.2,-9.5),(8.6,-13),(10,-13.2)],b)[0]
    x0,x1=-1.55,1.55;holes=[(x0,x1,f0+i*fh,f0+i*fh+2.05) for i in range(NF)];side=[(a,a+1.1,f0+i*fh+.2,f0+i*fh+1.9) for i in range(-1,NF) for a in(-6.4,-4.2,3.1,5.3)]
    Z.wall(-8,8,-6,zt,holes+side,br,y);r=random.Random(8)
    for k,h in enumerate(side):
        Z.sash(*h,y,bars=(1,1),pane=False);on=r.random()<.5;E.mesh_obj('w',[(h[0],.4,h[2]),(h[1],.4,h[2]),(h[1],.4,h[3]),(h[0],.4,h[3])],[(0,1,2,3)],P.M('lit%d'%(k%4),(.02,.02,.02),.9,emit=((1,.62,.30),(1,.70,.42),(1,.55,.22),(.5,.66,1.))[k%4],es=(1.6,1.2,.9,.5)[k%4]) if on else P.M('dark',(.006,.007,.01),.3))
    P.box((0,2.,zt+.05),(16.4,5,.3),P.M('stone2',(.30,.28,.25),.8),bev=.03);P.box((0,2.,zt+.3),(16.5,5.1,.3),sn,bev=.12)
    for i,h in enumerate(holes):
        Z.sash(*h,y,bars=(0,0),pane=False);z=h[2]-.02;c=((1,.72,.45),(.8,.92,1.),(1,.80,.55),(1,.62,.36),(1,.60,.30))[i];Z.room(x0-.8,x1+.8,z-.55,h[3]+.35,y+.3,2.6,((.40,.12,.09),(.36,.44,.46),(.20,.34,.36),(.42,.36,.40),(.32,.20,.12))[i],(62,58,62,40,46)[i],c,(0,.95,h[3]+.18))
    z=lambda i:holes[i][2]-.57
    pr=P.M('sheetm',(.8,.79,.74),.8)
    for k,(w_,x) in enumerate((('Female_Adult_05',-1.05),('Male_Adult_14',-.36),('Female_Adult_13',.36),('Male_Adult_03',1.05))):
        a=A.Actor(w_,(x,1.0+.12*(k%2),z(0)),D_(-4*x),idle(w_,k),own=True);P.hold(a,'L','music',P.cuboid((0,2,.6),(24,17,.3)),pr);arms_only(a,lambda t,k=k:dict(head=(0,0,-3+5*math.sin(beat(t)*math.pi+k)),chest=(0,0,-2),L=dict(at=('r',.05,.34,1.16),el=(1,-.2,-.6),fist=.4,roll=70),R=dict(at=('r',.10,.34,1.12),el=(1,-.2,-.6),fist=.4,roll=60)));a.faces=lambda t,k=k:dict(open=.55*abs(math.sin(beat(t)*math.pi/2+k*.3)),blink=.45,brow=.0,frown=.3)
    a=A.Actor('nurse',(-.25,.80,z(1)),D_(18),'f_idle_neutral_04',2.,own=True);P.hold(a,'R','sandwich',P.join(P.cuboid((0,4,3),(10,10,1.4)),P.cuboid((0,4,5.6),(10,10,1.4))),P.M('bread',(.55,.36,.18),.8));P.hold(a,'R','lettuce',P.cuboid((0,4,4.3),(11,11,1.0)),P.M('salad',(.10,.35,.05),.5));arms_only(a,lambda t:dict(head=(10,0,2),R=dict(at=('r',.06,.24,1.40),el=(1,-.1,-.5),fist=.6,roll=20),L=dict(at=('t',-.20,.28,-.30),el=(.95,.05,-.75),fist=.6)));a.faces=lambda t:dict(open=.25+.25*math.sin(t*9),blink=.15)
    a=A.Actor('Sports_Male_04',(.10,.85,z(2)),D_(-12),'m_idle_neutral_03',2.,own=True);D.Act(a,lambda t:(lambda q,h_:dict(hips=(.11*h_,0,.03,-10*h_,-13*h_,2),chest=(8*h_,12*h_,0),head=(0,5*h_,-2),R=dict(at=('h',.05+.025*q,.13,.015),el=(1.,.0,-.2),fist=.9),L=HIP(),fL=(W_,.02,0,14,30*max(0,-h_)),fR=(-W_,.02,0,-14,30*max(0,h_))))(math.sin(t*26),D.hit(beat(t),[1,-1],.22,.16)));a.faces=lambda t:dict(open=.3,blink=.3,smile=.3);P.hold(a,'R','brush',P.cyl(.45,.45,-3,13,8),P.M('brush',(.05,.35,.75),.3),(3.5,3,2.5),Q((0,1,0),D_(90)));P.box((1.05,2.0,z(2)+1.45),(.8,.05,1.0),P.M('mirror',(.8,.85,.9),.03,1.))
    a=A.Actor('Female_Adult_09',(0,.85,z(3)),D_(6),'f_idle_neutral_05',2.,own=True);arms_only(a,lambda t:dict(hips=(.03*math.sin(t*2),0,0,0,0,0),head=(-6,6,6),L=dict(at=('r',.02,.28,1.15),el=(1,-.1,-.6),fist=.3,roll=60),R=dict(at=('h',.005,.155,-.005),el=(1.,.0,-.45),fist=1.,point=True)));a.faces=lambda t:dict(o=.8,brow=.4,blink=.12);P.hold(a,'L','bundle',P.join(P.ellipsoid((-6,-4,6),(17,8,8),18)),X.cloth('blanket',(.62,.66,.75),'wool'));P.hold(a,'L','babyhead',P.ellipsoid((10,-4,8),(5.6,5.4,5.6),16),P.M('babyskin',(.62,.36,.26),.5,sss=.2))
    # a cat, whose head follows us all the way
    ct=P.empty((.10,.24,holes[4][2]+.05),0,'cat');ct.scale=(1.75,)*3;fu=X.cloth('cat',(.33,.15,.05),'fur');ed=E.link(bpy.data.objects.new('catm',None));P.mesh('catbody',*P.join(P.ellipsoid((0,.06,.16),(.105,.13,.17),20),P.ellipsoid((-.06,-.05,.06),(.035,.05,.08),12),P.ellipsoid((.06,-.05,.06),(.035,.05,.08),12)),fu,ct);hd=P.empty((0,.0,.37),0,'cathead',ct);P.mesh('head_',*P.ellipsoid((0,0,0),(.088,.080,.076),20),fu,hd)
    for sg in(-1,1):P.mesh('ear',[(sg*.030,0,.055),(sg*.085,0,.040),(sg*.068,0,.125),(sg*.056,.025,.055)],[(0,1,2),(0,2,3),(1,3,2)],fu,hd,smooth=False);P.mesh('eye',*P.ellipsoid((sg*.034,-.070,.010),(.016,.010,.017),12),P.M('cateye',(.55,.60,.05),.05,emit=(.6,.75,.08),es=.7),hd);P.mesh('pupil',*P.ellipsoid((sg*.034,-.0795,.010),(.005,.003,.014),8),P.M('pupil',(.0,.0,.0),.05),hd)
    P.mesh('nose',*P.ellipsoid((0,-.082,-.018),(.010,.008,.007),8),P.M('catnose',(.45,.14,.12),.4),hd);P.mesh('tail',*tail(),fu,ct);s.every.append((hd,lambda w:((0,0,.37),(D_(max(-70,min(62,-math.degrees(math.atan2(Hf(b_(w))-(holes[4][2]+.70),3.9))))),0,0))))
    # builders on a beam
    bz=zt+2.25;st=P.M('steelb',(.20,.05,.02),.55,.4,bump=(18,.4,.01));
    for a_,b2 in(((0,-.10,bz),(9.5,.30,.05)),((0,-.10,bz+.42),(9.5,.30,.05)),((0,-.10,bz+.21),(9.5,.05,.40))):P.box(a_,b2,st)
    for x in(-4.4,4.4):P.box((x,.12,bz-.6),(.30,.30,6),st)
    for k,(w_,x) in enumerate((('Construction_Male_04',-1.25),('Construction_Male_06',-.35),('Construction_Male_02',.60),('Construction_Male_03',1.55))):
        a=A.Actor(w_,(x,.02,bz+.0),D_((14,-8,10,-16)[k]),'m_sit_chair_idle_neutral_0%d'%(1+k%2),k*3.);sw=lambda t,k=k:dict(head=(0,0,4),fL=(.10,.42+.05*math.sin(t*2.4+k),-.12,6,-30),fR=(-.10,.42+.05*math.sin(t*2.4+k+1.4),-.12,-6,-30));arms_only(a,lambda t,k=k:dict(head=(12*math.sin(t+k),0,16-20*(b_(t)>4.8))))
        if k in(1,2):P.mug(a,'R',(.5,.5,.52),'cup')
    area((-2.5,-4.0,bz+2.2),(0,0,bz+1.),70,(1,.70,.42),1.)
    # the goose
    gz=lambda b:Hf(b)
    g=P.Animal('goose',scale=1.2,pose=lambda t:{'Neck1':(38,0,0),'Neck2':(14,0,0),'Head':(-46,0,-52*ease((b_(t)-6.75)/.35)*(1-ease((b_(t)-7.6)/.4))),'L Thigh':(60,0,0),'R Thigh':(60,0,0)},path=lambda t:(lambda b:((1.55-1.45*max(0,(b-6.2)/1.5),cy(b)+2.35,gz(b)-.50-.62*ease((b-6.2)/2.4)-.35*max(0,b-8)+.05*math.sin(t*15)-9*(b<5.9)),D_(-66)))(b_(t)));P.on_bone(g,P.loose_hat(scale=.46,tilt=.8,rot=(0,0,D_(160))),'Head',(0,.01,.045));wm=X.cloth('wing',(.80,.79,.76),'wool');W2=[]
    for sg in(-1,1):Vs,Fc=wing(sg);o_=P.mesh('wing',Vs,Fc,wm,g.root);W2.append((o_,sg))
    for o_,sg in W2:s.every.append((o_,lambda w,sg=sg:((sg*.08,-.05,.42),(0,sg*D_(-8+42*math.sin(w*15.)),0))))
    us=point((0,0,0),0,(1,.60,.24),.12,'us')
    def follow(w,t):b=b_(t);h=Hf(b);k=(1 if b>-.1 else 0)*(1-.55*ease((b-8.4)/1.6))*(1+.16*math.sin(t*71)*math.sin(t*43));us.location=(.75,cy(b)+.75,h-1.05);us.data.energy=(150-70*ease((b-6)/.6))*k
    s.every.append(follow);s.hazeon=True
    def sparks(sh,im,z,M,ppm,t,w):
        b=b_(t);r=np.random.default_rng(int(t*24)*7+1);k=(1-.86*ease((b-7.)/2.));n=int(420*k)+14;age=r.random(n)**1.3*.55;h=np.array([Hf(b-a/BEAT) for a in age]);p=np.stack([.55+r.normal(0,1,n)*(.05+.75*age),cy(b)+1.5+r.normal(0,1,n)*(.05+.75*age),h-.75-2.6*age-3.*age**2],1);q=p-np.array([[0,0,1.]])*(.05+.35*age[:,None]);c=np.array([[1.,.52,.16]])*((1-age/.55)[:,None]**1.4)*(.8+2.4*r.random(n)[:,None]**3);return im+F.paint([(p,q,np.full(n,.0045),c)],M,im.shape[1],im.shape[0],z,1.,ppm,0)
    s.mid=sparks;s.snow=dict(n=5200,box=22.,ground=-50);s.expo=1.5;s.haze=(.018,.018,.024)
    def cam(t):
        b=b_(t);h=Hf(b);k=ease((b-6.2)/2.4);return dict(loc=V((-.35+.35*math.sin(b*.6),cy(b),h))+shake(t,.012*(1-.8*k),3),at=(0,spline([(0,0),(5.2,0),(6.6,11),(8.2,42),(10,50)],b)[0],h+spline([(0,1.1),(1.0,.30),(2.2,.05),(5.0,.0),(6.1,-.5),(7.4,-7.5),(8.8,-26),(10,-31)],b)[0]),lens=29-4.*k,focus=3.9+60*k,stop=2.8,roll=2.5*math.sin(b*.7)*(1-k))
    s.cam=cam
def tail():
    Vs,Fc=[],[];n=14
    for i in range(n+1):
        u=i/n;c=(.10+.13*math.sin(u*2.4),.10,.05-.20*u+.10*math.sin(u*4.5));r=.024*(1-.5*u)
        for j in range(8):a=j/8*r360;Vs.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]))
    for i in range(n):
        for j in range(8):Fc.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
    return Vs,Fc
def wing(sg):
    """a goose wing, spread: feather over feather"""
    Vs,Fc=[],[]
    def feather(b,d,L,w,z):
        k=len(Vs);n=8;d=V(d).normalized();c=V((-d.y,d.x,0))
        for i in range(n+1):u=i/n;ww=w*(math.sin(math.pi*min(1,u*1.05+.12))**.5)*(1-.25*u);p=V(b)+d*L*u+V((0,0,z+.018*math.sin(u*math.pi)-.03*u*u));Vs.extend([tuple(p-c*ww),tuple(p+c*ww+V((0,0,.006)))])
        for i in range(n):Fc.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    for i in range(13):
        u=i/12;a=math.radians(78-74*u);feather((sg*(.05+.33*u),-.02-.03*math.sin(u*3),0),(sg*math.cos(a),math.sin(a),0),.24+.20*u,.040,.004*i)
    for i in range(9):u=i/8;a=math.radians(84-52*u);feather((sg*(.04+.31*u),-.05-.02*math.sin(u*3),.012),(sg*math.cos(a),math.sin(a),0),.15+.05*u,.040,.004*i+.012)
    k=len(Vs);n=10
    for i in range(n+1):
        u=i/n
        for j in range(8):q=j/8*r360;Vs.append((sg*(.0+.40*u),-.055-.03*math.sin(u*3)+.030*(1-.6*u)*math.cos(q),.014+.020*(1-.5*u)*math.sin(q)))
    for i in range(n):
        for j in range(8):Fc.append((k+i*8+j,k+i*8+(j+1)%8,k+(i+1)*8+(j+1)%8,k+(i+1)*8+j))
    return Vs,Fc
# ============ 0:50 to 1:05, the first burst =====================================================
GOLD=lambda t,**k:F.Shell(t,'kamuro',(6,225,132),'gold',**{**dict(big=1.0,seed=5,rise=0),**k})
def burst(s):
    """we open"""
    S.park();tg=target((0,225,118));t0=bar(29);S.people(tg,skip=('cop',));Z.area((0,-3,15),(0,-3,0),260,(.46,.62,1.),16,name='moon')
    s.sky=Sky([GOLD(t0)],power=5.6e6,cardgain=16,gain=3.6);s.expo=lambda t:1.30+.5*math.exp(-(t-t0)*9);s.warm=.03
    def cam(t):u=(t-t0)/(bar(31)-t0);return dict(loc=V((.55-.35*u,-10.4+1.5*ease(u),1.40+.28*u))+shake(t,.006),at=(1.0,225,54+6*u),lens=25,focus=9.2,stop=2.4)
    s.cam=cam
def face(s):
    """she has forgotten that she is cold"""
    Z.park(back=True,extra=False,moon=260);t0=bar(31);t1=bar(32);tg=target((2.2,46,24))
    g=A.Actor('girl',(3.35,2.78,0),D_(184),'f_idle_neutral_02',3.,own=True,smooth=True);hires(g);g.look(tg,.3,.55);g.faces=lambda t:(lambda u:dict(wide=.35+.35*u,open=.12+.30*ease(u*1.6),smile=.10+.55*ease((u-.35)/.6),brow=.35+.25*u,blink=0,squint=0))((t-t0)/(t1-t0))
    crowd([('Female_Adult_14',1.5,.6,176,'w'),('Male_Adult_12',2.0,.2,186,'w'),('Male_Adult_08',5.3,.9,180,'w'),('Female_Adult_04',5.9,.6,172,'w')],tg)
    s.sky=Sky([GOLD(bar(29))],power=7.5e6,cardgain=26,gain=3.);k=area((1.0,5.2,3.0),(3.35,2.7,1.35),58,(1,.58,.22),.8);k2=area((5.4,2.2,2.2),(3.35,2.8,1.35),16,(.40,.55,1.),.6);ey=E.mesh_obj('eyelight',[(-1.2,0,-1.2),(1.2,0,-1.2),(1.2,0,1.2),(-1.2,0,1.2)],[(0,1,2,3)],P.shown('eyefire',starburst(),18.));ey.location=(2.6,6.0,3.6);ey.rotation_euler=(D_(28),0,D_(8));ey.visible_camera=False;ey.visible_diffuse=False;ey.visible_shadow=False
    s.every.append(lambda w,t:setattr(k.data,'energy',58+9*math.sin(t*31)*math.sin(t*13)));s.light=(.30,.18,.08);s.expo=1.35;s.warm=.03;s.snow=dict(n=5200,box=9.);hz=1.40
    s.cam=lambda t:(lambda u:dict(loc=V((3.05+.05*u,4.02-.16*u,1.36))+shake(t,.0025),at=(3.36,2.80,1.355),lens=72,focus=(3.34,2.90,1.37),stop=3.2))((t-t0)/(t1-t0))
def hires(a):
    """the big pictures for the ones we look at closely"""
    X.wet_eyes(a)
    for m in a.me.data.materials:
        if not m or not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('1024_') and os.path.exists(A.HERE+'tex/'+n.image.name.replace('1024_','2048_')):n.image=A.picture(n.image.name.replace('1024_','2048_'))
def starburst():
    def d(g,im):
        r=random.Random(4)
        for i in range(150):
            a=r.random()*r360;q=60+150*r.random()**.5;x,y=256+q*math.cos(a),256+q*math.sin(a);g.line((256+q*.35*math.cos(a),256+q*.35*math.sin(a),x,y),fill=(200,110,35),width=2);g.ellipse((x-4,y-4,x+4,y+4),fill=(255,205,120))
    return P.picture('starburst',512,512,d,(0,0,0))
def down(s):
    """one by one the blue faces turn warm"""
    Z.park(extra=False,back=True,moon=240);t0=bar(32);t1=bar(33);b_=lambda t:beat(t)-B(32);tg=target((0,60,34))
    L=[('Male_Adult_12',-1.55,.75,176,'w'),('Female_Adult_17',-.82,.42,190,'w'),('boy',-.22,.95,182,'h'),('Male_Adult_17',.45,.35,172,'h'),('Female_Adult_08',1.12,.72,186,'w'),('Male_Adult_08',-2.3,.35,184,'w'),('Female_Adult_12',1.9,.3,176,'w')];o=crowd(L,k0=24);dl={'boy':.1,'Female_Adult_17':.7,'Male_Adult_17':1.5,'Male_Adult_12':1.1,'Female_Adult_08':2.0,'Male_Adult_08':2.4,'Female_Adult_12':1.8}
    for k,(n,a) in enumerate(o.items()):
        P.phone(a,'R',(0,1.5,2.6));h=a.leg/.895;q=lambda b,n=n:ease((b-dl[n])/1.15);l=point((a.where[0]-.02,a.where[1]+.34,1.27*h),5.,(.30,.52,1.),.05);x,y=a.where[:2]
        def act(t,k=k,n=n,h=h,q=q):
            e=q(b_(t));return dict(hips=(0,0,0,0,0,-2*e),chest=(0,0,7-9*e),head=(3*math.sin(t*.4+k)*(1-e),2*math.sin(t*.4+k),27-44*e),R=dict(at=('r',.03+.20*e,.36-.22*e,(1.16-.36*e)*h),el=(.8,-.3,-.7),fist=.42,roll=95-70*e))
        arms_only(a,act);a.faces=lambda t,k=k,q=q:dict(blink=.34*(1-q(b_(t)))+.02,open=.42*ease((b_(t)-dl[list(o)[k]]-.5)/.7),wide=.5*q(b_(t)),brow=.6*q(b_(t)),smile=.5*ease((b_(t)-dl[list(o)[k]]-1.1)/.9),frown=.25*(1-q(b_(t))),squint=.2*(1-q(b_(t))));snowcap(a,k)
        def lit(w,t,l=l,q=q,x=x,y=y,h=h):e=q(b_(t));l.data.energy=5.2*(1-e)*(1 if e<.6 else .3);l.location=(x-.02-.15*e,y+.34-.2*e,(1.27-.5*e)*h)
        s.every.append(lit)
    s.sky=Sky([GOLD(t0-.05,seed=9,big=.95)],power=7e6,card=False);k=area((-1.5,6.2,4.2),(-.2,.6,1.3),0,(1,.60,.24),1.6);s.every.append(lambda w,t:setattr(k.data,'energy',150*ease((b_(t)+.15)/.5)*(1+.12*math.sin(t*31)*math.sin(t*13))));s.light=(.18,.12,.08);s.expo=1.4;s.warm=.02
    s.cam=lambda t:(lambda u:dict(loc=V((.55-.75*u,3.55-.15*u,1.38))+shake(t,.004),at=(-.05-.25*u,.6,1.33),lens=44,focus=2.9,stop=2.8))((t-t0)/(t1-t0))
def granny(s):
    """on the clap, one fist goes up"""
    Z.park(extra=False,moon=420);t0=bar(33);t1=bar(35);b_=lambda t:beat(t)-B(33);T1=bar(34)
    # the same lady twice: before and after
    a=A.Actor('granny',(0,-1.9,0),D_(5),'f_idle_neutral_02',2.,own=True,smooth=True,name='before');S.dress(a,'granny','g',2);c=A.Actor('granny',(0,-1.9,0),D_(5),'f_idle_neutral_02',2.,own=True,smooth=True,name='after');P.tracksuit(c);hires(c)
    def shy(t):
        b=b_(t);u=keys(b,[(0,0),(.55,0),(1.0,1),(1.9,1),(2.35,.25),(3.0,1),(3.7,1),(4,1)]);d_=max(0,1-abs(b-1)/.5)*.05+max(0,1-abs(b-3)/.5)*.06;return dict(hips=(.03*u,0,.01+d_,-4*u,-3*u,2),chest=(-6*u,4*u,-5*u),head=(-4*u,-4*u,4-12*u),R=arm('w',.05+.10*(1-u),.10+.16*(1-u),-.55+1.52*u,(.8,.2,-.4),.3+.7*u),L=dict(at=('p',.21,.0,.05-.05*(1-u)),el=(1.,-.4,-.2),fist=.4,wrist=-20*u),fL=(W_,.02,0,14,0),fR=(-W_,.02,0,-14,10*u))
    D.Act(a,shy);a.faces=lambda t:dict(blink=.12,smile=.15+.4*ease((b_(t)-2.5)/1.),squint=.35,brow=.2,angry=.25);D.Dancer(c,[(-99,'fists'),(B(34)+2,'fistR')],gain=1.18,seed=2);c.faces=blinky(1,smile=.95,open=.45,blink=.05,squint=.25,cheek=.4)
    A_=[o for o in bpy.data.objects if o.name.startswith('before') and o.type=='MESH'];C_=[o for o in bpy.data.objects if o.name.startswith('after') and o.type=='MESH']
    # her coat leaves
    k0=len(A.ALL);co=empty_coat((.10,.012,.02),'granny');co.data.materials.clear();co.data.materials.append(X.cloth('burgundy',(.10,.012,.02),'wool'))
    s.every.append((co,lambda w:(lambda q:((-.55*q*1.5,-1.9-2.55*q,.05+1.9*q-1.5*q*q),(D_(70*q),D_(-95*q),D_(40*q)),1+.15*q) if q>0 else ((0,-1.9,-9),(0,0,0),1.))((b_(w)-3.80)/1.25)))
    def swap(w,t):
        late=b_(t)>=3.80
        for o in A_:o.hide_render=late
        for o in C_:o.hide_render=not late
    s.every.append(swap);tg=target((0,-1.9,1.5));L=[('dad',-1.75,-.9,20,'d'),('mom',1.65,-.95,-24,'w'),('cop',-2.95,.1,30,''),('driver',2.7,.2,-30,'h'),('boy',-1.05,-.15,8,'h'),('he',-3.9,1.2,40,'w'),('she',.95,.55,-14,'w'),('Male_Adult_17',3.75,1.1,-38,'h'),('Female_Adult_04',-2.1,1.5,18,'w'),('Male_Adult_12',2.0,1.7,-14,'w')];o=crowd(L,k0=5)
    for k,(n,p) in enumerate(o.items()):
        d_=(k*.37)%1.*.7+1.0;turn=lambda t,d_=d_:ease((b_(t)-d_)/.55);yw=-math.degrees(math.atan2(0-p.where[0],-1.9-p.where[1]))*0;arms_only(p,lambda t,p=p,turn=turn:(lambda e,ang:dict(head=(ang*.62*e,0,-2+3*e),chest=(ang*.30*e,0,0)))(turn(t),max(-85,min(85,math.degrees(math.atan2(0-p.where[0],1.9+p.where[1]))-math.degrees(p.yaw)))));p.faces=lambda t,k=k,turn=turn:dict(blink=.1,open=.45*turn(t)*((k%3)/2),brow=.7*turn(t),wide=.4*turn(t),smile=.5*ease((b_(t)-4.2)/1.),squint=0)
        if k in(0,1,4):D.Dancer(p,[(-99,None),(B(34)+2+k*.5,'fistR')],late=.05,gain=.8,seed=k) if 0 else None
    s.sky=Sky([GOLD(bar(32)-.05,seed=9,big=.95),F.Shell(T1-.02,'chrys',(-52,240,112),'lemon','gold',seed=3,big=1.,rise=0),F.Shell(T1+2*BEAT,'willow',(60,260,120),'gold',seed=6,rise=0)],power=6.5e6);area((-2.6,-6.6,2.7),(0,-1.8,1.2),190,(1,.68,.42),1.4);area((3.4,-5.4,2.6),(0,-1.8,1.2),50,(.55,.70,1.),2);s.expo=1.5
    def cam(t):
        b=b_(t);q=ease((b-3.75)/.5);return dict(loc=V((.55-.45*q,-6.0+.75*ease(b/3.6)*(1-q)-.55*q+.0,1.18-.42*q+.0*b))+shake(t,.005+.004*q)+V((0,.10*(kick(b)-b)*q*1.,0)),at=(.06,-1.9,1.22+.02*b-.06*q),lens=46-15*q,focus=(0,-1.95,1.4),stop=2.0,roll=-4*q*math.sin((b-4)*math.pi/2))
    s.cam=cam
def one(s,who,how,P_fn,faces,cam,extra=None,fill=190,play=None):
    """a quick look at somebody who is losing the fight"""
    Z.park(extra=False,moon=420);a=A.Actor(who,(0,-1.6,0),D_(4),play or idle(who,1),2.,own=True,smooth=True);S.dress(a,who,how,3) if how is not None else None;D.Act(a,P_fn);a.faces=faces;s.sky=Sky([F.Shell(bar(34)+2*BEAT,'willow',(70,270,122),'gold',seed=6,rise=0),F.Shell(bar(35)-.1,'kamuro',(-60,250,125),'gold',seed=12,big=.9,rise=0),F.Shell(bar(36)-.05,'chrys',(52,240,110),'red','gold',seed=14,rise=0)],power=6.e6);area((-2.4,-5.8,2.5),(0,-1.6,1.1),fill,(1,.68,.42),1.3);area((3.2,-4.8,2.6),(0,-1.6,1.2),45,(.55,.70,1.),2);s.expo=1.5;s.cam=cam;return a
def spread1(s):
    """the cop's shoulder goes"""
    t0=bar(35);b_=lambda t:beat(t)-B(35);sh=lambda b:max(0,math.sin(b*math.pi*2-1.2))**1.5
    a=one(s,'cop',None,lambda t:(lambda b:dict(hips=(.012*ease(b/2),0,.004+.02*down_(b)*ease(b/2),0,2*sh(b)*ease(b),0),chest=(4*sh(b),9*sh(b)*ease(b/.7),-3),head=(2,-5*sh(b),-1+3*down_(b)*ease(b/2)),L=dict(at=('t',-.27,.29,-.20),el=(.95,.05,-.75),fist=.8,roll=20),R=dict(at=('t',-.27,.32,-.27),el=(.95,.05,-.75),fist=.8,roll=20)))(b_(t)),lambda t:dict(blink=.12,angry=.4*(1-ease(b_(t)/1.6)),frown=.5*(1-ease(b_(t)/1.4)),brow=.6*ease((b_(t)-.6)/.8),smile=.25*ease((b_(t)-1.2)/.8),squint=.2),lambda t:dict(loc=V((.45,-4.45+.10*kick(b_(t)),1.42))+shake(t,.004),at=(0,-1.6,1.40),lens=50,focus=2.85,stop=1.8))
    crowd([('Female_Adult_04',-1.3,.6,40,'w'),('Male_Adult_12',1.5,.9,-30,'w')])
def spread2(s):
    """the delivery driver fights it, and loses"""
    t0=bar(35.375);b_=lambda t:beat(t)-B(35.375)
    a=one(s,'driver',None,lambda t:(lambda b,h_:dict(hips=(.10*h_,0,.02+.03*down_(b),-8*h_,-13*h_,3),chest=(7*h_,11*h_,4),head=(3*h_,6*h_,4),L=dict(at=('r',.23,.40,.93+.02*h_),el=(1,-.3,-.5),fist=.35,roll=60),R=dict(at=('r',.23,.40,.93-.02*h_),el=(1,-.3,-.5),fist=.35,roll=60),fL=(W_,.02,0,14,30*max(0,-h_)),fR=(-W_,.02,0,-14,30*max(0,h_))))(b_(t),D.hit(b_(t),[1,-1],.2,.16)*ease((b_(t)+.4)/.6)),lambda t:dict(blink=.15,squint=.3,brow=.5,open=.12,smile=.7*ease((b_(t)-.8)/.8),frown=.5*(1-ease((b_(t)-.6)/.6))),lambda t:dict(loc=V((-.35,-5.2+.12*kick(b_(t)),1.0))+shake(t,.004),at=(0,-1.6,1.02),lens=44,focus=3.5,stop=2.0))
    bx=[]
    for i,(z,sz,c) in enumerate(((1.02,(.46,.36,.26),(.33,.19,.09)),(1.25,(.36,.30,.20),(.30,.02,.02)))):
        o=P.present((0,0,0),sz,c,(.75,.5,.12) if i else (.5,.36,.2));s.every.append((o,lambda w,i=i,z=z:(lambda h_:((.10*h_*(1+.18*i),-2.0,z),(0,D_(-3-4*i)*h_,D_(6*i+4*h_))))(D.hit(b_(w)-.05*i,[1,-1],.2,.16)*ease((b_(w)+.4)/.6))))
def spread3(s):
    """Santa's belly has its own opinion"""
    t0=bar(35.75);b_=lambda t:beat(t)-B(35.75);Z.park(back=True,extra=False,moon=420);a=A.Actor('santa',(0,-1.15,0),D_(176),'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);S.camp_chair((0,-1.15,0),D_(176),S.CL['red'],1.12);d=down_
    D.Act(a,lambda t:(lambda b:dict(hips=(.02*math.sin(b*math.pi),.10+.025*d(b),-.05*(1-d(b)),0,5*math.sin(b*math.pi),-6),chest=(0,-7*math.sin(b*math.pi),-4+6*d(b)),head=(0,8*math.sin(b*math.pi),-4+8*d(b)),L=dict(at=('r',.40,.30,1.02+.10*(1-d(b))),el=(1,-.2,-.6),fist=1.),R=dict(at=('r',.40,.30,1.02+.10*d(b)),el=(1,-.2,-.6),fist=1.)))(b_(t)));a.faces=lambda t:dict(blink=.35,smile=.9,open=.25,squint=.4,brow=.4)
    ck=P.M('cookie',(.42,.21,.07),.8,bump=(60,.8,.006));pl=P.lathe([(.001,0),(.07,.0),(.115,.016),(.118,.020),(.07,.006),(.001,.006)],P.M('plate',(.75,.75,.74),.2),n=30);C=[P.lathe([(.001,-.006),(.031,-.006),(.033,0),(.030,.006),(.001,.007)],ck,n=16) for i in range(6)];s.every.append((pl,lambda w:((0,-1.15+.45,.865+.055*(1-d(b_(w)))),(D_(-8+10*math.sin(b_(w)*math.pi)),D_(8*math.sin(b_(w)*math.pi)),0))))
    for i,c in enumerate(C):s.every.append((c,lambda w,i=i:(lambda u:((.055*math.cos(i*1.05),-1.15+.45+.055*math.sin(i*1.05),.89+.05*(1-d(b_(w)))+.11*max(0,math.sin(u*math.pi))*(.6+.4*(i%3)/2)),(D_(60*math.sin(u*math.pi)*((i%2)*2-1)),D_(40*math.sin(u*math.pi)),0)))((b_(w)+.0)%1)))
    g=A.Actor('mom',(-1.05,-1.0,0),D_(192),'f_sit_chair_idle_neutral_02',2.,own=True);X.winter(g,4);S.camp_chair((-1.05,-1.0,0),D_(192),S.CL['blue']);g.faces=blinky(1,smile=.6,brow=.4);arms_only(g,lambda t:dict(head=(38,0,10+3*d(b_(t)))))
    crowd([('Female_Adult_14',2.0,-2.8,200,'w'),('Male_Adult_12',2.7,-3.2,165,'w'),('Male_Adult_08',-3.0,-3.0,176,'w')],k0=9);k=area((-1.8,3.4,3.2),(0,-1.1,.9),190,(1,.60,.28),1.5);s.every.append(lambda w,t:setattr(k.data,'energy',190+40*math.sin(t*23)*math.sin(t*9)));s.expo=1.5;s.light=(.2,.13,.08)
    s.cam=lambda t:dict(loc=V((.32,1.75-.10*kick(b_(t)),1.05))+shake(t,.004),at=(0,-1.1,.92),lens=42,focus=2.45,stop=2.0)
down_=D.down
def spread4(s):
    """not him"""
    t0=bar(36.25);t1=bar(36.75);b_=lambda t:beat(t)-B(36.25)
    cr=lambda q:dict(at=('t',-.27,.29+.03*q,-.20-.07*q),el=(.95,.05,-.75),fist=.8,roll=20);tap=lambda b:26*max(0,math.sin((b%1)*math.pi))**1.2
    a=one(s,'teen',None,lambda t:dict(hips=(.02,0,.012,8,2,-1),chest=(4,0,-2),head=(16*(b_(t)<.7)+10,-3,-2),L=cr(0),R=cr(1),fL=(.13,.0,0,10,0),fR=(-.15,.10,0,-22,0)),lambda t:dict(blink=.42,frown=.35,squint=.3,angry=.1),None,fill=170)
    # the shoe that gives him away: only its toe moves
    ft=[a.rig.i[n] for n in('R Foot','R Toe0')];d0=a.dance
    def dance(q,l,r,t):
        q,l,r=d0(q,l,r,t);W,Pp=a.rig.fk(q,V(l),Q(r));k=a.rig.i['R Foot'];up=Q((1,0,0),D_(-tap(b_(t))));p=a.rig.p[k];q[k]=tuple((W[p]@a.rig.R[k]).inverted()@(up@W[k]));return q,l,r
    a.dance=dance;crowd([('Female_Adult_17',-1.5,.7,60,'w'),('Male_Adult_08',1.6,.9,-50,'w')])
    def cam(t):u=ease(((b_(t)-.45)/1.05));return dict(loc=V((.55-.45*u,-3.7+.55*u,1.42-1.12*u))+shake(t,.003),at=(-.02-.12*u,-1.6-.1*u,1.38-1.28*u),lens=44+8*u,focus=(-.05,-1.7,1.4-1.3*u),stop=2.0)
    s.cam=cam
# ============ 1:05 to 1:19, plant Christmas =====================================================
def petal_mesh(L=.055,W=.024,curl=.35,nu=10,nv=8,vein=.0016):
    Vs,Fc=[],[]
    for i in range(nu+1):
        u=i/nu;w=W*(math.sin(math.pi*min(.985,u*.86+.10))**.75)
        for j in range(nv+1):v=j/nv*2-1;Vs.append((v*w,-u*L,curl*L*(u*u*.9-.55*u)+.22*w*v*v*(1-.4*u)+vein*math.cos(v*9)*(1-u)+.0014*math.sin(u*17+v*5)))
    for i in range(nu):
        for j in range(nv):a=i*(nv+1)+j;Fc.append((a,a+1,a+nv+2,a+nv+1))
    return Vs,Fc
def velvet(name,c,edge):
    m=bpy.data.materials.get(name)
    if m:return m
    g=E.G(name);b=g.n('BsdfPrincipled');tc=g.n('TexCoord');n=g.n('TexNoise',i_Scale=140.,i_Detail=4.);mp=g.n('Mapping');mp.inputs['Scale'].default_value=(1,.12,1);g.set(mp.inputs[0],tc.outputs['Object']);g.set(n.inputs['Vector'],mp.outputs[0]);lw=g.n('LayerWeight',i_Blend=.45);x=g.mix(g.math('MULTIPLY',n.outputs[0],.9),(*c,1),(c[0]*.35,c[1]*.35,c[2]*.35,1));x=g.mix(g.math('MULTIPLY',lw.outputs['Facing'],.6),x,(*edge,1));g.set(b.inputs['Base Color'],x);b.inputs['Roughness'].default_value=.6;b.inputs['Sheen Weight'].default_value=.6;b.inputs['Sheen Tint'].default_value=(*edge,1);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(1.,.25,.15);b.inputs['Subsurface Scale'].default_value=.004;return g.surf(b.outputs[0])
class Flower:
    """a small red flower. state(w): dict(at=head place, tip=(pitch, roll, yaw) degrees, flat 0..1, open, eyes (left, right), grin, squint)"""
    def __init__(s_,at,state,face=True,k=1.,n=9):
        s_.st=state;s_.k=k;s_.root=P.empty(at,0,'flower');s_.head=P.empty((0,0,.135),0,'fhead',s_.root);red=velvet('petal',(.52,.012,.02),(.95,.10,.08));s_.pet=[];s_.gr=P.M('stem',(.05,.16,.03),.55)
        for ring in range(2):
            for i in range(n):
                e=P.empty((0,0,-.002*ring),0,'pet',s_.head);v,f=petal_mesh(.056-.010*(1-ring),.021,.30);o=P.mesh('petal',v,f,red,e,sub=1);s_.pet.append((e,i/n*360+ring*180/n,ring))
        ds=P.M('disc',(.62,.34,.03),.8);v,f=P.ellipsoid((0,0,.004),(.0195,.0195,.0085),24);P.mesh('disc_',v,f,ds,s_.head);r=random.Random(2);fz=[]
        for i in range(120):a=i*2.4;q=.0190*math.sqrt(i/120);fz.append(P.ellipsoid((q*math.cos(a),q*math.sin(a),.0125-.0062*(q/.0195)**2),(.00125,.00125,.0016),6))
        if not face:P.mesh('fuzz',*P.join(*fz),P.M('fuzz',(.75,.48,.05),.8),s_.head)
        s_.face=face
        if face:
            fz=[z for i,z in enumerate(fz) if .0190*math.sqrt(i/120)>.0155];P.mesh('fuzz',*P.join(*fz),P.M('fuzz',(.75,.48,.05),.8),s_.head);w=P.M('fwhite',(.9,.9,.88),.12);bk=P.M('fblack',(.004,.004,.005),.06);s_.eye=[]
            for sg in(-1,1):
                e=P.empty((sg*.0068,.0040,.0118),0,'feye',s_.head);P.mesh('ball',*P.ellipsoid((0,0,0),(.0050,.0056,.0036),18),w,e);p=P.mesh('pup',*P.ellipsoid((0,0,.0026),(.0022,.0027,.0014),12),bk,e);P.mesh('glint',*P.ellipsoid((.0010,.0014,.0040),(.0007,.0007,.0003),8),P.M('glint',(1,1,1),.1,emit=(1,1,1),es=3.),e);ld=P.mesh('lid',*P.ellipsoid((0,0,.0002),(.0056,.0062,.0042),18),P.M('lid',(.60,.32,.03),.7),e);s_.eye.append((e,ld,p))
            s_.mouth=P.mesh('mouth',*s_.lips(.5,.3),bk,s_.head);s_.tongue=P.mesh('tongue',*P.ellipsoid((0,-.0092,.0107),(.0034,.0022,.0012),12),P.M('tongue',(.75,.10,.12),.35),s_.head)
        NS=14;s_.stem=P.mesh('stem_',[(0,0,0)]*((NS+1)*8),[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(NS) for j in range(8)],s_.gr,s_.root);s_.NS=NS
        for i,(z,a,L) in enumerate(((.03,.4,.05),(.055,2.7,.042))):v,f=petal_mesh(L,.012,.5);o=P.mesh('leaf',v,f,s_.gr,s_.root);o.location=(0,0,z);o.rotation_euler=(D_(-35),0,a+math.pi/2);s_.__dict__.setdefault('leaf',[]).append((o,z,a))
    def lips(s_,wd,op):
        n=16;Vs,Fc=[],[]
        for i in range(n+1):u=i/n*2-1;x=u*.0088*(.6+.6*wd);c=-.0072+.0040*wd*(u*u);t=(.0006+.0052*op)*math.sqrt(max(0,1-u*u));z=.0122-.0062*((x*x+c*c)/.00038);Vs+=[(x,c+.0004,z+.0008),(x,c-t,z+.0008-.02*t)]
        for i in range(n):Fc.append((2*i,2*i+1,2*i+3,2*i+2))
        return Vs,Fc
    def __call__(s_,w,t):
        q=s_.st(w);h=V(q['at']);s_.head.location=h;p,r,y=q.get('tip',(60,0,0));s_.head.rotation_euler=(D_(p),D_(r),D_(y));fl=q.get('flat',0);s_.head.scale=(s_.k*(1-.22*fl),s_.k*(1+.12*fl),s_.k*(1-.72*fl));op=q.get('open',1.)
        for i,(e,a,ring) in enumerate(s_.pet):j=q.get('jig',0)*math.sin(w*40+i*1.9);e.rotation_euler=(D_(-(1-op)*62-ring*6+(8+5*math.sin(i*2.3))*(1-fl)+j),0,D_(a+180+5*fl*math.sin(i*3.1)))
        for i,(o,z,a) in enumerate(s_.leaf):o.location=V((0,0,z)).lerp(V((0,h.y*(.12+.22*i),.003)),fl);o.rotation_euler=(D_(-35*(1-fl)),0,a+math.pi/2)      # pressed flat, the leaves lie by the stem
        R=s_.head.rotation_euler.to_quaternion();d=R@V((0,0,-1));A0,B0,C0,D0=V((0,0,0)),V((q.get('sway',0),0,h.z*.55+.01)),h+d*.03,h+d*.004;Vs=[]
        for i in range(s_.NS+1):
            u=i/s_.NS;c=A0*(1-u)**3+B0*3*u*(1-u)**2+C0*3*u*u*(1-u)+D0*u**3;rr=.0026*(1-.25*u)
            for j in range(8):a=j/8*r360;Vs.append((c.x+rr*math.cos(a),c.y+rr*math.sin(a),c.z))
        s_.stem.data.vertices.foreach_set('co',np.array(Vs,np.float32).ravel());s_.stem.data.update()
        if s_.face:
            for (e,ld,p_),o,sg in zip(s_.eye,q.get('eyes',(1,1)),(-1,1)):ld.location=(0,.0075*o,-.0022*o);ld.rotation_euler=(D_(-40*o),0,0);lx,ly=q.get('gaze',(0,0));p_.location=(lx*.0022,ly*.0024,0);e.scale=(1,1-.35*q.get('squint',0),1)
            v,_=s_.lips(q.get('grin',.5),q.get('gape',.3));s_.mouth.data.vertices.foreach_set('co',np.array(v,np.float32).ravel());s_.mouth.data.update();s_.tongue.scale=(1,)*3 if q.get('gape',.3)>.35 else (.01,)*3
PRINT=(26.,-.030,.013)
def ground_snow(half=.9,step=.012,print_=None,seed=4,name='near'):
    """snow close enough to see its grain. print_: (x, y, turn) of one boot"""
    n=int(2*half/step);ax=np.linspace(-half,half,n);xx,yy=np.meshgrid(ax,ax);r=np.random.default_rng(seed);z=np.zeros_like(xx)
    for f,a in((1.6,.016),(4.,.008),(9.,.0045),(28.,.0016)):
        for _ in range(5):t=r.random()*6.28;p=r.random()*6.28;z+=a*.5*np.sin((xx*math.cos(t)+yy*math.sin(t))*f*2+p)
    z+=r.normal(0,.00035,z.shape);z0=z.copy()
    if print_:
        x,y,a=print_;c,s_=math.cos(a),math.sin(a);u=(xx-x)*c+(yy-y)*s_;v=-(xx-x)*s_+(yy-y)*c;w=.050-.010*np.clip((-v)/.10,-1,1);d=np.maximum(np.abs(u)/w,np.abs(v)/.150);st_,dp,rm=PRINT;dd=1/(1+np.exp((d-1)*st_));tr=.0035*(np.sin(v*150)>0);z=z*(1-dd)+(dp+tr)*dd+rm*np.exp(-((d-1.12)/(.10*max(1.,14/st_)))**2)
    i=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel();return E.mesh_obj(name,np.stack([xx,yy,z],-1).reshape(-1,3).tolist(),np.stack([i,i+1,i+n+1,i+n],-1).tolist(),E.snow_mat('snowfine',scale=.10,strength=1.3) if 'snowfine' not in bpy.data.materials else bpy.data.materials['snowfine'],smooth=True),z0,z
def sink(x,y,q=1.45):
    """makes room in the big snow for the small one"""
    for o in list(bpy.data.objects):
        if o.name.startswith('snow_near'):
            n=len(o.data.vertices);P_=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',P_);P_=P_.reshape(-1,3);d=np.hypot(P_[:,0]-x,P_[:,1]-y);k=np.clip((q-d)/.12,0,1);P_[:,2]=P_[:,2]*(1-k)-.16*k;far=np.clip((d-q)/1.5,0,1);P_[:,2]=np.where(d>=q,P_[:,2]*far,P_[:,2]);o.data.vertices.foreach_set('co',P_.ravel());o.data.update()
            for i,(a_,b_,st_,Z_,d_) in enumerate(H_.GROUND):
                if Z_.size==n:H_.GROUND[i]=(a_,b_,st_,P_[:,2].reshape(Z_.shape).copy(),d_)
def stomp(s):
    """the last flower"""
    t0=bar(36.75);tb=bar(37);t1=bar(38.5);slow=.17
    s.clock=lambda t:t if t<tb else tb+(t-tb)*slow+.16*(1-math.exp(-(t-tb)*4.))*.6
    S.park(trees=False);Z.area((0,-3,15),(0,-3,0),420,(.46,.62,1.),16,name='moon');fx,fy=0.,-3.
    sink(fx,fy)
    g,za,zb=ground_snow(1.52,.0125,(0,-.045,0));g.location=(fx,fy,.0);g.name='nearsnow';flat=np.empty(len(g.data.vertices)*3,np.float32);g.data.vertices.foreach_get('co',flat);pr=flat.reshape(-1,3);un=pr.copy();un[:,2]=za.ravel()
    def press(w,t):q=1 if w>=tb-.004 else 0;g.data.vertices.foreach_set('co',(pr if q else un).ravel());g.data.update()
    s.every.append(press);hit_=lambda w:ease((w-tb+.05)/.05)
    s.every.append(Flower((fx,fy+.02,.0),lambda w:(lambda k,sw:dict(at=(.006*sw*(1-k),-.004-.052*k,.132*(1-k)+(-.018)*k),tip=(58*(1-k)-4*k,4*sw*(1-k),0),flat=k,open=.92+.08*k,eyes=(1-k,1-k) if 0 else ((1,1) if k<.05 else (0,0)),grin=.7*(1-k),gape=.0,gaze=(0,.9*ease((w-t0)/.25)),sway=.01*sw))(hit_(w),math.sin(w*3))))
    a=A.Actor('Construction_Male_04',(fx+.155,fy+.125-.045,0),0,'m_idle_neutral_02',2.);a.rig=D.Rig(a);bw=lambda w:beat(w)-B(37)
    def st(w):
        b=bw(w);up=.42*ease(-b/.55) if b<0 else .55*ease((b-.95)/.7);fw=(-.10*ease(-b/.6) if b<0 else -.35*ease((b-.95)/.8))+.0;return dict(hips=(-.05,.0,.05,0,0,4),chest=(6,0,2),head=(0,0,0),L=arm('t',.2,.3,-.1),R=arm('t',.2,.3,.3),fL=(W_,.0,0,10,0),fR=(-.155,-.02+fw,up,0,24*ease(-b/.5) if b<0 else 30*ease((b-.8)/.4)))
    D.Act(a,st);L=[('dad',-1.0,2.2,-10,'d'),('mom',.85,1.9,14,'w'),('granny',-.25,3.1,4,None),('driver',1.9,2.9,20,'h'),('Male_Adult_10',-2.1,3.0,-20,''),('Female_Adult_17',.35,3.6,0,'w'),('boy',-1.5,1.3,8,'h')]
    for k,(w_,x,y,yw,h) in enumerate(L):
        p=A.Actor(w_,(fx+x,fy+y,0),D_(yw),idle(w_,k));(S.dress(p,w_,h,k) if h is not None else P.tracksuit(p,False));D.Dancer(p,[(-999,('running','fists','running','jump','running','hips','running')[k])],late=.05*k,seed=k)
    s.sky=Sky([F.Shell(bar(36)-.05,'chrys',(52,240,110),'red','gold',seed=14,rise=0),F.Shell(bar(36.8),'willow',(-60,250,120),'gold',seed=21,rise=0)],power=6e6,card=False);area((-1.2,-4.6,1.1),(fx,fy,.08),16,(1,.70,.42),.5);area((1.4,-3.9,.9),(fx,fy,.05),5,(.5,.66,1.),.5);s.expo=1.55;s.snow=dict(n=2600,box=5.)
    def puff(sh,im,z,M,ppm,t,w):
        if w<tb:return im
        r=np.random.default_rng(5);n=900;a_=r.random(n)*r360;v=.35+1.0*r.random(n)**1.6;u=w-tb;p=np.stack([fx+.055*np.cos(a_)+v*np.cos(a_)*u*.8,fy-.045+.13*np.sin(a_)+v*np.sin(a_)*u*.8,.015+(.35+1.15*r.random(n))*u-4.9*u*u],1);ok=p[:,2]>.0;p=p[ok];d_=(np.array([[.50,.36,.24]])+np.array([[.10,.13,.22]]))*(.3+.9*r.random(n)[ok][:,None]);return im+F.paint([(p,p+np.array([[0,.0,.0015]]),(.0010+.0016*r.random(n)[ok]),d_)],M,im.shape[1],im.shape[0],z,1.,ppm,0)
    s.mid=puff
    def cam(t):
        b=beat(t)-B(37);u=ease((b-1.2)/4.6);j=.010*max(0,1-abs(b-.06)/.12);return dict(loc=V((fx+.10-.09*u,fy-.62+.40*u,.115+.24*u-j))+shake(t,.0012),at=(fx,fy-.03*u,.085-.075*u),lens=32+4*u,focus=(fx,fy-.03,.10-.08*u),stop=7.-2*u)
    s.cam=cam
def flake(seed,name='flake'):
    """one snowflake, big enough to walk around in"""
    k=bpy.data.meshes.get('%s%d'%(name,seed))
    if k:return k
    r=random.Random(seed);keep=dict(E._tubes);E._tubes.clear();m=frost();n=r.randint(4,6);br=[(.22+.70*i/n+.04*r.random(),(.34*(1-i/n)+.10)*(.7+.6*r.random())) for i in range(n)]
    for q in range(6):
        a=q*math.pi/3;c,s_=math.cos(a),math.sin(a);E.tube([(0,0,0),(c*.98,s_*.98,0)],.020,m,6);
        for d,L in br:
            for sg in(-1,1):e=a+sg*math.pi/3;E.tube([(c*d,s_*d,0),(c*d+L*math.cos(e),s_*d+L*math.sin(e),0)],.013,m,6)
        E.ball((c*.98,s_*.98,0),.045,m,6)
    v,f=E._tubes[m.name];E._tubes.clear();E._tubes.update(keep);me=bpy.data.meshes.new('%s%d'%(name,seed));me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]);me.materials.append(m);return me
def frost():
    """ice for the snowflakes: bright edges, and nothing to see through, which is quicker"""
    m=bpy.data.materials.get('frost')
    if m:return m
    g=E.G('frost');b=g.n('BsdfPrincipled');lw=g.n('LayerWeight',i_Blend=.35);c=g.mix(lw.outputs['Facing'],(.16,.30,.52,1),(.75,.88,1.,1));g.set(b.inputs['Base Color'],c);b.inputs['Roughness'].default_value=.16;b.inputs['Specular IOR Level'].default_value=.9;g.set(b.inputs['Emission Color'],c);b.inputs['Emission Strength'].default_value=.035;g.m.cycles.emission_sampling='NONE';return g.surf(b.outputs[0])
def ice():
    m=bpy.data.materials.get('ice')
    if m:return m
    g=E.G('ice');t=g.n('BsdfTransparent');t.inputs[0].default_value=(.72,.86,.98,1);b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(.55,.75,.95,1);b.inputs['Roughness'].default_value=.12;b.inputs['Specular IOR Level'].default_value=.9;f=g.n('LayerWeight',i_Blend=.42);x=g.n('MixShader');g.set(x.inputs[0],g.rng(f.outputs['Facing'],0,1,.22,.95));g.t.links.new(t.outputs[0],x.inputs[1]);g.t.links.new(b.outputs[0],x.inputs[2]);return g.surf(x.outputs[0])
def dive(s):
    """down into the boot print: snowflakes become chandeliers, then cathedrals"""
    s.bounce=4;t0=bar(38.5);t1=bar(41);E.world((.030,.055,.12),(.004,.006,.016),(.008,.016,.040),clouds=.3);r=random.Random(3);dep=lambda u:26*ease(u*.98+.0)*.55+30*u**2.4*.98
    fl=[]
    for i in range(150):
        z=-r.random()**.9*62+1;a=r.random()*r360;q=r.uniform(1.2,7.5) if z<-3 else r.uniform(1.6,7.5);R=r.uniform(.5,1.5)*(1+(-z)/30);o=E.link(bpy.data.objects.new('fl',flake(r.randrange(7))));o.scale=(R,)*3;fl.append((o,(q*math.cos(a),q*math.sin(a),z),r.random()*6,r.uniform(.2,.6),(r.uniform(-1,1),r.uniform(-1,1))))
    for o,p,f0,sp,ax in fl:s.every.append((o,lambda w,p=p,f0=f0,sp=sp,ax=ax:((p[0],p[1],p[2]-.12*(w-t0)),(ax[0]*1.1+sp*.5*(w-t0),ax[1]*1.1,f0+sp*(w-t0)))))
    m=ice();n=22
    for i in range(n):
        for lay in range(2):
            a=(i+.5*lay)/n*r360+r.uniform(-.06,.06);q=(9.2+2.6*lay)*(1+r.uniform(-.06,.10));w_=r.uniform(.55,1.25);h=r.uniform(46,70);v,f=P.cyl(w_,w_*r.uniform(.5,.9),0,h,6);o=P.mesh('pillar',v,f,m,smooth=False);o.location=(q*math.cos(a),q*math.sin(a),-66+r.uniform(-4,6));o.rotation_euler=(r.uniform(-.10,.10),r.uniform(-.10,.10),r.random()*3)
    for z,e,c in((8,900,(.42,.62,1.)),(-16,700,(.50,.62,1.)),(-34,800,(.95,.62,.50)),(-50,2600,(1,.60,.22)),(-62,5200,(1,.52,.16))):point((r.uniform(-2,2),r.uniform(-2,2),z),e,c,1.2,'cave',True)
    gl=P.lathe([(.001,0),(8.,0)],P.M('deep',(0,0,0),.9,emit=(1.,.42,.10),es=1.3),(0,0,-70),40,cap=False)
    s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.55;s.glare=.16
    def fog(sh,im,z,M,ppm,t,w):
        u=(t-t0)/(t1-t0);H,W=im.shape[:2];f=np.clip(1-np.exp(-T.cv2.GaussianBlur(np.minimum(z,90.).astype(np.float32),(0,0),H/150)/30.),0,1)[...,None];c2,d2=F.project(M,np.array([[0.,0.,-68.]]),W,H);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r_=np.sqrt((xx-c2[0,0])**2+(yy-c2[0,1])**2)/H;k=ease(u*1.1);gl=(np.exp(-r_/(.10+.55*k))*(.08+.62*k*k))[...,None]*np.array([1.,.42,.10],np.float32);c=np.array([.004,.012,.040],np.float32)*(1-k)+np.array([.030,.011,.005],np.float32)*k;im=im*(1-f*.70)+(c+gl*.55)*f+gl*.10;rr=np.random.default_rng(6);n=420;p=np.stack([rr.uniform(-6,6,n),rr.uniform(-6,6,n),rr.uniform(-64,2,n)],1);p[:,0]+=.3*np.sin(w*1.3+p[:,2]);tw=.35+.65*np.sin(w*5+rr.random(n)*6)**2;k=np.clip((-p[:,2]-14)/30,0,1)[:,None];cc=(np.array([[.6,.8,1.]])*(1-k)+np.array([[1.,.62,.25]])*k)*tw[:,None]*2.2;return im+F.paint([(p,p+np.array([[0,0,.03]]),np.full(n,.016),cc)],M,im.shape[1],im.shape[0],z,1.,ppm,0)
    s.mid=fog
    def cam(t):u=(t-t0)/(t1-t0);z=2.5-dep(u);tw=.9*ease(u)+.25*math.sin(u*3);p=V((1.1*math.sin(u*4.2),1.0*math.cos(u*3.4)-1.,z));return dict(loc=p,rot=Q((0,0,1),tw)@Q((1,0,0),.10*math.sin(u*5)),lens=20,focus=7,stop=5.6)
    s.cam=cam
def ant_mesh(var=0):
    """about as big as a grain of rice, standing up because it is Saturday"""
    me=bpy.data.meshes.get('antbody%d'%var)
    if me:return me
    br=P.M('ant%d'%var,((.055,.018,.010),(.030,.012,.010),(.10,.030,.012))[var],.22);wt=P.M('antwhite',(.9,.9,.88),.1);bk=P.M('antblack',(.004,.004,.004),.05);keep=dict(E._tubes);E._tubes.clear()
    body=P.join(P.ellipsoid((0,.30,.62),(.27,.34,.36),16),P.ellipsoid((0,.03,1.02),(.17,.19,.25),14),P.ellipsoid((0,-.10,1.48),(.25,.22,.23),16),P.ellipsoid((0,.14,.84),(.09,.09,.09),10));T_=E.tube;m=br
    for sg in(-1,1):
        T_([(sg*.10,.05,.84),(sg*.34,-.02,.62),(sg*.24,-.04,.0)],.032,m,6);T_([(sg*.24,-.04,.02),(sg*.28,-.18,.0)],.036,m,6);T_([(sg*.12,.02,.98),(sg*.36,-.10,.86),(sg*.30,-.26,1.02)],.026,m,6);T_([(sg*.07,-.20,1.66),(sg*.16,-.32,1.96),(sg*.26,-.52,2.02)],.018,m,6);E.ball((sg*.26,-.52,2.02),.034,m,8)
    v,f=E._tubes[m.name];E._tubes.clear();E._tubes.update(keep);V0,F0=P.join(body,([tuple(p) for p in v],f));nb=len(F0);ey=[P.ellipsoid((sg*.115,-.265,1.54),(.088,.070,.105),12) for sg in(-1,1)];pu=[P.ellipsoid((sg*.108,-.325,1.55),(.036,.020,.048),8) for sg in(-1,1)];mo=[P.ellipsoid((0,-.300,1.37),(.075,.030,.028),10)];Va,Fa=P.join((V0,F0),*ey,*pu,*mo);me=bpy.data.meshes.new('antbody%d'%var);me.from_pydata(Va,[],Fa);[me.materials.append(x) for x in(br,wt,bk)];ne=sum(len(e[1]) for e in ey);me.polygons.foreach_set('material_index',[0]*nb+[1]*ne+[2]*(len(Fa)-nb-ne));me.polygons.foreach_set('use_smooth',[True]*len(Fa));return me
def ant_arm(var=0):
    n='antarm%d'%var;me=bpy.data.meshes.get(n)
    if me:return me
    m=bpy.data.materials['ant%d'%var];keep=dict(E._tubes);E._tubes.clear();E.tube([(0,0,0),(.24,-.02,.12),(.34,-.06,.46)],.028,m,6);E.ball((.34,-.06,.48),.045,m,8);v,f=E._tubes[m.name];E._tubes.clear();E._tubes.update(keep);me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in v],[],f);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return me
class Ant:
    def __init__(a,s,p,yaw,var=0,move=0,late=0.,hat=False,sugar=None,k=1.,path=None,arms=None,lean=None):
        a.r=P.empty(p,yaw,'ant');b=E.link(bpy.data.objects.new('antb',ant_mesh(var)));b.parent=a.r;a.A=[]
        for sg in(-1,1):o=E.link(bpy.data.objects.new('anta',ant_arm(var)));o.parent=a.r;o.scale=(sg,1,1);a.A.append((o,sg))
        if hat:h=P.loose_hat((0,-.08,1.66),(D_(-6),0,D_(180*(late>.03))),2.55,a.r,tilt=.8)
        if sugar:c=P.box((.40,-.06,.60),(.22,.22,.22),sugar,(.3,.4,.2),.02);c.parent=a.A[1][0]
        def body(w):
            b_=(beat(w)-late)*.5;d=D.down(b_*2)*.7
            if path:pp,yy=path(w)
            else:pp,yy=p,yaw
            j=(.26*max(0,math.sin((b_%1)*math.pi))**1.15 if move==1 else .05*(1-d));tw=(.35*math.sin(b_*math.pi) if move in(0,3) else .0);l=lean(w) if lean else (.10*math.sin(b_*math.pi),.16*math.sin(b_*math.pi/2) if move!=2 else .22*math.sin(b_*math.pi));return ((pp[0],pp[1],pp[2]+j),(l[0]*.6,l[1],yy+tw),(k*(1+.07*d),k*(1+.07*d),k*(1-.11*d)))
        s.every.append((a.r,body))
        for o,sg in a.A:
            def am(w,sg=sg):
                b_=(beat(w)-late)*.5;q=arms(w,sg) if arms else ((.2-1.0*(D.hit(b_,[1,0]) if sg>0 else D.hit(b_,[0,1])),-.35*sg) if move in(0,1) else (-.2-.6*D.down(b_),-.5*sg*math.sin(b_*math.pi)) if move==2 else (-.5+.6*math.sin(b_*math.pi/2),-.3*sg));return ((sg*.13,-.02,1.10),(q[0],q[1],0),(sg,1,1))
            s.every.append((o,am))
def ants(s):
    """the ants were already here"""
    t0=bar(41);t1=bar(44);b_=lambda t:beat(t)-B(41);E.world((.03,.05,.12),(.02,.02,.04),clouds=.3);r=random.Random(5);red=velvet('petal',(.52,.012,.02),(.95,.10,.08))
    for n in ('petal',):
        for nd in bpy.data.materials[n].node_tree.nodes:
            if nd.type=='TEX_NOISE':nd.inputs['Scale'].default_value=1.3
            if nd.type=='BSDF_PRINCIPLED':nd.inputs['Subsurface Weight'].default_value=0
    # the flower, flat on its back: petals for a dance floor, the yellow middle for a stage
    H=lambda x,y:0.
    for i in range(9):v,f=petal_mesh(17.,6.6,.13,22,14,.10);o=P.mesh('floor',v,f,red,sub=1);a=i/9*360+4*math.sin(i*2.1);o.location=(0,0,.10*(i%2));o.rotation_euler=(D_(1.5*math.sin(i*3)),0,D_(a));
    dv=P.M('disc',(.62,.34,.03),.8);v,f=P.ellipsoid((0,0,-.1),(4.6,4.6,1.5),36);P.mesh('stage',v,f,dv);Fz=[]
    for i in range(330):a=i*2.39996;q=4.45*math.sqrt(i/330);Fz.append(P.ellipsoid((q*math.cos(a),q*math.sin(a),1.42*math.sqrt(max(0,1-(q/4.6)**2))-.02),(.17,.17,.24),6))
    P.mesh('fuzz',*P.join(*Fz),P.M('fuzz',(.80,.50,.05),.7))
    Hz=lambda x,y:(1.5*math.sqrt(max(0,1-(math.hypot(x,y)/4.6)**2))+.16) if math.hypot(x,y)<4.5 else (.13*17.*((lambda u:u*u*.9-.55*u)(min(1,math.hypot(x,y)/17.)))+.12)
    # snow cliffs all round, with lights in them
    sn=E.snow_mat('cave',scale=2.2);v,f=[],[];N_=64;K=9
    for i in range(K+1):
        for j in range(N_):a=j/N_*r360;q=15.5+i*.9+1.3*math.sin(a*5+i)+.6*math.sin(a*11+i*2);v.append((q*math.cos(a),q*math.sin(a)*1.05,-2.2+i*1.9+.5*math.sin(a*7+i*1.4)))
    for i in range(K):
        for j in range(N_):f.append((i*N_+j,i*N_+(j+1)%N_,(i+1)*N_+(j+1)%N_,(i+1)*N_+j))
    P.mesh('cliff',v,f,sn,sub=1);P.mesh('under',*P.cyl(17,17,-2.6,-2.2,40),sn);sg_=[P.M('sugar%d'%i,(.9,.88,.84),.25,emit=c,es=e) for i,(c,e) in enumerate((((1,.62,.24),5.),((1,.20,.16),4.),((.24,1.,.40),3.),((.35,.55,1.),4.5)))]
    for i in range(46):a=r.random()*r360;q=r.uniform(12.6,15.4);z=Hz(q*math.cos(a),q*math.sin(a))+r.uniform(-.3,3.2);P.box((q*math.cos(a),q*math.sin(a)*1.05,z),(.42,.42,.42),sg_[i%4],(r.random(),r.random(),r.random()),.04)
    for k in range(7):
        a=k/7*r360+.2;a2=(k+1)/7*r360+.2;q=14.2;n=16
        for i in range(n):
            u=i/n;x=q*(math.cos(a)*(1-u)+math.cos(a2)*u);y=q*(math.sin(a)*(1-u)+math.sin(a2)*u);E.ball((x,y,7.4-2.2*math.sin(u*math.pi)),.15,sg_[i%4],8)
    # the DJ, on a bottle cap
    cap=P.M('cap',(.55,.03,.03),.25,.8);n=42;v=[];f=[]
    for i,(q,z) in enumerate(((1.95,0),(1.95,.62),(1.72,.86),(1.6,.90),(.01,.92))):
        for j in range(n):a=j/n*r360;k=1+.045*(1 if j%2 else -1)*(i<2);v.append((q*k*math.cos(a),q*k*math.sin(a),z))
    for i in range(4):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    c=P.mesh('cap',v,f,cap,smooth=False);dy=1.6;zc=Hz(0,dy)+.05;c.location=(0,dy,zc);vin=P.M('vinyl',(.01,.01,.012),.2)
    for sg in(-1,1):o=P.lathe([(.001,0),(.55,0),(.55,.05),(.2,.055),(.001,.055)],vin,(sg*.75,dy-1.1,zc+.94),26);P.lathe([(.001,0),(.16,0),(.16,.012),(.001,.012)],P.M('lab%d'%sg,((.8,.6,.05),(.05,.6,.5))[sg>0],.5),(0,0,.056),16,o);P.box((.30,0,.06),(.12,.03,.01),P.M('mark',(.9,.9,.9),.5),parent=o);s.every.append((o,lambda w,sg=sg:((sg*.75,dy-1.1,zc+.94),(0,0,(beat(w)*3.1+(.9*math.sin(beat(w)*r360*2) if sg>0 and beat(w)%4>3 else 0))*sg))))
    Ant(s,(0,dy-.15,zc+.92),0,1,3,0,hat=False,arms=lambda w,sg:((.75+.18*math.sin(beat(w)*r360*2+sg),-.25*sg) if sg>0 or beat(w)%4<2 else (-1.0-.25*D.down(beat(w)),-.4*sg)),k=1.12)
    hp=P.empty((0,0,0),0,'hp');spots=[]
    # everybody else. One of them is crying on somebody's shoulder
    cam_=lambda t:(lambda u:V((-6.8+9.6*u-1.2*math.sin(u*3),-11.6+5.4*u,Hz(0,-8)+2.0+.7*u)))((t-t0)/(t1-t0));cl=[cam_(t0+(t1-t0)*q/12) for q in range(13)];n=0;tries=0
    while n<74 and tries<4000:
        tries+=1;a=r.random()*r360;q=r.uniform(3.2,13.4);x,y=q*math.cos(a),q*math.sin(a)*1.0
        if math.hypot(x,y-dy)<2.7 or any((x-c.x)**2+(y-c.y)**2<2.0 for c in cl) or any((x-p[0])**2+(y-p[1])**2<1.15 for p in spots) or math.hypot(x+1.6,y+5.2)<1.6:continue
        spots.append((x,y));yw=math.atan2(0-x,-(dy-y))+math.pi if r.random()<.55 else r.random()*r360;yw=(math.atan2(-x,-(-(dy-2)+y)) if 0 else yw);face=V((-6.8+6*r.random(),-12,0))-V((x,y,0));yw=math.atan2(face.x,-face.y)+r.uniform(-.7,.7) if r.random()<.7 else yw;Ant(s,(x,y,Hz(x,y)),yw,r.randrange(3),(0,1,0,2,1,3)[n%6],r.uniform(-.05,.10),hat=r.random()<.24,sugar=sg_[n%4] if r.random()<.34 else None,k=r.uniform(.88,1.16));n+=1
    x,y=-1.6,-5.2;z=Hz(x,y);Ant(s,(x-.32,y,z),.25,0,3,0,arms=lambda w,sg:(.55,.5*sg),lean=lambda w:(.30+.03*math.sin(w*22),.42),k=.98);Ant(s,(x+.36,y+.05,z),-.15,2,3,0,arms=lambda w,sg:((.7+.12*abs(math.sin(beat(w)*math.pi)),.9*sg) if sg<0 else (.9,-.2)),lean=lambda w:(0,-.10),k=1.08,hat=True)
    L=[area((6*math.cos(q*2.1),6*math.sin(q*2.1)-2,10.5),(0,-3,1),0,(1,1,1),1.4,name='disco') for q in range(3)];key=area((-3,-13,8),(0,-3,1.4),720,(1,.72,.46),3);top=area((0,2,15),(0,-2,0),330,(.45,.55,1.),7)
    def disco(w,t):
        b=beat(w)*.5;k=.55+.75*ease((b%1)/.16)*math.exp(-2.2*(b%1))
        for i,l in enumerate(L):c=((1,.24,.10),(.20,.9,.42),(.28,.42,1.),(1,.70,.14),(1,.15,.45))[(int(b)+i*2)%5];l.data.color=c;l.data.energy=2700*k;p=V((8*math.cos(b*.5+i*2.1),8*math.sin(b*.5+i*2.1)-2,10.5));l.location=p;l.rotation_euler=(V((3*math.sin(b+i),-4+3*math.cos(b*.8+i),1))-p).to_track_quat('-Z','Y').to_euler()
    s.every.append(disco);s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.25;s.glare=.15
    def cam(t):u=(t-t0)/(t1-t0);b=b_(t);p=cam_(t)+V((0,.16*(kick(b)-b),.05*D.down(b)));return dict(loc=p,at=spline([(0,(-1.5,-3.0,1.6)),(.45,(-1.2,-3.6,1.5)),(1,(0,1.4,3.0))],u),lens=26,focus=spline([(0,7.),(.42,6.0),(1,6.6)],u)[0],stop=.45,roll=4*math.sin(b*math.pi/4))
    s.cam=cam
def flower(s):
    """it is ticklish"""
    t0=bar(44);t1=bar(45);b_=lambda t:beat(t)-B(44);S.park(trees=False);Z.area((0,-3,15),(0,-3,0),420,(.46,.62,1.),16,name='moon');fx,fy=0.,-3.
    sink(fx,fy)
    g,za,zb=ground_snow(1.52,.0125,(0,-.045,0));g.location=(fx,fy,.0);r=random.Random(3)
    def st(w):
        b=b_(w);k=1-ease((b-1.15)/1.25);ov=.075*math.sin((b-2.2)*4.6)*math.exp(-(b-2.2)*1.3) if b>2.2 else 0;gi=.8*math.sin(w*25)*(ease((b-.55)/.3)*(1-ease((b-3.6)/.4)));return dict(at=(.022*(1-k)+.004*gi+.02*ov,-.056*k-.012*(1-k),-.016*k+.112*(1-k)+.10*ov),tip=(-4*k+50*(1-k)+30*ov+2.5*gi,(11*(1-k)+3*gi),6*(1-k)),flat=k*(1-.12*abs(gi)),open=.94+.05*gi,eyes=(ease((b-.10)/.22),ease((b-.55)/.2)*(1-.75*max(0,1-abs(b-3.0)/.28))),grin=.25+.75*ease((b-.5)/.35),gape=.10+.75*ease((b-.6)/.3)*(.78+.22*math.sin(w*13)),gaze=(-.5*(b<.55)+.12*gi,-.2),squint=.6*ease((b-.8)/.3),jig=9*abs(gi)+6*abs(ov)*10,sway=.024*(1-k))
    s.every.append(Flower((fx,fy+.02,.0),st))
    # ants slide off, delighted
    for i in range(9):
        a=i/9*r360+.4;d0=.12*i%1*.5
        def path(w,a=a,i=i):b=b_(w)-1.35-.06*i;q=.030+.030*(i%3)/2+.10*ease(b/1.0);h=(.004+.016*(1-ease(b/.9))+.050*max(0,math.sin(min(1,max(0,b/.9))*math.pi))*.6) if b>0 else .004;return ((fx+q*math.cos(a),fy-.045+q*math.sin(a)*.9,h),a+math.pi/2+(3*b if 0<b<1 else 0))
        Ant(s,(0,0,0),0,i%3,1,.05*i,hat=i%4==0,k=.0062,path=path,arms=lambda w,sg:(-.9+.3*math.sin(w*20+sg),-.35*sg))
    # moss with ornaments
    ms=X.cloth('moss',(.07,.24,.03),'fur');Bc=[P.M('orn%d'%i,c,.12,.6) for i,c in enumerate(((.7,.03,.03),(.75,.5,.08),(.05,.2,.6),(.6,.6,.65)))]
    for i in range(16):
        a=i*2.4;q=.13+.12*((i*7)%5)/4;x,y=fx+q*math.cos(a),fy+.02+abs(q*math.sin(a))*1.25+.02;z=.010;k=.016+.014*r.random();P.mesh('moss',*P.ellipsoid((x,y,z),(k*1.5,k*1.4,k),14),ms)
        for j in range(4):b1=r.random()*r360;e=r.uniform(.3,1.1);p=(x+k*1.5*math.cos(b1)*math.cos(e),y-abs(k*1.4*math.sin(b1)*math.cos(e)),z+k*math.sin(e));E.ball(p,.0042,Bc[(i+j)%4],10) if j else E.ball(p,.0028,P.M('fairy%d'%(i%3),(.1,.1,.1),.3,emit=((1,.6,.2),(1,.2,.15),(.3,1,.4))[i%3],es=9),8)
    s.sky=Sky([F.Shell(bar(43.4),'willow',(-60,250,120),'gold',seed=21,rise=0),F.Shell(bar(44.5),'chrys',(60,250,124),'green','gold',seed=23,rise=0)],power=6e6,card=False);area((-.8,-3.9,.8),(fx,fy,.07),7.5,(1,.70,.42),.35);area((.9,-3.7,.5),(fx,fy,.06),2.4,(.5,.66,1.),.35);area((.2,-2.2,.5),(fx,fy,.08),4,(1,.55,.22),.2);s.expo=1.5;s.snow=dict(n=2200,box=4.)
    def cam(t):u=(t-t0)/(t1-t0);b=b_(t);k=ease((b-1.2)/1.1);return dict(loc=V((fx+.015+.05*k,fy-.150-.17*k,.262-.12*k))+shake(t,.0008),at=(fx+.012*k,fy-.030+.02*k,.018+.080*k),lens=36,focus=(fx+.01*k,fy-.045+.02*k,.02+.085*k),stop=11)
    s.cam=cam
# ============ 1:19 to 1:41, everywhere we go ====================================================
def headtop(a,t,up=.20):
    """where the top of somebody's head is"""
    if isinstance(a,P.Animal):
        q,l,r,at,yaw=a.compute(t);i=a.bonekey('Head');b=a.arm.data.bones[a.names[i]];p=a.r0@(b.head_local*.01)+V(a.l0);p=Q((0,0,1),yaw)@(p*a.root.scale[0]);return V(at)+p+V((0,0,up*.45))
    a.rig=getattr(a,'rig',None) or D.Rig(a);q,l,r,at,yaw=a.body(t);W,Pp=a.rig.fk(q,V([float(x) for x in l]),Q([float(x) for x in r]));k=a.rig.i['Head'];b=a.arm.data.bones['Bip01 Head'];ax=W[k]@(b.matrix_local.to_quaternion().inverted()@V((0,0,1)));return V(at)+Q((0,0,1),yaw)@((Pp[k]+ax*up)*a.root.scale[0])
R2=[(-99,'fists'),(B(45),'step'),(B(46),'fever'),(B(47),'running'),(B(48),'jump')]
def dance(s):
    """everybody. We chase the hat"""
    s.blur=.24;S.park();t0=bar(45);t1=bar(49);b_=lambda t:beat(t)-B(45)
    M_=[('cop',-4.7,-2.3,-6,''),('granny',-3.2,-2.85,4,'n'),('dad',-1.75,-2.0,-6,'d'),('boy',.75,-2.45,6,'h'),('mom',2.05,-3.0,-4,'w'),('driver',3.45,-2.15,8,'h'),('works1',4.85,-2.9,-4,''),('nurse',6.2,-2.0,10,'hs')]
    L=M_+[('he',-5.7,-.7,-14,'w'),('she',-4.0,-.6,10,'w'),('Male_Adult_10',-2.5,-.45,-8,''),('Female_Adult_12',-1.0,-.35,6,'hs'),('Male_Adult_17',.2,-.75,-4,'h'),('Female_Adult_04',1.5,-.5,8,'w'),('works2',2.8,-.55,-8,''),('Female_Adult_17',4.2,-.6,12,'w'),('Male_Adult_06',5.6,-.45,4,''),('Male_Adult_12',7.1,-.5,18,'w'),('Female_Adult_08',-3.2,1.0,-6,'w'),('Male_Adult_04',-1.7,1.2,6,'hs'),('Female_Adult_05',-.3,1.1,0,'w'),('Male_Adult_08',1.0,1.2,-6,'w'),('Female_Adult_14',2.3,1.1,6,'w'),('Male_Adult_02',3.6,1.2,-4,'w'),('Business_Male_07',4.9,1.0,8,'')]
    o={}
    for k,(w_,x,y,yw,h) in enumerate(L):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=k<8);o[w_]=a;P.tracksuit(a) if h=='n' else S.dress(a,w_,h,k+5);D.Dancer(a,R2,late=.012*((k*7)%6),gain=.88+.06*((k*5)%6),flip=k%5==3,seed=k,swing=.10*((k*3)%3-1));a.faces=lambda t,k=k:dict(smile=.5+.12*(k%4),open=.15+.35*(.5+.5*math.sin(beat(t)*math.pi/2+k)),blink=.06+.9*max(0,1-abs((t*1.1+k*.7)%2.9-.08)/.08),squint=.25,brow=.2)
    sa=A.Actor('santa',(8.0,-2.6,0),D_(20),'m_idle_neutral_02',2.);P.santa_suit(sa);D.Dancer(sa,R2,gain=.8,seed=77)
    gs=P.Animal('goose',(-6.15,-3.1,0),D_(10),pose=lambda t:(lambda b:{'Neck1':(14*math.sin(b*r360),0,0),'Head':(-14*math.sin(b*r360),0,10*math.sin(b*math.pi)),'Spine1':(0,10*math.sin(b*math.pi),0),'L Thigh':(18*math.sin(b*math.pi),0,0),'R Thigh':(-18*math.sin(b*math.pi),0,0)})(beat(t)));dg=P.Animal('beagle',(-.45,-3.05,0),D_(-8),pose=lambda t:(lambda b:{'L UpperArm':(-38*D.down(b),0,0),'R UpperArm':(-38*D.down(b+.5),0,0),'Head':(12*math.sin(b*r360),0,16*math.sin(b*math.pi)),'Tail':(0,0,40*math.sin(b*r360))})(beat(t)),lift=lambda t:(.06*(1-D.down(beat(t))),-10*(1-D.down(beat(t))),0))
    seq=[gs,o['cop'],o['granny'],o['dad'],dg,o['boy'],o['mom'],o['driver'],o['works1'],o['nurse'],sa]
    hat=P.loose_hat(scale=1.0,tilt=.9)
    def hatpos(w):
        b=b_(w)+.0;k=int(max(0,min(len(seq)-1,math.floor(b))));u=b-k;a=headtop(seq[k],w)
        if k==len(seq)-1 or b>=10.4:
            # thrown away over everybody
            q=max(0,b-10.4);h0=headtop(seq[-1],t0+10.4*BEAT) if b>10.4 else a;return (h0+V((-1.75*q*.62,-.35*q,3.3*q*.72-.20*q*q)),4.*q) if b>10.4 else (a,0.)
        if u<.42:return a,0.
        e=(u-.42)/.58;c=headtop(seq[k+1],w);return a.lerp(c,ease(e))+V((0,-.10*math.sin(e*math.pi),.52*math.sin(e*math.pi))),1.6*math.sin(e*math.pi)
    def hp(w):p,sp=hatpos(w);b=b_(w);k=.62 if (b<.42 or 4<=b<4.42) else 1.;return (tuple(p),(D_(-10)+sp*.5,.25*math.sin(b*math.pi)+sp*.8,D_(170)+sp*1.3),.0101*k)
    s.every.append((hat,hp));s.sky=Sky([F.Shell(bar(45)-.06,'kamuro',(-70,260,128),'gold',seed=31,big=.95,rise=0),F.Shell(bar(46)-.03,'chrys',(20,250,118),'red','gold',seed=32,rise=0),F.Shell(bar(47)-.03,'chrys',(84,270,124),'green','lemon',seed=33,rise=0),F.Shell(bar(48)-.03,'kamuro',(6,235,140),'gold',seed=34,big=1.15,rise=0)],power=6.e6)
    area((-6,-8.4,3.6),(-3,-1.5,1.2),330,(1,.67,.40),2.2);area((4.5,-8.4,3.4),(3,-1.5,1.2),330,(1,.67,.40),2.2);s.expo=1.45
    smooth_={}
    def hs(t):
        P_=[hatpos(t+q*.05)[0]*w_ for q,w_ in((-3,.1),(-2,.15),(-1,.2),(0,.2),(1,.15),(2,.12),(3,.08))];return sum(P_,V((0,0,0)))
    def cam(t):
        b=b_(t);h=hs(min(t,t0+10.4*BEAT));u=ease((b-10.2)/4.6);x=h.x*.92+.55;return dict(loc=V((mix(x,1.2,u),mix(-6.15,-10.4,u),mix(.82+.10*math.sin(b*.8),1.5,u)))+V((0,.14*(kick(b)-b),0))+shake(t,.010),at=(mix(h.x,1.1,u),mix(-2.0,2.5,u),mix(1.30,3.2,u)),lens=mix(27,23,u),focus=mix(3.7,8.6,u),stop=2.0,roll=4.5*math.sin(b*math.pi/8)*(1-u))
    s.cam=cam
def waltz(s):
    """music playing low"""
    t0=bar(49);t1=bar(50);E.world((.01,.012,.02),(.01,.01,.015),clouds=0);E.snow_mat();w,h=2.6,2.75;L_=15.;wl=P.M('ward',(.44,.52,.50),.7);wl2=P.M('ward2',(.20,.36,.38),.6);fl=P.M('lino',(.30,.33,.32),.16,bump=(3.,.03,.02));dr=P.M('door',(.50,.36,.22),.45);tr=P.M('trim',(.7,.7,.68),.5)
    E.mesh_obj('lfl',[(-w/2,-4,0),(w/2,-4,0),(w/2,L_,0),(-w/2,L_,0)],[(0,1,2,3)],fl);E.mesh_obj('ceil',[(-w/2,-4,h),(w/2,-4,h),(w/2,L_,h),(-w/2,L_,h)],[(3,2,1,0)],tr)
    for sg in(-1,1):
        x=sg*w/2;P.box((x+sg*.05,L_/2-2,1.9),(.1,L_+4,1.72),wl);P.box((x+sg*.05,L_/2-2,.52),(.1,L_+4,1.04),wl2);P.box((x-sg*.02,L_/2-2,1.05),(.05,L_+4,.09),dr,bev=.02)
        for i in range(4):
            y=1.6+i*3.2+(1.6 if sg>0 else 0)
            if sg>0 and i==0:continue
            P.box((x-sg*.012,y,1.05),(.05,1.05,2.1),dr,bev=.01);P.box((x-sg*.03,y+.2,1.55),(.05,.25,.55),P.M('dglass',(.02,.03,.035),.08,emit=(1,.75,.45),es=.25))
    # the doorway she stands in, with light behind her
    P.box((w/2+.03,2.35,1.05),(.12,1.15,2.1),P.M('open',(.02,.02,.02),.9,emit=(1.,.74,.46),es=1.1));area((w/2-.05,2.35,1.5),(-.6,2.0,1.0),26,(1,.74,.46),.9)
    for i in range(5):P.box((0,-1+i*3.4,h-.02),(.9,1.3,.03),P.M('strip%d'%(i in(1,3)),(.1,.1,.1),.5,emit=(.72,.88,1.),es=(.5,2.4)[i in(1,3)]));area((0,-1+i*3.4,h-.06),(0,-1+i*3.4,0),(7,26)[i in(1,3)],(.72,.88,1.),1.)
    Z.sash(-.75,.75,1.0,2.3,L_-.3,bars=(1,1),pane=False);E.mesh_obj('win',[(-.75,L_+.1,1.),(.75,L_+.1,1.),(.75,L_+.1,2.3),(-.75,L_+.1,2.3)],[(0,1,2,3)],P.M('sky_',(0,0,0),.9,emit=(.05,.08,.2),es=1.));P.box((0,L_-.1,1.4),(w,.1,2.8),wl)
    gl=area((0,L_-.6,1.7),(0,5,0),0,(1,.6,.22),1.4);s.every.append(lambda w_,t:setattr(gl.data,'energy',150*(.35+.65*D.down(beat(t)/2))))
    # a small tree on a trolley
    P.box((-.95,3.6,.78),(.5,.75,.04),P.M('steel',(.5,.5,.52),.25,1.),bev=.01);[P.box((-.95+a*.2,3.6+b*.32,.39),(.025,.025,.78),P.M('steel',(.5,.5,.52),.25,1.)) for a in(-1,1) for b in(-1,1)]
    for i in range(4):P.lathe([(.001,.18),(.05,.10),(.155-.032*i,0),(.001,.02)],P.M('fir',(.02,.10,.03),.8),(-.95,3.6,.84+.10*i),18)
    r=random.Random(2)
    for i in range(22):a=i*2.4;z=.86+.36*i/22;q=.145*(1-i/26);E.ball((-.95+q*math.cos(a),3.6+q*math.sin(a),z),.011,P.M('tl%d'%(i%4),(.1,.1,.1),.3,emit=((1,.6,.2),(1,.15,.1),(.2,1,.35),(.3,.5,1))[i%4],es=9),8)
    b_=lambda t:beat(t)-B(49);c=A.Actor('cleaner',(0,2.7,0),0,'m_idle_neutral_02',2.,own=True,smooth=True);bare(c);X.beanie(c,(.11,.115,.125),'grey');sw=lambda t:math.sin(b_(t)*r360/3*1.);c.path=lambda t:((-.28+.24*math.sin(b_(t)*.9),2.6+.20*math.cos(b_(t)*.9),0),D_(-40+38*b_(t)))
    D.Act(c,lambda t:(lambda q,b:dict(hips=(.05*q,.02,.02+.03*(.5-.5*math.cos(b*r360/1.5)),4*q,-5*q,0),chest=(6*q,7*q,-6),head=(-16,8*q,-10),L=dict(at=('r',.10,.40,1.50),el=(1,-.1,-.2),fist=.8),R=dict(at=('r',-.02,.36,1.02),el=(1,-.2,-.5),fist=.8),fL=(.10+.08*q,.10*math.sin(b*2.1),.04*max(0,math.sin(b*4.2)),14,14*max(0,-q)),fR=(-.10+.08*q,-.10*math.sin(b*2.1),.04*max(0,-math.sin(b*4.2)),-14,14*max(0,q))))(sw(t),b_(t)));c.faces=lambda t:dict(blink=.95,smile=.5,brow=.35)
    mp=P.empty((0,0,0),0,'mop');P.mesh('pole',*P.cyl(.013,.013,.05,1.62,10),P.M('mopwood',(.45,.28,.12),.5),mp);v,f=[],[];rr=random.Random(4)
    keep=dict(E._tubes);E._tubes.clear();mw=X.cloth('mopw',(.62,.60,.55),'wool')
    for i in range(46):a=i*2.4;q=.05+.07*rr.random();E.tube([(.02*math.cos(a),.02*math.sin(a),1.66),(q*math.cos(a),q*math.sin(a),1.70),((q+.05)*math.cos(a),(q+.05)*math.sin(a),1.58),((q+.055)*math.cos(a),(q+.055)*math.sin(a),1.34+.10*rr.random())],.0075,mw,5)
    v,f=E._tubes[mw.name];E._tubes.clear();E._tubes.update(keep);P.mesh('mophead',[tuple(p) for p in v],f,mw,mp)
    s.every.append((mp,lambda w_:(lambda at,yw:(tuple(V(at)+Q((0,0,1),yw)@V((-.06*1.+.10*.0,-.40,.0))),(D_(6*sw(w_)),D_(7*sw(w_)),yw),1.))(*c.path(w_))))
    n=A.Actor('nurse',(.98,2.25,0),D_(-62),'f_idle_neutral_04',2.,own=True,smooth=True);e=lambda t:ease((b_(t)-1.0)/1.6);arms_only(n,lambda t:dict(hips=(0,0,0,0,0,0),chest=(-6*e(t),0,4*e(t)),head=(-8,6*e(t),4),R=dict(at=('w',.10*(1-e(t))-.05*e(t),.10+.62*e(t),-.92+.80*e(t)),el=(.8,-.3,-.6),fist=.25,roll=60*e(t)),L=dict(at=('t',-.12,.24,-.10-.0*e(t)),el=(.9,.05,-.75),fist=.3)));n.faces=lambda t:dict(smile=.3+.6*e(t),brow=.3*e(t),blink=.12)
    s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.45;s.vig=.4;s.cam=lambda t:(lambda u:dict(loc=V((-.30+.12*u,-1.9+.55*u,1.28))+shake(t,.003),at=(.10,2.6,1.12),lens=33,focus=4.1,stop=1.8))((t-t0)/(t1-t0))
def up(s):
    """up and away: town after town, all on the same beat"""
    t0=bar(50);t1=bar(51);b_=lambda t:beat(t)-B(50);r=np.random.default_rng(7);E.world((.004,.006,.016),(.02,.018,.03),clouds=.2)
    Rk=60.;g=E.mesh_obj('land',[(-400,-400,-.35),(400,-400,-.35),(400,400,-.35),(-400,400,-.35)],[(0,1,2,3)],E.snow_mat('land',(.10,.13,.20),scale=6.,strength=2.2));area((-120,-80,160),(0,0,0),90000,(.42,.58,1.),60)
    T_=[];C_=[];S_=[];PH=[];towns=[(0,0,2.6,11000)]
    for k in range(110):
        a=r.random()*r360;q=5.5+62*r.random()**.62;sz=r.uniform(.30,1.35)*(1.6 if r.random()<.18 else 1);towns.append((q*math.cos(a),q*math.sin(a),sz,int(520*sz**1.3)+110))
    for k,(x,y,sz,n) in enumerate(towns):
        u=np.zeros(n);v=np.zeros(n);hd=r.integers(0,6,n);an=r.random(6)*3
        for h in range(6):
            m_=hd==h;q=int(m_.sum());ox,oy=r.normal(0,.36,2)*sz;uu=r.normal(0,.26,q)*sz;vv=r.normal(0,.22,q)*sz;st=(.085,.11,.14)[h%3];gx=r.random(q)<.5;free=r.random(q)<.22;uu=np.where(gx&~free,np.round(uu/st)*st+r.normal(0,.004,q),uu);vv=np.where(~gx&~free,np.round(vv/st)*st+r.normal(0,.004,q),vv);c,sn_=math.cos(an[h]),math.sin(an[h]);u[m_]=ox+uu*c-vv*sn_;v[m_]=oy+uu*sn_+vv*c
        rv=np.abs(u-.55*sz*(.30+.35*np.sin(v/sz*2.2+k)))<.055*sz+.02;keep=~rv;u,v=u[keep],v[keep];n=len(u);T_.append(np.stack([x+u,y+v,np.full(n,-.30)],1));cc=np.array([[1.,.56,.22],[1.,.72,.42],[.75,.86,1.],[1.,.35,.15]])[r.choice(4,n,p=(.55,.28,.10,.07))];C_.append(cc*(.10+1.9*r.random(n)[:,None]**5));S_.append(np.full(n,.0050*(1+.5*r.random(n))));PH.append(np.full(n,k))
    # roads between them
    for i in range(1,len(towns)):
        a=np.array(towns[i][:2]);j=min((j for j in range(i)),key=lambda j:np.hypot(*(a-np.array(towns[j][:2]))));b=np.array(towns[j][:2]);n=int(np.hypot(*(a-b))*16);u=r.random(n)[:,None];p=a*(1-u)+b*u+np.stack([np.sin(u[:,0]*5+i),np.cos(u[:,0]*4+i)],1)*.35;T_.append(np.c_[p,np.full(n,-.30)]);C_.append(np.array([[1.,.5,.2]])*(.08+.25*r.random(n)[:,None]));S_.append(np.full(n,.005));PH.append(np.full(n,i))
    Pt,Ct,St,Ph=np.concatenate(T_),np.concatenate(C_),np.concatenate(S_),np.concatenate(PH);Hz=lambda t:.9*math.exp(4.40*ease((t-t0)/(t1-t0)*.86+.03))*(1-.90*ease((t-t0-1.42)/.40))
    def lights(sh,im,z,M,ppm,t,w):
        b=b_(t);k=.55+1.9*math.exp(-4.2*(b%1));cw=np.array(sh.cam(t)['loc']);d=np.linalg.norm(Pt-cw,axis=1);W_=np.maximum(St,d*.00045);e=np.minimum(1,(St/W_))**1.1;im=im+F.paint([(Pt,Pt+np.array([[0,0,.0004]]),W_,Ct*(e*k*1.7)[:,None])],M,im.shape[1],im.shape[0],None,1.,ppm,0)
        # one small burst over every town, on the beat
        bi=int(b);u=b-bi;q=.05+.95*(1-math.exp(-3.4*u));sg=[]
        for j,(x,y,sz,n) in enumerate(towns):
            rr=np.random.default_rng(j*31+bi);m=70;a_=rr.normal(0,1,(m,3));a_/=np.linalg.norm(a_,axis=1,keepdims=True);R_=(.50+.62*sz)*q;c=np.array([x+rr.normal(0,.12),y+rr.normal(0,.12),1.0+.5*sz]);p=c+a_*R_-np.array([[0,0,.30*u*u]]);p0=c+a_*R_*.80-np.array([[0,0,.25*u*u]]);dd=np.linalg.norm(c-cw);col=np.array([[1.,.52,.16],[1.,.16,.10],[.25,1.,.35],[1.,.75,.35]][(j+bi)%4])[None]*(1-u)**1.3*3.*np.ones((m,1));sg.append((p0,p,np.full(m,max(.008,dd*.0007)),col))
        im=im+F.paint(sg,M,im.shape[1],im.shape[0],None,1.,ppm,0)
        # cloud we go through
        h=cw[2];c_=math.exp(-((math.log(h+.2)-math.log(5.))/.34)**2);H,W=im.shape[:2];n=T.smoke((H,W),(W/2,H/2),W*1.1,(.16,.17,.24),9,t*3,1.4);return im*(1-.6*c_)+n*c_*1.5
    s.after=lights;s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.35;s.glare=.2;s.cam=lambda t:(lambda h,u:dict(loc=(0+.6*u,-.55*h-.3*u,h),rot=Q((0,0,1),.35*u)@(V((0,.10*h,-h))-V((0,-.12*h,0))).to_track_quat('-Z','Y'),lens=24,focus=50,stop=11))(Hz(t),(t-t0)/(t1-t0))
def nightland(top=(.008,.016,.05),low=(.10,.05,.06),mid=(.035,.028,.055)):E.world(top,low,mid,clouds=.35)
def stars(n=900,seed=2,k=1.):
    r=np.random.default_rng(seed);a=r.random(n)*r360;e=np.arcsin(r.random(n)*.98+.02);p=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1)*4000;c=(r.random(n)**5*2.6+.12)[:,None]*np.array([[1.,.95,.9]])*k
    def f(sh,im,z,M,ppm,t,w):
        q=np.array(sh.cam(t)['loc'])+p;return im+F.paint([(q,q+1e-3,np.full(n,1.3),c)],M,im.shape[1],im.shape[0],z,1.,ppm,0)
    return f
def cowboy_hat(a,c=(.20,.11,.05)):
    ce,Mp,nu,nv,lo=X.headmap(a);m=X.cloth('hat%d'%(sum(c)*1000),c,'wool');Vs,Fc=[],[];n=40;R0=float(Mp[4].mean())+.6
    for q,z,sd in((2.05,1.2,1.),(1.62,.0,.55),(1.02,.0,.0),(1.0,1.2,0),(.94,7.5,0),(.80,10.5,0),(.45,10.2,0),(.01,9.2,0)):
        for j in range(n):p=j/n*r360;r_=R0*q;up=3.4*sd*abs(math.cos(p))**2.2;din=(1-.16*abs(math.cos(p))) if z>7 else 1;Vs.append((ce[0]+r_*math.cos(p)*din,ce[1]+.6+r_*1.12*math.sin(p),ce[2]+5.2+z+up-(1.2*(q-1.02) if sd else 0)-(1.6*math.exp(-(math.cos(p)*3)**2) if z>9 else 0)))
    for i in range(7):
        for j in range(n):Fc.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o=X.attach(a,'cowhat',Vs,Fc,m,'Head');q=o.modifiers.new('t','SOLIDIFY');q.thickness=.35
def town(s,L,rt,gain=1.05,fl=0,stand=None):
    """the same steps, somewhere else"""
    o={}
    for k,(w_,x,y,yw) in enumerate(L):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=True);o[w_]=a;D.Dancer(a,rt,late=.012*((k*7)%5),gain=gain*(.92+.05*((k*5)%5)),flip=k%4==3,seed=k+fl,swing=.10*((k*3)%3-1));a.faces=lambda t,k=k:dict(smile=.5+.12*(k%4),open=.15+.3*(.5+.5*math.sin(beat(t)*math.pi/2+k)),blink=.08,squint=.25)
    return o
def desert(s):
    """cowboys, a petrol station, and a reindeer nobody can switch off"""
    t0=bar(51);t1=bar(53);b_=lambda t:beat(t)-B(51);nightland((.010,.020,.060),(.22,.09,.06),(.06,.035,.065));sd=P.M('sand',(.46,.27,.14),.9)
    X_=np.linspace(-40,40,330);Y_=np.linspace(-14,60,300);xx,yy=np.meshgrid(X_,Y_);z=.05*np.sin(xx*1.1+np.sin(yy*.6)*1.4)*np.sin(yy*.9)+.012*np.sin(yy*9+1.6*np.sin(xx*1.3))+.5*np.clip((yy-14)/30,0,1)*np.sin(xx*.21+1)**2;n,m=len(X_),len(Y_);i=np.arange((m-1)*n).reshape(m-1,n)[:,:-1].ravel();E.mesh_obj('sand',np.stack([xx,yy,z],-1).reshape(-1,3).tolist(),np.stack([i,i+1,i+n+1,i+n],-1).tolist(),sd,smooth=True)
    r=random.Random(3);mesa=P.M('mesa',(.10,.045,.04),.95)
    for x,y,w_,h in((-150,330,120,46),(60,380,90,60),(200,340,140,40),(-20,420,60,34)):v,f=P.cyl(w_,w_*.72,0,h,14);o=P.mesh('mesa',v,f,mesa,smooth=False);o.location=(x,y,-1);o.scale=(1,.4,1)
    # the station
    wh=P.M('canopy',(.72,.70,.66),.4);rd=P.M('red',(.45,.02,.02),.35);P.box((3.2,7.5,4.4),(9.5,5.6,.5),wh,bev=.06);P.box((3.2,4.66,4.4),(9.56,.06,.34),rd);[P.box((x,7.5,2.1),(.32,.32,4.2),wh) for x in(.2,6.2)];P.box((3.2,7.5,4.13),(8.6,4.6,.03),P.M('canlight',(.1,.1,.1),.5,emit=(1.,.86,.62),es=3.2));area((3.2,7.3,4.05),(3.2,5.5,0),420,(1,.84,.60),7,4);P.box((3.2,11.6,1.6),(8,3.4,3.2),P.M('shack',(.50,.44,.34),.7));P.box((3.6,9.86,1.7),(3.6,.06,1.5),P.M('shopw',(.02,.02,.02),.2,emit=(1,.68,.36),es=1.5))
    for x in(1.6,4.8):P.box((x,7.0,.95),(.62,.42,1.7),rd,bev=.08);P.box((x,6.78,1.35),(.44,.02,.36),P.M('dial',(.1,.1,.1),.3,emit=(1,.9,.7),es=2.),bev=.01);E.ball((x,7.0,2.05),.24,P.M('pumpglobe',(.8,.8,.8),.3,emit=(1,.82,.55),es=2.5),16)
    im=P.picture('gas',620,520,lambda g,i:(g.rectangle((14,14,606,506),outline=(255,210,60),width=12),g.text((310,120),'LAST GAS',font=P.font('Anton-Regular',150),fill=(255,214,60),anchor='mm'),g.text((310,270),'BEFORE',font=P.font('ArchivoBlack-Regular',74),fill=(255,255,255),anchor='mm'),g.text((310,400),'CHRISTMAS',font=P.font('Anton-Regular',128),fill=(255,80,60),anchor='mm')),(20,26,60));P.box((-5.2,8.4,2.5),(.24,.24,5.),P.M('iron',(.012,.013,.015),.38,.6));P.panel((-5.2,8.2,4.9),3.4,2.85,P.shown('gas_m',im,2.0))
    cg=P.M('cactus',(.06,.16,.05),.7,bump=(26,.6,.03))
    for x,y,h in((-8.2,5.5,3.2),(-3.0,12,2.6),(10.8,6.2,3.6),(-13,11,3.),(15,12,3.2)):
        E.tube([(x,y,0),(x,y,h*.5),(x,y,h)],.22,cg,14,rad=lambda t:.22*(1-.12*t));E.ball((x,y,h),.20,cg,14)
        for sg,z_ in((-1,.38),(1,.52)):E.tube([(x,y,h*z_),(x+sg*.5,y,h*z_+.05),(x+sg*.62,y,h*z_+.35),(x+sg*.62,y,h*z_+.95)],.13,cg,12);E.ball((x+sg*.62,y,h*z_+.95),.13,cg,12)
        for j in range(26):a=j*.9;u=j/26;E.ball((x+.24*math.cos(a),y+.24*math.sin(a)-.02,.2+u*(h-.3)),.030,P.M('bulb%d'%(j%6),(.2,.2,.2),.3,emit=E.BULB[j%6],es=16),8)
    E.bulbs((-5.2,8.2,5.6),(-1.5,4.7,4.5),.7,20,.035);E.bulbs((-1.5,4.7,4.45),(8,4.7,4.45),.12,40,.035)
    RT=[(-99,'hips'),(B(51),'fever'),(B(52),'hips')]
    o=town(s,[('Wood_Male_01',-1.5,-.2,-6),('Female_Adult_17',-.35,-.9,2),('Male_Adult_11',.85,-.1,6),('Male_Adult_09',-2.6,1.2,-10),('Female_Adult_08',1.75,.9,10),('Business_Male_07',.25,1.4,0),('Male_Adult_16',-4.0,.3,-18)],RT)
    for k,a in enumerate(o.values()):cowboy_hat(a,((.20,.11,.05),(.55,.45,.32),(.05,.04,.035),(.30,.17,.08))[k%4]);n_=X.WOOL[(k*3)%8];X.scarf(a,n_[1],n_[0],seed=k,tail=False)
    # the reindeer
    mc=P.M('machine',(.05,.055,.06),.4,.7);P.lathe([(.001,0),(1.35,0),(1.35,.16),(1.1,.22),(.001,.22)],P.M('mat',(.40,.03,.03),.7),(4.4,1.2,0),36);P.box((4.4,1.2,.55),(.34,.34,.8),mc,bev=.04)
    buck=lambda t:(lambda b:(D_(24*math.sin(b*math.pi)),D_(9*math.sin(b*math.pi*.5)),D_(-55+58*math.sin(b*math.pi/2.)),.07*abs(math.sin(b*math.pi))))(b_(t));piv=P.empty((4.4,1.2,1.0),0,'rig');s.every.append((piv,lambda w:((4.4,1.2,1.0+buck(w)[3]),(buck(w)[0],buck(w)[1],buck(w)[2]),1.)))
    dr=P.Animal('deer',(0,0,0),0,1.18,pose=lambda t:{'L UpperArm':(-52,0,0),'R UpperArm':(-52,0,0),'L Forearm':(66,0,0),'R Forearm':(66,0,0),'L Thigh':(42,0,0),'R Thigh':(42,0,0),'Neck1':(-26,0,0),'Head':(18,0,0)});dr.root.parent=piv;dr.where=(0,.12,-.92);dr.yaw=0.;an=P.M('antler',(.30,.20,.11),.6)
    for sg in(-1,1):
        k0=P.empty((0,0,0),0,'ant');keep=dict(E._tubes);E._tubes.clear();E.tube([(0,0,0),(sg*.06,.05,.14),(sg*.17,.09,.27),(sg*.20,.05,.42)],.016,an,8);E.tube([(sg*.06,.05,.14),(sg*.08,-.05,.22)],.011,an,6);E.tube([(sg*.15,.085,.24),(sg*.26,.05,.34)],.011,an,6);v,f=E._tubes[an.name];E._tubes.clear();E._tubes.update(keep);P.mesh('antler',[tuple(p) for p in v],f,an,k0);P.on_bone(dr,k0,'Head',(sg*.04,-.02,.09))
    ns=P.empty((0,0,0),0,'nose');P.mesh('rnose',*P.ellipsoid((0,0,0),(.045,.045,.045),14),P.M('rednose',(.6,.01,.01),.2,emit=(1,.03,.02),es=4.),ns);P.on_bone(dr,ns,'Head',(0,-.265,-.115))
    ri=A.Actor('Male_Adult_12',(0,0,0),0,'m_sit_chair_idle_neutral_01',4.,own=True);cowboy_hat(ri,(.55,.45,.32));ri.root.parent=piv;ri.where=(0,.20,-.42);D.Act(ri,lambda t:(lambda b,q:dict(hips=(0,.04,-.42,0,-7*math.sin(b*math.pi*.5),-20*math.sin(b*math.pi)-4),chest=(0,9*math.sin(b*math.pi*.5),-14*math.sin(b*math.pi)),head=(0,0,10*math.sin(b*math.pi)),R=arm('w',.25+.12*math.sin(b*math.pi),-.05,.95,(.8,-.2,-.3),0.),L=dict(at=('r',.05,.30,.60),el=(1,-.2,-.2),fist=1.),fL=(.34,.10,.28,24,-10),fR=(-.34,.10,.28,-24,-10)))(b_(t),0));ri.faces=lambda t:dict(open=.85,wide=.9,brow=.9,blink=0,squint=0)
    ho=P.Animal('horse',(2.75,3.3,0),D_(-32),pose=lambda t:(lambda n_:{'Neck1':(17*n_,0,0),'Neck2':(8*n_,0,0),'Head':(12*n_,0,0),'Tail':(0,0,18*math.sin(beat(t)*math.pi)),'L UpperArm':(-16*max(0,D.down(beat(t)/2)-.6)*2.4,0,0)})(D.down(beat(t))))
    s.sky=Sky([F.Shell(bar(51)-.05,'chrys',(-90,230,110),'amber','gold',seed=41,rise=0),F.Shell(bar(52)-.03,'palm',(20,240,120),'gold',seed=42,rise=0)],power=4e6,card=False);area((-3.4,-6.0,3.0),(0,0,1.1),260,(1,.62,.34),1.8);area((4.5,-5.0,3.),(1,0,1),90,(.45,.55,1.),2);s.mid=stars();s.snow=None;s.lamps=[];s.hazeon=False;s.expo=1.4
    def cam(t):b=b_(t);u=(t-t0)/(t1-t0);dv=math.exp(-b*2.6);return dict(loc=V((-1.6+3.6*ease(u),-6.0-.4*u+6*dv,.95+.35*u+15*dv))+V((0,.10*(kick(b)-b),0))+shake(t,.007),at=(.2+1.5*ease(u),.8,1.45-1.2*dv+.12*u),lens=25,focus=6.2,stop=2.8,roll=2.5*math.sin(b*math.pi/4)+18*dv)
    s.cam=cam
def swoop(b,h=15,back=6,k=2.6):
    """every town is one dive down"""
    d=math.exp(-b*k);return V((0,-back*d*-1.,h*d)),d
def palm(p,h=6.5,lean=.9,seed=1,lights=True):
    r=random.Random(seed);tk=P.M('palmtrunk',(.13,.085,.05),.9,bump=(16,.8,.03));lf=P.M('palmleaf',(.03,.12,.03),.55);a=r.random()*r360;P_=[]
    for i in range(9):u=i/8;P_.append(V(p)+V((lean*u*u*math.cos(a),lean*u*u*math.sin(a),h*u)))
    E.tube(P_,.16,tk,10,rad=lambda t:.17-.06*t);top=P_[-1];Vs,Fc=[],[]
    for k in range(15):
        b=k/15*r360+r.uniform(-.1,.1);el=r.uniform(.15,.75);L=r.uniform(1.9,2.6);n=12;d=V((math.cos(b),math.sin(b),0));c=V((-d.y,d.x,0));pr=None
        for i in range(n+1):
            u=i/n;q=top+d*L*u*.92+V((0,0,L*(el*u-.95*u*u)));w=.34*math.sin(math.pi*min(1,u*.92+.10))
            if pr is not None:
                for sg in(-1,1):
                    k0=len(Vs);Vs+=[tuple(pr[0]),tuple(q),tuple(q+c*sg*w+V((0,0,-.16*w))+d*.12),tuple(pr[0]+c*sg*pr[1]*.86+V((0,0,-.16*w))+d*.10)];Fc.append((k0,k0+1,k0+2,k0+3))
            pr=(q,w)
    P.mesh('fronds',Vs,Fc,lf,smooth=False)
    if lights:
        for j in range(44):u=j/44;q=P_[min(7,int(u*8))].lerp(P_[min(8,int(u*8)+1)],u*8-int(u*8));b=j*.85;E.ball(q+V((.17*math.cos(b),.17*math.sin(b),0)),.034,P.M('bulb%d'%(j%6),(.2,.2,.2),.3,emit=E.BULB[j%6],es=16),8)
def sandy(x0,x1,y0,y1,fn,mat,step=.09,name='sand'):
    X_=np.arange(x0,x1,step);Y_=np.arange(y0,y1,step);xx,yy=np.meshgrid(X_,Y_);z=fn(xx,yy);H_.GROUND.append((X_[0],Y_[0],step,z,0.));n,m=len(X_),len(Y_);i=np.arange((m-1)*n).reshape(m-1,n)[:,:-1].ravel();return E.mesh_obj(name,np.stack([xx,yy,z],-1).reshape(-1,3).tolist(),np.stack([i,i+1,i+n+1,i+n],-1).tolist(),mat,smooth=True)
def coast(s):
    """a snowman made of sand, and the tide coming in"""
    t0=bar(53);t1=bar(54);b_=lambda t:beat(t)-B(53);nightland((.012,.028,.075),(.16,.10,.10),(.05,.045,.08));r=np.random.default_rng(3);sd=P.M('beach',(.50,.38,.24),.85);zf=lambda x,y:.05*np.sin(x*.7+np.sin(y*.5))*np.sin(y*.8)+.014*np.sin(x*5+np.sin(y*4))*np.sin(y*6)-.055*np.clip(y-1.5,0,40)
    sandy(-26,26,-9,16,zf,sd);w=E.water();w.location=(0,1.0,2.72);bpy.data.materials['water'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.01,.05,.06,1)
    fm=P.M('foam',(.85,.90,.92),.7)
    for k in range(4):
        n=90;Vs=[((i/n-.5)*52,.0,0) for i in range(n+1)]+[((i/n-.5)*52,.35,0) for i in range(n+1)];o=P.mesh('foam',Vs,[(i,i+1,n+2+i,n+1+i) for i in range(n)],fm);P0=np.array(Vs,np.float32)
        def wash(w_,t,o=o,k=k,P0=P0):
            p=P0.copy();ph=w_*.55+k*.9;y=6.6+k*3.6-2.1*(.5+.5*math.sin(ph))*(1 if k==0 else .7);p[:,1]=y+p[:,1]*(1.+.8*np.sin(p[:,0]*1.7+k))+.35*np.sin(p[:,0]*.55+k*2)+.12*np.sin(p[:,0]*2.3+ph*2);p[:,2]=np.maximum(-.46+.02*np.sin(p[:,0]*3),-.055*np.clip(p[:,1]-1.5,0,40)+.02);o.data.vertices.foreach_set('co',p.ravel());o.data.update()
        s.every.append(wash)
    for i,(x,y,h) in enumerate(((-7.5,-1.0,6.8),(7.2,-.4,7.4),(-11,2,6.),(11.5,1.5,6.4))):palm((x,y,-.1),h,1.2,i+2,i<2)
    E.bulbs((-7.0,-1.0,5.2),(7.0,-.4,5.4),1.3,54,.040)
    sb=P.M('sandball',(.56,.42,.26),.95,bump=(40,.6,.02));ce=(0,.6)
    for z,q in((.52,.62),(1.32,.44),(1.93,.30)):P.mesh('ball',*P.ellipsoid((ce[0],ce[1],z),(q,q,q*.94),30),sb)
    bk=P.M('shades',(.004,.004,.005),.08);[P.mesh('shade',*P.ellipsoid((sg*.115,ce[1]-.275,1.99),(.085,.035,.062),14),bk) for sg in(-1,1)];P.box((0,ce[1]-.30,2.0),(.10,.02,.02),bk);P.mesh('carrot',*P.join(([(.035*math.cos(j/8*r360),ce[1]-.27,1.90+.035*math.sin(j/8*r360)) for j in range(8)]+[(.03,ce[1]-.62,1.87)],[(j,(j+1)%8,8) for j in range(8)])),P.M('carrot',(.85,.26,.02),.5))
    dw=P.M('drift',(.32,.25,.18),.8);[E.tube([(sg*.36,ce[1],1.40),(sg*.80,ce[1]-.05,1.62),(sg*1.05,ce[1]-.05,1.98)],.028,dw,6) for sg in(-1,1)];[E.tube([(sg*.86,ce[1]-.05,1.70),(sg*1.08,ce[1]-.1,1.68)],.016,dw,6) for sg in(-1,1)]
    for z in(1.12,1.32,1.52):P.mesh('shell',*P.ellipsoid((0,ce[1]-.43+abs(z-1.32)*.12,z),(.045,.02,.045),10),P.M('shell',(.85,.80,.74),.3))
    h=P.loose_hat((0,ce[1]+.02,2.14),(D_(-6),0,D_(170)),2.3,tilt=.8);area((-3,-5,3.2),(0,.4,1.2),330,(1,.66,.36),1.8);area((4,-3.6,3.),(0,.6,1.2),120,(.45,.62,1.),2)
    names=['Male_Adult_01','Female_Adult_12','Sports_Male_04','Male_Adult_16','Female_Adult_17','Male_Adult_09','Female_Adult_08','Male_Adult_11'];o={}
    for k,n in enumerate(names):
        a0=k/8*r360;a=A.Actor(n,(0,0,0),0,idle(n,k),k*1.3,own=True);o[n]=a
        def path(t,a0=a0):q=a0-.42*b_(t)*.5;x,y=ce[0]+2.35*math.cos(q),ce[1]-.1+1.9*math.sin(q);return ((x,y,float(zf(np.array(x),np.array(y)))),math.atan2(-(ce[0]-x),(ce[1]-y))+math.pi if 0 else math.atan2(ce[0]-x,-(ce[1]-y))+(math.pi if y<ce[1]-.4 else 0))
        a.path=path;D.Dancer(a,[(-99,'step'),(B(53)+2,'fists')],gain=1.05,flip=k%2==1,seed=k,late=.01*(k%4));a.faces=lambda t,k=k:dict(smile=.7,open=.2+.2*(k%3),blink=.08,squint=.2)
    for i,(x,y,c) in enumerate(((-4.6,1.9,(.75,.10,.05)),(4.8,2.2,(.05,.35,.55)),(5.7,1.6,(.85,.60,.05)))):v,f=P.ellipsoid((0,0,0),(.27,.045,1.05),20);q=P.mesh('board',v,f,P.M('board%d'%i,c,.2));q.location=(x,y,.95);q.rotation_euler=(D_(8),D_(6-6*i),D_(14-14*i))
    s.sky=Sky([F.Shell(bar(53)-.05,'chrys',(-60,260,96),'aqua','white',seed=51,rise=0),F.Shell(bar(53.5),'willow',(70,280,110),'gold',seed=52,rise=0)],centre=(0,270,110),power=5e6);s.mid=stars();s.snow=None;s.lamps=[];s.hazeon=False;s.expo=1.4
    def cam(t):b=b_(t);u=b/4;d=math.exp(-b*3.);return dict(loc=V((-1.8+2.6*u,-5.4+5*d,1.05+.25*u+14*d))+V((0,.10*(kick(b)-b),0))+shake(t,.007),at=(.0,.8,1.35-1.*d),lens=25,focus=5.6,stop=2.8,roll=2.5*math.sin(b*math.pi/4)-16*d)
    s.cam=cam
def fish_geo():
    v,f=P.ellipsoid((0,0,0),(.26,.052,.088),20);v=[(x,y,z*(1-.25*(x>0)*x/.26)) for x,y,z in v];t=([(-.22,0,.0),(-.37,0,.105),(-.33,0,0),(-.37,0,-.105)],[(0,1,2),(0,2,3)]);d=([(.05,0,.075),(-.07,0,.145),(-.13,0,.05)],[(0,1,2)]);return P.join((v,f),t,d)
def harbour(s):
    """a line of fishermen, a line of fish, and the last man"""
    t0=bar(54);t1=bar(56);b_=lambda t:beat(t)-B(54);nightland((.010,.018,.050),(.07,.06,.07),(.03,.035,.055));w=E.water();w.location=(0,-1.,1.95);sn=E.snow_mat();wd=P.M('plank',(.16,.10,.06),.75,bump=(8,.6,.02));P.box((0,-.8,-.16),(26,5.2,.12),P.M('under',(.03,.02,.015),.9))
    for i in range(64):P.box((-12.8+i*.40,-.8,-.055+.006*math.sin(i*2.3)),(.375,5.2,.09),wd,(0,0,.004*math.sin(i*1.7)),.012)
    for i in range(8):x=-12+i*3.4;P.mesh('post',*P.cyl(.13,.12,-2,.75,14),wd).location=(x,1.72,0);P.mesh('pcap',*P.ellipsoid((x,1.72,.78),(.17,.17,.075),14),sn)
    for i,(x,y) in enumerate(((-6,.9),(-2,1.2),(3,1.0),(7.5,.6),(9,-2))):P.box((x,y,.02),(1.7,.9,.06),sn,(0,0,i*.6),.03)
    hull=[P.M('hull%d'%i,c,.4) for i,c in enumerate(((.28,.03,.02),(.02,.10,.20),(.03,.16,.09)))]
    for i,(x,y,k) in enumerate(((-6.2,6.6,1.),(1.6,7.4,1.15),(9.4,6.9,1.))):
        o=P.empty((x,y,-.75),D_(4*i-4),'boat');o.scale=(k,)*3;Vs,Fc=[],[];n=14
        for j in range(n+1):
            u=j/n*2-1;w_=1.25*(1-abs(u)**2.6)**.6*(1 if u<0 else (1-u**3*.4))+.02;zt=1.0+.55*max(0,u)**2+.16*max(0,-u)**2
            for q in range(7):a=q/6*2-1;Vs.append((u*3.4,a*w_,-.35+(zt+.35)*abs(a)**1.7))
        for j in range(n):
            for q in range(6):Fc.append((j*7+q,j*7+q+1,(j+1)*7+q+1,(j+1)*7+q))
        P.mesh('hull',Vs,Fc,hull[i],o,solid=.06);P.box((0,0,.72),(5.4,1.9,.06),wd,parent=o);P.box((-.9,0,1.5),(1.5,1.35,1.55),P.M('cabin',(.70,.68,.62),.5),bev=.06,parent=o);P.box((-.9,-.69,1.72),(1.1,.03,.55),P.M('cabw',(.02,.02,.02),.3,emit=(1,.70,.36),es=2.6),parent=o);P.box((-.9,0,2.34),(1.8,1.6,.14),sn,bev=.05,parent=o);P.mesh('mast',*P.cyl(.05,.035,.7,5.2,10),wd,o).location=(.5,0,0)
        s.every.append((o,lambda w_,x=x,y=y,i=i,k=k:((x,y,-.75+.06*math.sin(w_*1.1+i)),(D_(2.6*math.sin(w_*.9+i*2)),D_(1.6*math.sin(w_*.7+i)),D_(4*i-4)),k)))
        for a_,b2 in(((x-3.2*k,y,.65),(x+.5*k,y,4.35)),((x+.5*k,y,4.35),(x+3.2*k,y,.95))):E.bulbs(a_,b2,.25,18,.040)
    oil=P.M('oilskin',(.80,.52,.015),.24);N_=6;dx=1.18;X0=-3.35;o=[];who=['Male_Adult_03','Male_Adult_05','Male_Adult_17','Male_Adult_08','Delivery_Male_01','Business_Male_07']
    sway=lambda b:math.sin(b*r360);slap=lambda b:max(0,1-abs(((b-.02)%4)-0.)/.0001) if 0 else math.exp(-3.2*((b-.80)%4))*(1 if b>=.80 else 0)
    for k in range(N_):
        a=A.Actor(who[k],(X0+k*dx,-.35-.10*(k%2),0),D_(-4+3*(k%3)),'m_idle_neutral_0%d'%(1+k),k*1.7,own=True);c=X.coat(a,(1,1,0),'oil','wool',24,2.0);c.data.materials.clear();c.data.materials.append(oil);P.trousers(a,None,'x',mat=oil,thick=1.7);q=X.WOOL[(k*3+1)%8];X.beanie(a,q[1],q[0]);
        if k in(0,3):P.beard(a)
        last=k==N_-1
        def act(t,k=k,last=last):
            b=b_(t);h=sway(b)*(.30 if not last else .10);d=D.down(b);S_=slap(b) if last else 0;hx=lambda sg:h*sg;return dict(hips=(.05*sway(b),0,.03+.045*d,16*sway(b),-4*sway(b),4-10*S_),chest=(22*sway(b)+34*S_,3*sway(b)+8*S_,4-14*S_),head=(-10*sway(b)+40*S_,-6*sway(b)+14*S_,2-12*S_),L=dict(at=('r',.13+h,.42,1.06+.08*abs(h)),el=(1,-.3,-.5),fist=.35,roll=50),R=dict(at=('r',.13-h,.42,1.06+.08*abs(h)),el=(1,-.3,-.5),fist=.35,roll=50),fL=(W_+.03,.02,0,14,14*max(0,-sway(b))),fR=(-W_-.03,.02,0,-14,14*max(0,sway(b))))
        D.Act(a,act);a.faces=lambda t,last=last,k=k:(dict(blink=.1+.9*min(1,slap(b_(t))*1.6),open=.55*slap(b_(t)),frown=.6,brow=.3,smile=0,squint=.2) if last else dict(smile=.55+.1*(k%3),open=.15+.2*(k%2),blink=.1,squint=.25));o.append(a)
    fm=P.M('fish',(.42,.50,.56),.18,.55);g_=fish_geo();ey=P.M('fisheye',(.9,.85,.5),.1);epu=P.M('ant_pupil',(0,0,0),.1);cr=P.M('crate',(.30,.19,.10),.7)
    for q,(p,z_) in enumerate((((X0-1.5,-.35,.32),0),((X0+N_*dx+.15,-.55,.32),0))):
        for a_,b2 in(((0,-.36,0),(1.0,.04,.6)),((0,.36,0),(1.0,.04,.6)),((-.5,0,0),(.04,.76,.6)),((.5,0,0),(.04,.76,.6)),((0,0,-.2),(1.,.76,.04))):P.box((p[0]+a_[0],p[1]+a_[1],p[2]+a_[2]),b2,cr)
        r=random.Random(q)
        for j in range(9):e=P.mesh('fishq',*g_,fm);e.location=(p[0]+r.uniform(-.2,.2),p[1]+r.uniform(-.2,.2),p[2]+.12+.05*(j%4));e.rotation_euler=(D_(80+20*r.random()),r.random()*.5,r.random()*6)
    for j in range(-N_-1,9):
        e=P.empty((0,0,-9),0,'fish');P.mesh('fishm',*g_,fm,e);[P.mesh('eye',*P.ellipsoid((.185,sg*.040,.022),(.018,.010,.018),10),ey,e) for sg in(-1,1)];[P.mesh('eyep',*P.ellipsoid((.187,sg*.049,.022),(.008,.004,.008),8),epu,e) for sg in(-1,1)]
        def fly(w_,j=j):
            b=b_(w_);u=b-j;
            if u<-1 or u>N_+.9:return ((0,0,-9),(0,0,0),1.)
            k=math.floor(u);f_=u-k;e_=ease(f_);x=X0+(k+e_)*dx;y=-.35-.10*((k%2)*(1-e_)+((k+1)%2)*e_)-.44;z=1.08+.26*math.sin(f_*math.pi);rx=(k+f_)*math.pi;last=(j+N_-1)%4==1
            if k==N_-2 and last:z=1.08+(1.60-1.08)*ease(f_/.8)+.05;y=mix(y,-.35-.10-.13,ease(f_/.8));rx=(k+f_*1.2)*math.pi
            if k>=N_-1:
                if last:q=u-(N_-1)+0.;x=X0+(N_-1)*dx-.05-.25*q;y=-.62-.35*q;z=1.62-1.0*q-2.6*q*q*.9;z=max(z,.05)
                else:x=X0+(N_-1)*dx+(1.15)*ease(f_)*1.;z=1.08+.35*math.sin(f_*math.pi)-.72*ease(f_)
            return ((x,y,z),(D_(24*math.sin(w_*19+j)),0,D_(18*math.sin(u*math.pi))+0*rx),1.12)
        s.every.append((e,fly))
    P.box((X0+2.9,.9,1.4),(.12,.12,3.),P.M('iron',(.012,.013,.015),.38,.6));E.ball((X0+2.9,.9,3.0),.17,P.M('globe',(.9,.8,.6),.4,emit=(1,.62,.30),es=22),16);point((X0+2.9,.6,2.9),110,(1,.62,.32),.18)
    s.sky=Sky([F.Shell(bar(54)-.05,'chrys',(-70,250,100),'red','gold',seed=61,rise=0),F.Shell(bar(55)-.03,'kamuro',(50,260,112),'gold',seed=62,big=.85,rise=0)],centre=(0,255,105),power=5e6);area((-3.4,-6.0,3.0),(-.6,-.3,1.1),300,(1,.70,.42),1.8);area((4.6,-5.,3.),(1.5,-.3,1.2),110,(.45,.62,1.),2);s.snow=dict(n=4200,box=26.);s.lamps=[(X0+2.9,.9,3.0)];s.hazeon=False;s.expo=1.4
    def cam(t):
        b=b_(t);u=b/8;d=math.exp(-b*3.);q=ease((b-3.4)/1.3);return dict(loc=V((mix(-2.2+1.2*u,1.55,q),mix(-5.6,-3.5,q)+5*d,mix(1.25,1.52,q)+13*d))+V((0,.08*(kick(b)-b),0))+shake(t,.006),at=(mix(-1.2+.9*u,X0+(N_-1)*dx-.35,q),-.35,mix(1.12,1.38,q)-.8*d),lens=mix(29,35,q),focus=mix(5.2,3.3,q),stop=2.4,roll=2*math.sin(b*math.pi/4)+14*d)
    s.cam=cam
def penguin_mesh():
    me=bpy.data.meshes.get('penguin')
    if me:return me
    bk=P.M('pblack',(.012,.014,.02),.35);wh=P.M('pwhite',(.82,.82,.80),.5);og=P.M('porange',(.85,.33,.02),.4);v,f=P.ellipsoid((0,0,.40),(.185,.165,.40),22);v2,f2=P.ellipsoid((0,-.02,.86),(.105,.115,.125),16);v3=[(.028*math.cos(j/8*r360),-.12,.86+.022*math.sin(j/8*r360)) for j in range(8)]+[(0,-.235,.845)];f3=[(j,(j+1)%8,8) for j in range(8)];ft=[P.ellipsoid((sg*.075,-.075,.012),(.05,.095,.016),10) for sg in(-1,1)];ey=[P.ellipsoid((sg*.078,-.098,.895),(.013,.008,.013),8) for sg in(-1,1)];Va,Fa=P.join((v,f),(v2,f2),(v3,f3),*ft,*ey);me=bpy.data.meshes.new('penguin');me.from_pydata(Va,[],Fa);[me.materials.append(m) for m in(bk,wh,og)];ix=[]
    a=len(f);b=a+len(f2);c=b+len(f3);d=c+sum(len(q[1]) for q in ft)
    for i,q in enumerate(Fa):
        p=sum((V(Va[k]) for k in q),V((0,0,0)))/len(q)
        if i<a:ix.append(1 if p.y<-.055 and abs(p.x)<.15 and p.z<.72 else 0)
        elif i<b:ix.append(2 if (abs(p.x)>.075 and -.06<p.y<.05 and p.z<.87) else (1 if p.y<-.03 and p.z<.80 else 0))
        elif i<d:ix.append(2)
        else:ix.append(1)
    me.polygons.foreach_set('material_index',ix);me.polygons.foreach_set('use_smooth',[True]*len(Fa));fm=bpy.data.meshes.new('flipper');v,f=P.ellipsoid((0,0,-.19),(.022,.060,.215),12);fm.from_pydata(v,[],f);fm.materials.append(bk);fm.polygons.foreach_set('use_smooth',[True]*len(f));return me
def aurora(cam,k=1.,seed=0):
    """green light over the bottom of the world"""
    def f(sh,im,z,M,ppm,t,w):
        H,W=im.shape[:2];c=sh.cam(t);q=c['rot'] if 'rot' in c else (V(c['at'])-V(c['loc'])).to_track_quat('-Z','Y');R_=np.array(q.to_matrix());ys,xs=np.mgrid[0:H:3,0:W:3].astype(np.float32);d=np.stack([(xs-W/2)/ppm,-(ys-H/2)/ppm,-np.ones_like(xs)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);d=d@R_.T;az=np.arctan2(d[...,0],d[...,1]);el=np.arcsin(np.clip(d[...,2],-1,1));o=np.zeros(xs.shape+(3,),np.float32);b=beat(t);pul=.75+.5*D.down(b)
        for i in range(3):
            base=.20+.13*i+.07*np.sin(az*2.1+i*1.7+w*.35)+.035*np.sin(az*5.3-w*.5+i);h=el-base;ray=.55+.45*np.sin(az*38+3*np.sin(az*7+w*.6)+i*2)*np.sin(az*17-w*.8+i);e=np.where(h>0,np.exp(-h/(.12+.05*i)),np.exp(h/.018))*ray*(.6+.4*np.sin(az*3+w*.4+i*2.2));m=np.clip(h/.26,0,1)[...,None];o+=np.maximum(e,0)[...,None]*((1-m)*np.array([.05,1.,.35])+m*np.array([.45,.18,.95]))*(.42-.08*i)
        o=T.cv2.resize(o,(W,H),interpolation=T.cv2.INTER_CUBIC);sky=T.cv2.GaussianBlur((z>1200).astype(np.float32),(0,0),.8)[...,None];return im+np.maximum(o,0)*sky*k*pul
    return f
def pole(s):
    """two hundred penguins do it better"""
    t0=bar(56);t1=bar(57);b_=lambda t:beat(t)-B(56);E.world((.006,.020,.034),(.02,.05,.05),(.010,.030,.040),clouds=.2);sn=E.snow_mat();zf=lambda x,y:.10*np.sin(x*.35+1)*np.sin(y*.28)+.03*np.sin(x*1.3+np.sin(y))*np.sin(y*1.1)+.006*np.sin(x*9+3*np.sin(y*.8));sandy(-40,40,-10,60,zf,sn,.16,'ice');me=penguin_mesh();fl=bpy.data.meshes['flipper'];r=random.Random(4);n=0
    for i in range(13):
        for j in range(17):
            x=(j-8)*1.02+(i%2)*.5+r.uniform(-.10,.10);y=3.0+i*.98+r.uniform(-.08,.08)
            if n>=200 or (abs(x-6.9)<2.6 and y>9.5):continue
            n+=1;o=E.link(bpy.data.objects.new('pg',me));z=float(zf(np.array(x),np.array(y)));k=r.uniform(.93,1.08)
            def mv(w,x=x,y=y,z=z,k=k):b=b_(w);q=D.hit(b,[1,-1],.2,.16);h=.13*max(0,math.sin((b%1)*math.pi)) if b>=2 else .0;return ((x+.05*q,y,z+h),(0,-.20*q,.16*q),(k,k,k*(1-.06*D.down(b))))
            s.every.append((o,mv))
            if i<5:
                for sg in(-1,1):e=E.link(bpy.data.objects.new('fl',fl));e.parent=o;s.every.append((e,lambda w,sg=sg:((sg*.165,.0,.64),(0,-sg*D_(28+68*(.5+.5*D.hit(b_(w),[1,-1],.2,.16)*sg)),0),1.)))
    st=P.M('station',(.42,.05,.03),.45);P.box((7.0,14.5,2.3),(6.4,3.2,2.2),st,bev=.3);[P.box((x,y,.6),(.2,.2,1.5),P.M('iron',(.012,.013,.015),.38,.6)) for x in(4.6,9.4) for y in(13.4,15.6)];[P.box((x,12.88,2.5),(.8,.05,.6),P.M('stw',(.02,.02,.02),.3,emit=(1,.72,.40),es=3.),bev=.05) for x in(5.2,6.6,8.0)];P.box((7.0,14.5,3.48),(6.3,3.1,.16),sn,bev=.07);E.tube([(9.2,14.6,3.4),(9.2,14.6,7.2)],.05,P.M('iron',(.012,.013,.015),.38,.6),8);E.bulbs((4.0,12.8,3.5),(9.2,14.6,7.1),.6,34,.045)
    o={}
    for k,(w_,x,y,yw) in enumerate((('Female_Adult_04',-1.55,-.2,-6),('Male_Adult_05',-.5,-.75,2),('Male_Adult_12',.62,-.25,6),('Female_Adult_14',1.65,-.65,12))):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*2.,own=True);X.coat(a,(.85,.20,.02),'parka','puffer',22,3.0);q=X.WOOL[(k*3+3)%8];X.beanie(a,q[1],q[0],(.7,.66,.6));X.scarf(a,X.WOOL[(k*5)%8][1],X.WOOL[(k*5)%8][0],seed=k,tail=False);D.Dancer(a,[(-99,'hips'),(B(56)+2,'fistR')],late=.05*k-.02,gain=.85,flip=k%2==1,seed=k,swing=.2*(k%2));a.faces=lambda t,k=k:dict(smile=.7,open=.3,blink=.1,squint=.3)
    gl=area((0,8,16),(0,4,0),500,(.25,1.,.50),12);s.every.append(lambda w,t:setattr(gl.data,'energy',900*(.6+.6*D.down(b_(t)))));area((-3.2,-5.4,2.6),(0,-.4,1.1),190,(1,.70,.42),1.5);area((0,-6,4),(0,8,.6),260,(.7,.85,1.),5);au=aurora(None,1.05);st_=stars(700,5,.8);s.mid=lambda *q:au(q[0],st_(*q),*q[2:]);s.sky=None;s.snow=dict(n=2600,box=30.);s.lamps=[];s.hazeon=False;s.expo=1.5
    def cam(t):b=b_(t);u=b/4;d=math.exp(-b*3.);q=ease((b-1.8)/1.2);return dict(loc=V((.2+.5*u,-4.7+5*d-.6*q,1.15+1.25*q+14*d))+V((0,.08*(kick(b)-b),0))+shake(t,.006),at=(.25+.4*q,2.0+1.5*q,1.2-.1*q-.8*d),lens=26,focus=mix(4.4,8.,q),stop=3.2,roll=2*math.sin(b*math.pi/4)-14*d)
    s.cam=cam
def bare(a):
    """takes a helmet off"""
    ix=[i for i,m in enumerate(a.me.data.materials) if m and 'helmet' in m.name];bm=bmesh.new();bm.from_mesh(a.me.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in ix],context='FACES');bm.to_mesh(a.me.data);bm.free();a.me.data=a.me.data.copy();return a
# ============ 1:41 to 2:02, feel it in the air ===================================================
def curtain(s):
    """one plate, one chair, one television. The gold gets in anyway"""
    t0=bar(57);t1=bar(58);b_=lambda t:beat(t)-B(57);E.world((.01,.014,.03),(.02,.02,.03),clouds=0);sn=E.snow_mat();w1,w2=-2.3,2.7;d_=4.4;h=2.6;wp=P.M('paper_',(.30,.31,.26),.9);fl=P.M('boards',(.20,.12,.07),.35,bump=(5,.3,.01))
    E.mesh_obj('floor',[(w1,0,0),(w2,0,0),(w2,d_,0),(w1,d_,0)],[(0,1,2,3)],fl);E.mesh_obj('walls',[(w1,0,0),(w2,0,0),(w2,d_,0),(w1,d_,0),(w1,0,h),(w2,0,h),(w2,d_,h),(w1,d_,h)],[(0,3,7,4),(1,5,6,2),(4,7,6,5)],wp);Z.wall(w1,w2,0,h,[(-.62,.62,.62,2.30)],wp,0,-.22);Z.sash(-.62,.62,.62,2.30,-.30,bars=(0,1),pane=False)
    gr=X.cloth('armchair',(.16,.20,.15),'wool');o=P.empty((.55,2.0,0),D_(-62),'arm');[P.box(p,q,gr,bev=.09,parent=o) for p,q in(((0,0,.28),(.78,.76,.28)),((0,.38,.70),(.80,.22,.90)),((-.42,.0,.44),(.18,.80,.46)),((.42,.0,.44),(.18,.80,.46)))]
    P.box((-1.75,1.35,.30),(.42,.95,.58),P.M('tvstand',(.16,.09,.05),.5),(0,0,.12),.02);P.box((-1.75,1.35,.88),(.40,.86,.60),P.M('tvcase',(.03,.03,.032),.3),(0,0,.12),.05);tvm=P.M('tvglow',(.02,.02,.02),.2,emit=(.42,.60,1.),es=3.4);P.panel((-1.535,1.375,.90),.68,.46,tvm,(0,0,D_(90)+.12));tl=area((-1.45,1.4,.95),(.6,1.9,1.),60,(.42,.60,1.),.5);s.every.append(lambda w,t:setattr(tl.data,'energy',(62+22*math.sin(t*13)*math.sin(t*4.7))))
    P.box((-.35,2.75,.44),(.55,.5,.03),fl,bev=.01);[P.box((-.35+a*.22,2.75+b*.2,.22),(.03,.03,.44),fl) for a in(-1,1) for b in(-1,1)];P.lathe([(.001,0),(.07,.0),(.12,.016),(.07,.006),(.001,.006)],P.M('plate',(.75,.75,.74),.2),(-.35,2.75,.455),30);P.mesh('peas',*P.join(*[P.ellipsoid((-.35+.05*math.cos(i*2.4)*math.sqrt(i/9),2.75+.05*math.sin(i*2.4)*math.sqrt(i/9),.478),(.009,.009,.009),8) for i in range(9)]),P.M('peas_',(.10,.40,.05),.4))
    P.box((1.65,.02,1.55),(.62,.03,.48),P.M('frame',(.20,.12,.05),.4),bev=.01);P.box((1.65,.045,1.55),(.50,.03,.36),P.M('photo',(.35,.30,.24),.5))
    # a very small tree, still in its box
    P.box((-1.72,.32,.16),(.34,.34,.32),P.M('cardb',(.36,.22,.11),.8),bev=.01);[P.lathe([(.001,.18),(.05,.10),(.15-.036*i,0),(.001,.02)],P.M('fir',(.02,.10,.03),.8),(-1.72,.32,.34+.10*i),18) for i in range(3)]
    cu=P.M('hiscurtain',(.20,.055,.05),.9,sheen=.4);[setattr(Z.curtain(sg*.37,.14,.42,2.42,.72,cu,7),'name','cu') for sg in(-1,1)];rl=P.mesh('rail',*P.cyl(.014,.014,-1.05,1.05,10),P.M('brass',(.6,.42,.15),.3,1.));rl.rotation_euler=(0,D_(90),0);rl.location=(0,.14,2.45)
    a=A.Actor('man',(.60,1.98,0),D_(-62),'m_sit_chair_idle_relaxed_01',3.,own=True,smooth=True);lk=lambda b:ease((b-1.35)/.8);arms_only(a,lambda t:dict(chest=(-10*lk(b_(t)),0,4-3*lk(b_(t))),head=(-52*lk(b_(t)),4*lk(b_(t)),6-8*lk(b_(t)))));a.faces=lambda t:dict(blink=max(.2-.1*lk(b_(t)),max(0,1-abs(b_(t)-1.2)/.14)),frown=.3*(1-lk(b_(t))),brow=.5*lk(b_(t)),squint=.2)
    # gold round the edges of the cloth
    g1=area((.1,-1.2,2.6),(.0,.6,1.2),0,(1,.56,.20),.5);g2=area((-1.7,-1.0,1.9),(.6,1.2,1.5),0,(1,.60,.24),.35);e1=[P.box((sg*.775,.05,1.45),(.05,.015,1.72),P.M('leak',(.1,.05,.02),.9,emit=(1,.52,.18),es=1.)) for sg in(-1,1)];e2=P.box((0,.05,2.36),(1.5,.015,.05),bpy.data.materials['leak']);lkm=bpy.data.materials['leak'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];gl=point((0,.5,2.45),0,(1,.56,.20),.06,'leakl')
    def gold(w,t):k=(.25+1.*math.exp(-2.4*(b_(t)%1)))*ease((b_(t)-.1)/.4)*(1+.15*math.sin(t*37)*math.sin(t*11));g1.data.energy=900*k;g2.data.energy=500*k;lkm.default_value=9*k;gl.data.energy=20*k
    s.every.append(gold);s.sky=None;s.snow=None;s.hazeon=False;s.lamps=[];s.expo=1.7;s.warm=-.01;s.vig=.36
    s.cam=lambda t:(lambda u:dict(loc=V((1.75-.10*u,4.25-.35*u,1.42))+shake(t,.003),at=(-.10,.9,1.10),lens=26,focus=(.5,1.9,1.1),stop=2.8))((t-t0)/(t1-t0))
def curtain2(s):
    """he opens it. It surprises him"""
    Z.street(shop=False);t0=bar(58);t1=bar(59);b_=lambda t:beat(t)-B(58);x0,x1,z0,z1=-1.62,-.38,8.7,10.45;op=lambda b:ease((b-.55)/1.05)
    Z.room(x0-1.3,x1+1.5,z0-.95,z1+.5,.32,3.6,(.24,.25,.22),12,(.55,.66,1.),(-2.2,2.6,9.6))
    a=A.Actor('man',(-1.0,.86,z0-.52),0,'m_idle_neutral_02',1.,own=True,smooth=True);hires(a)
    def act(t):o_=op(b_(t));x=.10+.44*o_;q=1-ease((b_(t)-2.2)/1.);return dict(chest=(0,0,5-7*o_),head=(4*math.sin(t*1.1)*(1-q),0,9-13*o_),L=dict(at=('r',mix(.24,x,q),mix(.10,.36,q),mix(.86,1.36,q)),el=(1,-.3,-.6),fist=.8*q+.2),R=dict(at=('r',mix(.24,x,q),mix(.10,.36,q),mix(.86,1.36,q)),el=(1,-.3,-.6),fist=.8*q+.2))
    arms_only(a,act);a.faces=lambda t:(lambda b:dict(blink=max(.18-.14*op(b),max(0,1-abs(b-1.95)/.16)*.95),frown=.35*(1-op(b)),smile=1.65*ease((b-1.9)/1.3),open=.10*op(b)*(1-ease((b-2.2)/.8))+.07*ease((b-2.7)/.9),wide=.45*op(b)*(1-ease((b-2.4)/1.)),brow=.7*op(b),squint=.12+.34*ease((b-2.4)/1.),cheek=.9*ease((b-2.2)/1.)))(b_(t))
    cu=P.M('hiscurtain',(.20,.055,.05),.9,sheen=.4);C=[Z.curtain(0,.46,z0-.1,z1+.12,.62,cu,6) for _ in range(2)]
    for sg,c in zip((-1,1),C):s.every.append((c,lambda w,sg=sg:((-1.0+sg*(.32+.30*op(b_(w))),.46+.01*math.sin(w*3),z0-.1),(0,0,0),(1.04-.62*op(b_(w)),1+.8*op(b_(w)),1.))))
    g1=area((-2.6,-3.6,11.4),(-1.0,.7,9.85),0,(1,.56,.20),1.6);g2=area((.9,-3.0,10.8),(-1,.7,9.8),0,(1,.40,.22),1.);s.every.append(lambda w,t:[setattr(g1.data,'energy',(420+330*math.exp(-2.6*(b_(t)%2)))*(1.+.10*math.sin(t*37)*math.sin(t*11))),setattr(g2.data,'energy',240*math.exp(-2.6*((b_(t)+1)%2)))])
    s.hazeon=False;s.lamps=[];s.expo=1.35;s.warm=.03;s.light=(.35,.22,.10);s.snow=dict(n=4200,box=16.,ground=-50);s.cam=lambda t:(lambda u:dict(loc=V((-1.12+.10*u,-1.85+.75*ease(u),9.92))+shake(t,.003),at=(-1.0,.5,9.80+.045*u),lens=40+24*ease(u*1.05-.05),focus=(-1,mix(.40,.72,op(b_(t))),9.85),stop=2.2))((t-t0)/(t1-t0))
def sling(s):
    """presents, by air"""
    t0=bar(59);t1=bar(61);b_=lambda t:beat(t)-B(59);tr=t0+5.7*BEAT;s.clock=lambda t:t0+(t-t0)*.42 if t<tr else t0+(tr-t0)*.42+(t-tr)*.75
    Z.park(extra=False,back=True,moon=520);iron=bpy.data.materials['iron'];px=2.55;py=-1.9
    for sg in(-1,1):E.lamp(sg*px,py,3.7,60)
    pull=lambda w:(lambda b:mix(.9,3.15,ease(b/5.4)))( (w-t0)/.42/BEAT );rel=t0+(tr-t0)*.42
    rb=P.M('rubber',(.30,.025,.02),.5);bands=[P.mesh('band',[(0,0,0)]*(26*8),[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(25) for j in range(8)],rb) for _ in range(2)]
    def pouch(w):
        if w<rel:return py-pull(w)
        u=w-rel;return py-pull(rel)+ (pull(rel)+.9)*min(1,u/.10) if u<.10 else py+.9*math.exp(-(u-.10)*5)*math.cos((u-.10)*34)
    def stretch(w,t):
        y=pouch(w)
        for bd,sg in zip(bands,(-1,1)):
            Vs=[]
            for i in range(26):
                u=i/25;x=sg*(px*(1-u)+.34*u);yy=py*(1-u)+y*u;z=1.30-.38*u*(1 if w<rel else .3)-.08*math.sin(u*math.pi)*(1 if w<rel else math.cos((w-rel)*40)*2.);th=.030-.012*min(1,abs(y-py)/3.2)
                for j in range(8):a=j/8*r360;Vs.append((x+th*.6*math.cos(a),yy+0*u,z+th*1.5*math.sin(a)))
            bd.data.vertices.foreach_set('co',np.array(Vs,np.float32).ravel());bd.data.update()
    s.every.append(stretch);pc=P.mesh('pouch',[(x*.38,.30*(1-abs(x)**2)*-1.*0-.16*(1-x*x)-.02,z*.24) for z in(-1,0,1) for x in(-1,-.5,0,.5,1)],[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(2) for j in range(4)],P.M('leather',(.12,.05,.025),.6),solid=.012);s.every.append((pc,lambda w:((0,pouch(w),.90),(0,0,0),1.)))
    GF=[((-.16,.10,.80),(.30,.26,.24),(.30,.02,.02),(.75,.5,.12)),((.17,.12,.78),(.28,.24,.20),(.02,.12,.05),(.8,.8,.8)),((0,.05,1.02),(.26,.24,.20),(.03,.08,.30),(.8,.75,.7)),((-.02,.32,.80),(.24,.24,.24),(.55,.36,.04),(.4,.02,.02)),((.12,.30,1.00),(.20,.18,.16),(.45,.05,.22),(.8,.8,.8))];VL=[(-1.3,9.0,5.4),(1.5,9.6,5.0),(.1,10.,6.6),(-.5,8.8,4.4),(.75,9.3,6.0)]
    for i,((p,q,c,r_),v) in enumerate(zip(GF,VL)):
        o=P.present((0,0,0),q,c,r_);s.every.append((o,lambda w,p=p,v=v,i=i:((p[0],pouch(w)+p[1],p[2]),(.1*i,.05*i,.2*i),1.) if w<rel+.075 else (lambda u:((p[0]+v[0]*u,py+.5+p[1]+v[1]*u,p[2]+v[2]*u-4.9*u*u*.55),(2.2*u*(i-2),3.*u,.2*i+2.5*u),1.))(w-rel-.075)))
    TM=[('Fire_Male_06',-.50,.62,0),('Fire_Male_01',.55,.66,0),('boy',.03,.98,1),('driver',-.82,1.25,0),('works1',.92,1.30,0),('girl',-.22,1.55,1),('dad',.34,1.75,0),('cop',-.62,2.0,0)];y1=lambda w:pouch(min(w,rel))
    for k,(w_,x,dy,kid) in enumerate(TM):
        a=A.Actor(w_,(0,0,0),0,idle(w_,k),k*2.,own=True);S.dress(a,w_,{'dad':'d','boy':'h','driver':'h'}.get(w_,''),k);h=a.leg/.895;fall=lambda w:ease((w-rel-.03)/.30)
        a.path=lambda t,x=x,dy=dy,k=k:((x,y1(t)-dy-.75*ease((t-rel)/.5),0),D_(180+(6 if x<0 else -6)))
        def act(t,k=k,h=h,kid=kid,dy=dy):
            f=fall(t);j=.5+.5*math.sin(t*7+k*1.3);st=math.sin((t-t0)*8.5+k*2);g=(1-f);rch=.52 if k<2 else .56;return dict(hips=(.02*st,-.16*g-.30*f,.16*g+.36*f,0,2*st,-24*g-8*f),chest=(4*st,0,10*g-14*f),head=(5*st,0,8*g-10*f),L=dict(at=('r',(.10-.0*k)*g+.62*f,rch*g+.10*f,(.96-.06*kid)*h*g+(1.25*h)*f),el=(1,-.3,-.4),fist=.95*g),R=dict(at=('r',(.10)*g+.62*f,rch*g+.10*f,(.90-.06*kid)*h*g+(1.25*h)*f),el=(1,-.3,-.4),fist=.95*g),fL=(.16,.26+.05*st+.22*f,.02*max(0,st)*g+.30*f,8,-16),fR=(-.16,.02-.05*st+.28*f,.02*max(0,-st)*g+.22*f,-8,-10))
        D.Act(a,act);a.faces=lambda t,k=k:(lambda f:dict(angry=.5*(1-f),frown=.4*(1-f),squint=.6*(1-f),open=.25+.6*f,wide=.7*f,brow=.8*f,blink=.12*(1-f),smile=.3+.4*f))(ease((t-rel)/.12))
    # a rope of helping hands between them
    for k in range(3):
        a=A.Actor(('mom','Female_Adult_04','Male_Adult_12')[k],((3.6,-4.1,0),(-3.7,-3.6,0),(4.1,-3.0,0))[k],D_((-80,70,-70)[k]),idle(('mom','x','x')[k],k),own=True);S.dress(a,('mom','x','x')[k],'w',k+4);D.Act(a,lambda t,k=k:(lambda f:dict(hips=(0,0,.05*math.sin(t*3+k)**2,0,0,-4*f),chest=(0,0,-6*f),head=(0,0,-16*f),L=arm('w',.12,.12,mix(-.2,.95,f),(.8,.1,-.4),1.),R=arm('w',.12,.12,mix(-.25,.95,f),(.8,.1,-.4),1.)))(ease((t-rel)/.35)));a.faces=lambda t:dict(open=.5,smile=.6,brow=.5,wide=.3,blink=.05,squint=0)
    s.sky=Sky([F.Shell(bar(59)-.4,'willow',(-66,250,128),'gold',seed=71,rise=0)],power=6e6,card=False);area((-2.8,1.0,2.7),(0,-4.4,1.0),200,(1,.68,.40),1.5);area((3.2,.4,3.2),(0,-4.6,1.1),70,(.5,.66,1.),2);s.light=(.12,.10,.09);s.expo=1.35
    def cam(t):b=b_(t);w=s.clock(t);u=ease(b/5.8);y=py-pull(min(w,rel));return dict(loc=V((.95-.80*u,y+mix(2.9,2.25,u),mix(1.42,1.30,u)))+shake(t,.004+.05*max(0,.12-abs(w-rel-.06))),at=(0,y-1.1,mix(1.06,1.10,u)+max(0,w-rel)*.9),lens=mix(30,27,u),focus=(0,y-.4,1.2),stop=2.4,roll=-1.5*u)
    s.cam=cam
def poly_points(P_,n,seed=1):
    """dots along lines"""
    S_=[];
    for q in P_:
        for a,b in zip(q,q[1:]):S_.append((np.array(a,float),np.array(b,float)))
    L=np.array([np.linalg.norm(b-a) for a,b in S_]);c=np.cumsum(L)/L.sum();r=np.random.default_rng(seed);u=(np.arange(n)+r.random(n)*.6)/n;i=np.minimum(np.searchsorted(c,u),len(S_)-1);c0=np.r_[0,c][i];f=((u-c0)/(L[i]/L.sum()))[:,None];A0=np.array([S_[k][0] for k in i]);B0=np.array([S_[k][1] for k in i]);return A0*(1-f)+B0*f+r.normal(0,.006,(n,2))
def curve(*p,n=7):
    """a smooth line through points"""
    p=[np.array(q,float) for q in p];o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for k in range(n):t=k/n;o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return o+[p[-1]]
W_CHAIR=[[(-.38,0),(.30,.46)],[(.38,0),(-.30,.46)],[(-.34,.46),(.34,.46)],[(-.34,.46),(-.40,1.0)],[(.34,.46),(.40,1.0)],[(-.40,1.0),(.40,1.0)],[(-.385,.80),(.385,.80)],[(-.36,.62),(-.52,.62),(-.50,.46)],[(.36,.62),(.52,.62),(.50,.46)]]
W_DINO=[curve((-.92,.30),(-.55,.36),(-.25,.52),(.02,.70),(.18,.88),(.34,1.0),(.56,1.0),(.68,.92),(.66,.84)),[(.66,.84),(.44,.82)],[(.44,.82),(.62,.76)],curve((.62,.76),(.44,.72),(.34,.66),(.28,.50),(.20,.36),(.16,.26)),curve((-.92,.30),(-.50,.20),(-.24,.20),(-.10,.22)),curve((-.10,.24),(-.16,.12),(-.06,.02),(.06,.0)),curve((.16,.28),(.12,.14),(.20,.03),(.32,.0)),[(.30,.56),(.42,.52),(.40,.46)],[(.32,.60),(.45,.59),(.47,.53)],[(.46,.91),(.49,.93),(.50,.90),(.47,.89),(.46,.91)]]+[[(-.30+.13*i,.50+.11*i),(-.27+.13*i,.62+.10*i),(-.20+.13*i,.56+.11*i)] for i in range(4)]
def w_puppy(b):
    """four steps across the sky"""
    q=b*math.pi*2;y=.05*abs(math.sin(q));l=lambda x,ph:curve((x,.36+y),(x+.10*math.sin(q+ph),.20+y),(x+.20*math.sin(q+ph),.02+.09*max(0,math.cos(q+ph))),n=4);return [curve((-.44,.52+y),(-.20,.58+y),(.10,.57+y),(.26,.66+y),(.30,.82+y),(.44,.90+y),(.56,.82+y),(.72,.76+y),(.74,.69+y),(.60,.64+y),(.46,.60+y),(.40,.46+y),(.30,.36+y),(-.10,.34+y),(-.40,.38+y),(-.46,.46+y),(-.44,.52+y)),curve((.34,.84+y),(.24,.78+y),(.20,.62+y-.05*math.sin(q)),(.30,.62+y),(.37,.78+y)),curve((-.44,.52+y),(-.58,.68+y),(-.60+.08*math.sin(q*2),.86+y)),l(-.36,0),l(-.26,math.pi),l(.20,math.pi*.8),l(.30,math.pi*1.8),[(.51,.78+y),(.53,.80+y),(.54,.77+y),(.51,.78+y)],[(.72,.75+y),(.76,.73+y)]]
def sparkwords(P2,c,size,centre,t,t_on,t_off,col,seed=1,fade=1.1,rise=.38):
    """points that burst into place, twinkle, and rain down. P2 in units, centre in metres"""
    u=t-t_on
    if u<0:return None
    n=len(P2);r=np.random.default_rng(seed);k=1-np.exp(-u/rise*3.2);g=max(0,t-t_off);dr=r.random(n);T3=np.stack([centre[0]+P2[:,0]*size,np.full(n,float(centre[1])),centre[2]+P2[:,1]*size],1);c0=np.array(centre,float)+np.array([0,0,size*.45]);p=c0+(T3-c0)*k+r.normal(0,.35,(n,3))*np.array([1,.3,1]);p[:,2]-=(3.+9*dr)*g*g+1.2*g;p[:,0]+=1.6*g;f=np.clip(1-g/(fade*(.5+.8*dr)),0,1);tw=.55+.75*np.random.default_rng(int(t*24)*3+seed).random(n)**2;hot=2.4*math.exp(-u*7);cc=np.array(col)[None]*(tw*f*(1+hot))[:,None]*2.4;return (p,p+np.array([[0,0,-.35-2.2*g]]),np.full(n,.40),cc)
def lookers(L=None,k0=0,up=(0,225,118),cheer=()):
    """people seen from behind, looking up"""
    tg=target(up,'up');o=crowd(L or [('Male_Adult_12',-3.4,.5,176,'w'),('Female_Adult_14',-2.75,.75,186,'w'),('dad',-1.35,.3,172,'d'),('boy',-.75,.85,186,'h'),('mom',-.1,.35,184,'w'),('granny',.75,.6,176,None),('girl',1.35,.95,190,''),('driver',2.3,.4,180,'h'),('Female_Adult_17',3.1,.8,172,'w'),('Male_Adult_08',4.0,.45,184,'w'),('Female_Adult_04',-4.5,.8,170,'w'),('Male_Adult_17',5.1,.7,186,'h')],tg,k0) if not isinstance(L,dict) else L
    return o
def gifts(s):
    """what everybody wanted"""
    t0=bar(61);t1=bar(63);b_=lambda t:beat(t)-B(61);S.park();Z.area((0,-3,15),(0,-3,0),420,(.46,.62,1.),16,name='moon');tg=target((0,225,150),'up');L=[('Male_Adult_12',-3.5,.5,176,'w'),('Female_Adult_14',-2.8,.75,186,'w'),('dad',-1.45,.3,172,'d'),('boy',-.75,.85,186,'h'),('mom',-.05,.35,184,'w'),('granny',.80,.6,176,'n'),('girl',1.45,.95,190,''),('driver',2.4,.4,180,'h'),('Female_Adult_17',3.2,.8,172,'w'),('Male_Adult_08',4.1,.45,184,'w'),('Female_Adult_04',-4.6,.8,170,'w'),('Male_Adult_17',5.2,.7,186,'h')]
    pt={'dad':(0.,1.6),'boy':(2.2,2.8),'girl':(4.0,3.6),'mom':(4.4,2.6)}
    for k,(w_,x,y,yw,h) in enumerate(L):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=True);P.tracksuit(a) if h=='n' else S.dress(a,w_,h,k+3);a.look(tg,.3,.6)
        if w_ in pt:t_,d=pt[w_];D.Act(a,lambda t,t_=t_,d=d,w_=w_:(lambda e:dict(hips=(0,0,.0+.03*D.down(b_(t))*e,0,0,-3*e),chest=(0,0,-4*e),head=(0,0,-6),R=arm('w',.05+.10*(1-e),mix(.05,.55,e),mix(-.92,.62,e),(.7,.0,-.5),.9*e,point=True),L=arm('w',.12,mix(.02,.12,e),mix(-.93,.0 if w_!='girl' else .85,e),(.8,-.2,-.5),.5)))(ease((b_(t)-t_)/.5)*(1-ease((b_(t)-t_-d)/.5))))
        else:D.Act(a,lambda t,k=k:dict(hips=(.03*math.sin(b_(t)*math.pi+k),0,.01+.03*D.down(b_(t)),0,3*math.sin(b_(t)*math.pi+k),-2),chest=(0,0,-4),head=(0,0,-4)))
    CH,DN=poly_points(W_CHAIR,520,1),poly_points(W_DINO,760,2);A1,A2,A3=t0+.9*BEAT,t0+2.6*BEAT,t0+4.3*BEAT;Q1,Q2=(-88,232,84),(84,236,88);pcol=[INK_(c) for c in('gold','green','white')]
    s.sky=Sky([F.Shell(A1-.01,'cross',(-88,232,134),'gold',seed=81,big=.42,rise=0,life=1.0),F.Shell(A2-.01,'cross',(84,236,138),'green',seed=82,big=.42,rise=0,life=1.0),F.Shell(A3-.01,'cross',(-86,230,132),'white',seed=83,big=.4,rise=0,life=1.0)],power=4e6,card=True)
    def wishes(sh,im,z,M,ppm,t,w):
        sg=[]
        for p2,q,on,off,c,sd in((CH,Q1,A1,A1+2.5*BEAT,(1.,.55,.16),1),(DN,Q2,A2,A2+2.6*BEAT,(.22,1.,.30),2)):
            x=sparkwords(p2,None,112,q,t,on,off,c,sd)
            if x:sg.append(x)
        if t>A3:
            b=(t-A3)/BEAT;x=-88+40*max(0,b-.25);x_=sparkwords(poly_points(w_puppy(b),560,5),None,112,(x,230,82),t,A3,A3+3.9*BEAT,(1.,.84,.62),3)
            if x_:sg.append(x_)
        if sg:im=im+F.paint(sg,M,im.shape[1],im.shape[0],z,1.7,ppm,.0004)
        return im
    s.mid=wishes;GF=[((-.8,-4.2,1.6),(-70,226,146),A1,(.30,.02,.02),(.75,.5,.12)),((1.1,-4.0,1.5),(66,230,152),A2,(.02,.12,.05),(.8,.8,.8)),((.2,-4.4,1.4),(-60,226,150),A3,(.03,.08,.30),(.8,.75,.7)),((-1.7,-4.4,1.3),(-20,226,170),A3+.3,(.55,.36,.04),(.4,.02,.02)),((1.9,-4.6,1.4),(24,226,176),A2+.4,(.45,.05,.22),(.8,.8,.8))]
    for i,(a,b,on,c,r_) in enumerate(GF):
        o=P.present((0,0,0),(.32,.28,.24),c,r_);s.every.append((o,lambda w,a=a,b=b,on=on,i=i:(lambda u:((a[0]+(b[0]-a[0])*u**2.4*.13+(b[0]*.02)*u,a[1]+26*u**1.35+(b[1]-a[1])*.12*u**3,a[2]+7.5*u+16*u**2.2),(3.*u*(1+i*.3),4.2*u,2.*u+i),1.) if u<1 else ((0,0,-9),(0,0,0),.01))((w-(t0-.10-.10*i))/(on-t0+.10+.10*i))))
    area((-3.4,-6.4,3.2),(0,.5,1.),120,(1,.68,.42),1.6);s.expo=1.45;s.cam=lambda t:(lambda u:dict(loc=V((.35-.5*u,-7.4+1.*u,1.05+.15*u))+shake(t,.006),at=(-.5+2.*u,225,spline([(0,70),(.16,86),(1,92)],u)[0]),lens=22,focus=8.2,stop=3.2))((t-t0)/(t1-t0))
def INK_(c):return F.INK[c]
SOLO=[(-99,'fever'),(B(64),'fever'),(B(64)+4,'running'),(B(65),'rolling'),(B(65)+4,'jump'),(B(66),'egypt'),(B(66)+2,'fever')]
def party(s):
    """the circle opens"""
    t0=bar(63);t1=bar(64);circle(s,63,64);b_=lambda t:beat(t)-B(63);s.cam=lambda t:(lambda b,u:dict(loc=V((mix(3.4,.62,ease(u)),mix(-7.4,-4.05,ease(u)),mix(4.3,1.30,ease(u*1.05))))+shake(t,.010),at=(0,-1.2,mix(.9,1.30,u)),lens=mix(23,26,u),focus=(0,-1.4,1.3),stop=2.2,roll=6*(1-u)))(b_(t),(t-t0)/(t1-t0))
def teen(s):
    """he is extraordinary"""
    t0=bar(64);t1=bar(67);circle(s,64,67);b_=lambda t:beat(t)-B(64)
    def cam(t):b=b_(t);a=D_(12-118*(b/12)-6*math.sin(b*math.pi/2));d=2.72-.14*math.sin(b*math.pi/4)-.10*ease((b-6)/2)*(1-ease((b-9)/1.5));up_=ease((b-5.4)/.9)*(1-ease((b-8.2)/.8));return dict(loc=V((d*math.sin(a),-1.5-d*math.cos(a),.78+.35*math.sin(b*.5)**2-.36*up_))+V((0,0,.05*(kick(b)-b)))+shake(t,.010),at=(0,-1.5,1.16+.22*up_),lens=23,focus=(0,-1.5,1.2),stop=2.2,roll=5*math.sin(b*math.pi/6))
    s.cam=cam
def circle(s,b0,b1):
    """everybody round him"""
    S.park();t0=bar(b0);b_=lambda t:beat(t)-B(64);Z.area((0,-3,15),(0,-3,0),300,(.46,.62,1.),16,name='moon');jt=bar(65)+4*BEAT
    s.clock=(lambda t:t) if b1<65 else (lambda t:t)
    a=A.Actor('teen',(0,-1.5,0),D_(4),'m_idle_neutral_02',1.,own=True,smooth=True);D.Dancer(a,SOLO if b0>63 else [(-99,'hips')],gain=1.25,seed=3);hires(a)
    if b0==63:
        D.Act(a,lambda t:(lambda b:dict(hips=(.02,0,.012+.02*D.down(b),6,2,-1),chest=(3,0,-2),head=(24*math.sin(b*1.3),-3,-2+6*ease((b-2)/1.)),L=mixarm(dict(at=('t',-.27,.29,-.20),el=(.95,.05,-.75),fist=.8,roll=20),dict(at=('r',.24,.06,.80),el=(1,-.4,-.4),fist=.3,roll=0),ease((b-2.2)/.9)),R=mixarm(dict(at=('t',-.27,.32,-.27),el=(.95,.05,-.75),fist=.8,roll=20),dict(at=('r',.24,.06,.80),el=(1,-.4,-.4),fist=.3,roll=0),ease((b-2.2)/.9)),fL=(.13,.0,0,10,0),fR=(-.15,.05,0,-20,22*max(0,math.sin((b%1)*math.pi)))))(beat(t)-B(63)));a.faces=lambda t:dict(blink=.35-.25*ease((beat(t)-B(63)-2)/1.),frown=.3*(1-ease((beat(t)-B(63)-2.)/1.)),smile=.35*ease((beat(t)-B(63)-2.6)/1.),squint=.3)
    else:a.faces=lambda t:dict(smile=.75,open=.20+.15*math.sin(t*5),blink=.10,squint=.35,brow=.3)
    W=[('granny','n'),('dad','d'),('mom','w'),('boy','h'),('girl',''),('cop',''),('driver','h'),('he','w'),('she','w'),('works1',''),('works2',''),('nurse','hs'),('Male_Adult_10',''),('Female_Adult_12','hs'),('Male_Adult_17','h'),('Female_Adult_04','w'),('Female_Adult_17','w'),('Male_Adult_06',''),('Male_Adult_12','w'),('Female_Adult_08','w'),('Fire_Male_06',''),('Male_Adult_08','w'),('Female_Adult_14','w')]
    for k,(w_,h) in enumerate(W):
        ring=k%2 if k>11 else 0;n=12 if k<12 else 11;j=k if k<12 else k-12;an=(j+.5*(k>=12))/n*r360+.12*math.sin(k*2.3)+.26;q=(3.75 if k<12 else 5.0)+.18*math.sin(k*1.9);x,y=q*math.sin(an)*1.1,-1.5+q*math.cos(an)*.98
        if y>2.6:y=2.6
        yw=math.atan2(0-x,-( -1.5-y));p=A.Actor(w_,(x,y,0),yw+D_(8*math.sin(k)),idle(w_,k),k*1.7%9,own=True);P.tracksuit(p) if h=='n' else S.dress(p,w_,h,k+3);st=('fists','step','hips','fistR','step','wave')[k%6];D.Dancer(p,[(-99,'step' if b0==63 else st)],late=.02*((k*7)%4),gain=.62+.06*((k*5)%5),flip=k%3==1,seed=k);p.faces=lambda t,k=k:dict(smile=.7,open=.25+.4*(.5+.5*math.sin(beat(t)*math.pi/2+k)),blink=.08,squint=.2,brow=.4)
    s.sky=Sky([F.Shell(bar(61.2),'willow',(-20,250,130),'gold',seed=90,rise=0),F.Shell(bar(63)-.04,'chrys',(-60,250,122),'pink','gold',seed=91,rise=0),F.Shell(bar(64)-.04,'kamuro',(40,250,130),'gold',seed=92,rise=0),F.Shell(bar(65)-.04,'chrys',(-80,250,124),'blue','silver',seed=93,rise=0),F.Shell(bar(65.5)-.04,'chrys',(70,260,118),'violet','gold',seed=94,rise=0),F.Shell(bar(66)-.04,'palm',(-10,240,126),'gold',seed=95,rise=0),F.Shell(bar(66.5)-.04,'chrys',(-90,260,116),'red','gold',seed=96,rise=0)],power=6e6);k=area((-2.4,-5.6,4.2),(0,-1.5,1.),380,(1,.70,.44),1.2);k2=area((2.8,-5.0,3.6),(0,-1.5,1.),130,(.55,.68,1.),1.6);sp=area((0,1.4,5.2),(0,-1.5,.8),420,(1,.78,.55),.7);s.expo=1.4
def mixarm(a,b,k):
    """the arm on its way between two places"""
    return a if k<.5 else b
def typo(s):
    """the sky can't spell"""
    sky_words(s,67,67.75)
def typo3(s):
    """nobody say anything"""
    sky_words(s,68.4,69)
def letter_points(txt,n=70):
    from PIL import Image,ImageDraw
    f=P.font('ArchivoBlack-Regular',120);o=[];x=0;r=np.random.default_rng(3)
    for i,c in enumerate(txt):
        w=f.getlength(c)
        if c!=' ':
            im=Image.new('L',(int(w)+20,170),0);ImageDraw.Draw(im).text((10,140),c,font=f,fill=255,anchor='ls');m=np.asarray(im)>128;e=m&~(np.roll(m,5,0)&np.roll(m,-5,0)&np.roll(m,5,1)&np.roll(m,-5,1));ys,xs=np.where(e);pk=[]
            q=r.permutation(len(xs));t=[]
            for j in q:
                if all((xs[j]-a)**2+(ys[j]-b)**2>46 for a,b in t):t.append((xs[j],ys[j]))
                if len(t)>=n:break
            o.append((c,x+w/2,np.array([(a-10-w/2,140-b) for a,b in t],float)))
        x+=w+12
    return o,x-12
def sky_words(s,b0,b1):
    t0=bar(b0);t1=bar(b1);T_=bar(67);b_=lambda t:beat(t)-B(67);S.park();Z.area((0,-3,15),(0,-3,0),360,(.46,.62,1.),16,name='moon');tg=target((0,240,140),'up');L1,W1=letter_points('MERRY',64);L2,W2=letter_points('CHRISMTAS',64);sc=.36
    Ls=[(c,(x-W1/2)*sc,164.,p*sc,i) for i,(c,x,p) in enumerate(L1)]+[(c,(x-W2/2)*sc,108.,p*sc,i+5) for i,(c,x,p) in enumerate(L2)];iM=5+5;iT=5+6;Tsw=bar(68.25)+.9*BEAT
    PL=[('Male_Adult_12',-3.7,.4,176,'w'),('Female_Adult_14',-2.9,.7,186,'w'),('granny',-1.55,.35,178,'n'),('dad',-.75,.75,172,'d'),('mom',.1,.35,184,'w'),('teen',1.0,.65,176,''),('boy',1.7,.95,190,'h'),('girl',2.25,.7,186,''),('driver',3.1,.45,180,'h'),('Female_Adult_17',3.9,.8,172,'w'),('cop',-4.8,.8,170,''),('Male_Adult_17',4.9,.6,186,'h'),('he',-2.3,-.6,176,'w'),('Male_Adult_08',.55,-.75,184,'w'),('Female_Adult_04',2.7,-.6,180,'w')]
    for k,(w_,x,y,yw,h) in enumerate(PL):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=True);P.tracksuit(a) if h=='n' else S.dress(a,w_,h,k+3);a.look(tg,.3,.6)
        # hands on hips, frozen, until the letters sort themselves out
        D.Act(a,lambda t,k=k:(lambda b:(lambda e,j:dict(hips=(.045*(1 if k%2 else -1)*(1-e),0,.02+.02*(1-e)+.07*D.down(b)*e-.05*e*(1-D.down(b)),0,(7 if k%2 else -7)*(1-e),-3),chest=(0,(-6 if k%2 else 6)*(1-e),-6),head=(0,(9 if k%3 else -10)*(1-e)*ease((b-1.6-.1*(k%4))/.6),-4),L=HIP() if e<.35 else arm('w',.14,.08,.92,(.8,.1,-.3),1.),R=HIP() if e<.35 else arm('w',.14,.08,.92,(.8,.1,-.3),1.)))(ease((b-6.35-.05*(k%5))/.4),0))(b_(t)))
    dg=P.Animal('beagle',(-.15,-1.75,0),D_(176),pose=lambda t:(lambda e:{'Head':(-14,30*e,0),'Neck1':(-10,6*e,0),'Tail':(0,0,(30*math.sin(t*16))*(1 if b_(t)>6.3 else .15))})(ease((b_(t)-1.7)/.4)*(1-ease((b_(t)-6.3)/.3))))
    s.sky=Sky([F.Shell(bar(68)+(2.25+.30*i)*BEAT,('chrys','kamuro','chrys','kamuro')[i%4],((-1)**i*(150-14*i),262,104+34*(i%3)),('red','gold','green','blue')[i%4],'gold',seed=110+i,rise=0) for i in range(4)],power=5e6,card=False);gl=S.burst_light((0,240,140),(1.,.55,.2),50,0);s.every.append(lambda w,t:setattr(gl.data,'energy',2.6e6*ease((t-T_)/.4)))
    card_=S.card((0,245,135),150,wordcard(Ls));card_.active_material.node_tree.nodes['Emission'].inputs[1].default_value=7
    def words(sh,im,z,M,ppm,t,w):
        sg=[]
        for c,x,y,p,i in Ls:
            on=T_+(i*.105)*BEAT;u=t-on
            if u<0:continue
            e=ease((t-Tsw)/(1.35*BEAT));xx,yy,an=x,y,0.
            if i in(iM,iT):o=[q for q in Ls if q[4]==(iT if i==iM else iM)][0];xx=x+(o[1]-x)*e;yy=y+(20 if i==iM else -17)*math.sin(e*math.pi);an=(.5 if i==iM else -.5)*math.sin(e*math.pi)+.10*math.sin(t*22)*(1 if bar(68.25)<t<Tsw else 0)
            ca,sa=math.cos(an),math.sin(an);q=np.stack([p[:,0]*ca-(p[:,1]-16)*sa,p[:,0]*sa+(p[:,1]-16)*ca+16],1);n=len(q);r=np.random.default_rng(int(t*24)*5+i);k=1-math.exp(-u*9);P3=np.stack([xx+q[:,0]*k,np.full(n,240.),yy+(q[:,1]-16)*k+16],1);tw=(.55+.8*r.random(n)**2)*(1+3*math.exp(-u*8));col=np.array([[1.,.56,.18]])*tw[:,None]*2.1;sg.append((P3,P3+np.array([[0,0,-.5]]),np.full(n,.62),col));m=int(n*.5);d_=r.random(m);j=r.integers(0,n,m);P4=P3[j]+np.stack([r.normal(0,.5,m)+1.2*d_,0*d_,-9*d_**1.4],1);sg.append((P4,P4+np.array([[0,0,-.8]]),np.full(m,.24),np.array([[1.,.42,.10]])*((1-d_)*1.1)[:,None]))
        return im+F.paint(sg,M,im.shape[1],im.shape[0],z,1.6,ppm,.0003) if sg else im
    s.mid=words;area((-3.6,-6.2,3.),(0,.3,1.1),130,(1,.68,.42),1.6);s.expo=1.45;s.cam=lambda t:(lambda u:dict(loc=V((.1,-8.2+.5*u,1.25))+shake(t,.004 if b0<68 else .010),at=(0,240,90),lens=23,focus=8.,stop=3.2))((t-t0)/(t1-t0))
def wordcard(Ls):
    K=384;im=np.zeros((K,K,3),np.float32)
    for c,x,y,p,i in Ls:
        for a,b in p:u=int((x+a+150)/300*K);v=int((y+b-135+150)/300*K);im[max(0,min(K-1,v)),max(0,min(K-1,u))]+=np.array([1.,.55,.18])*3
    im=T.cv2.GaussianBlur(im,(0,0),1.);b=bpy.data.images.new('wcard',K,K,float_buffer=True);b.pixels.foreach_set(np.dstack([im,np.ones((K,K),np.float32)]).astype(np.float32).ravel());return b
def typo2(s):
    """the clipboard, the sky, the clipboard"""
    t0=bar(67.8);t1=bar(68.25);b_=lambda t:beat(t)-B(67.8);E.world();E.city();w=E.water();w.location=(0,-60,1.2);sn=E.snow_mat();E.simple('iron',(.012,.013,.015),.38,.6);dk=P.M('deck',(.10,.105,.11),.6,.3,bump=(12,.3,.01));P.box((0,-2,-.1),(14,9,.2),dk,bev=.03)
    for i in range(5):
        for j in range(3):P.lathe([(.001,0),(.17,0),(.17,.9),(.15,.9),(.15,.05)],P.M('tube%d'%(j%2),((.42,.22,.12),(.30,.05,.04))[j%2],.7),(-3.2+i*1.5+.3*j,1.0+j*.6,0),20,rot=(D_(4),D_(3-2*j),0));P.lathe([(.15,.88),(.185,.90),(.185,.93),(.15,.95)],sn,(-3.2+i*1.5+.3*j,1.0+j*.6,0),20,rot=(D_(4),D_(3-2*j),0),cap=False)
    a=A.Actor('pyro',(0,-1.5,0),D_(6),'f_idle_neutral_02',2.,own=True,smooth=True);P.hold(a,'L','board',P.cuboid((0,0,0),(23,31,.7)),P.M('clip',(.22,.11,.05),.6),(2,6,2.2));P.hold(a,'L','sheet',P.cuboid((0,-1,.5),(20.5,27,.2)),P.M('sheet',(.8,.8,.78),.8),(2,6,2.2))
    lk=lambda b:keys(b,[(0,0),(.15,0),(.42,1),(.92,1),(1.2,0),(3,0)]);arms_only(a,lambda t:(lambda q:dict(head=(-20*q,0,24-52*q),chest=(-4*q,0,6-8*q),L=dict(at=('r',.08,.36,1.14),el=(1,-.2,-.6),fist=.45,roll=70),R=dict(at=('r',.16,.38,1.10),el=(1,-.1,-.4),fist=.5)))(lk(b_(t))));a.faces=lambda t:dict(blink=.1,wide=.75*lk(b_(t)),brow=.8*lk(b_(t)),open=.32*lk(b_(t)),frown=.7*(1-lk(b_(t))),squint=.35*(1-lk(b_(t))))
    k=area((-1.6,-5.4,3.8),(0,-1.5,1.4),120,(1,.60,.24),1.6);s.every.append(lambda w_,t:setattr(k.data,'energy',120+18*math.sin(t*29)));area((2.4,-3.6,2.4),(0,-1.5,1.4),36,(.5,.66,1.),1.);s.expo=1.5;s.lamps=[];s.cam=lambda t:dict(loc=V((.25,-3.95,1.46))+shake(t,.004),at=(0,-1.5,1.42),lens=48,focus=2.35,stop=2.)
# ============ 2:02 to the end, room for one more =================================================
def yellow(a,fit=1.):
    """the coat, at last"""
    c=X.coat(a,(.62,.36,.02),'yellow','puffer',14,2.6);X.scarf(a,(.62,.57,.48),'cream',seed=9,pad=1.9);return c
def ember(s):
    """one spark, coming down"""
    t0=bar(69);t1=bar(70);b_=lambda t:beat(t)-B(69);Z.park(extra=False,moon=300);g=A.Actor('girl',(3.35,2.90,0),D_(186),'f_idle_breathe_01',2.,own=True,smooth=True);hires(g);sl=lambda t:None
    cr=lambda q:dict(at=('t',-.24,.25+.03*q,-.26-.07*q),el=(.95,.05,-.75),fist=.7,roll=20);arms_only(g,lambda t:dict(hips=(.003*math.sin(t*33),.003*math.sin(t*29),0,0,0,0),chest=(0,0,6),head=(0,0,10),L=cr(0),R=cr(1)));g.faces=blinky(0,2.2,blink=.2)
    end=V((3.19,2.80,1.02));s0=V((2.35,2.35,2.75));pos=lambda t:(lambda u:s0.lerp(end,u)+V((.13*math.sin(u*7.),.07*math.sin(u*5+1),.05*math.sin(u*9)))*max(0,1-u)**.6)(min(1,max(0,(t-t0)/(t1-t0)*1.08))**.92)
    el=point((0,0,0),0,(1,.50,.16),.01,'ember');s.every.append(lambda w,t:(setattr(el,'location',pos(t)),setattr(el.data,'energy',.9*(1+.2*math.sin(t*41)))));area((1.0,.3,2.6),(3.3,2.9,1.),16,(1,.66,.38),1.2)
    def dot(sh,im,z,M,ppm,t,w):
        p=np.array([pos(t)]);q=np.array([pos(t+.012)]);im=im+F.paint([(p,q,np.array([.0042]),np.array([[1.,.62,.24]])*26)],M,im.shape[1],im.shape[0],None,1.,ppm,0);r=np.random.default_rng(3);n=26;ph=r.random(n);T3=np.array([list(pos(t-.55*((ph[i]+t*1.3)%1))) for i in range(n)]);a=((ph+t*1.3)%1);T3+=r.normal(0,.006,(n,3))*(1+3*a[:,None]);T3[:,2]+=.02*a;return im+F.paint([(T3,T3+1e-4,np.full(n,.0011),np.array([[1.,.45,.12]])*((1-a)**2*3.)[:,None])],M,im.shape[1],im.shape[0],None,1.,ppm,0)
    s.mid=dot;s.expo=1.5;s.warm=.0;s.snow=dict(n=3000,box=10.);s.glare=.14
    def cam(t):u=(t-t0)/(t1-t0);p=pos(t);k=ease((u-.35)/.65);d=mix(.62,1.10,k);return dict(loc=p+V((-.30*d,-1.*d,.10-.02*k))+shake(t,.002),at=p.lerp(V((3.22,2.85,1.16)),k*.62),lens=50,focus=d*1.04,stop=2.0)
    s.cam=cam
def warm(s):
    """the coat comes round her from behind. She leans back"""
    t0=bar(70);t1=bar(71);b_=lambda t:beat(t)-B(70);Z.park(back=True,extra=False,moon=260);g=A.Actor('girl',(3.35,2.78,0),D_(184),'f_idle_breathe_01',3.,own=True,smooth=True,name='girl');n0=len(bpy.data.objects);y=yellow(g);hires(g);k=lambda b:ease((b+.15)/1.55);lean=lambda b:ease((b-1.9)/1.3)
    arms_only(g,lambda t:(lambda q,l:dict(hips=(0,-.035*l,0,0,0,0),chest=(0,2*l,6-9*l),head=(10*l,7*l,9-14*l),L=dict(at=('t',-.26,.25,-.30+.10*q),el=(.95,.05,-.75),fist=.7,roll=20),R=dict(at=('t',-.26,.28,-.37+.10*q),el=(.95,.05,-.75),fist=.7,roll=20)))(k(b_(t)),lean(b_(t))));g.faces=lambda t:(lambda q,l:dict(blink=max(.18,.92*ease((b_(t)-2.0)/.6)),brow=.45*q*(1-l)+.2,smile=.15*q+.55*l,open=.10*q*(1-l),frown=.35*(1-q),squint=.1))(k(b_(t)),lean(b_(t)))
    # the coat starts behind her, wide open, and closes
    me=y.data;n=len(me.vertices);P0=np.empty(n*3,np.float32);me.vertices.foreach_get('co',P0);P0=P0.reshape(-1,3).copy();cy=P0[:,1].mean();fr=np.clip((-P0[:,1]+cy+2)/8,0,1);sd=np.sign(P0[:,0]+1e-6)
    def wrap(w,t):q=1-k(b_(t));p=P0.copy();p[:,0]+=q*(sd*(4.+20*fr)*(np.abs(P0[:,0])<24)+P0[:,0]*.25);p[:,1]+=q*(9+22*fr);p[:,2]-=q*(5+5*fr);me.vertices.foreach_set('co',p.ravel());me.update()
    s.every.append(wrap);m=A.Actor('mom',(3.07,2.30,0),D_(178),'f_idle_neutral_02',2.,own=True,smooth=True);X.winter(m,4);sh_=1.02;D.Act(m,lambda t:(lambda q,l:dict(hips=(-.03*q,.03+.07*q,.13+.07*q,0,-3*q,14+5*q),chest=(-8*q,-6*q,12),head=(-6*l,-9*q-5*l,8-3*l),L=dict(at=('r',mix(.30,-.10,q),mix(.46,.50,q),mix(1.10,1.14,q)),el=(.7,-.1,-.5),fist=.3,roll=30),R=dict(at=('r',mix(.70,.45,q),mix(.40,.40,q),mix(1.12,1.18,q)),el=(1,-.2,-.4),fist=.3,roll=30)))(k(b_(t)),lean(b_(t))));m.faces=lambda t:dict(blink=.45+.4*lean(b_(t)),smile=.35+.4*lean(b_(t)),squint=.2)
    key=area((2.2,5.6,2.6),(3.35,2.7,1.25),40,(1,.64,.34),1.1);area((5.4,2.0,2.2),(3.35,2.8,1.3),12,(.45,.60,1.),.6);s.light=(.14,.10,.07);s.expo=1.45;s.warm=lambda t:-.01+.04*k(b_(t));s.snow=dict(n=5200,box=9.);s.every.append(lambda w,t:setattr(key.data,'energy',mix(34,72,k(b_(t)))))
    s.cam=lambda t:(lambda u:dict(loc=V((3.02+.10*u,4.72-.10*u,1.40))+shake(t,.0025),at=(3.36,2.72,1.31),lens=54,focus=(3.34,2.92,1.32),stop=2.0))((t-t0)/(t1-t0))
def chair(s):
    """there is one chair left"""
    t0=bar(71);t1=bar(72);b_=lambda t:beat(t)-B(71);Z.park(back=True,extra=False,moon=430);cx,cy=-.35,-1.6;o=lambda t:keys(b_(t),[(0,-.02),(.10,-.02),(.42,1.10),(.62,.97),(.85,1.),(4,1.)]);tn=lambda t:keys(b_(t),[(0,0),(1.9,0),(2.7,1),(4,1)]);ch=P.Chair((cx,cy,0),0,open=o,path=lambda t:((cx,cy,.10*max(0,math.sin((b_(t)-.08)/.4*math.pi))*(.08<b_(t)<.48)),(0,0,D_(150+44*tn(t)))));s.every.append(ch)
    a=A.Actor('dad',(-1.10,-1.42,0),D_(150),'m_idle_neutral_02',3.,own=True,smooth=True);S.dress(a,'dad','d',1);up_=lambda b:ease((b-1.15)/.6)
    def act(t):
        b=b_(t);u=up_(b);q=tn(t);st=max(0,1-abs(b-.35)/.3);return dict(hips=(.0,-.05*st,.01,6*q,0,2-4*st),chest=(8*q,0,5-6*st),head=(mix(34,16,u),0,mix(22,-1,u)-8*st),L=dict(at=('r',mix(.24,.44,q),mix(.10,.36,q),mix(.86,.92,q)),el=(1,-.4,-.5),fist=.3-.2*q,roll=60*q),R=dict(at=('r',.24,.08+.05*st,.84+.10*st),el=(1,-.5,-.4),fist=.4))
    D.Act(a,act);a.faces=lambda t:dict(wide=.8*max(0,1-abs(b_(t)-.6)/.6),brow=.6*max(0,1-abs(b_(t)-.7)/.7)+.35*tn(t),smile=.2+.55*tn(t),open=.25*max(0,1-abs(b_(t)-.6)/.5),blink=.1)
    m=A.Actor('man',(1.95,-6.15,0),D_(196),'m_idle_neutral_03',2.,own=True,smooth=True);X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);arms_only(m,lambda t:dict(chest=(0,0,3),head=(4*(1-tn(t)),0,8-9*ease((b_(t)-2.6)/.8)),L=dict(at=('r',.23,.09,.88),el=(1,-.7,-.2),fist=.6),R=dict(at=('r',.23,.09,.88),el=(1,-.7,-.2),fist=.6)));m.faces=lambda t:dict(brow=.5*ease((b_(t)-2.4)/.8),smile=.45*ease((b_(t)-3.)/.9),blink=max(.15,max(0,1-abs(b_(t)-2.35)/.16)))
    # where the lamplight ends
    E.lamp(-2.6,-3.2,3.5,40);area((-1.6,.6,2.5),(-.8,-1.5,1.),60,(1,.66,.38),1.2);area((.2,-2.6,3.4),(1.9,-6.,1.3),70,(1,.64,.36),.9);s.expo=1.5;s.lamps=[(-2.6,-3.2,3.5)];s.cam=lambda t:(lambda u,q:dict(loc=V((-.95+.30*u,1.35-.25*u,1.36))+shake(t,.003),at=(mix(-.45,.35,q),-3.2,mix(.98,1.12,q)),lens=33,focus=mix(3.0,7.6,ease((b_(t)-1.45)/.7)) if b_(t)<3.0 else 7.6,stop=1.6))((t-t0)/(t1-t0),ease((b_(t)-1.3)/1.))
def hat(s):
    """she gives him back his hat"""
    t0=bar(72);t1=bar(73);b_=lambda t:beat(t)-B(72);Z.park(back=True,extra=False,moon=420);a=A.Actor('santa',(0,-1.15,0),D_(178),'m_sit_chair_idle_relaxed_01',5.,own=True,smooth=True);P.santa_suit(a);S.camp_chair((0,-1.15,0),D_(178),S.CL['red'],1.12);on=lambda b:ease((b-.15)/1.35)
    D.Act(a,lambda t:(lambda q:dict(hips=(0,.10,0,0,0,-6),chest=(0,0,-2+3*q),head=(-6*(1-q),-4*q,2+7*q),L=dict(at=('r',.20,.40,.80),el=(1,-.2,-.4),fist=.4),R=dict(at=('r',.20,.38,.80),el=(1,-.2,-.4),fist=.4)))(on(b_(t))));a.faces=lambda t:(lambda b:dict(blink=max(.15,.95*ease((b-1.35)/.5)),smile=.25+.6*ease((b-1.2)/.8),brow=.45*(1-ease((b-1.6)/.8)),squint=.2))(b_(t))
    bx=P.M('cooler',(.03,.16,.36),.35);P.box((-.62,-1.42,.20),(.56,.36,.40),bx,bev=.04);P.box((-.62,-1.42,.42),(.60,.40,.07),P.M('coolertop',(.75,.76,.78),.35),bev=.03);g=A.Actor('girl',(-.60,-1.40,.455),D_(178-78),'f_idle_neutral_02',2.,own=True,smooth=True);yellow(g);hires(g)
    ht=P.loose_hat(scale=1.,tilt=.9);top=lambda t:headtop(a,t,.105);hp=lambda t:(lambda b:top(t0+2.5*BEAT)+V((-.10*(1-on(b)),.0,.34*(1-on(b)))) if b<2.0 else top(t))(b_(t));s.every.append((ht,lambda w:(tuple(hp(w)),(D_(-10+10*(1-on(b_(w)))),D_(-14*(1-on(b_(w)))),D_(178)),.0108)))
    def give(t):
        q=ease((b_(t)-1.75)/.7);h=hp(t);at,yw=g.where,g.yaw;out={}
        for sd,sg in(('L',1),('R',-1)):
            p=Q((0,0,1),-yw)@(h+V((.0,sg*-.0,.0))-V(at));out[sd]=(p.x,-p.y,p.z)
        l,r=out['L'],out['R'];return dict(hips=(0,.03,.0,0,0,6),chest=(0,0,6),head=(0,4,8),L=dict(at=('r',mix(l[0]+.10,.17,q),mix(l[1]-.03,.12,q),mix(l[2],.62,q)),el=(1,-.2,-.5),fist=.45*(1-q)+.2),R=dict(at=('r',-(r[0]-.10) if 0 else mix(.10-r[0],.17,q),mix(r[1]-.03,.12,q),mix(r[2],.62,q)),el=(1,-.2,-.5),fist=.45*(1-q)+.2))
    arms_only(g,give);g.faces=lambda t:dict(smile=.75,open=.12,blink=max(.12,max(0,1-abs(b_(t)-2.3)/.15)),brow=.3,squint=.2,cheek=.3);gr=A.Actor('granny',(1.02,-1.05,0),D_(170),'f_sit_chair_idle_neutral_01',2.,own=True);P.tracksuit(gr);S.camp_chair((1.02,-1.05,0),D_(170),S.CL['green']);gr.faces=blinky(2,smile=.7,squint=.3);arms_only(gr,lambda t:dict(head=(-34,0,2)))
    crowd([('he',2.35,-2.5,196,'w'),('she',2.78,-2.42,186,'w'),('Male_Adult_08',-3.0,-3.0,176,'w'),('Female_Adult_04',-3.6,-2.9,190,'w')],k0=9);gs=P.Animal('goose',(-1.35,-.35,0),D_(150),pose=lambda t:{'Head':(0,0,-20+10*math.sin(t*2))})
    key=area((-1.6,3.2,2.7),(-.1,-1.1,1.05),105,(1,.66,.38),1.2);area((3.2,.8,2.8),(0,-1.1,1.1),32,(.5,.64,1.),1.2);s.light=(.13,.10,.07);s.expo=1.5;s.cam=lambda t:(lambda u:dict(loc=V((.02+.10*u,1.72-.26*u,1.30))+shake(t,.003),at=(-.17,-1.2,1.17),lens=33,focus=(0,-1.05,1.15),stop=2.0))((t-t0)/(t1-t0))
LINE=[('he',-3.55,.95,182,'w'),('she',-3.16,.98,178,'w'),('Male_Adult_17',-5.6,1.0,176,'h'),('Female_Adult_17',-4.9,1.25,186,'w'),('cop',-2.35,.70,176,''),('mom',-1.62,.95,180,'w'),('girl',-1.18,1.30,184,'y'),('dad',-.52,.72,178,'d'),('granny',1.02,.62,180,'n'),('teen',1.72,1.0,176,''),('boy',2.25,1.45,186,'h'),('driver',2.95,.85,180,'h'),('works1',3.75,1.15,174,''),('works2',4.4,.95,184,''),('nurse',5.3,1.2,180,'hs'),('Male_Adult_12',6.2,.9,184,'w'),('Female_Adult_04',6.75,1.05,176,'w'),('Male_Adult_08',-6.6,.8,184,'w'),('Fire_Male_06',-7.4,1.1,176,''),('Female_Adult_14',7.7,1.2,184,'w')]
def line(s,tg):
    """a crooked line at the edge of the dark river"""
    o={}
    for k,(w_,x,y,yw,h) in enumerate(LINE):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,k),k*1.7%9,own=True);o[w_]=a;P.tracksuit(a) if h=='n' else yellow(a) if h=='y' else S.dress(a,w_,h,k+3)
        if tg:a.look(tg,.3,.6)
        a.faces=lambda t,k=k:dict(smile=.65,open=.25+.2*(k%3)/2,wide=.3,brow=.5,blink=.05,squint=.1)
    m=A.Actor('man',(.24,.42,0),D_(181),'m_sit_chair_idle_neutral_01',3.,own=True,smooth=True);o['man']=m;X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);P.Chair((.24,.42,0),D_(181));sa=A.Actor('santa',(-4.25,.30,0),D_(176),'m_sit_chair_idle_relaxed_01',5.,own=True);P.santa_suit(sa,hat=True);S.camp_chair((-4.25,.30,0),D_(176),S.CL['red'],1.12);o['santa']=sa
    if tg:m.look(tg,.3,.6);sa.look(tg,.3,.55)
    P.Animal('beagle',(-.98,.30,0),D_(180),pose=lambda t:{'Head':(-18,0,8*math.sin(t*2)),'Neck1':(-12,0,0),'Tail':(0,0,30*math.sin(t*13))});P.Animal('goose',(2.35,.35,0),D_(176),pose=lambda t:{'Neck1':(-8,0,0),'Head':(-22,0,10*math.sin(t*1.7))});return o
def finale():
    """the only time the sky is full"""
    T_=bar(73);r=random.Random(8);L=[F.Shell(T_-.02,'kamuro',(0,255,170),'gold',seed=200,big=1.35,rise=0),F.Shell(T_+.02,'kamuro',(-150,290,140),'gold',seed=201,big=1.1,rise=0),F.Shell(T_+.04,'kamuro',(150,290,140),'gold',seed=202,big=1.1,rise=0)]
    for i in range(30):
        t=T_+.24+i*.104;x=r.uniform(-215,215);L.append(F.Shell(t,r.choice(('chrys','peony','chrys','willow','cross','palm')),(x,r.uniform(235,330),r.uniform(80,205)),r.choice(('red','green','blue','violet','gold','lemon','pink','aqua','silver')),r.choice(('gold','white','gold','lemon')),big=r.uniform(.75,1.15),seed=210+i,rise=0))
    for i in range(3):L.append(F.Shell(T_+4*BEAT+.02*i,'kamuro',((0,-120,120)[i],250+20*i,(176,150,150)[i]),'gold',seed=260+i,big=1.3,rise=0))
    return L
def sky(s):
    """everything"""
    t0=bar(73);t1=bar(74.25);b_=lambda t:beat(t)-B(73);S.park();tg=target((0,240,150),'up');o=line(s,tg);s.sky=Sky(finale(),centre=(0,265,140),half=235,power=4.6e6,cardgain=11,gain=3.0);s.expo=lambda t:1.05+.35*math.exp(-(t-t0)*8);s.warm=.03
    for n in('boy','girl','teen','works1','works2','granny'):a=o[n];D.Act(a,lambda t,n=n:(lambda e:dict(hips=(0,0,.05*D.down(b_(t))*e,0,0,-3),chest=(0,0,-6),L=arm('w',.12,.10,mix(-.92,.95,e),(.8,.1,-.4),1.),R=arm('w',.12,.10,mix(-.92,.95,e),(.8,.1,-.4),1.)))(ease((b_(t)-.25)/.6)))
    s.cam=lambda t:(lambda u:dict(loc=V((.15,-7.2-1.9*ease(u),1.25+1.55*ease(u)))+shake(t,.007),at=(0,240,66+16*u),lens=21,focus=8.4,stop=3.2))((t-t0)/(t1-t0))
def sky2(s):
    """like he forgot how it goes"""
    t0=bar(74.25);t1=bar(75);b_=lambda t:beat(t)-B(74.25);Z.park(back=True,extra=False,moon=200);tg=target((0,60,42),'up');keep=('man','granny','dad','mom','girl','cop','teen');global LINE;L0=LINE;LINE=[q for q in LINE if q[0] in keep];o=line(s,None);LINE=L0;m,g,d=o['man'],o['granny'],o['dad'];hires(m);hires(g)
    laugh=lambda t:.5+.5*math.sin(t*19);arms_only(m,lambda t:dict(hips=(0,0,0,0,0,0),chest=(3*math.sin(t*2),0,-5+3*laugh(t)),head=(6*math.sin(t*2.3)-22,3*math.sin(t*3),-9+3*laugh(t)),L=dict(at=('r',.16,.36,.74),el=(1,-.2,-.4),fist=.4),R=dict(at=('r',.20,.38,.70),el=(1,-.2,-.4),fist=.4)));m.faces=lambda t:dict(smile=1.5,open=.22+.10*laugh(t),squint=.40,cheek=.6,blink=.10+.1*laugh(t),brow=.5)
    g.where=(.74,.24,0);g.yaw=D_(186);g.play=[(0.,'f_idle_breathe_01',1.,1.)];D.Act(g,lambda t:dict(fL=(.18,.10,0,10,0),fR=(-.20,-.12,0,-14,20),hips=(-.06,.02,.30,0,-8,20+2*laugh(t)),chest=(10,-10,8),head=(4,-6,-34+3*laugh(t)),R=dict(at=('r',.40,.24,1.02),el=(.6,-.3,-.5),fist=.4),L=dict(at=('r',.22,.12,.86),el=(1,-.4,-.4),fist=.4)));g.faces=lambda t:dict(smile=1.,open=.45,squint=.35,brow=.5,blink=.05);d.where=(-.40,.16,0);D.Act(d,lambda t:dict(fL=(.20,.12,0,14,0),fR=(-.20,-.10,0,-14,18),hips=(.05,.02,.24,0,6,18),chest=(-8,8,6),head=(-4,6,-28),L=dict(at=('r',.24,.08,.86),el=(1,-.4,-.4),fist=.4),R=dict(at=('r',.24,.08,.86),el=(1,-.4,-.4),fist=.4)));d.faces=lambda t:dict(smile=.9,open=.3,brow=.5,blink=.06,squint=.2)
    k=[area((x,5.4,3.6),(.2,.4,1.2),0,(1,.6,.25),1.4) for x in(-2.4,1.0,3.4)]
    def fl(w,t):
        for i,l in enumerate(k):
            q=t*4.4+i*.37;j=int(q);l.data.color=((1,.58,.22),(1,.22,.14),(1,.72,.40),(.35,.95,.45),(1,.55,.20),(.45,.55,1.))[(j*2+i)%6];l.data.energy=150*(.45+1.1*math.exp(-3.2*(q%1)))
    s.every.append(fl);s.light=(.30,.20,.11);s.expo=1.35;s.warm=.02;s.snow=dict(n=5200,box=10.);s.cam=lambda t:(lambda u:dict(loc=V((.10+.10*u,2.75-.22*u,1.30))+shake(t,.005),at=(.20,.40,1.27),lens=46,focus=(.24,.55,1.2),stop=2.2))((t-t0)/(t1-t0))
def caption(s,ta,tb,lines,side=-1,size=.098,col=(255,226,40)):
    """the picture stops, and an 80s caption slams in"""
    fz=ta;s.clock=lambda t:min(t,fz);H0={}
    def fl(sh,o,t,M,z):
        if t<fz:return o
        from PIL import Image,ImageDraw
        H,W=o.shape[:2];u=t-fz;k=1+1.9*math.exp(-u*26);g=o.astype(np.float32);l=g.mean(-1,keepdims=True);g=l+(g-l)*.62;g=g*np.array([1.06,.98,.92])*(.82+.9*math.exp(-u*30));yy,xx=np.mgrid[0:H,0:W];im=Image.fromarray(np.clip(g,0,255).astype(np.uint8));im=im.convert('RGBA');q=2;y=H*(.795 if len(lines)>1 else .84)
        for i,ln in enumerate(lines):
            f=P.font('Anton-Regular',int(size*H*q*(1.0 if i==0 else .62)));w=f.getlength(ln);h=int(size*H*q*1.7);t_=Image.new('RGBA',(int(w)+90*q,h),(0,0,0,0));d=ImageDraw.Draw(t_)
            for a,c in((int(.0065*H*q),(190,18,60,255)),(0,col+(255,))):d.text((45*q+a,h*.5+a),ln,font=f,fill=c,anchor='lm',stroke_width=int(.0035*H*q),stroke_fill=(12,8,18,255))
            sc=k/q;t_=t_.resize((max(1,int(t_.width*sc)),max(1,int(t_.height*sc))),Image.LANCZOS).rotate(2.6,resample=Image.BICUBIC,expand=True);cx=W*(.5);im.alpha_composite(t_,(int(cx-t_.width/2),int(y-t_.height/2))) if 0<=int(cx-t_.width/2) and t_.height<H else im.paste(t_,(int(cx-t_.width/2),int(y-t_.height/2)),t_);y+=size*H*.86
        return np.asarray(im.convert('RGB'))
    s.flat=fl
def fz(s,k0,lines,at=1.05):
    s.t0=bar(k0);caption(s,s.t0+at*BEAT,None,lines);area((-2.4,-5.9,2.9),(0,-1.6,1.1),270,(1,.68,.42),1.5);area((3.2,-5.0,2.8),(0,-1.6,1.2),80,(.55,.70,1.),2);s.expo=1.45;s.sky=Sky([F.Shell(s.t0-1.1,'kamuro',(-46,250,126),'gold',seed=300,rise=0),F.Shell(s.t0-.35,'chrys',(62,250,118),'red','gold',seed=301,rise=0)],power=6e6)
def fz1(s):
    """DAD"""
    Z.park(extra=False,moon=420);fz(s,75,['DAD','STILL CAN\'T FOLD IT BACK UP']);b_=lambda t:beat(t)-B(75);a=A.Actor('dad',(0,-1.5,0),D_(6),'m_idle_neutral_02',3.,own=True,smooth=True);S.dress(a,'dad','d',1);ch=P.Chair((.05,-2.0,.55),0,open=lambda t:.55+.35*math.sin(b_(t)*9),path=lambda t:((.05+.05*math.sin(b_(t)*8),-1.98,.42+.16*b_(t)),(D_(30+40*b_(t)),D_(18-60*b_(t)),D_(20*math.sin(b_(t)*7)))));s.every.append(ch)
    D.Act(a,lambda t:(lambda b:dict(hips=(.05*math.sin(b*8),-.06,.10,8*math.sin(b*8),-8*b,-6-8*b),chest=(10*math.sin(b*8),-10*b,4-14*b),head=(12,12*b,-16*b),L=dict(at=('r',.34+.12*b,.42,1.20+.34*b),el=(1,-.1,.1),fist=.8),R=dict(at=('r',.26,.44,.92-.12*b),el=(1,-.1,-.2),fist=.8),fL=(.22,.05,.0,20,0),fR=(-.26,-.05,.22*b,-26,10)))(b_(t)));a.faces=lambda t:dict(open=.55,wide=.8,brow=.8,frown=.5,blink=0,squint=0)
    crowd([('mom',1.55,-.7,-20,'w'),('boy',-1.6,-.5,20,'h'),('Male_Adult_17',2.7,.6,-20,'h'),('Female_Adult_17',-2.7,.5,16,'w')]);s.cam=lambda t:dict(loc=V((.15,-5.0,1.0))+shake(t,.004),at=(.05,-1.6,1.02),lens=36,focus=3.2,stop=2.4)
def fz2(s):
    """GRANDMA"""
    Z.park(extra=False,moon=420);fz(s,75.5,['GRANDMA','BANNED FROM THREE OTHER PARTIES'],1.0);b_=lambda t:beat(t)-B(75.5);a=A.Actor('granny',(0,-1.7,0),D_(-8),'f_idle_neutral_02',2.,own=True,smooth=True);P.tracksuit(a);hires(a);j=lambda b:max(0,math.sin(min(1,b/1.7)*math.pi))
    D.Act(a,lambda t:(lambda q:dict(hips=(0,0,.10-.62*q,10*q,-4*q,4),chest=(8*q,6*q,-8*q),head=(0,-8*q,-16*q),L=arm('w',.42*q+.1,.05,-.2+1.05*q,(.8,.0,-.2),0.),R=arm('w',.42*q+.1,.05,-.2+1.05*q,(.8,.0,-.2),0.),fL=(.15+.40*q,.12*q,.52*q,30,-20*q),fR=(-.15-.40*q,.12*q,.52*q,-30,-20*q)))(j(b_(t))));a.faces=lambda t:dict(open=.75,smile=1.,wide=.5,brow=.6,blink=0,squint=0)
    crowd([('cop',-2.1,-.3,18,''),('driver',2.0,-.2,-20,'h'),('Female_Adult_04',-3.2,.8,14,'w'),('Male_Adult_08',3.2,.9,-16,'w'),('nurse',.9,1.2,-6,'hs')]);s.cam=lambda t:dict(loc=V((-.2,-5.2,.70))+shake(t,.004),at=(0,-1.7,1.22),lens=32,focus=3.4,stop=2.4)
def fz3(s):
    """THE WATER WORKS"""
    Z.street(shop=False);b_=lambda t:beat(t)-B(76);caption(s,bar(76)+.95*BEAT,None,['THE WATER WORKS','ARE HELPING POLICE WITH THEIR ENQUIRIES'],size=.088);bw=[]
    for k,(w_,x) in enumerate((('works1',-.62),('works2',.62))):
        a=A.Actor(w_,(x,-1.2,0),D_(6-12*k),'m_idle_neutral_0%d'%(2+k),2.,own=True,smooth=True);D.Act(a,lambda t,k=k:(lambda q:dict(hips=(0,0,.01,0,0,0),chest=(0,0,-2),head=(0,4-8*k,-2+4*q),L=arm('w',.42,.10,mix(-.4,.46,q),(.8,.0,-.6),.05),R=arm('w',.42,.10,mix(-.4,.46,q),(.8,.0,-.6),.05)))(ease((b_(t)+.1)/.6)));a.faces=lambda t,k=k:dict(smile=.75-.5*k,brow=.8,wide=.4+.4*k,blink=.05,squint=0,o=.0)
    c=A.Actor('cop',(1.62,-1.55,0),D_(58),'m_idle_neutral_04',2.,own=True);arms_only(c,lambda t:dict(head=(-10,0,6),chest=(0,0,4),L=dict(at=('r',.08,.34,1.12),el=(1,-.2,-.6),fist=.5,roll=60),R=dict(at=('r',.05,.36,1.16),el=(1,-.2,-.5),fist=.7)))
    lb=bpy.data.images.get('label') or None;P.lathe([(.001,0),(.28,0),(.285,.45),(.285,.88),(.001,.88)],P.M('barrel',(.05,.13,.30),.35,.2),(-1.62,-1.0,0),36);P.lathe([(.29,.28),(.29,.60)],P.M('band_',(.80,.70,.45),.6),(-1.62,-1.0,0),36,cap=False)
    r_=area((-4.6,-4.2,1.9),(0,-1.2,1.2),0,(1,.05,.05),.5);bl=area((4.6,-4.0,1.9),(0,-1.2,1.2),0,(.08,.16,1.),.5);s.every.append(lambda w,t:[setattr(r_.data,'energy',700*(.12+max(0,math.sin(w*17))**2)),setattr(bl.data,'energy',1100*(.12+max(0,-math.sin(w*17))**2))]);area((0,-5.6,3.4),(0,-1.2,1.2),95,(1,.80,.62),1.4);s.hazeon=False;s.lamps=[];s.expo=1.4;s.cam=lambda t:dict(loc=V((0,-4.9,1.34))+shake(t,.004),at=(.10,-1.2,1.12),lens=34,focus=3.6,stop=2.6)
def fz4(s):
    """HE HAS A CHAIR NOW"""
    Z.park(back=True,extra=False,moon=360);b_=lambda t:beat(t)-B(76.5);caption(s,bar(76.5)+.9*BEAT,None,['HE HAS A CHAIR NOW'],size=.125);m=A.Actor('man',(0,-1.2,0),D_(178),'m_sit_chair_idle_neutral_01',3.,own=True,smooth=True);hires(m);X.coat(m,(.05,.06,.075),'slate','wool',20,1.6);X.scarf(m,(.11,.115,.125),'grey',seed=5);P.Chair((0,-1.2,0),D_(178))
    arms_only(m,lambda t:(lambda q:dict(hips=(.03*math.sin(b_(t)*6),0,0,0,0,0),chest=(6*math.sin(b_(t)*6),4*math.sin(b_(t)*6),-6),head=(0,6*math.sin(b_(t)*6),-6),L=arm('w',.30,.12,.72*q-.1,(.8,.0,-.4),1.),R=arm('w',.30,.12,.72*q-.1,(.8,.0,-.4),1.)))(ease((b_(t)+.1)/.7)));m.faces=lambda t:dict(smile=1.,open=.45,squint=.4,cheek=.6,brow=.5,blink=.05)
    for w_,x,y,yw,h in(('dad',-1.05,-1.35,170,'d'),('granny',1.0,-1.45,190,'n'),('girl',-1.75,-.95,166,'y'),('mom',-2.1,-1.7,170,'w'),('teen',1.85,-1.6,196,''),('boy',1.6,-.9,196,'h')):
        a=A.Actor(w_,(x,y,0),D_(yw),idle(w_,1),2.,own=True);P.tracksuit(a) if h=='n' else yellow(a) if h=='y' else S.dress(a,w_,h,3);D.Dancer(a,[(-99,'fists')],gain=.8,seed=len(w_));a.faces=lambda t:dict(smile=.9,open=.4,brow=.4,blink=.05,squint=.2)
    k=area((-1.8,3.4,3.),(0,-1.2,1.),190,(1,.64,.34),1.4);area((3.,1.8,2.8),(0,-1.2,1.),60,(.55,.70,1.),1.5);s.light=(.2,.14,.09);s.expo=1.45;s.cam=lambda t:dict(loc=V((0,2.35,1.16))+shake(t,.004),at=(0,-1.2,.98),lens=33,focus=3.5,stop=2.6)
def feed_image(k,seen=None):
    """an endless row of the same video"""
    from PIL import Image,ImageDraw,ImageFilter
    W,H=360,780;r=random.Random(k);base=Image.open(P.HERE+'tex/1024_ai%d.jpg'%(k%3)).convert('RGB');im=base.resize((W,H));ov=ImageDraw.Draw(im,'RGBA');T1=['this AI snowman made me CRY','AI Christmas #4,812','you won\'t BELIEVE this snowman','I asked AI for Christmas again','AI Christmas (part 97)','same snowman, but sadder'][k%6]
    ov.rectangle((0,H-210,W,H),fill=(0,0,0,90));ov.text((18,H-176),'@ai.xmas.%d'%(1000+k*37),font=P.font('Poppins-Medium',19),fill=(255,255,255,255));y=H-146
    w='';lines=[]
    for q in T1.split():
        if P.font('Poppins-Medium',23).getlength(w+' '+q)>262:lines.append(w);w=q
        else:w=(w+' '+q).strip()
    for ln in lines+[w]:ov.text((18,y),ln,font=P.font('Poppins-Medium',23),fill=(255,255,255,255));y+=30
    ov.ellipse((18,y+19,26,y+25),fill=(230,230,230,255));ov.line((25,y+22,25,y+8),fill=(230,230,230,255),width=2);ov.line((25,y+8,32,y+11),fill=(230,230,230,255),width=3);ov.text((40,y+6),'that same song',font=P.font('DMSans',18),fill=(230,230,230,255))
    for i,(t_,n) in enumerate((('\u2665','1.%dM'%r.randint(1,9)),('\u25cf\u25cf\u25cf','%dK'%r.randint(20,99)),('\u2794','%dK'%r.randint(10,90)))):
        yy=H-430+i*78;ov.ellipse((W-60,yy,W-14,yy+46),fill=(255,255,255,45))
        if i==0:ov.polygon([(W-37,yy+35),(W-51,yy+20),(W-49,yy+13),(W-43,yy+11),(W-37,yy+16),(W-31,yy+11),(W-25,yy+13),(W-23,yy+20)],fill=(255,60,90,255))
        elif i==1:[ov.ellipse((W-50+j*10,yy+19,W-44+j*10,yy+26),fill=(255,255,255,255)) for j in range(3)]
        else:ov.polygon([(W-48,yy+14),(W-24,yy+23),(W-48,yy+32),(W-43,yy+23)],fill=(255,255,255,255))
        ov.text((W-37,yy+58),n,font=P.font('Poppins-Medium',14),fill=(255,255,255,255),anchor='mm')
    ov.rounded_rectangle((14,16,120,42),8,fill=(0,0,0,110));ov.text((67,29),'AI generated',font=P.font('Poppins-Medium',13),fill=(255,255,255,220),anchor='mm');return im
def bigphone(s,parent=None):
    """a phone one can see the thumbprints on. Screen 6.6 by 14.3 centimetres, facing up its own z"""
    o=P.empty((0,0,0),0,'phone',parent);bd=P.M('phonebody',(.02,.021,.024),.22,.7);w,h,t=.0745,.156,.0082;Vs,Fc=[],[]
    def rr(w,h,r,n=8):return [(sx*(w/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in[math.radians(a0+90*i/n) for i in range(n+1)]]
    rings=[(rr(w-.003,h-.003,.0105),-t/2),(rr(w,h,.012),-t/2+.0014),(rr(w,h,.012),t/2-.0014),(rr(w-.003,h-.003,.0105),t/2)];m=len(rings[0][0])
    for p,z in rings:Vs+=[(x,y,z) for x,y in p]
    for i in range(3):
        for j in range(m):Fc.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    Fc+=[tuple(range(m))[::-1],tuple(range(3*m,4*m))];P.mesh('pbody',Vs,Fc,bd,o);sw,sh_=.0705,.1520;p=rr(sw,sh_,.0095);im=E.Live('feed');mt=P.shown('feed_m',im.im,1.5,.06);sc=E.mesh_obj('screen',[(x,y,t/2+.00025) for x,y in p],[tuple(range(len(p)))],mt,uv=[(x/sw+.5,y/sh_+.5) for x,y in p]);sc.parent=o;return o,im
def show_on(im,a):
    im.set((a.astype(np.float32)/255.)**2.2)
FEED={}
def feed_at(p):
    """the feed, scrolled to p pictures"""
    from PIL import Image
    H=1170;W=540
    for k in range(int(p),int(p)+2):
        if k not in FEED:FEED[k]=np.asarray(feed_image(k).resize((W,H),Image.LANCZOS))
    f=int((p%1)*H);return np.vstack([FEED[int(p)],FEED[int(p)+1]])[f:f+H]
def feed(s):
    """the thumb"""
    t0=0.;t1=bar(3);S.park(trees=False);a=A.Actor('teen',(0,-1.2,0),D_(14),'m_idle_neutral_02',2.,own=True,smooth=True);hires(a);o,im=bigphone(s);b_=lambda t:beat(t);fl=lambda b:sum(ease((b-k+.42)/.42) for k in range(1,9) if k in(1,2,3,4,5,6,7))
    s.every.append(lambda w,t:show_on(im,feed_at(fl(b_(t)))));ph=V((0.02,-1.60,1.235));s.every.append((o,lambda w:(tuple(ph+V((0,0,.0012*math.sin(w*2)))),(D_(52),0,D_(14)),1.)))
    def act(t):
        return dict(chest=(0,0,8),head=(0,2,24),L=dict(at=('r',.075,.375,1.150),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12),R=dict(at=('r',.085,.360,1.135),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12))
    arms_only(a,act);a.faces=blinky(0,2.6,blink=.42,squint=.1)
    th=P.empty((0,0,0),0,'thumb');sk=P.M('thumbskin',(.10,.045,.026),.42,sss=.12,bump=(900,.25,.0004));prof=[(-.050,.0098),(-.034,.0100),(-.022,.0108),(-.012,.0112),(-.004,.0100),(.003,.0076),(.0075,.0040),(.0092,.0008)];n=20;Vs=[(r_*1.12*math.cos(j/n*r360),y,r_*.86*math.sin(j/n*r360)*(1.-.18*(math.sin(j/n*r360)<0))) for y,r_ in prof for j in range(n)];P.mesh('thumb_',Vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)],sk,th,sub=1);nl=P.M('nail',(.36,.22,.17),.18);P.mesh('nail_',*P.ellipsoid((0,-.0005,.0068),(.0072,.0088,.0024),18),nl,th)
    R0=Q((0,0,1),D_(14))@Q((1,0,0),D_(52))
    def thumb(w):
        b=b_(w);k=b-math.floor(b);y=mix(-.018,.030,ease((k-.58)/.40)) if k>.55 else mix(.030,-.018,ease(k/.42));lf=.0075*(math.sin(min(1,k/.42)*math.pi) if k<.42 else 0)+.0002;p=ph+R0@V((.0185,y-.012,.0125+lf));q=R0@Q((0,0,1),D_(24+6*(y-.006)/.024))@Q((1,0,0),D_(12));return (tuple(p),tuple(q.to_euler()),1.)
    s.every.append((th,thumb));gl=area(tuple(ph+R0@V((0,0,.02))),tuple(ph+R0@V((0,0,.4))),.9,(.62,.78,1.),.07);area((-.5,-2.6,2.0),(0,-1.6,1.2),3.2,(1,.7,.44),.5);area((.6,-1.4,1.7),(0,-1.6,1.2),1.0,(.5,.66,1.),.3);s.expo=1.25;s.snow=dict(n=2600,box=5.);s.vig=.4
    def cam(t):u=(t-t0)/(t1-t0);n_=R0@V((0,0,1));up_=R0@V((0,1,0));return dict(loc=ph+n_*(.225+.05*u)-up_*(.060-.035*u)+V((.028-.02*u,0,0))+shake(t,.0008),rot=((ph+up_*(-.004+.020*u))-(ph+n_*(.225+.05*u)-up_*(.060-.035*u)+V((.028-.02*u,0,0)))).to_track_quat('-Z','Y'),lens=36,focus=.232+.05*u,stop=5.6)
    s.cam=cam
def knows(s):
    """not again"""
    t0=bar(3);t1=bar(5);b_=lambda t:beat(t)-B(3);S.park(trees=True);a=A.Actor('teen',(0,-1.2,0),D_(8),'m_idle_neutral_02',2.,own=True,smooth=True);hires(a);o,im=bigphone(s);show_on(im,feed_at(7.));ph=lambda t:V((0.0,-1.56,1.235-.0*b_(t)));a.gaze=lambda t:ph(t);s.every.append((o,lambda w:(tuple(ph(w)+V((0,0,.0012*math.sin(w*2)))),(D_(52),0,D_(8)),1.)))
    ro=lambda b:ease((b-2.0)/.8)*(1-ease((b-5.2)/.6));arms_only(a,lambda t:(lambda q:dict(chest=(0,0,8-6*q),head=(4*q,3*q,22-26*q),L=dict(at=('r',.075,.345,1.150),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12),R=dict(at=('r',.085,.330,1.135),el=(.8,-.3,-.7),fist=.55,roll=95,wrist=-12)))(ro(b_(t))));a.faces=lambda t:(lambda b,q:dict(blink=max(.06,ease((b-2.3)/.5)*(1-ease((b-5.3)/.6))),brow=.5*max(0,1-abs(b-1.6)/.6),frown=.5*q,open=.16*q,squint=.15,up=.8*max(0,1-abs(b-2.1)/.4)))(b_(t),ro(b_(t)))
    crowd([('Male_Adult_12',-1.7,1.5,160,'w'),('Female_Adult_14',-1.0,1.7,200,'w'),('Male_Adult_08',1.9,1.2,170,'w'),('boy',2.7,2.0,180,'h'),('Female_Adult_05',3.4,1.4,190,'w')]);sl=area((0,-1.62,1.27),(0,-1.22,1.62),2.6,(.42,.62,1.),.10);area((-1.8,-3.2,2.5),(0,-1.2,1.5),22,(1,.68,.42),.9);area((1.6,.4,2.4),(0,-1.2,1.6),30,(1,.60,.30),.6);s.expo=1.45
    def cam(t):u=ease((b_(t))/3.4);v=(t-t0)/(t1-t0);return dict(loc=V((.05-.04*u,mix(-1.86,-2.42,u)-.05*v,mix(1.255,1.60,u)))+shake(t,.002),at=(0,mix(-1.50,-1.2,u),mix(1.26,1.585,u)),lens=mix(38,50,u),focus=mix(.36,1.16,u)+.03*v,stop=2.2)
    s.cam=cam
def end(s):
    """up next"""
    t0=bar(77);t1=END/24;b_=lambda t:beat(t)-B(77);S.park(trees=False);fx,fy=0.,-3.;sink(fx,fy);g,za,zb=ground_snow(1.52,.0125,(-.42,.30,.5),name='near');g.location=(fx,fy,0);dawn=area((-4,6,3.),(0,-3,0),160,(1,.50,.36),3);area((3,-6,5),(0,-3,0),110,(.42,.56,1.),4);[P.Chair((x,y,0),D_(yw),S.CL[c]) for x,y,yw,c in((-.9,1.0,170,'red'),(.35,1.25,186,'green'),(1.35,.85,200,'blue'))]
    o,im=bigphone(s);o.location=(fx,fy-.02,.034);o.rotation_euler=(D_(17),D_(-4),D_(13));
    def scr(d,i):
        w,h=i.size;b=P.Image_open('tex/1024_ai0.jpg').resize((w,h));i.paste(b);v=np.asarray(i,np.float32)*.30;i.paste(__import__('PIL.Image',fromlist=['x']).fromarray(v.astype(np.uint8)));d.text((w/2,h*.30),'Up next',font=P.font('Poppins-Medium',44),fill=(255,255,255),anchor='mm');d.rounded_rectangle((w*.5-150,h*.36,w*.5+150,h*.36+300),24,fill=(150,18,30));d.text((w*.5,h*.36+120),'Christmas',font=P.font('CrimsonText-SemiBold',58),fill=(255,232,190),anchor='mm');d.text((w*.5,h*.36+182),'Lights',font=P.font('CrimsonText-SemiBold',58),fill=(255,232,190),anchor='mm');d.text((w/2,h*.67),'that same song',font=P.font('Poppins-Medium',36),fill=(255,255,255),anchor='mm');d.text((w/2,h*.715),'again',font=P.font('DMSans',30),fill=(200,200,200),anchor='mm');d.rounded_rectangle((70,h*.77,w-70,h*.77+8),4,fill=(110,110,110));d.rounded_rectangle((70,h*.77,120,h*.77+8),4,fill=(255,255,255));d.polygon([(w/2-22,h*.83-30),(w/2-22,h*.83+30),(w/2+32,h*.83)],fill=(255,255,255))
    from PIL import Image,ImageDraw
    i_=Image.new('RGB',(540,1170));scr(ImageDraw.Draw(i_),i_);show_on(im,np.asarray(i_));sl=point((fx,fy-.05,.16),.10,(.70,.82,1.),.05,'scr')
    ht=P.loose_hat(scale=.62,tilt=.9);dn=lambda t:ease((b_(t)-1.55)/1.35);hp=lambda t:V((fx+.02,fy+.01+.02*(1-dn(t)),.045+.36*(1-dn(t))));s.every.append((ht,lambda w:(tuple(hp(w)),(D_(16*(1-dn(w))+8),D_(10*(1-dn(w))),D_(200)),.0066)));s.every.append(lambda w,t:setattr(sl.data,'energy',.10*(1-dn(t))))
    a=A.Actor('girl',(fx+.10,fy+.62,0),D_(4),'f_crouch_idle',2.,own=True,smooth=True);yellow(a)
    def give(t):
        q=ease((b_(t)-3.0)/.9);h=hp(t);p=Q((0,0,1),-a.yaw)@(h-V(a.where));return dict(chest=(0,0,20-10*q),head=(0,0,10),L=dict(at=('r',mix(p.x+.075,.2,q),mix(-p.y-.02,.2,q),mix(p.z+.02,.5,q)),el=(1,-.2,.2),fist=.4),R=dict(at=('r',mix(.075-p.x,.2,q),mix(-p.y-.02,.2,q),mix(p.z+.02,.5,q)),el=(1,-.2,.2),fist=.4))
    arms_only(a,give);s.expo=1.45;s.snow=dict(n=2600,box=5.);bk=lambda t:ease((t-(bar(77)+3.3*BEAT))/.55)
    def flat(sh,o,t,M,z):
        k=bk(t);o=o.astype(np.float32)*(1-k);H,W=o.shape[:2];e=ease((t-(bar(77)+5.1*BEAT))/.8);e2=ease((t-(bar(77)+6.9*BEAT))/.8)
        if e>0:m=letters('Merry Christmas',W,H,.105,track=.02,y=.50);gl=T.cv2.GaussianBlur(m,(0,0),H*.012);o=o+((m+gl*.25)*e)[...,None]*np.array([255.,232.,196.])
        if e2>0:m=letters('made with AI, one tired song and a folding chair',W,H,.036,'DMSans',.02,.60);o=o+(m*e2)[...,None]*np.array([176.,160.,138.])
        return np.clip(o,0,255).astype(np.uint8)
    s.flat=flat;s.cam=lambda t:(lambda u:dict(loc=V((fx-.05+.03*u,fy-.40+.03*u,.42-.02*u))+shake(t,.0006),at=(fx+.005,fy+.0,.034),lens=58,focus=.56,stop=6.))(min(1,(t-t0)/2.))
    s.black=lambda f:bk(f/24)>=1.
exec(compile(open(P.HERE+'takes.py').read(),P.HERE+'takes.py','exec'))
