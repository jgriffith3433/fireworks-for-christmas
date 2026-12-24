# dance80.py : the steps. A whole body is worked out from where the hips, hands and feet should be on each beat,
# starting from recorded movement, so that nobody ever stands like a doll
import math,random,json
import numpy as np
from mathutils import Quaternion as Q,Vector as V
import actor as A
T0,BEAT=.3886,.44836                     # the song: when beat 0 falls, and how long a beat is
beat=lambda t:(t-T0)/BEAT
bar=lambda k:T0+(k-1)*BEAT*4             # when bar k starts
X,F,Z=V((1,0,0)),V((0,-1,0)),V((0,0,1))  # to the person's left, forward, up
rad=math.radians
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
def down(b):return (.5+.5*math.cos(b*math.tau))**.85          # 1 on the beat
def hit(b,keys,hold=.06,over=.0):
    hold=min(hold,.12);over=0.
    """goes from one position to the next, arrives exactly on the beat, and swings through a little"""
    k=math.floor(b);u=b-k;n=len(keys);a,c,p=keys[k%n],keys[(k+1)%n],keys[(k-1)%n];e=ease((u-hold)/(1-hold));o=over*math.exp(-4.5*u)*math.sin(u*10.)*(1-e)
    f=lambda a,c,p:a+(c-a)*e+(a-p)*o
    return tuple(f(*z) for z in zip(a,c,p)) if isinstance(a,(tuple,list)) else f(a,c,p)
class Rig:
    def __init__(s,a):
        B=a.arm.data.bones;s.a=a;s.n=[b.name.replace('Bip01 ','') for b in B];s.i={n:k for k,n in enumerate(s.n)};s.p=[s.i[b.parent.name.replace('Bip01 ','')] if b.parent else -1 for b in B];s.R=[];s.t=[]
        for b in B:
            m=(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local;s.R.append(m.to_quaternion());s.t.append(m.to_translation()*.01)
        s.key=[s.i[n] for n in('Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0')];s.key.sort()
        d=lambda u,v:(B['Bip01 '+u].head_local-B['Bip01 '+v].head_local).length*.01
        s.up,s.fo=d('L UpperArm','L Forearm'),d('L Forearm','L Hand');s.th,s.ca=d('L Thigh','L Calf'),d('L Calf','L Foot');s.foot=d('L Foot','L Toe0')
        f=lambda c,fr,side:{k:q for k,q in zip(s.n,a.raw((0,c,fr/30.,1),0)[0]) if k.startswith(side+' Finger')}
        s.fist={'R':f('f_cheer_01',61,'R'),'L':f('f_cheer_01',62,'L')};s.open={'L':f('m_crouch_gestic',138,'L'),'R':f('m_crouch_gestic',241,'R')}
    def fk(s,q,l,r):
        W,P=[None]*len(s.n),[None]*len(s.n)
        for k in s.key:
            p=s.p[k];L=Q(q[k])
            if p<0:W[k]=r@s.R[k]@L;P[k]=l+r@s.t[k]
            else:W[k]=W[p]@s.R[k]@L;P[k]=P[p]+W[p]@s.t[k]
        return W,P
def frame3(u,h):
    """an orientation from a direction and a hinge"""
    from mathutils import Matrix
    w=u.cross(h).normalized();h=w.cross(u).normalized();return Matrix((u,h,w)).transposed().to_quaternion()
def eul(pitch=0,roll=0,yaw=0):
    """pitch: bow forward, roll: lean to the person's left, yaw: turn to the person's left"""
    return Q(Z,rad(yaw))@Q(F,rad(roll))@Q(X,rad(pitch)) if 0 else Q(Z,rad(yaw))@Q(V((0,1,0)),rad(roll))@Q(X,rad(pitch))
def solve(a,q,l,r,P):
    """P: hips=(side,forward,down,yaw,roll,pitch) chest=(yaw,roll,pitch) head=(yaw,roll,pitch) L/R=arm, fL/fR=foot"""
    g=a.rig;k=a.leg/.895;i=g.i;l=V(l);r=Q(r);q=q.copy();W0,P0=g.fk(q,l,r);h=P.get('hips',(0,0,0,0,0,0));l1=l+(X*h[0]+F*h[1]-Z*h[2])*k;dq=eul(h[5],h[4],h[3]);r1=dq@r
    feet={}
    for s,sg in(('L',1),('R',-1)):
        f=P.get('f'+s);A0=P0[i[s+' Foot']];T0_=P0[i[s+' Toe0']]
        if f is None:f=(sg*(A0.x*sg)/k,-A0.y/k,0,0,0)
        sd,fw,up,yaw,heel=f;D=Q(Z,rad(yaw));fl=(T0_-A0);fd=D@V((0,-1,0));base=V((sd*k,-fw*k,.0));toe=base+fd*g.foot*.82;hr=rad(heel);an=toe+Z*(.028*k+up*k)-fd*math.cos(hr)*g.foot*.80+Z*(math.sin(hr)*g.foot*.80+.072*k*math.cos(hr));feet[s]=(an,D,hr,fd)
    # never pull a leg longer than it is
    for _ in range(3):
        for s in 'LR':
            w=r1@g.R[0]@Q(q[0]);pv=l1+r1@g.t[0];sp=i['Spine'];wS=w@g.R[sp]@Q(q[sp]);pS=pv+w@g.t[sp];hj=pS+wS@g.t[i[s+' Thigh']];an=feet[s][0];d=hj-an;L=(g.th+g.ca)*.993
            if d.length>L:
                hz=math.sqrt(max(L*L-d.x**2-d.y**2,.01));l1.z-=max(0,d.z-hz)
    W,Pp=g.fk(q,l1,r1);c=P.get('chest',(0,0,0));cq=eul(c[2],c[1],c[0]);un=(dq.inverted() if P.get('level',.0) else Q())
    if P.get('level'):un=Q().slerp(dq.inverted(),P['level'])
    tot=cq@un
    def put(n,Wd):
        kk=i[n];p=g.p[kk];q[kk]=tuple((W[p]@g.R[kk]).inverted()@Wd);
    for n,f in(('Spine1',.45),('Spine2',.55)):
        W,Pp=g.fk(q,l1,r1);put(n,Q().slerp(tot,f)@W[i[n]])
    W,Pp=g.fk(q,l1,r1);hd=P.get('head',(0,0,0));hq=eul(hd[2],hd[1],hd[0]);put('Neck',Q().slerp(hq,.4)@W[i['Neck']].slerp(W0[i['Neck']],.35));W,Pp=g.fk(q,l1,r1);put('Head',hq@W0[i['Head']].slerp(W[i['Head']],.25));W,Pp=g.fk(q,l1,r1)
    al=g.up+g.fo;Tq=W[i['Spine2']]@W0[i['Spine2']].inverted()
    for s,sg in(('L',1),('R',-1)):
        m=P.get(s)
        if m is None:continue
        kind,sd,fw,up=m['at'];W,Pp=g.fk(q,l1,r1);sh=Pp[i[s+' UpperArm']];v=X*sd*sg+F*fw+Z*up
        if kind=='t':T=sh+Tq@v*al;lift=up
        elif kind=='w':T=sh+v*al;lift=up
        elif kind=='p':T=Pp[0]+(r1@r.inverted())@v*k;lift=-.3
        elif kind=='r':T=v*1.;lift=up-1.25
        elif kind=='h':T=Pp[i['Head']]+(W[i['Head']]@W0[i['Head']].inverted())@v*k;lift=.5
        cl=rad(max(0,min(1,(lift-.05)/.8))*26)*sg;cw=Q(Tq@V((0,1,0)),-cl)@W[i[s+' Clavicle']];put(s+' Clavicle',cw);W,Pp=g.fk(q,l1,r1);sh=Pp[i[s+' UpperArm']]
        if kind=='t':T=sh+Tq@v*al
        elif kind=='w':T=sh+v*al
        el=m.get('el',(.6,-.5,-.6));pole=Tq@(X*el[0]*sg+F*el[1]+Z*el[2]);limb(g,q,W,Pp,W0,P0,put,i,s+' UpperArm',s+' Forearm',s+' Hand',T,pole,g.up,g.fo,l1,r1,m)
        fi=m.get('fist',0.)
        if fi is not None:
            for n in g.fist[s]:
                o=g.open[s][n];c_=g.fist[s][n];kf=fi if not(m.get('point') and n.startswith(s+' Finger1')) else .05;q[i[n]]=A.slerp(o,c_,kf)
    for s,sg in(('L',1),('R',-1)):
        an,D,hr,fd=feet[s];W,Pp=g.fk(q,l1,r1);pole=fd+X*sg*.16;limb(g,q,W,Pp,W0,P0,put,i,s+' Thigh',s+' Calf',s+' Foot',an,pole,g.th,g.ca,l1,r1,None,leg=True);W,Pp=g.fk(q,l1,r1)
        f0=(P0[i[s+' Toe0']]-P0[i[s+' Foot']]);f0.z=0;yaw0=math.atan2(f0.x,-f0.y);ax=D@V((1,0,0));Wf=Q(ax,-hr)@D@Q(Z,-yaw0)@W0[i[s+' Foot']];put(s+' Foot',Wf);W,Pp=g.fk(q,l1,r1)
        if hr>.05:put(s+' Toe0',Q(ax,hr*.9)@W[i[s+' Toe0']])
    return q,np.array(l1),np.array(r1)
def limb(g,q,W,Pp,W0,P0,put,i,a,b,c,T,pole,L1,L2,l1,r1,m,leg=False):
    p0=Pp[i[a]];n=T-p0;d=min(max(n.length,abs(L1-L2)+.02),(L1+L2)*(.999 if leg else .985));n.normalize();ca=(L1*L1+d*d-L2*L2)/(2*L1*d);sa=math.sqrt(max(0,1-ca*ca));mm=pole-n*pole.dot(n);mm.normalize();E=p0+n*L1*ca+mm*L1*sa;H=p0+n*d;u1=(E-p0).normalized();u2=(H-E).normalized();h=n.cross(mm).normalized()
    a0,b0,c0=P0[i[a]],P0[i[b]],P0[i[c]];v1=(b0-a0).normalized();v2=(c0-b0).normalized();h0=v1.cross(v2)
    ref=None
    if h0.length<.10:h0=(V((1,0,0)) if leg else V((1,0,0)))          # a straight limb: knees and elbows hinge sideways
    h0=h0.normalized();h=h if not leg else h
    s=1. if u1.cross(u2).dot(h)>=0 else -1.;h=h*s
    put(a,frame3(u1,h)@frame3(v1,h0).inverted()@W0[i[a]]);W2,_=g.fk(q,l1,r1);Wb=frame3(u2,h)@frame3(v2,h0).inverted()@W0[i[b]];kk=i[b];q[kk]=tuple((W2[g.p[kk]]@g.R[kk]).inverted()@Wb)
    if m is not None:
        W2,_=g.fk(q,l1,r1);kk=i[c];roll=Q(u2,rad(m.get('roll',0)));Wh=roll@Wb@W0[i[b]].inverted()@W0[i[c]].slerp(W0[i[b]]@g.R[kk],.6);bend=m.get('wrist',0)
        if bend:Wh=Q(h,rad(bend))@Wh
        pm=m.get('palm')
        if pm:Wh=turnhand(g,q,i,b,c,W2,Wb,Wh,u2,pm,l1,r1,m.get('hold',1.));W2,_=g.fk(q,l1,r1)
        q[kk]=tuple((W2[g.p[kk]]@g.R[kk]).inverted()@Wh)
def handrest(g,c):
    """a hand in the pose it was built in: along the fingers and out of the palm, plus the way from the wrist to the middle of the palm (m)"""
    h=g.__dict__.setdefault('hr_',{})
    if c not in h:
        import props as P;a=g.a;s_=c[0];o,ac,al,n=P.handframe(a,s_);M=(a.me.matrix_parent_inverse@a.me.matrix_basis);f=lambda v:(M@V(tuple(v))-M@V((0,0,0)));M0=a.arm.data.bones['Bip01 '+c].matrix_local
        h[c]=(f(al).normalized(),f(n).normalized(),M0.to_quaternion(),((M@V(tuple(o)))-M0.to_translation()).length*.01)
    return h[c]
def turnhand(g,q,i,b,c,W2,Wb,Wh,u2,pm,l1,r1,k=1.):
    """the palm looks where it should. A wrist bends 62 degrees at most, and half of the turning is done by the forearm, as with real arms"""
    al0,n0,M0,_=handrest(g,c);R0=frame3(al0,n0);u=V(pm[0]);u=V((u.x,-u.y,u.z)).normalized();n=V(pm[1]);n=V((n.x,-n.y,n.z));n=(n-u*n.dot(u)).normalized();ang=u.angle(u2)
    if ang>rad(62):ax=u2.cross(u).normalized();t=Q(ax,-(ang-rad(62)));u=t@u;n=t@n
    Wd=frame3(u,n)@R0.inverted()@M0
    if k<1:Wd=Wh.slerp(Wd,k)
    # what is left of the difference when the bend is taken away is a turn about the forearm
    d=Wd@Wh.inverted();tw=2*math.atan2(V((d.x,d.y,d.z)).dot(u2),d.w);tw=(tw+math.pi)%(2*math.pi)-math.pi;kb=i[b];wb=Q(u2,tw*.5)@Wb;q[kb]=tuple((W2[g.p[kb]]@g.R[kb]).inverted()@wb);return Wd
# ---- the steps. b: beats. Each returns where everything should be ------------------------------------------------
HIP=lambda **k:dict(at=('p',.205,-.015,.115),el=(1.,-.45,.05),fist=.25,wrist=-38,roll=10,**k)
def arm(kind,s,f,u,el=(.6,-.5,-.6),fist=1.,**k):return dict(at=(kind,s,f,u),el=el,fist=fist,**k)
W_=.155
def fists(b,o):
    """one fist up, then the other"""
    s=hit(b,[1,-1]);d=down(b);U=lambda k:arm('w',.10+.10*k,.06+.10*(1-k),-.12+1.08*k,(.8,.25,-.3+.2*k),1.,roll=-20*k)
    r=hit(b,[1,0]);l=1-r;return dict(hips=(.045*s,0,.075*d+.012,-7*s,-4*s,3+3*d),chest=(10*s,5*s,-4*r-2),head=(6*s,-5*s,-8+7*d),R=U(r),L=U(l),fL=(W_,.02,0,14,22*max(0,-s)),fR=(-W_,.02,0,-14,22*max(0,s)))
def fistR(b,o):
    """one hand on the hip, one fist in the air, like you mean it"""
    d=down(b);p=down(b);s=hit(b/2,[1,-1],.55);U=arm('w',.06+.04*p,.10+.10*(1-p),.42+.55*p,(.85,.35,-.2),1.);return dict(hips=(.05*s,0,.085*d+.012,6*s,-6*s,3),chest=(-8*s,6*s,-6),head=(-4*s,-6*s,-12+8*d),R=U,L=HIP(),fL=(W_+.02,.0,0,16,18*max(0,-s)),fR=(-W_-.02,.03,0,-16,18*max(0,s)))
def hips(b,o):
    """hands on hips, hips from side to side, no shame"""
    s=hit(b,[1,-1],.22,.16);d=down(b);return dict(hips=(.10*s,.01,.035+.03*d,-9*s,-13*s,4),chest=(12*s,13*s,-5),head=(5*s,9*s,-4+4*d),R=HIP(),L=HIP(),fL=(W_,.02,0,18,34*max(0,-s)),fR=(-W_,.02,0,-18,34*max(0,s)))
def fever(b,o):
    """points to the sky, points to the floor"""
    u=hit(b,[1,0],.30,.10);s=hit(b,[-1,1],.30);at=(.42*u-.36*(1-u),.18+.28*(1-u),.86*u-.66*(1-u));return dict(hips=(.08*s,0,.04+.045*down(b),-14*s,-9*s,2),chest=(24*s,8*s,-8*u+8*(1-u)),head=(-30*u+18*(1-u),6*s,-16*u+12*(1-u)),R=arm('t',*at,el=(.7,-.6,-.1),fist=1.,point=True),L=HIP(),fL=(W_+.05,.02,0,22,30*max(0,-s)),fR=(-W_-.05,.02,0,-22,30*max(0,s)))
def running(b,o):
    """running, without going anywhere"""
    d=down(b+.5);K=[(.20,.34,-20),(.17,.0,0),(-.20,.0,26),(-.02,.16,38)]
    def leg(p):
        x=p*2;k=int(math.floor(x));u=ease(x-k);a,c=K[k%4],K[(k+1)%4];return tuple(a[j]+(c[j]-a[j])*u for j in range(3))
    l=leg(b);r=leg(b+1);s=hit(b,[1,-1],.1);A_=lambda k:arm('t',.10,.10+.42*k,-.42+.26*k,(.25,-1.,-.2),1.);return dict(hips=(.02*s,.0,.065-.03*d,-8*s,-3*s,9),chest=(16*s,0,2),head=(-4*s,0,-6),R=A_(.5+.5*s),L=A_(.5-.5*s),fL=(.10,l[0],l[1],6,max(0,l[2])),fR=(-.10,r[0],r[1],-6,max(0,r[2])))
def rolling(b,o):
    """round and round with the arms, then: ta-da"""
    c=b%4;s=hit(b/2,[1,-1],.4);d=down(b)
    if c<3:
        a=b*math.tau;H=lambda k:arm('t',-.26,.42+.13*math.cos(a+k),-.24+.15*math.sin(a+k),(.9,-.2,-.35),1.,wrist=0);return dict(hips=(.05*s,0,.05+.05*d,0,-5*s,6),chest=(6*s,6*s,4),head=(0,-7*s,4*d),R=H(0),L=H(math.pi),fL=(W_,.02,0,12,16*max(0,-s)),fR=(-W_,.02,0,-12,16*max(0,s)))
    e=ease((c-3)*2.2);H=arm('t',-.26+.86*e,.42-.25*e,-.24+.70*e,(.7,-.4,-.5),1-e);return dict(hips=(0,.02,.09*(1-e)+.02,0,0,6-12*e),chest=(0,0,4-14*e),head=(0,0,-12*e),R=H,L=H,fL=(W_,.02,0,14,0),fR=(-W_,.02,0,-14,0))
def sprinkler(b,o):
    """the lawn sprinkler"""
    c=(b%4);k=min(1,math.floor(c*2)/5+ease((c*2)%1*1.9)/5) if c<3 else 1-ease(c-3);y=-52+104*k;d=down(b*2);return dict(hips=(0,0,.045+.03*d,y*.35,0,4),chest=(y*.65,0,3),head=(y*.15,0,-2),R=arm('w',.22,.86,.02,(.4,-.3,-.8),0.) if 0 else arm('t',.12,.92,.05,(.5,-.2,-.8),0.),L=dict(at=('h',.11,-.10,.10),el=(1.,.1,.25),fist=.2),fL=(W_+.02,.02,0,16,0),fR=(-W_-.02,.02,0,-16,0))
def cabbage(b,o):
    a=b*math.tau/2;d=down(b);x,y=math.cos(a),math.sin(a);H=lambda sg:arm('t',-.27-.18*x*sg,.52+.20*y,-.22,(.9,-.3,-.1),1.);return dict(hips=(.04*x,.03*y,.05+.05*d,10*x,-4*x,4),chest=(-16*x,-4*x,4+6*y),head=(6*x,4*x,0),R=H(-1),L=H(1),fL=(W_,.02,0,14,0),fR=(-W_,.02,0,-14,0))
def step(b,o):
    """step, together, clap"""
    c=(b/2)%2;s=hit(b/2,[1,-1],.12,.04);d=down(b);x=.20*s;cl=down((b-1)/2*1.)**3;H=arm('t',-.20-.05*cl+.35*(1-cl),.42+.06*(1-cl),.12*cl-.38*(1-cl),(.9,-.3,-.5),0.)
    u=b%2;L=(W_*.75+x*.9,0,0,10,0);R=(-W_*.75+x*.9,0,0,-10,0);lift=.05*math.sin(math.pi*min(1,max(0,(u-.2)/.8)));return dict(hips=(x*.95,0,.03+.05*d,6*s,-5*s,3),chest=(8*s,7*s,2),head=(6*s,-8*s,-3+6*d),R=H,L=H,fL=(L[0],0,lift if s>0 else 0,10,18 if lift>.01 and s>0 else 0),fR=(R[0],0,lift if s<0 else 0,-10,18 if lift>.01 and s<0 else 0))
def wave(b,o):
    """both arms up, everybody the same way"""
    s=math.sin(b*math.pi/2+math.pi/2);H=lambda sg:arm('w',.12+.26*s*sg,.10,.92,(.8,.2,-.2),0.);d=down(b);return dict(hips=(.07*s,0,.02+.04*d,0,-6*s,0),chest=(0,-3*s,-6),head=(0,8*s,-14),R=H(-1),L=H(1),fL=(W_,0,0,14,20*max(0,-s)),fR=(-W_,0,0,-14,20*max(0,s)))
def jump(b,o):
    """down, up, everything in the air"""
    c=b%2;cr=ease((c-.35)/.75)*(1-ease((c-1.35)/.22)) if c>.35 else 0;air=max(0,1-((c-1.72)/.30)**2) if 1.42<c<2.02 else 0;air=max(air,0);up=ease((c-1.35)/.25)*(1 if c>1.35 else 0)+(1-ease(c/.35) if c<.35 else 0);up=min(1,up);H=arm('w',.05+.16*up,.05+.15*(1-up),-.45+1.40*up,(.8,-.1,-.4),1.);return dict(hips=(0,.02-.08*cr,.20*cr-.26*air+.06*(1-ease(c/.35)) *(c<.35),0,0,22*cr-6*up),chest=(0,0,16*cr-10*up),head=(0,0,-14*cr-8*up),R=H,L=H,fL=(W_*(1+.4*air),-.08*air,.26*air,14,20*air),fR=(-W_*(1+.4*air),-.08*air,.26*air,-14,20*air))
def egypt(b,o):
    s=hit(b,[1,-1],.3);hs=hit(b*2,[1,-1],.2);k=.5+.5*s;U=lambda k:arm('w',.42,.20,.12+.36*k,(.9,0,-.7),0.,wrist=-55*k+30*(1-k)) ;return dict(hips=(.03*s,0,.05+.03*down(b),24*s,0,0),chest=(20*s,0,0),head=(-34*s,0,0),R=U(k),L=U(1-k),fL=(W_,.08*s,0,16+14*s,20*max(0,-s)),fR=(-W_,-.08*s,0,-16+14*s,20*max(0,s)))
def twist(b,o):
    s=math.cos(b*math.pi);d=.5+.5*math.sin(b*math.pi/4);H=lambda sg:arm('t',.18,.30+.22*s*sg,-.35+.12*s*sg,(.7,-.7,-.3),1.);return dict(hips=(.03*s,-.03*d,.08+.13*d,26*s,0,10+6*d),chest=(-34*s,5*s,4),head=(6*s,-5*s,-8),R=H(-1),L=H(1),fL=(W_,.03,0,10+26*s,14),fR=(-W_,.03,0,-10+26*s,14))
def chicken(b,o):
    f=down(b*2);s=hit(b/2,[1,-1],.5);d=down(b);H=dict(at=('t',.02,.16,-.12),el=(1.,-.2,-.75+1.0*f),fist=.7);return dict(hips=(.03*s,-.04,.08+.07*d,0,-4*s,12),chest=(0,4*s,8),head=(0,0,-14+8*f),R=H,L=H,fL=(W_,.02,0,24,0),fR=(-W_,.02,0,-24,0))
STEPS=dict(fists=fists,fistR=fistR,hips=hips,fever=fever,running=running,rolling=rolling,sprinkler=sprinkler,cabbage=cabbage,step=step,wave=wave,jump=jump,egypt=egypt,twist=twist,chicken=chicken)
SWAP={'L':'R','R':'L','fL':'fR','fR':'fL'}
def mirror(P):
    o={}
    for k,v in P.items():
        if k in('hips',):v=(-v[0],v[1],v[2],-v[3],-v[4],v[5])
        elif k in('chest','head'):v=(-v[0],-v[1],v[2])
        elif k in('fL','fR'):v=(-v[0],v[1],v[2],-v[3],v[4])
        o[SWAP.get(k,k)]=v
    return o
def loud(P,g):
    """how much somebody gives it"""
    o=dict(P);h=P['hips'];o['hips']=tuple(x*g for x in h);o['chest']=tuple(x*g for x in P['chest']);o['head']=tuple(x*g for x in P['head']);return o
_X=np.linspace(-.30,.24,13)
def soft(fn,t,s,lags):
    """what fn says around a moment, gently averaged, every part of the body a little later than the one that leads it"""
    P0=fn(t)
    if P0 is None:return None
    S=[fn(t+x) for x in _X];S=[p if p is not None else P0 for p in S];o={}
    for k,v in P0.items():
        w=np.exp(-.5*((_X+lags.get(k,0.))/(s if k[0]!='f' else s*.7))**2)
        if isinstance(v,dict):
            ok=np.array([k in p and p[k] is not None and p[k]['at'][0]==v['at'][0] for p in S]);w=w*ok;w/=w.sum()+1e-9;d=dict(v);A_=[p[k]['at'][1:] if g else v['at'][1:] for p,g in zip(S,ok)];d['at']=(v['at'][0],)+tuple(np.tensordot(w,np.array(A_,float),1))
            for q in('el','fist','wrist','roll','palm','hold'):
                if q in v and v[q] is not None:d[q]=(lambda r:tuple(r) if np.ndim(r) else float(r))(np.tensordot(w,np.array([(p[k].get(q,v[q]) if g else v[q]) for p,g in zip(S,ok)],float),1))
            o[k]=d
        elif isinstance(v,tuple):ok=np.array([k in p for p in S]);w=w*ok;w/=w.sum()+1e-9;o[k]=tuple(np.tensordot(w,np.array([p.get(k,v) for p in S],float),1))
        else:o[k]=v
    return o
LAG=dict(hips=0.,chest=.03,head=.07,L=.05,R=.045)
class Act:
    """somebody doing something: fn(t) says where hips, hands and feet are. None leaves the recorded movement alone"""
    def __init__(s,a,fn,k=lambda t:1.):s.a=a;a.rig=getattr(a,'rig',None) or Rig(a);s.fn=fn;s.k=k;a.dance=s
    def __call__(s,q,l,r,t):
        k=s.k(t);sg=getattr(s.a,'soft',.095);P=(soft(s.fn,t,sg,LAG) if sg else s.fn(t)) if k>0 else None
        if P is None:return q,l,r
        o=solve(s.a,q,l,r,P);return o if k>=1 else (A.slerp(q,np.array(o[0]),k),np.array(l)*(1-k)+np.array(o[1])*k,A.slerp(np.array(r),np.array(o[2]),k))
REC={'fists':('m_cheer_02',10.),'fistR':('m_dancing_cool',2.2),'hips':('f_dancing_neutral',5.4),'fever':('m_x15_04',3.9),'egypt':('m_x15_04',3.9),'running':('m_x93_03',.35),'rolling':('m_x15_04',22.1),'cabbage':('m_x15_04',22.1),'sprinkler':('m_dancing_silly',9.6),'step':('f_dancing_silly',12.6),'wave':('f_dancing_cool',15.4),'jump':('f_cheer_02',.5),'twist':('m_x15_04',14.3),'chicken':('m_x18_15',.0),'russian':('m_x90_31',2.4),'cool':('m_dancing_cool',1.),'silly':('m_dancing_silly',1.6),'big':('m_dancing_aggressive',1.4),'sexy':('m_dancing_sexy',1.),'faff':('f_dancing_affective',1.6),'fcool':('f_dancing_cool',2.),'fbig':('f_dancing_aggressive',1.5),'fsilly':('f_dancing_silly',1.5),'cheer':('m_cheer_02',.3),'fcheer':('f_cheer_02',5.),'laugh':('m_gestic_laugh_extreme',3.2)}
def Dancer(a,routine,late=0.,gain=1.,flip=False,mix=1.,seed=1,swing=0.):
    """the names of the steps, danced by people who were recorded dancing them"""
    import perform;o=[]
    for b,n in routine:
        if n is None:o.append((b,None))
        else:c,st=REC[n];o.append((b,c+('~' if flip else ''),st))
    return perform.Perform(a,o,late=late,gain=gain)
class Dancer_:
    """routine: [(beat it starts on, step), ...]. late: in beats. gain: how much they give it. flip: the other way round"""
    def __init__(s,a,routine,late=0.,gain=1.,flip=False,mix=1.,seed=1,swing=0.):
        s.a=a;a.rig=getattr(a,'rig',None) or Rig(a);s.r=sorted(routine);s.late=late;s.gain=gain;s.flip=flip;s.mix=mix;R=random.Random(seed);s.ph=[R.random()*6.28 for _ in range(8)];s.swing=swing;a.dance=s
    def one(s,name,b,q,l,r):
        P=STEPS[name](b,None);P=loud(P,s.gain);w=lambda k,f,am:am*math.sin(b*f+s.ph[k]);h=P['hips'];P['hips']=(h[0]+w(0,.9,.012),h[1]+w(1,.7,.012),h[2],h[3]+w(2,.6,3),h[4]+w(3,.8,1.5),h[5]);c=P['chest'];P['chest']=(c[0]+w(4,.5,4),c[1]+w(5,.7,2.5),c[2]+w(6,.6,2.5));d=P['head'];P['head']=(d[0]+w(7,.35,9),d[1]+w(2,.45,4),d[2]+w(3,.5,4))
        if s.flip:P=mirror(P)
        return solve(s.a,q,l,r,P)
    def __call__(s,q,l,r,t):
        b=beat(t)-s.late;b+=s.swing*math.sin(b*math.tau)/math.tau;k=max([i for i,x in enumerate(s.r) if x[0]<=b] or [0]);n=s.r[k][1];out=None
        if n is None:out=(q,l,r)
        else:out=s.one(n,b,q,l,r)
        if k and b-s.r[k][0]<.55:
            p=s.r[k-1][1];old=(q,l,r) if p is None else s.one(p,b,q,l,r);e=ease((b-s.r[k][0])/.55);out=(A.slerp(old[0],np.array(out[0]),e),np.array(old[1])*(1-e)+np.array(out[1])*e,A.slerp(np.array(old[2]),np.array(out[2]),e))
        return out
