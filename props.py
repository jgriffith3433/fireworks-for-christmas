# props.py : everything people hold, wear, sit on, steal or pour into the water supply
import bpy,bmesh,math,random,os
import numpy as np
from mathutils import Vector as V,Quaternion as Q,Matrix
import env as E,wear as X,actor as A
HERE=os.path.dirname(os.path.abspath(__file__))+'/';rad=math.radians
def M(n,c=(.5,.5,.5),r=.6,metal=0,emit=None,es=1.,**k):return bpy.data.materials.get(n) or E.simple(n,c,r,metal,emit,es,**k)
def empty(p=(0,0,0),yaw=0,name='e',parent=None):
    o=E.link(bpy.data.objects.new(name,None));o.location=p;o.rotation_euler=(0,0,yaw) if not isinstance(yaw,(tuple,list)) else yaw
    if parent:o.parent=parent
    return o
def mesh(name,Vs,F,mat,parent=None,smooth=True,sub=0,solid=0,bev=0,uv=None,at=None,rot=None):
    o=E.mesh_obj(name,Vs,F,mat,uv=uv,smooth=smooth)
    if parent:o.parent=parent
    if at:o.location=at
    if rot:o.rotation_euler=rot
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
    if solid:s=o.modifiers.new('t','SOLIDIFY');s.thickness=solid
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=0;s.render_levels=sub
    return o
def box(p,s,mat,rot=(0,0,0),bev=0,parent=None):
    o=E.cube(p,s,mat,rot,bev)
    if parent:o.parent=parent
    return o
def lathe(prof,mat,p=(0,0,0),n=28,parent=None,rot=(0,0,0),name='lathe',cap=True):
    Vs,F=[],[];m=len(prof)
    for r,z in prof:
        for j in range(n):a=j/n*math.tau;Vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(m-1):
        for j in range(n):k=(j+1)%n;F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap:F.append(tuple(range(n))[::-1]);F.append(tuple((m-1)*n+j for j in range(n)))
    return mesh(name,Vs,F,mat,parent,at=p,rot=rot)
_geo={}
def ellipsoid(c,r,n=16):
    Vs,F=[],[];H=n//2
    for i in range(H+1):
        for j in range(n):t=i/H*math.pi;q=j/n*math.tau;Vs.append((c[0]+r[0]*math.sin(t)*math.cos(q),c[1]+r[1]*math.sin(t)*math.sin(q),c[2]+r[2]*math.cos(t)))
    for i in range(H):
        for j in range(n):F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    return Vs,F
def cyl(r0,r1,z0,z1,n=20,c=(0,0),cap=True):
    Vs=[(c[0]+r*math.cos(j/n*math.tau),c[1]+r*math.sin(j/n*math.tau),z) for r,z in((r0,z0),(r1,z1)) for j in range(n)];F=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
    if cap:F+=[tuple(range(n))[::-1],tuple(range(n,2*n))]
    return Vs,F
def cuboid(c,s):
    Vs=[(c[0]+x*s[0]/2,c[1]+y*s[1]/2,c[2]+z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];return Vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def join(*P):
    Vs,F=[],[]
    for v,f in P:k=len(Vs);Vs+=list(v);F+=[tuple(i+k for i in q) for q in f]
    return Vs,F
# ---- pictures with words on them
def font(n,size):
    from PIL import ImageFont
    return ImageFont.truetype(HERE+'fonts/'+n+'.ttf',size)
def Image_open(n):
    from PIL import Image
    return Image.open(HERE+n).convert('RGB')
def picture(name,w,h,draw,bg=(255,255,255)):
    """draw(ImageDraw, Image) paints it. Returned as a Blender image"""
    if name in bpy.data.images:return bpy.data.images[name]
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(w,h),bg);r=draw(ImageDraw.Draw(im),im);im=r if isinstance(r,Image.Image) else im;a=np.asarray(im.convert('RGBA'),np.float32)/255.;b=bpy.data.images.new(name,im.width,im.height);b.pixels.foreach_set(a[::-1].ravel());b.pack();return b
def shown(name,img,emit=0.,r=.5,uvmap='wall',col=1.):
    """a material that shows a picture, lit from behind if emit"""
    m=bpy.data.materials.get(name)
    if m:return m
    g=E.G(name);b=g.n('BsdfPrincipled');t=g.n('TexImage');t.image=img;t.extension='EXTEND';u=g.n('UVMap',uv_map=uvmap);g.set(t.inputs[0],u.outputs[0]);b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=.3
    if emit:b.inputs['Base Color'].default_value=(.01,.01,.01,1);g.set(b.inputs['Emission Color'],t.outputs[0]);b.inputs['Emission Strength'].default_value=emit;g.m.cycles.emission_sampling='NONE'
    else:g.set(b.inputs['Base Color'],t.outputs[0])
    return g.surf(b.outputs[0])
def panel(p,w,h,mat,rot=(0,0,0),parent=None,name='panel'):
    """a flat picture, upright, facing -y"""
    o=E.mesh_obj(name,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],mat,uv=[(0,0),(1,0),(1,1),(0,1)]);o.location=p;o.rotation_euler=rot
    if parent:o.parent=parent
    return o
# ---- hands
def handframe(a,s='R'):
    """the palm: centre, across, along the fingers, out of the palm. In the space clothes are cut in"""
    S=lambda b:X.spot(a,s+' '+b);h,f1,f2,f4,tip=S('Hand'),S('Finger1'),S('Finger2'),S('Finger4'),S('Finger22');al=f2-h;al/=np.linalg.norm(al);ac=f1-f4;ac-=al*(ac@al);ac/=np.linalg.norm(ac);n=np.cross(al,ac);d=tip-f2;d-=al*(d@al);n=n if n@d>0 else -n;return h*.35+f2*.65,ac,al,n/np.linalg.norm(n)
def hold(a,s,name,geo,mat,at=(0,0,0),turn=None,uv=None):
    """geo is in centimetres: x towards the index finger, y along the fingers, z out of the palm"""
    c,ac,al,n=handframe(a,s);R=np.stack([ac,al,n]);P=np.array(geo[0],float)
    if turn is not None:P=P@np.array(turn.to_matrix()).T
    return X.attach(a,name,((P+np.array(at))@R+c).tolist(),geo[1],mat,s+' Hand',uv=uv)
def phone(a,s='R',at=(0,2,3.),turn=None,screen=None,es=2.2):
    b=hold(a,s,'phone',cuboid((0,0,0),(7.2,14.6,.8)),M('phone',(.012,.012,.014),.25,.3),at,turn);w,h=6.6,13.8;g=([(-w/2,-h/2,.42),(w/2,-h/2,.42),(w/2,h/2,.42),(-w/2,h/2,.42)],[(0,1,2,3)]);m=screen or M('screen',(.02,.02,.02),.15,emit=(.32,.52,1.),es=es);return b,hold(a,s,'screen',g,m,at,turn,uv=[(0,0),(1,0),(1,1),(0,1)])
def mug(a,s='R',c=(.55,.06,.05),name='mug',at=(0,1.5,4.6),turn=None):
    prof=[(3.3,-4.6),(3.7,-4.2),(3.9,0),(3.9,4.8),(3.5,4.8),(3.4,-3.6)];n=18;Vs=[(r*math.cos(j/n*math.tau),r*math.sin(j/n*math.tau),z) for r,z in prof for j in range(n)];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]+[tuple(range(n))[::-1]]
    # the mug stands up along the arm's outside: across the palm
    T=turn or Q((0,1,0),rad(90));return hold(a,s,name,(Vs,F),M(name,c,.25),at,T)
# ---- animals
class Animal:
    """goose, deer, beagle, shepherd, horse. pose(t) gives {bone: (nod, tilt, turn)} in degrees, path(t) gives place and facing"""
    def __init__(s,k,at=(0,0,0),yaw=0,scale=1.,pose=None,path=None,lift=None):
        with bpy.data.libraries.load(HERE+'people/'+k+'.blend') as (a,b):b.objects=list(a.objects)
        o={x.type:x for x in b.objects};s.arm,s.me=o['ARMATURE'],o['MESH'];s.name=k;[E.link(x) for x in(s.arm,s.me)];s.root=empty(at,yaw,k+'_at');s.root.scale=(scale,)*3
        s.l0=np.array(s.arm.location);s.r0=s.arm.rotation_euler.to_quaternion();s.arm.rotation_mode='QUATERNION';s.arm.parent=s.root;s.where=at;s.yaw=yaw;s.pose=pose;s.path=path;s.lift=lift;s.names=[b.name for b in s.arm.pose.bones];s.short={b.name.split(' ',2)[2] if b.name.startswith('Bip01') and len(b.name.split(' ',2))>2 else b.name:i for i,b in enumerate(s.arm.pose.bones)};s.W=[s.r0@b.matrix_local.to_quaternion() for b in s.arm.data.bones]
        s.me.data.polygons.foreach_set('use_smooth',[True]*len(s.me.data.polygons));m=s.me.modifiers.new('s','SUBSURF');m.levels=0;m.render_levels=1;A.ALL.append(s)
    def bonekey(s,n):
        for k,i in s.short.items():
            if k==n or k.endswith(' '+n):return i
        raise KeyError(n+' not in '+str(list(s.short)))
    def compute(s,t):
        q=np.zeros((len(s.names),4),np.float32);q[:,0]=1
        for n,(p,r,y) in (s.pose(t) if s.pose else {}).items():
            i=s.bonekey(n);d=Q((0,0,1),rad(y))@Q((0,1,0),rad(r))@Q((1,0,0),rad(p));q[i]=tuple(s.W[i].inverted()@d@s.W[i])
        at,yaw=s.path(t) if s.path else (s.where,s.yaw);l,r=s.l0,s.r0
        if s.lift:dz,p,ro=s.lift(t);l=l+np.array([0,0,dz]);r=Q((0,1,0),rad(ro))@Q((1,0,0),rad(p))@r
        return q,l,tuple(r),at,yaw
def waddle(f=2.2,amp=1.):
    """a goose with somewhere to be"""
    def pose(t):
        s=math.sin(t*f*math.tau/2);c=math.cos(t*f*math.tau);return {'L Thigh':(28*s*amp,0,0),'R Thigh':(-28*s*amp,0,0),'L Calf':(max(0,-s)*-24*amp,0,0),'R Calf':(max(0,s)*-24*amp,0,0),'Spine1':(0,5*s*amp,0),'Neck1':(9*c*amp,0,0),'Head':(-9*c*amp,0,0),'Tail':(0,0,12*s*amp)}
    return pose
# ---- hats, beards and suits
def santa_hat(a,name='santahat',tilt=1.,front=4.4,back=-.3):
    """red felt over the ears, white fur, and a tip that falls over"""
    ce,ax,ay,yb,az,e=X.skull(a);sc=ay/9.8;Vs,F=[],[];nu=36;red=X.cloth('santa',(.36,.010,.012),'wool');fur=X.cloth('fur',(.80,.78,.74),'fur');B0=[X.shell_at(a,j/nu*math.tau,X.rim(a,j/nu*math.tau,front,back),1.,.25*sc) for j in range(nu)];c0=np.mean(B0,0);sd=1 if tilt>=0 else -1;tl=abs(tilt)
    # the line through the middle of the hat: up, over, and down beside the ear
    S_=[0,3,6,9,12,15,18,21,24,27,30,33];R_=[1.,1.,.93,.80,.64,.50,.40,.32,.26,.21,.17,.13];pts=[];p=np.array([0.,0.,0.]);an=0.
    for i,s in enumerate(S_):
        pts.append((p.copy(),an));bend=0 if s<8 else 26*tl
        if i<len(S_)-1:an=min(172,an+bend);d=np.array([math.sin(rad(an))*.93*sd,math.sin(rad(an))*.36,math.cos(rad(an))]);p=p+d*3*sc
    for i,(q,an) in enumerate(pts):
        r=R_[i];x_=np.array([math.cos(rad(an))*sd,0,-math.sin(rad(an))]);y_=np.array([0,1.,0])
        for j in range(nu):
            b=B0[j]-c0;w=min(1,i/2.5);flat=np.array([b[0],b[1],b[2]*(1-w)]);k=r*(1+.045*math.sin(3*j/nu*math.tau+i*.9)*(i>1)+.03*math.sin(5*j/nu*math.tau-i*1.7)*(i>2));Vs.append(tuple(c0+q+x_*flat[0]*sd*k+y_*flat[1]*k+np.array([0,0,flat[2]])))
    for i in range(len(pts)-1):
        for j in range(nu):F.append((i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j))
    h=X.attach(a,name,Vs,F,red,'Head');m=h.modifiers.new('s','SUBSURF');m.levels=0;m.render_levels=1;top=np.array(Vs[-nu:]).mean(0);Bv,Bf=[],[];n=10
    for j in range(nu):
        d=B0[j]-c0;d[2]=0;d/=np.linalg.norm(d)
        for q in range(n):s=q/n*math.tau;k=1+.09*math.sin(j*2.7+q*1.9);Bv.append(tuple(B0[j]+d*.3*sc+(d*math.cos(s)*1.35+np.array([0,0,1.])*math.sin(s)*2.2)*k*sc))
    for j in range(nu):
        for q in range(n):Bf.append((j*n+q,((j+1)%nu)*n+q,((j+1)%nu)*n+(q+1)%n,j*n+(q+1)%n))
    b=X.attach(a,name+'_fur',Bv,Bf,fur,'Head');p=X.ball(a,name+'_pom',top,2.7*sc,fur,'Head',lump=.16);X.scalp(a,front,back);return [h,b,p]
def beard(a):
    """white, soft, full of crumbs"""
    fur=X.cloth('beard',(.78,.76,.72),'fur');P,W=X.weights(a.me);h=X.spot(a,'Head');e=(X.spot(a,'LEye')+X.spot(a,'REye'))/2;face=W['Head']+sum(w for k,w in W.items() if any(q in k for q in('Lip','lip','Mouth','Cheek','Jaw','Nose')));Qp=P[(face>.4)&(P[:,2]<e[2])];y0=Qp[:,1].min();mz=e[2]-6.8;Vs,F=[],[];nu,nv=26,16;r=random.Random(3)
    for i in range(nv+1):
        v=i/nv;z=mz-1.2-v*15.5;wd=(7.9*(1-v**2.4)**.5)*(.92+.16*math.sin(v*3)) if v<1 else 0
        for j in range(nu+1):
            u=j/nu*2-1;x=u*wd;yy=y0+2.6+7.5*abs(u)**2.3-2.9*math.sin(v*math.pi*.8+.3)*(1-abs(u)**2*.6);Vs.append((x+.35*math.sin(z*1.7+j),yy+.45*math.sin(j*2.1+z*1.2),z+1.1*math.sin(j*1.3)*v+(abs(u)**3)*7.*(1-v)))
    for i in range(nv):
        for j in range(nu):a0=i*(nu+1)+j;F.append((a0,a0+1,a0+nu+2,a0+nu+1))
    b=X.attach(a,'beard',Vs,F,fur,'Head');s=b.modifiers.new('t','SOLIDIFY');s.thickness=1.9;s.offset=-1;s=b.modifiers.new('sub','SUBSURF');s.levels=0;s.render_levels=1
    for sg in(-1,1):
        Mv,Mf=ellipsoid((0,0,0),(4.1,1.5,1.55),14);Mv=[(x*1.+sg*3.3,y+y0-.1+.055*x*x*.5,z+mz+.9-.12*abs(x+sg*2.2)*1.3) for x,y,z in Mv];X.attach(a,'tash%d'%sg,Mv,Mf,fur,'Head')
        Ev,Ef=ellipsoid((sg*3.3,y0+1.9,e[2]+2.5),(2.1,.8,.62),10);X.attach(a,'eyebrow%d'%sg,Ev,Ef,fur,'Head')
    return b
def santa_suit(a,hat=False,white=True):
    red=(.36,.010,.012);X.coat(a,red,'santa','wool',26,3.2);fur=X.cloth('fur',(.80,.78,.74),'fur');P,W=X.weights(a.me);trousers(a,red,'santa','wool',1.4)
    pe,sp=X.spot(a,'Pelvis'),X.spot(a,'Spine2');tor=sum(W.get(k,0) for k in('Pelvis','Spine','Spine1','Spine2','L Thigh','R Thigh'));coat=bpy.data.objects[a.name+'_coat'];C=np.empty(len(coat.data.vertices)*3,np.float32);coat.data.vertices.foreach_get('co',C);C=C.reshape(-1,3);n=36
    # a proper belly
    for v in coat.data.vertices:
        z=(v.co.z-(pe[2]+9))/21.;x=v.co.x/21.
        if v.co.y<2 and abs(z)<1.25 and abs(x)<1.2:v.co.y-=9.5*max(0,1-z*z*.8)*max(0,1-x*x)
    coat.data.vertices.foreach_get('co',C.ravel()) if 0 else None;C=np.array([tuple(v.co) for v in coat.data.vertices])
    def ring(z,name,mat,rr,h,pad=.4,w=None,bone=None):
        k=(np.abs(C[:,2]-z)<3.2)&(np.abs(C[:,0])<27);D=C[k];ce=np.array([0,D[:,1].mean()]);t=np.arctan2(D[:,1]-ce[1],D[:,0]);R=np.hypot(D[:,0],D[:,1]-ce[1]);Vs,F=[],[];m=10;RR=[]
        for j in range(n):p=j/n*math.tau;q=np.abs((t-p+math.pi)%math.tau-math.pi)<.22;RR.append(R[q].max() if q.any() else 17)
        RR=np.array(RR)
        for _ in range(2):RR=(np.roll(RR,1)+np.roll(RR,-1)+2*RR)/4
        for j in range(n):
            p=j/n*math.tau;d=np.array([math.cos(p),math.sin(p),0]);c=np.array([ce[0],ce[1],z])+d*(RR[j]+pad)
            for q in range(m):s=q/m*math.tau;Vs.append(tuple(c+d*math.cos(s)*rr+np.array([0,0,1.])*math.sin(s)*h))
        for j in range(n):
            for q in range(m):F.append((j*m+q,((j+1)%n)*m+q,((j+1)%n)*m+(q+1)%m,j*m+(q+1)%m))
        o=X.attach(a,name,Vs,F,mat);X.follow(a,o,Vs,src=coat);return o,RR,ce
    ring(C[:,2].min()+2.4,'hemfur',fur,2.0,3.0);o,RR,ce=ring(pe[2]+5.5,'belt',M('belt',(.012,.011,.011),.35),.7,2.9);y=ce[1]-RR[int(n*.75)]-1.4;bk=M('buckle',(.75,.52,.16),.28,1.);X.attach(a,'buckle',*join(cuboid((0,y,pe[2]+5.5+3.0),(9,.8,1.3)),cuboid((0,y,pe[2]+5.5-3.0),(9,.8,1.3)),cuboid((-4,y,pe[2]+5.5),(1.2,.8,7)),cuboid((4,y,pe[2]+5.5),(1.2,.8,7))),bk,'Spine');boots(a,fur)
    for s in 'LR':cuff(a,s,fur)
    # fur down the front, and a collar
    Vs,F=[],[];zz=np.linspace(C[:,2].min()+3,X.spot(a,'Neck')[2]-3,14)
    for i,z in enumerate(zz):
        k=(np.abs(C[:,2]-z)<2.6)&(np.abs(C[:,0])<5);y=C[k][:,1].min()-.5 if k.any() else -12
        for q in range(8):s=q/8*math.tau;Vs.append((math.cos(s)*2.5,y+math.sin(s)*1.2,z))
    for i in range(len(zz)-1):
        for q in range(8):F.append((i*8+q,i*8+(q+1)%8,(i+1)*8+(q+1)%8,(i+1)*8+q))
    o=X.attach(a,'frontfur',Vs,F,fur);X.follow(a,o,Vs,src=coat)
    if white:beard(a)
    if hat:santa_hat(a)
def boots(a,fur=None,mat=None,up=17.):
    """black boots, and white fur where they end"""
    P,W=X.body(a);src=a.me;an=X.spot(a,'L Foot')[2];mt=mat or M('bootl',(.012,.011,.011),.32);z=lambda *k:sum(W.get(x,0) for x in k);keep=(z('L Foot','R Foot','L Toe0','R Toe0','L Calf','R Calf')>.5)&(P[:,2]<an+up);o=src.copy();o.data=src.data.copy();bpy.context.scene.collection.objects.link(o);o.name=a.name+'_boots';o.parent=a.arm
    if o.data.shape_keys:o.shape_key_clear()
    bm=bmesh.new();bm.from_mesh(o.data)
    if len(bm.verts)!=len(P):bm.free();bpy.data.objects.remove(o);return
    bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts)],context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.05)
    for _ in range(3):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:k=max(0,min(1,(v.co.z-an)/up));d=v.normal*(.75+1.5*k);d.z=max(d.z,-.12);v.co+=d
    bm.to_mesh(o.data);bm.free();o.data.materials.clear();o.data.materials.append(mt);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
    for s in 'LR':
        c=X.spot(a,s+' Calf');f=X.spot(a,s+' Foot');u=(an+up-.5-f[2])/(c[2]-f[2]);p0=f+(c-f)*u;k=(W[s+' Calf']>.4)&(np.abs(P[:,2]-p0[2])<4);R_=np.hypot(P[k][:,0]-p0[0],P[k][:,1]-p0[1]).max()+2.6 if k.any() else 8.5;Vs,F=[],[];n,m=18,8
        for j in range(n):
            q=j/n*math.tau;d=np.array([math.cos(q),math.sin(q),0])
            for i in range(m):t=i/m*math.tau;Vs.append(tuple(p0+d*(R_+1.5*math.cos(t))+np.array([0,0,2.3*math.sin(t)])))
        for j in range(n):
            for i in range(m):F.append((j*m+i,((j+1)%n)*m+i,((j+1)%n)*m+(i+1)%m,j*m+(i+1)%m))
        if fur:X.attach(a,'bootfur'+s,Vs,F,fur,s+' Calf')
def cuff(a,s,mat,r=1.9,h=2.6):
    f,h_=X.spot(a,s+' Forearm'),X.spot(a,s+' Hand');d=h_-f;L=np.linalg.norm(d);d/=L;c=f+d*(L*.93);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(d,u);Vs,F=[],[];n,m=16,8
    for j in range(n):
        p=j/n*math.tau;q=u*math.cos(p)+w*math.sin(p)
        for k in range(m):t=k/m*math.tau;Vs.append(tuple(c+q*(5.2+r*math.cos(t))+d*h*math.sin(t)))
    for j in range(n):
        for k in range(m):F.append((j*m+k,((j+1)%n)*m+k,((j+1)%n)*m+(k+1)%m,j*m+(k+1)%m))
    return X.attach(a,'cuff'+s,Vs,F,mat,s+' Forearm')
def trousers(a,c,name,kind='wool',thick=1.2,mat=None):
    """trousers over the trousers"""
    src=a.me;P,W=X.weights(src);z=lambda *k:sum(W.get(x,0) for x in k);leg=z('L Thigh','R Thigh','L Calf','R Calf','Pelvis','Spine');foot=z('L Foot','R Foot','L Toe0','R Toe0');keep=(leg>.55)&(foot<.4)&(P[:,2]>X.spot(a,'L Foot')[2]*.75)
    o=src.copy();o.data=src.data.copy();bpy.context.scene.collection.objects.link(o);o.name=a.name+'_trousers';o.parent=a.arm
    if o.data.shape_keys:o.shape_key_clear()
    bm=bmesh.new();bm.from_mesh(o.data)
    if len(bm.verts)!=len(P):bm.free();bpy.data.objects.remove(o);return None
    bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts)],context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.05)
    for _ in range(3):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.6,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:v.co+=v.normal*thick*(1+.25*math.sin(v.co.z*.35))
    bm.to_mesh(o.data);bm.free();o.data.materials.clear();o.data.materials.append(mat or X.cloth(name,c,kind));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
    X.hide(a,keep,P);return o
def neon():
    """1986 has called"""
    m=bpy.data.materials.get('neon')
    if m:return m
    g=E.G('neon');b=g.n('BsdfPrincipled');tc=g.n('TexCoord');sp=g.n('SeparateXYZ');g.set(sp.inputs[0],tc.outputs['Object']);x,z=sp.outputs[0],sp.outputs[2];pk,tu,ye,pu=(.95,.02,.32,1),(.0,.62,.55,1),(.95,.80,.02,1),(.22,.03,.62,1)
    zig=g.math('ADD',z,g.math('MULTIPLY',g.math('ABSOLUTE',x),-.62));f1=g.rng(zig,113.,113.4,0,1);f2=g.rng(zig,118.,118.4,0,1);c=g.mix(f1,tu,ye);c=g.mix(f2,c,pk);low=g.rng(z,88.,88.4,1,0);c=g.mix(low,c,pu);g.set(b.inputs['Base Color'],c);b.inputs['Roughness'].default_value=.32;b.inputs['Specular IOR Level'].default_value=.55;b.inputs['Sheen Weight'].default_value=.2
    n=g.n('TexNoise',i_Scale=.13,i_Detail=3.,i_Roughness=.5,i_Distortion=1.2);g.set(n.inputs['Vector'],tc.outputs['Object']);k=g.n('Bump',i_Strength=.5,i_Distance=1.6);g.set(k.inputs['Height'],n.outputs[0]);g.set(b.inputs['Normal'],k.outputs[0]);g.set(b.inputs['Emission Color'],c);b.inputs['Emission Strength'].default_value=.10;g.m.cycles.emission_sampling='NONE';return g.surf(b.outputs[0])
def tracksuit(a,band=True):
    c=X.coat(a,(1,0,1),'neon_','wool',7,1.9);c.data.materials.clear();c.data.materials.append(neon());trousers(a,None,'x',mat=neon(),thick=1.5)
    if band:
        ce,Mp,nu,nv,lo=X.headmap(a,pad=0.);ce,ax,ay,yb,az,e=X.skull(a);sc=ay/9.8;Vs,F=[],[];n=10;m=M('band',(.95,.02,.32),.8,emit=(.95,.02,.32),es=.10)
        for j in range(nu):
            p=j/nu*math.tau;t=X.rim(a,p,4.9,3.2);d=np.array([math.cos(t)*math.cos(p),math.cos(t)*math.sin(p),math.sin(t)]);c0=ce+d*(X.felt(a,p,t,2)+.05);f_=np.array([math.cos(p),math.sin(p),0.])
            for q in range(n):s=q/n*math.tau;Vs.append(tuple(c0+f_*(.10+.42*math.cos(s))*sc+np.array([0,0,1.55*math.sin(s)])*sc))
        for j in range(nu):
            for q in range(n):F.append((j*n+q,((j+1)%nu)*n+q,((j+1)%nu)*n+(q+1)%n,j*n+(q+1)%n))
        X.attach(a,'band',Vs,F,m,'Head');X.press(a,lambda c:max(0,1-abs(c.z-(e[2]+(4.9+(3.2-4.9)*(c.y-(ce[1]-ay))/(ay+yb))*sc))/(3.4*sc))**.7)
    return c
def earmuffs(a,c=(.86,.80,.80)):
    """she'll wear these. Not the coat"""
    fur=X.cloth('muff%d'%(sum(c)*100),c,'fur');bd=M('muffband',(.45,.05,.14),.35);ce,ax,ay,yb,az,e=X.skull(a);_,Mp,nu,nv,lo=X.headmap(a,pad=0.);sc=ay/9.8;ez=e[2]-2.0*sc;cy=ce[1]+.6*sc
    for sg in(-1,1):X.ball(a,'muff%d'%sg,(sg*(X.felt(a,0 if sg>0 else math.pi,-.30,1)*.955+.55*sc),cy,ez),3.6*sc,fur,'Head',lump=.16,sq=(.50,1,1))
    Vs,F=[],[];n=26;m=8
    for i in range(n+1):
        t=i/n*math.pi;d=np.array([math.cos(t),0,math.sin(t)]);el=math.asin(max(0,d[2]));r=X.felt(a,0 if d[0]>0 else math.pi,el,1)+.22*sc;p=ce+d*r;p[1]=cy;k=min(1,min(i,n-i)/3.);p[2]=p[2]*k+(1-k)*(ez+2.2*sc);p[0]=p[0]*k+(1-k)*math.copysign(X.felt(a,0 if d[0]>0 else math.pi,-.05,1)+.9*sc,d[0])
        for q in range(m):s=q/m*math.tau;Vs.append(tuple(p+d*.26*sc*math.cos(s)+np.array([0,1.,0])*.8*sc*math.sin(s)))
    for i in range(n):
        for q in range(m):F.append((i*m+q,i*m+(q+1)%m,(i+1)*m+(q+1)%m,(i+1)*m+q))
    X.attach(a,'muffband',Vs,F,bd,'Head')
# ---- the folding chair, which has opinions
class Chair:
    """open(t): 1 is a chair, 0 is a bundle of tubes. path(t): place, turn as euler"""
    def __init__(s,at,yaw,cloth=('yellow',(.55,.30,.02)),open=1.,path=None,k=1.):
        s.k=k;s.open=open;s.path=path;s.root=empty(at,yaw,'chair_at');s.met=M('tubes',(.05,.055,.06),.32,.85);s.cl=M('cloth_'+cloth[0],cloth[1],.85,sheen=.4,bump=(260,.25,.002));a,b=s.geo(open if not callable(open) else open(0.));s.a=mesh('chairtubes',a[0],a[1],s.met,s.root);s.b=mesh('chaircloth',b[0],b[1],s.cl,s.root,solid=.006)
    def geo(s,o):
        E._tubes.clear() if 0 else None;keep=dict(E._tubes);E._tubes.clear();o=max(0,min(1.12,o));w=.27*(.16+.84*o);d=.24*(.22+.78*o);h=1+.32*(1-o);r=.0125;m=s.met
        for g in(-1,1):
            E.tube([(g*w,-d,0),(-g*w*.9,-d*.85,.43*h)],r,m,6);E.tube([(g*w,d,0),(-g*w*.9,d*.9,.40*h)],r,m,6);E.tube([(g*w,-d,0),(g*w*.95,d*.85,.42*h)],r,m,6);E.tube([(g*w*.95,d*.85,.42*h),(g*w,d*(1+.33*o),.88*(1+.10*(1-o)))],r,m,6);E.tube([(g*w,d,0),(g*w*.93,-d*.85,.43*h)],r,m,6);E.tube([(g*w*1.07,-d*.85,.43*h),(g*w*1.07,-d*.85,.62*h)],r,m,6);E.tube([(g*w*1.07,-d,.63*h),(g*w*1.07,d,.63*h)],.019,m,6)
        tb=E._tubes[m.name];E._tubes.clear();E._tubes.update(keep);V_,F=[],[];nu=nv=8
        for f in(lambda u,v:((u-.5)*w*1.85,-d*.88+v*d*1.76,.43*h-(.055+.22*(1-o))*math.sin(u*math.pi)*math.sin(v*2.4+.4)),lambda u,v:((u-.5)*w*1.92,d*.9+.10*v*o+(.05+.10*(1-o))*math.sin(u*math.pi),.42*h+v*(.45+.02*(1-o)))):
            k0=len(V_);V_+=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];F+=[(k0+j*(nu+1)+i,k0+j*(nu+1)+i+1,k0+(j+1)*(nu+1)+i+1,k0+(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
        return ([tuple(p) for p in tb[0]],list(tb[1])),(V_,F)
    def __call__(s,w,t):
        o=s.open(w) if callable(s.open) else s.open;a,b=s.geo(o);s.a.data.vertices.foreach_set('co',np.array(a[0],np.float32).ravel());s.a.data.update();s.b.data.vertices.foreach_set('co',np.array(b[0],np.float32).ravel());s.b.data.update()
        if s.path:p,r=s.path(w);s.root.location=p;s.root.rotation_euler=r
def present(p,s,c,ribbon=(.75,.5,.12),rot=(0,0,0),parent=None,seed=0):
    """a box, a ribbon, a bow"""
    o=empty(p,rot,'present',parent);n='%d'%(sum(c)*1000);paper=M('paper'+n,c,.38);rb=M('ribbon%d'%(sum(ribbon)*1000),ribbon,.3,.3);x,y,z=s;box((0,0,0),s,paper,bev=.004,parent=o);t=.006;w=.14*min(x,y);box((0,0,0),(w,y+t,z+t),rb,parent=o);box((0,0,0),(x+t,w,z+t),rb,parent=o);Vs,F=[],[];k=min(x,y)*.34
    for g in range(6):
        a=g/6*math.tau+.3;u=V((math.cos(a),math.sin(a),0));q=V((-u.y,u.x,0));m=9;b0=len(Vs)
        for i in range(m):f=i/(m-1);r=k*math.sin(f*math.pi)*1.;pp=u*(k*1.05*math.sin(f*math.pi*.98)*(1 if f<.5 else .75))+V((0,0,z/2+k*.62*math.sin(f*math.tau*.5)*(f<.55)+k*.30*(f>=.55)*math.sin(f*math.pi)));Vs+=[tuple(pp-q*w*.42),tuple(pp+q*w*.42)]
        F+=[(b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2) for i in range(m-1)]
    mesh('bow',Vs,F,rb,o,solid=.002);return o
def hat_geo(R=9.5,H=24,tilt=1.,nu=32,K=9):
    """a Santa hat that sits on nobody in particular. Brim around the origin, the same cut as the one people wear"""
    sc=R/9.5;S_=[0,3,6,9,12,15,18,21,24,27,30,33];R_=[1.,1.,.95,.83,.67,.52,.41,.33,.27,.21,.17,.13];pts=[];p=np.zeros(3);an=0.;Vs,F=[],[]
    for i,s in enumerate(S_):
        pts.append((p.copy(),an));bend=0 if s<8 else 26*tilt
        if i<len(S_)-1:an=min(166,an+bend);p=p+np.array([math.sin(rad(an))*.93,math.sin(rad(an))*.36,math.cos(rad(an))])*3*sc
    for i,(q,an) in enumerate(pts):
        r=R_[i]*R;x_=np.array([math.cos(rad(an)),0,-math.sin(rad(an))])
        for j in range(nu):t=j/nu*math.tau;k=r*(1+.045*math.sin(3*t+i*.9)*(i>1)+.03*math.sin(5*t-i*1.7)*(i>2));Vs.append(tuple(q+x_*math.cos(t)*k*.90+np.array([0,math.sin(t)*k*1.06,0])))
    for i in range(len(pts)-1):
        for j in range(nu):F.append((i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j))
    top=np.array(Vs[-nu:]).mean(0);Bv,Bf=[],[];n=10
    for j in range(nu):
        t=j/nu*math.tau;d=np.array([math.cos(t)*.90,math.sin(t)*1.06,0.]);c=d*(R+.4*sc)
        for q in range(n):s=q/n*math.tau;k=1+.09*math.sin(j*2.7+q*1.9);Bv.append(tuple(c+(d*math.cos(s)*1.35+np.array([0,0,1.])*math.sin(s)*2.2)*k*sc))
    for j in range(nu):
        for q in range(n):Bf.append((j*n+q,((j+1)%nu)*n+q,((j+1)%nu)*n+(q+1)%n,j*n+(q+1)%n))
    return (Vs,F),join((Bv,Bf),ellipsoid(tuple(top),(2.7*sc,)*3,16))
def loose_hat(p=(0,0,0),rot=(0,0,0),scale=1.,parent=None,**k):
    """the hat by itself, in metres"""
    o=empty(p,rot,'hat',parent);o.scale=(scale*.01,)*3;a,b=hat_geo(**k);mesh('hat_red',a[0],a[1],X.cloth('santa',(.36,.010,.012),'wool'),o,sub=1);mesh('hat_fur',b[0],b[1],X.cloth('fur',(.80,.78,.74),'fur'),o);return o
def on_bone(an,o,bone,at=(0,0,0)):
    """fixes an object to an animal's joint. at: metres from the joint, in the animal's standing pose"""
    b=an.arm.data.bones[an.names[an.bonekey(bone)]];o.parent=an.arm;o.parent_type='BONE';o.parent_bone=b.name;h=an.arm.matrix_basis if 0 else None
    M0=Matrix.LocRotScale(V(an.l0),an.r0,V(an.arm.scale))@b.matrix_local@Matrix.Translation((0,b.length,0));w=Matrix.LocRotScale(V(an.l0),an.r0,V(an.arm.scale))@b.head_local+V(at);o.matrix_parent_inverse=M0.inverted();o.location=w;return o
