# sets.py : places
import bpy,math,random
import numpy as np
from mathutils import Vector as V,Quaternion as Q
import env as E,stage as S,props as P,actor as A,wear as X,post as T
rad=math.radians
def area(p,at,e,c,size=1.,sy=None,name='area'):
    l=bpy.data.lights.new(name,'AREA');l.energy=e;l.size=size;l.color=c
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=E.link(bpy.data.objects.new(name,l));o.location=p;o.rotation_euler=(V(at)-V(p)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;return o
def point(p,e,c,r=.1,name='point',glossy=False):
    l=bpy.data.lights.new(name,'POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=E.link(bpy.data.objects.new(name,l));o.location=p;o.visible_glossy=glossy;return o
def bench(p,yaw,w=1.7):
    """iron and wood, snow along the back"""
    o=P.empty(p,yaw,'bench');wood=P.M('wood',(.16,.075,.035),.6,bump=(9,.4,.01));iron=P.M('iron',(.012,.013,.015),.38,.6);sn=bpy.data.materials['snow']
    for i in range(4):P.box((0,-.20+i*.115,.44),(w,.095,.035),wood,bev=.008,parent=o)
    for i in range(3):P.box((0,.235+.045*i,.58+i*.125),(w,.03,.095),wood,(rad(-14),0,0),.008,o)
    for g in(-1,1):
        for (a,b) in(((g*(w/2-.12),-.22,0),(g*(w/2-.12),-.22,.43)),((g*(w/2-.12),.22,0),(g*(w/2-.12),.36,.92)),((g*(w/2-.12),-.24,.64),(g*(w/2-.12),.28,.64)),((g*(w/2-.12),-.24,.43),(g*(w/2-.12),-.24,.64))):
            d=V(b)-V(a);P.box(tuple((V(a)+V(b))/2),(.05,.05,d.length),iron,d.to_track_quat('Z','Y').to_euler(),parent=o)
    P.box((0,.345,.935),(w*.98,.07,.045),sn,bev=.02,parent=o);P.box((w*.36,-.02,.485),(w*.2,.34,.05),sn,bev=.024,parent=o);return o
def houses(y=-52,x0=-70,x1=70,seed=3,face=1):
    """a row of brick houses, looking at the park"""
    r=random.Random(seed);Vs,F,UV=[],[],[];AT={k:[] for k in('seed','cw','ch','occ','glass')};x=x0
    while x<x1:
        w=r.uniform(7,12);h=r.choice((10.5,13.5,16.5));d=11;st=dict(seed=r.random()*500,cw=w/4.,ch=3.15,occ=.40+.18*r.random(),glass=r.random()*.2);pts=[(x,y,0),(x+w-.25,y,0),(x+w-.25,y-d*face,0),(x,y-d*face,0)];k=len(Vs);Vs+=[(p[0],p[1],0) for p in pts]+[(p[0],p[1],h) for p in pts];per=0
        for i in range(4):
            j=(i+1)%4;L=math.dist(pts[i][:2],pts[j][:2]);F.append((k+i,k+j,k+4+j,k+4+i));UV+=[(per,0),(per+L,0),(per+L,h),(per,h)];per+=L
            for q in AT:AT[q].append(st[q])
        F.append((k+4,k+5,k+6,k+7));UV+=[(0,400)]*4
        for q in AT:AT[q].append(st[q] if q!='occ' else -1)
        P.box((x+w/2,y+.12*face,h+.15),(w,.7,.35),bpy.data.materials['snow'],bev=.08);x+=w
    return E.mesh_obj('houses',Vs,F,E.facade(),UV,AT)
def behind(trees=True,lights=True):
    """what is behind us when we look away from the river: trees with lights in them, a path, houses"""
    houses()
    if trees:
        for i,(x,y,h) in enumerate(((-9,-17,10),(6,-20,12),(17,-15,10),(-20,-19,11),(-1.5,-26,11),(27,-24,12))):E.tree((x,y,0),h,seed=i+20)
    if lights:
        for i,(x,y) in enumerate(((-4,-11),(9,-12.5),(-15,-13),(2.5,-19),(19,-20))):E.lamp(x,y)
        for a,b,sg in(((-15,-13,3.6),(-4,-11,3.6),1.),((-4,-11,3.6),(9,-12.5,3.6),1.2),((9,-12.5,3.6),(19,-20,3.6),1.3),((-4,-11,3.6),(2.5,-19,3.6),.8)):E.bulbs(a,b,sg,30,.035)
def kiosk(p=(-7.5,-8.5,0),yaw=.5):
    """the hut that sells cocoa"""
    o=P.empty(p,yaw,'kiosk');wd=P.M('hut',(.20,.09,.04),.7,bump=(7,.4,.01));sn=bpy.data.materials['snow'];w,d,h=2.6,1.7,2.35
    for a,s in(((0,d/2,h/2),(w,.06,h)),((-w/2,0,h/2),(.06,d,h)),((w/2,0,h/2),(.06,d,h)),((0,-d/2,.5),(w,.06,1.)),((0,-d/2,h-.12),(w,.06,.28))):P.box(a,s,wd,bev=.01,parent=o)
    P.box((0,-d/2-.12,1.02),(w+.1,.34,.05),wd,bev=.01,parent=o);P.box((0,0,h+.16),(w+.5,d+.6,.10),wd,(rad(6),0,0),.01,o);P.box((0,0,h+.28),(w+.56,d+.66,.17),sn,(rad(6),0,0),.07,o)
    im=P.picture('cocoa',512,128,lambda g,i:g.text((256,62),'HOT COCOA',font=P.font('ArchivoBlack-Regular',70),fill=(255,236,190),anchor='mm'),(90,14,12));P.panel((0,-d/2-.05,h-.10),1.9,.42,P.shown('cocoa_m',im,1.6),parent=o);l=point((0,0,0),70,(1,.62,.30),.2);l.parent=o;l.location=(0,-.1,h-.35);return o
def park(back=False,front=True,trees=True,extra=True,moon=900):
    S.park(trees=trees)
    if back:behind()
    if extra:kiosk()
    if moon:area((0,-3,15),(0,-3,0),moon,(.46,.62,1.),16,name='moon')
def set_light(n,e=None,c=None):
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith(n):
            if e is not None:o.data.energy=e
            if c:o.data.color=c
# ---- the street
def brick():
    m=bpy.data.materials.get('brick')
    if m:return m
    N=512;S=2.;im=np.zeros((N,N,3),np.float32);h=np.zeros((N,N),np.float32);r=np.random.default_rng(4);bh=N/26;bw=N/9;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);row=np.floor(yy/bh);x2=xx+(row%2)*bw/2;col=np.floor(x2/bw)%9;fx=(x2/bw)%1;fy=(yy/bh)%1;tone=r.random((26,9));t=tone[row.astype(int)%26,col.astype(int)];mo=np.minimum(np.minimum(fx,1-fx)*bw,np.minimum(fy,1-fy)*bh);k=np.clip((mo-1.0)/1.6,0,1);n=T.cv2.GaussianBlur(r.normal(0,1,(N,N)).astype(np.float32),(0,0),1.2)*2;base=np.array([.23,.075,.045])[None,None]*(.55+.75*t[...,None])*(1+.18*n[...,None]);im=base*k[...,None]+np.array([.16,.14,.125])*(1-k[...,None]);h=k+.12*n
    A_=np.ones((N,N,4),np.float32);A_[...,:3]=np.clip(im,0,1);bi=bpy.data.images.new('brick_c',N,N,float_buffer=True,is_data=True);bi.pixels.foreach_set(A_.ravel());gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);A_[...,0]=gx;A_[...,1]=gy;A_[...,2]=0;ni=bpy.data.images.new('brick_n',N,N,float_buffer=True,is_data=True);ni.pixels.foreach_set(A_.ravel())
    g=E.G('brick');b=g.n('BsdfPrincipled');tc=g.n('TexCoord');sp=g.n('SeparateXYZ');g.set(sp.inputs[0],tc.outputs['Object']);cb=g.n('CombineXYZ');g.set(cb.inputs[0],g.math('DIVIDE',g.math('ADD',sp.outputs[0],sp.outputs[1]),S));g.set(cb.inputs[1],g.math('DIVIDE',sp.outputs[2],S));c=g.n('TexImage');c.image=bi;g.set(c.inputs[0],cb.outputs[0]);q=g.n('TexImage');q.image=ni;g.set(q.inputs[0],cb.outputs[0]);g.set(b.inputs['Base Color'],c.outputs[0]);b.inputs['Roughness'].default_value=.88;v=g.n('SeparateXYZ');g.set(v.inputs[0],q.outputs[0]);w=g.n('CombineXYZ');g.set(w.inputs[0],g.math('MULTIPLY',v.outputs[0],-.45));g.set(w.inputs[2],g.math('MULTIPLY',v.outputs[1],-.45));a=g.n('VectorMath',operation='ADD');g.set(a.inputs[0],g.n('NewGeometry').outputs['Normal']);g.set(a.inputs[1],w.outputs[0]);z=g.n('VectorMath',operation='NORMALIZE');g.set(z.inputs[0],a.outputs[0]);g.set(b.inputs['Normal'],z.outputs[0]);return g.surf(b.outputs[0])
def wall(x0,x1,z0,z1,holes,mat,y=0,depth=.28,name='wall'):
    """a wall with holes in it. holes: (x0, x1, z0, z1)"""
    X_=sorted({x0,x1,*[h[0] for h in holes],*[h[1] for h in holes]});Z_=sorted({z0,z1,*[h[2] for h in holes],*[h[3] for h in holes]});Vs,F=[],[]
    def quad(*p):k=len(Vs);Vs.extend(p);F.append((k,k+1,k+2,k+3))
    for a,b in zip(X_,X_[1:]):
        for c,d in zip(Z_,Z_[1:]):
            mx,mz=(a+b)/2,(c+d)/2
            if any(h[0]<mx<h[1] and h[2]<mz<h[3] for h in holes):continue
            quad((a,y,c),(b,y,c),(b,y,d),(a,y,d))
    for a,b,c,d in holes:e=y+depth;quad((a,y,c),(a,e,c),(b,e,c),(b,y,c));quad((a,y,d),(b,y,d),(b,e,d),(a,e,d));quad((a,y,c),(a,y,d),(a,e,d),(a,e,c));quad((b,y,c),(b,e,c),(b,e,d),(b,y,d))
    return P.mesh(name,Vs,F,mat,smooth=False)
def glass():
    m=bpy.data.materials.get('glass')
    if m:return m
    g=E.G('glass');t=g.n('BsdfTransparent');t.inputs[0].default_value=(.93,.96,.97,1);b=g.n('BsdfGlossy' if hasattr(bpy.types,'ShaderNodeBsdfGlossy') else 'BsdfAnisotropic');b.inputs['Roughness'].default_value=.02;f=g.n('Fresnel',i_IOR=1.35);x=g.n('MixShader');g.set(x.inputs[0],f.outputs[0]);g.t.links.new(t.outputs[0],x.inputs[1]);g.t.links.new(b.outputs[0],x.inputs[2]);return g.surf(x.outputs[0])
def sash(x0,x1,z0,z1,y=0,frame=None,bars=(1,1),pane=True,sill=True):
    """a window: frame, bars, glass, a sill with snow on it"""
    fr=frame or P.M('sash',(.55,.54,.50),.5);sn=bpy.data.materials['snow'];cx,cz=(x0+x1)/2,(z0+z1)/2;w,h=x1-x0,z1-z0;t=.07;yy=y+.17
    for p,s in(((cx,yy,z0+t/2),(w,.08,t)),((cx,yy,z1-t/2),(w,.08,t)),((x0+t/2,yy,cz),(t,.08,h)),((x1-t/2,yy,cz),(t,.08,h))):P.box(p,s,fr,bev=.008)
    for i in range(1,bars[0]+1):P.box((x0+w*i/(bars[0]+1),yy,cz),(.04,.05,h),fr)
    for i in range(1,bars[1]+1):P.box((cx,yy,z0+h*i/(bars[1]+1)),(w,.05,.045),fr)
    if pane:E.mesh_obj('pane',[(x0,yy+.01,z0),(x1,yy+.01,z0),(x1,yy+.01,z1),(x0,yy+.01,z1)],[(0,1,2,3)],glass())
    if sill:P.box((cx,y-.06,z0-.05),(w+.26,.34,.10),P.M('stone2',(.30,.28,.25),.8),bev=.01);P.box((cx,y-.07,z0+.035),(w+.22,.30,.085),sn,bev=.035)
def room(x0,x1,z0,z1,y,deep=3.,col=(.42,.33,.24),light=40,c=(1,.70,.42),lp=None,floor=(.14,.08,.05)):
    """a lit box behind a window"""
    m=P.M('room%d'%(sum(col)*1000),col,.9);f=P.M('floor%d'%(sum(floor)*1000),floor,.5);y1=y+deep;E.mesh_obj('room',[(x0,y,z0),(x1,y,z0),(x1,y1,z0),(x0,y1,z0),(x0,y,z1),(x1,y,z1),(x1,y1,z1),(x0,y1,z1)],[(3,2,6,7),(0,3,7,4),(1,5,6,2),(4,7,6,5)],m);E.mesh_obj('roomfloor',[(x0,y,z0),(x1,y,z0),(x1,y1,z0),(x0,y1,z0)],[(0,1,2,3)],f)
    return point(lp or ((x0+x1)/2,y+deep*.45,z1-.35),light,c,.22,'room') if light else None
def street(shop=True,win=True):
    """our side: brick, a shop, flats above. The other side: more houses. Snow on everything"""
    E.world();sn=E.snow_mat();E.simple('iron',(.012,.013,.015),.38,.6);br=brick()
    # ground: pavement, kerb, road with tracks in it
    def ground(x0,x1,y0,y1,z,step,seed,rut=False):
        X_=np.arange(x0,x1+step/2,step);Y_=np.arange(y0,y1+step/2,step);xx,yy=np.meshgrid(X_,Y_);r=np.random.default_rng(seed);zz=np.zeros_like(xx)
        for f,a in((.4,.03),(1.3,.016),(3.4,.007)):
            for _ in range(4):t=r.random()*6.28;p=r.random()*6.28;zz+=a*.5*np.sin((xx*math.cos(t)+yy*math.sin(t))*f*2+p)
        if rut:
            for c in(-6.1,-7.7,-9.3,-10.9):zz-=.055*np.exp(-((yy-c-.10*np.sin(xx*.3+c))/.17)**4)
        n,m=len(X_),len(Y_);i=np.arange((m-1)*n).reshape(m-1,n)[:,:-1].ravel();return E.mesh_obj('ground',np.stack([xx,yy,zz+z],-1).reshape(-1,3).tolist(),np.stack([i,i+1,i+n+1,i+n],-1).tolist(),sn,smooth=True)
    ground(-26,26,-4.6,.1,0,.07,1);ground(-40,40,-12.4,-4.75,-.13,.08,2,True);ground(-40,40,-17,-12.4,0,.3,3);P.box((0,-4.68,-.05),(80,.18,.16),P.M('stone',(.16,.155,.15),.8),bev=.02);P.box((0,-4.68,.05),(80,.24,.07),sn,bev=.03)
    H=[(-4.4,3.4,.55,3.25),(4.1,5.5,0,2.9)] if shop else [];W=[]
    if win:
        for fl,z in enumerate((5.5,8.7,11.9)):
            for x in(-7.6,-4.3,-1.0,2.3,5.6):W.append((x-.62,x+.62,z,z+1.75))
    wall(-9.2,9.2,0,14.4,H+W,br);P.box((0,.0,14.5),(18.8,.9,.3),P.M('stone2',(.30,.28,.25),.8),bev=.03);P.box((0,.0,14.75),(18.9,1.,.24),sn,bev=.1);r=random.Random(5)
    for k,(a,b,c,d) in enumerate(W):
        sash(a,b,c,d,bars=(0,1) if (a+b)/2==-1. else (1,1))
        if (a+b)/2==-1. and c==8.7:continue                      # this one is somebody's
        on=r.random()<.55;m=P.M('lit%d'%(k%5),(.02,.02,.02),.9,emit=((1,.62,.30),(1,.70,.42),(1,.55,.22),(.55,.70,1.),(1,.74,.50))[k%5],es=(1.5,1.1,.9,.5,1.3)[k%5]) if on else P.M('dark',(.006,.007,.01),.3);E.mesh_obj('w',[(a,.5,c),(b,.5,c),(b,.5,d),(a,.5,d)],[(0,1,2,3)],m)
        if on:
            cu=P.M('curt%d'%(k%3),((.30,.10,.07),(.32,.27,.2),(.12,.16,.2))[k%3],.9)
            for sg in(-1,1):curtain((a+b)/2+sg*.47,.40,c,d,.32,cu)
    # neighbours
    houses(0,-60,-9.4,seed=8,face=-1);houses(0,9.4,60,seed=9,face=-1);houses(-17,-60,60,seed=10,face=1)
    for x in(-12,-5.7,11.5):E.lamp(x,-4.25,4.2,70)
    for a,b in((-12,-5.7),(-5.7,11.5)):E.bulbs((a,-4.25,4.0),(b,-4.25,4.0),.9,30,.035)
    area((0,-9,20),(0,-5,0),700,(.46,.62,1.),14,name='moon')
def curtain(x,y,z0,z1,w,mat,folds=5,name='curtain'):
    """cloth in folds. Scaled in x it opens and closes"""
    n=folds*8;Vs=[];F=[]
    for j in range(2):
        for i in range(n+1):u=i/n;Vs.append(((u-.5)*w,.05*math.sin(u*folds*math.tau)*(1 if j else 1.25)+.012*math.sin(u*31),(z1-z0) if j else 0))
    for i in range(n):F.append((i,i+1,n+2+i,n+1+i))
    o=P.mesh(name,Vs,F,mat);o.location=(x,y,z0);return o
def car(p,yaw,col=(.10,.02,.02),snowy=True):
    """parked since Tuesday"""
    o=P.empty(p,yaw,'car');b=P.M('car%d'%(sum(col)*1000),col,.25,.3);k=P.M('tyre',(.012,.012,.013),.8);gl=P.M('carglass',(.01,.012,.015),.08);sn=bpy.data.materials['snow'];prof=[(-2.1,.55),(-2.05,.80),(-1.25,.92),(-.75,1.36),(.75,1.40),(1.45,.98),(2.05,.90),(2.15,.55)];Vs,F=[],[];n=len(prof)
    for y,s in((-.84,1.),(-.80,.0),(.80,.0),(.84,1.)):
        for x,z in prof:Vs.append((x*(1 if s else .985),y*(1 if z<1.0 else .82),z+(0 if s else .015)))
    for r in range(3):
        for i in range(n-1):F.append((r*n+i,r*n+i+1,(r+1)*n+i+1,(r+1)*n+i))
    F+=[tuple(range(n))[::-1],tuple(range(3*n,4*n))];m=P.mesh('body',Vs,F,b,o,smooth=True,bev=.04);P.box((0,0,.48),(4.2,1.62,.34),b,bev=.10,parent=o)
    for x in(-1.35,1.35):
        for y in(-.78,.78):P.lathe([(.05,-.1),(.31,-.1),(.33,-.06),(.33,.06),(.31,.1),(.05,.1)],k,(x,y,.33),18,o,(rad(90),0,0))
    if snowy:
        P.box((0,0,1.45),(1.65,1.36,.20),sn,bev=.09,parent=o);P.box((-1.65,0,.95),(.95,1.45,.16),sn,(0,rad(-9),0),.07,o);P.box((1.78,0,1.0),(.72,1.45,.14),sn,(0,rad(6),0),.06,o)
    return o
TV={}
def tv(t,off=0,k=0):
    """one moment of what is on: other people's party"""
    if 'f' not in TV:
        a=T.cv2.imread(P.HERE+'tex/1024_tv.jpg')[...,::-1].astype(np.float32)/255.;TV['f']=[a[r*90:r*90+90,c*160:c*160+160] for r in range(8) for c in range(10)]
    f=TV['f'][int((t*24+off)%78)];return f**2.0*(np.array([[1,1,1],[1.15,.95,.8],[.8,.95,1.2],[1.1,.85,1.05]],np.float32)[k%4])
def televisions(at=(-.5,1.25,.62),nx=5,nz=3,dx=1.52,dz=.93,w=1.36,h=.78):
    """a wall of them. Returns the function that changes the channel"""
    bk=P.M('tvcase',(.012,.012,.013),.3);I=[];r=random.Random(2)
    for k in range(4):im=bpy.data.images.new('tv%d'%k,160,90,float_buffer=True,is_data=True);I.append(im);P.shown('tv_m%d'%k,im,2.4,.2)
    for i in range(nx):
        for j in range(nz):
            x=at[0]+(i-(nx-1)/2)*dx;z=at[2]+j*dz+h/2;P.box((x,at[1]+.05,z),(w,.08,h),bk,bev=.01);P.panel((x,at[1]-.002,z),w-.05,h-.05,bpy.data.materials['tv_m%d'%((i*3+j*5)%4)])
    P.box((at[0],at[1]+.35,at[2]-.12),(nx*dx,.9,.12),P.M('shelf',(.5,.5,.5),.6));L=area((at[0],at[1]-.12,at[2]+1.2),(at[0],at[1]-6,at[2]+.5),170,(1,.8,.6),5.5,2.4,'tvlight')
    def ch(w_,t):
        a=np.zeros(3)
        for k,im in enumerate(I):f=tv(t,k*19,k);A_=np.ones((90,160,4),np.float32);A_[...,:3]=f[::-1];im.pixels.foreach_set(A_.ravel());im.update();a+=f.mean((0,1))
        a/=a.max();L.data.color=[float(x) for x in a*.7+.3];L.data.energy=150+45*math.sin(t*17)*math.sin(t*5.3)
    return ch
