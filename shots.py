# shots.py : the film, shot by shot
import math,random
from film import *
D_=math.radians
def group(L,moves=None,look=None):
    """L: (who, x, y, facing, clothes, routine, late, gain, flip)"""
    o={}
    for k,(who,x,y,yaw,how,rt,late,gain,flip) in enumerate(L):
        fem='Female' in A.CAST.get(who,who);a=A.Actor(who,(x,y,0),D_(yaw),('f' if fem else 'm')+'_idle_neutral_0%d'%(1+k%6),start=k*1.7);o[who]=a;S.dress(a,who,how,k)
        if isinstance(rt,str):a.play=[(0.,rt,k*2.3,1.)]
        elif rt:D.Dancer(a,rt,late=late,gain=gain,flip=flip,seed=k);a.face(smile=.35+.4*((k*7)%5)/4,open=.12+.4*((k*3)%4)/3)
        if look:a.look(look,.2,.4)
    return o
def area(p,at,e,c,size=1.,sy=None):
    l=bpy.data.lights.new('area','AREA');l.energy=e;l.size=size;l.color=c;o=E.link(bpy.data.objects.new('area',l));o.location=p;o.rotation_euler=(V(at)-V(p)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;return o
B=lambda k:(k-1)*4                                    # beat number on which bar k starts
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
