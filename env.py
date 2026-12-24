# env.py : the river, the city across it, our bank, the snow
import bpy,json,math,random,os
import numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
def link(o):bpy.context.scene.collection.objects.link(o);return o
def mesh_obj(name,v,f,mat=None,uv=None,attrs=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]);me.update()
    if uv is not None:
        l=me.uv_layers.new(name='wall');l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for k,a in (attrs or {}).items():
        t=me.attributes.new(k,'FLOAT','FACE');t.data.foreach_set('value',np.asarray(a,np.float32))
    o=bpy.data.objects.new(name,me)
    if mat:me.materials.append(mat)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return link(o)
class G:
    """a short hand for wiring shader nodes"""
    def __init__(s,name,volume=False):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,kind,**k):
        n=s.t.nodes.new('ShaderNode'+kind);
        for a,v in k.items():
            if a.startswith('i_'):
                key=a[2:].replace('_',' ');key=int(key) if key.isdigit() else key;s.set(n.inputs[key],v)
            else:setattr(n,a,v)
        return n
    def set(s,i,v):
        if hasattr(v,'links') or hasattr(v,'is_linked'):s.t.links.new(v,i)
        else:i.default_value=v
    def math(s,op,a,b=None,c=None,clamp=False):
        n=s.t.nodes.new('ShaderNodeMath');n.operation=op;n.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if v is not None:s.set(n.inputs[i],v)
        return n.outputs[0]
    def mix(s,f,a,b):
        n=s.t.nodes.new('ShaderNodeMix');n.data_type='RGBA';s.set(n.inputs[0],f);s.set(n.inputs[6],a);s.set(n.inputs[7],b);return n.outputs[2]
    def ramp(s,f,*st):
        n=s.t.nodes.new('ShaderNodeValToRGB');s.set(n.inputs[0],f);e=n.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for q,(p,c) in zip(e,st):q.position=p;q.color=(*c,1) if len(c)==3 else c
        return n.outputs[0]
    def rng(s,v,a,b,c,d,clamp=True,smooth=False):
        n=s.t.nodes.new('ShaderNodeMapRange');n.clamp=clamp;n.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'
        for i,q in enumerate((v,a,b,c,d)):s.set(n.inputs[i],q)
        return n.outputs[0]
    def surf(s,o):s.t.links.new(o,s.out.inputs[0]);s.m.use_fake_user=True;return s.m
def facade():
    g=G('facade');uv=g.n('UVMap',uv_map='wall');sp=g.n('SeparateXYZ',i_0=uv.outputs[0]);A=lambda k:g.n('Attribute',attribute_name=k,attribute_type='GEOMETRY').outputs['Fac']
    seed,cw,ch,occ,glass=A('seed'),A('cw'),A('ch'),A('occ'),A('glass');u=g.math('DIVIDE',sp.outputs[0],cw);v=g.math('DIVIDE',sp.outputs[1],ch);cu=g.math('FLOOR',u);cv=g.math('FLOOR',v);fu=g.math('FRACT',u);fv=g.math('FRACT',v)
    def wn(x,y,z):
        c=g.n('CombineXYZ',i_0=x,i_1=y,i_2=z);w=g.n('TexWhiteNoise',noise_dimensions='3D',i_0=c.outputs[0]);return w
    r=wn(cu,cv,seed);rs=g.n('SeparateColor',i_0=r.outputs[1]);row=wn(cv,7.3,seed);grp=wn(g.math('FLOOR',g.math('DIVIDE',cu,4.)),cv,g.math('ADD',seed,3.1))
    lo=g.math('ADD',.10,g.math('MULTIPLY',g.math('SUBTRACT',1.,glass),.12));m=g.math('MULTIPLY',g.rng(fu,g.math('SUBTRACT',lo,.02),g.math('ADD',lo,.02),0,1),g.rng(fu,g.math('SUBTRACT',.98,lo),g.math('SUBTRACT',1.02,lo),1,0));lv=g.math('ADD',.14,g.math('MULTIPLY',g.math('SUBTRACT',1.,glass),.12))
    m=g.math('MULTIPLY',m,g.math('MULTIPLY',g.rng(fv,g.math('SUBTRACT',lv,.02),g.math('ADD',lv,.02),0,1),g.rng(fv,.86,.90,1,0)))
    # offices: whole floors and runs of windows are lit together
    p=g.math('ADD',g.math('MULTIPLY',rs.outputs[0],.50),g.math('ADD',g.math('MULTIPLY',row.outputs[0],.26),g.math('MULTIPLY',grp.outputs[0],.24)));on=g.math('LESS_THAN',p,occ)
    warm=g.ramp(rs.outputs[1],(0,(1.,.47,.16)),(.45,(1.,.60,.29)),(.72,(1.,.78,.52)),(.90,(.86,.92,1.)),(1,(.60,.78,1.)))
    room=g.math('ADD',.35,g.math('MULTIPLY',.9,fv));fur=g.n('TexNoise',noise_dimensions='3D',i_Scale=1.0);c3=g.n('CombineXYZ',i_0=g.math('MULTIPLY',sp.outputs[0],1.7),i_1=g.math('MULTIPLY',sp.outputs[1],1.3),i_2=seed);g.set(fur.inputs['Vector'],c3.outputs[0])
    e=g.math('MULTIPLY',g.math('MULTIPLY',m,on),g.math('MULTIPLY',room,g.math('MULTIPLY',g.math('POWER',rs.outputs[2],3.0),g.rng(fur.outputs[0],.3,.7,.35,1.25))))
    street=g.math('MULTIPLY',g.math('POWER',2.718,g.math('MULTIPLY',sp.outputs[1],-.30)),.05)
    wall=g.ramp(g.math('FRACT',g.math('MULTIPLY',seed,.618)),(0,(.16,.10,.075)),(.3,(.24,.20,.16)),(.55,(.13,.13,.14)),(.8,(.20,.16,.12)),(1,(.09,.095,.11)));dirt=g.n('TexNoise',i_Scale=.05,i_Detail=6.);wall=g.mix(g.math('MULTIPLY',dirt.outputs[0],.55),wall,(.03,.03,.035,1))
    dk=g.n('VectorMath',operation='SCALE');g.set(dk.inputs[0],wall);dk.inputs['Scale'].default_value=CITY['wall'];base=g.mix(m,dk.outputs[0],(.012,.016,.022,1));b=g.n('BsdfPrincipled');g.set(b.inputs['Base Color'],base);g.set(b.inputs['Roughness'],g.math('ADD',.08,g.math('MULTIPLY',.7,g.math('SUBTRACT',1.,m))));g.set(b.inputs['Specular IOR Level'],g.math('ADD',.3,g.math('MULTIPLY',m,.5)))
    ec=g.n('VectorMath',operation='SCALE');g.set(ec.inputs[0],warm);g.set(ec.inputs['Scale'],e);sc=g.n('VectorMath',operation='SCALE',i_0=(1.,.50,.20));g.set(sc.inputs['Scale'],street);ad=g.n('VectorMath',operation='ADD');g.set(ad.inputs[0],ec.outputs[0]);g.set(ad.inputs[1],sc.outputs[0]);g.set(b.inputs['Emission Color'],ad.outputs[0]);b.inputs['Emission Strength'].default_value=CITY['gain'];g.t.nodes.active=b;b.name='FACADE'
    g.surf(b.outputs[0]);g.m.cycles.emission_sampling='NONE';return g.m
CITY={'gain':2.6,'wall':.42}
def simple(name,c,r=.6,metal=0,emit=None,es=1,sheen=0,sss=0,bump=None):
    g=G(name);b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Sheen Weight'].default_value=sheen
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es;g.m.cycles.emission_sampling='NONE'
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.6,.75,1.);b.inputs['Subsurface Scale'].default_value=.05
    if bump:
        n=g.n('TexNoise',i_Scale=bump[0],i_Detail=8.,i_Roughness=.6);k=g.n('Bump',i_Strength=bump[1],i_Distance=bump[2]);g.set(k.inputs['Height'],n.outputs[0]);g.set(b.inputs['Normal'],k.outputs[0])
    return g.surf(b.outputs[0])
SHORE=440
class Live:
    """a picture that changes from frame to frame. The renderer remembers pictures, so every new one gets a new name"""
    def __init__(s,name):s.name=name;s.nodes=None;s.k=0;s.im=bpy.data.images.new(name,8,8,float_buffer=True,is_data=True)
    def set(s,a):
        """a: height x width x 3 or 4, light values, top row first"""
        if s.nodes is None:s.nodes=[n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==s.im]
        h,w=a.shape[:2]
        if a.shape[2]==3:a=np.dstack([a,np.ones((h,w),np.float32)])
        s.k+=1;im=bpy.data.images.new('%s_%d'%(s.name,s.k),w,h,float_buffer=True,is_data=True);im.pixels.foreach_set(a[::-1].astype(np.float32).ravel());old=s.im;s.im=im
        for n in s.nodes:n.image=im
        bpy.data.images.remove(old)
def city(seed=4):
    """Lower Manhattan as it stands, from its real outlines, seen from across the East River"""
    r=random.Random(seed);D=json.load(open(HERE+'/manhattan.json'));lat0,lon0=40.708,-74.0;kx=111320*math.cos(math.radians(lat0));ky=110540;d=np.array((.6,.8));n=np.array((-.8,.6));c=np.array((-560.,-330.));V,F,UV,AT=[],[],[],{k:[] for k in('seed','cw','ch','occ','glass')};lights=[]
    def ring(P,z0,z1,st,cap=True):
        a=len(V);m=len(P);peri=0
        for z in(z0,z1):
            for p in P:V.append((p[0],p[1],z))
        for i in range(m):
            j=(i+1)%m;w=math.dist(P[i],P[j]);F.append((a+i,a+j,a+m+j,a+m+i));UV.extend(((peri,z0),(peri+w,z0),(peri+w,z1),(peri,z1)));peri+=w
            for k in AT:AT[k].append(st[k])
        if cap:
            F.append(tuple(a+m+i for i in range(m)));UV.extend([(0,400)]*m)
            for k in AT:AT[k].append(st[k] if k!='occ' else -1)
    def block(P,h):
        A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
        if A<0:P=P[::-1]
        cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);gl=1. if (h>90 and r.random()<.5) else r.random()*.35;st=dict(seed=r.random()*500,cw=(1.5+r.random()*.8) if gl>.5 else 2.3+r.random()*1.3,ch=3.9 if gl>.5 else 3.2+r.random()*.5,occ=(.17+.24*r.random()**1.6) if h>60 else .17+.14*r.random(),glass=gl)
        sh=lambda k:[((p[0]-cx)*k+cx,(p[1]-cy)*k+cy) for p in P]
        if h>110 and gl<.35 and r.random()<.75:
            z=0;k=1.
            for s in(.52,.26,.14,.08):ring(sh(k),z,z+h*s,st);z+=h*s;k*=.80+.06*r.random()
            tip=h+h*.05;a=len(V);Q=sh(k*1.1);[V.append((q[0],q[1],h)) for q in Q];V.append((cx,cy,tip+(18 if r.random()<.35 else 2)));
            for i in range(len(Q)):
                F.append((a+i,a+(i+1)%len(Q),a+len(Q)));UV.extend(((0,400),(0,400),(0,400)));[AT[q].append(st[q] if q!='occ' else -1) for q in AT]
            lights.append((cx,cy,tip+9,'red'))
        else:
            ring(P,0,h,st);
            if h>40:
                ring(sh(.45),h,h+4+r.random()*5,{**st,'occ':-1.})
                if r.random()<.4 and h>120:lights.append((cx,cy,h+9,'red'))
    for b in D:
        P=[((p[0]-lon0)*kx,(p[1]-lat0)*ky) for p in b['polygon'][:-1]];Q=[]
        for p in P:q=np.array(p)-c;Q.append((float(q@d),float(q@n)))
        cx=sum(q[0] for q in Q)/len(Q);cy=sum(q[1] for q in Q)/len(Q)
        if cy<-60 or abs(cx)>1900 or cy>1500:continue
        Q=[(q[0],q[1]+SHORE+30+66) for q in Q]
        if min(q[1] for q in Q)<SHORE+8:continue
        block(Q,min(b['height'],420))
    # what the map leaves out: lower houses between and beside
    for k in range(520):
        x=r.uniform(-1900,1900);y=SHORE+r.uniform(18,900)**1.0;w=r.uniform(16,34);dd=r.uniform(16,30);h=r.uniform(14,46)*(1 if abs(x)<700 else 1.0);a=r.uniform(-.2,.2)
        block([(x+math.cos(a)*sx*w/2-math.sin(a)*sy*dd/2,y+math.sin(a)*sx*w/2+math.cos(a)*sy*dd/2) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],h)
    o=mesh_obj('city',V,F,facade(),UV,AT);
    return o,lights
def tile(name,N,slope,fn,seed=1):
    """a picture of slopes that repeats without a seam: far cheaper than working out waves and snow grain for every ray. fn(kx,ky)= how strong each wave is"""
    if name in bpy.data.images:return bpy.data.images[name]
    r=np.random.default_rng(seed);k=np.fft.fftfreq(N,1/N);kx,ky=np.meshgrid(k,k);K=np.hypot(kx,ky);K[0,0]=1;A=np.sqrt(np.maximum(fn(kx,ky,K),0));A[0,0]=0;H=np.fft.fft2(r.normal(0,1,(N,N)))*A;gx=np.real(np.fft.ifft2(1j*kx*H));gy=np.real(np.fft.ifft2(1j*ky*H));q=slope/np.sqrt((gx*gx+gy*gy).mean());P=np.zeros((N,N,4),np.float32);P[...,0]=gx*q;P[...,1]=gy*q;h=np.real(np.fft.ifft2(H));P[...,2]=(h-h.mean())/h.std();P[...,3]=1
    im=bpy.data.images.new(name,N,N,float_buffer=True,is_data=True);im.pixels.foreach_set(P.ravel());return im
def slopes(g,parts,strength=1.,base=None):
    """parts: (image, metres per repeat, how much, node name). Gives a normal for something lying down"""
    tc=g.n('TexCoord');tot=None
    for im,size,k,nm in parts:
        mp=g.n('Mapping');mp.name=nm;mp.inputs['Scale'].default_value=(1/size,)*3;g.set(mp.inputs[0],tc.outputs['Object']);t=g.n('TexImage');t.image=im;t.interpolation='Linear';g.set(t.inputs[0],mp.outputs[0]);v=g.n('VectorMath',operation='MULTIPLY',i_1=(-k*strength,-k*strength,0));g.set(v.inputs[0],t.outputs[0])
        if tot is None:tot=v.outputs[0]
        else:q=g.n('VectorMath',operation='ADD');g.set(q.inputs[0],tot);g.set(q.inputs[1],v.outputs[0]);tot=q.outputs[0]
    if base is None:base=g.n('NewGeometry').outputs['Normal']
    q=g.n('VectorMath',operation='ADD');g.set(q.inputs[0],tot);g.set(q.inputs[1],base);z=g.n('VectorMath',operation='NORMALIZE');g.set(z.inputs[0],q.outputs[0]);return z.outputs[0]
WAVES=dict(a=.085,b=.075,c=.05)
def water():
    g=G('water');b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(.004,.007,.011,1);b.inputs['Roughness'].default_value=.05;b.inputs['IOR'].default_value=1.33;b.inputs['Specular IOR Level'].default_value=.5
    wind=lambda p,d:lambda kx,ky,K:K**-p*np.exp(-(1.6/K)**2)*(.25+.75*(np.cos(np.arctan2(ky,kx)-d))**2)
    w1=tile('waves1',512,1.,wind(3.4,1.2),1);w2=tile('waves2',512,1.,wind(3.0,1.9),2)
    g.set(b.inputs['Normal'],slopes(g,((w1,31.,WAVES['a'],'FLOWa'),(w2,8.3,WAVES['b'],'FLOWb'),(w1,2.1,WAVES['c'],'FLOWc'))));m=g.surf(b.outputs[0])
    return mesh_obj('river',[(-3000,3.6,-3.2),(3000,3.6,-3.2),(3000,SHORE+4,-3.2),(-3000,SHORE+4,-3.2)],[(0,1,2,3)],m)
def flow(t):
    """the river moves"""
    m=bpy.data.materials.get('water')
    if not m:return
    for n,(x,y) in(('FLOWa',(.9,-.35)),('FLOWb',(-.32,.55)),('FLOWc',(.22,.30))):
        q=m.node_tree.nodes[n];s=q.inputs['Scale'].default_value[0];q.inputs['Location'].default_value=(x*t*s,y*t*s,0)
def snow_mat(name='snow',col=(.80,.84,.90),scale=1.,strength=1.):
    g=G(name);b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.3
    s1=tile('snow1',1024,1.,lambda kx,ky,K:K**-2.9*np.exp(-(K/340)**2),5);s2=tile('snow2',512,1.,lambda kx,ky,K:K**-2.2*np.exp(-(K/200)**2),6)
    g.set(b.inputs['Normal'],slopes(g,((s1,5.3*scale,.16,'S1'),(s2,.61*scale,.10,'S2')),strength));return g.surf(b.outputs[0])
def bank(seed=2,x0=-60,x1=60,y0=-45,y1=3.4,prints=True):
    """our side: trodden snow that really has bumps in it, a kerb, a railing"""
    r=np.random.default_rng(seed);sx,sy=.10,.10;fine=((-14,14),(-13,3.3));sn=snow_mat()
    def patch(ax,bx,ay,by,step,name,amp=1):
        X=np.arange(ax,bx+step*.5,step);Y=np.arange(ay,by+step*.5,step);xx,yy=np.meshgrid(X,Y);z=np.zeros_like(xx)
        for f,a in((.13,.10),(.41,.05),(1.3,.022),(3.7,.010)):
            for _ in range(4):t=r.random()*6.28;p=r.random()*6.28;z+=a*.5*np.sin((xx*math.cos(t)+yy*math.sin(t))*f*2+p)
        if prints and amp:
            for _ in range(int((bx-ax)*(by-ay)*2.4)):
                px,py=r.uniform(ax,bx),r.uniform(ay,by);t=r.normal(1.57,.6);c,s=math.cos(t),math.sin(t);i0,i1=int((px-ax-.25)/step),int((px-ax+.25)/step)+1;j0,j1=int((py-ay-.25)/step),int((py-ay+.25)/step)+1;i0,j0=max(i0,0),max(j0,0);qx=xx[j0:j1,i0:i1]-px;qy=yy[j0:j1,i0:i1]-py;u=(qx*c+qy*s)/.155;v=(-qx*s+qy*c)/.062;d=u*u+v*v;z[j0:j1,i0:i1]-=.045*np.exp(-d**2)-.018*np.exp(-(np.sqrt(d)-1.35)**2*8)
        import perform;perform.GROUND.append((X[0],Y[0],step,z-.02,0.));V=np.stack([xx,yy,z-.02],-1).reshape(-1,3);n,m=len(X),len(Y);i=np.arange((m-1)*n).reshape(m-1,n)[:,:-1].ravel();F=np.stack([i,i+1,i+n+1,i+n],-1);return mesh_obj(name,V.tolist(),F.tolist(),sn,smooth=True)
    patch(*fine[0],*fine[1],.045,'snow_near')
    for k,(a,b_,c,d) in enumerate(((x0,-14,y0,y1),(14,x1,y0,y1),(-14,14,y0,-13))):patch(a,b_,c,d,.5,'snow_far%d'%k,0)
    st=simple('stone',(.16,.155,.15),.8,bump=(14,.5,.02));cube((0,3.75,-.45),(x1-x0,.7,1.1),st);cube((0,3.75,.13),(x1-x0,.74,.10),sn,bev=.04);iron=simple('iron',(.012,.013,.015),.38,.6)
    for i in range(int((x1-x0)/2.4)+1):
        x=x0+i*2.4;tube([(x,3.8,.1),(x,3.8,1.12)],.028,iron);ball((x,3.8,1.17),.045,iron)
    for z,rr in((1.08,.026),(.62,.014),(.24,.014)):tube([(x0,3.8,z),(x1,3.8,z)],rr,iron)
    for i in range(int((x1-x0)/.16)):
        if abs(x0+i*.16)<18:tube([(x0+i*.16,3.8,.24),(x0+i*.16,3.8,1.08)],.007,iron,4)
    cube((0,3.8,1.115),(x1-x0,.05,.030),sn,bev=.012)
def cube(p,s,mat,rot=(0,0,0),bev=0):
    v=[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=mesh_obj('cube',v,f,mat);o.location=p;o.rotation_euler=rot
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    return o
_tubes={}
def tube(pts,r,mat,N=8,close=False,rad=None):
    """collected and turned into one object per material, because thousands of small objects are slow"""
    P=[Vector(p) for p in pts];V,F=_tubes.setdefault(mat.name,([],[]));ref=Vector((.12,.2,.97));k0=len(V);n=len(P)
    for i,p in enumerate(P):
        d=((P[(i+1)%n] if close or i<n-1 else P[i])-(P[i-1] if close or i>0 else P[i])).normalized();a=d.cross(ref if abs(d.dot(ref))<.95 else Vector((1,0,0))).normalized();b=d.cross(a);q=rad(i/(n-1)) if rad else r
        for j in range(N):t=j/N*2*math.pi;V.append(p+(a*math.cos(t)+b*math.sin(t))*q)
    for i in range(n if close else n-1):
        for j in range(N):a=k0+i*N+j;b=k0+i*N+(j+1)%N;c=k0+((i+1)%n)*N+(j+1)%N;e=k0+((i+1)%n)*N+j;F.append((a,b,c,e))
    if not close:F.append(tuple(k0+j for j in range(N))[::-1]);F.append(tuple(k0+(n-1)*N+j for j in range(N)))
def ball(p,r,mat,N=12,sq=(1,1,1)):
    V,F=_tubes.setdefault(mat.name,([],[]));k=len(V);H=N//2;V.append(Vector((p[0],p[1],p[2]+r*sq[2])))
    for i in range(1,H):
        for j in range(N):a=i/H*math.pi;b=j/N*2*math.pi;V.append(Vector((p[0]+r*sq[0]*math.sin(a)*math.cos(b),p[1]+r*sq[1]*math.sin(a)*math.sin(b),p[2]+r*sq[2]*math.cos(a))))
    V.append(Vector((p[0],p[1],p[2]-r*sq[2])));e=len(V)-1
    for j in range(N):F.append((k,k+1+j,k+1+(j+1)%N));F.append((e,k+1+(H-2)*N+(j+1)%N,k+1+(H-2)*N+j))
    for i in range(H-2):
        for j in range(N):a=k+1+i*N;F.append((a+j,a+N+j,a+N+(j+1)%N,a+(j+1)%N))
def flush_tubes():
    for m,(V,F) in _tubes.items():
        if V:mesh_obj('t_'+m,V,F,bpy.data.materials[m],smooth=True)
    _tubes.clear()
BULB=[(1,.10,.04),(1,.50,.08),(.10,1,.22),(.12,.30,1),(1,.62,.20),(1,.14,.42)]
def bulbs(a,b,sag=.6,n=26,r=.028,strength=16):
    wire=bpy.data.materials.get('wire') or simple('wire',(.01,.01,.01),.6);P=[]
    for i in range(n+1):
        u=i/n;P.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u-sag*math.sin(math.pi*u)))
    tube(P,.006,wire,4)
    for i,p in enumerate(P):
        k=i%6;m=bpy.data.materials.get('bulb%d'%k) or simple('bulb%d'%k,(.2,.2,.2),.3,emit=BULB[k],es=strength);ball((p[0],p[1],p[2]-.045),r,m,8,(1,1,1.4))
def lamp(x,y,h=3.7,e=46):
    iron=bpy.data.materials['iron'];tube([(x,y,0),(x,y,.5),(x,y,h-.35)],.05,iron,10,rad=lambda t:.075-.04*min(1,t*2));gl=bpy.data.materials.get('globe') or simple('globe',(.9,.8,.6),.4,emit=(1,.62,.30),es=22);ball((x,y,h),.17,gl,16,(1,1,1.15));ball((x,y,h+.22),.12,iron,10,(1.3,1.3,.4));ball((x,y,h+.27),.12,bpy.data.materials['snow'],10,(1.25,1.25,.42))
    l=bpy.data.lights.new('lamp','POINT');l.energy=e;l.color=(1,.60,.29);l.shadow_soft_size=.17;o=link(bpy.data.objects.new('lamp',l));o.location=(x,y,h);
def tree(p,h=9,seed=1,wrap=False,snowy=True):
    """a bare winter tree, grown branch by branch"""
    r=random.Random(seed);bark=bpy.data.materials.get('bark') or simple('bark',(.045,.034,.026),.9,bump=(30,.8,.02));sn=bpy.data.materials['snow']
    def grow(a,d,L,rad,lv):
        n=6;P=[Vector(a)];q=Vector(d).normalized()
        for i in range(n):q=(q+Vector((r.gauss(0,.11),r.gauss(0,.11),r.gauss(0,.07)+.035*(lv>0)))).normalized();P.append(P[-1]+q*L/n)
        tube(P,rad,bark,max(4,9-lv*2),rad=lambda t:rad*(1-.55*t))
        if snowy and 0<lv<4 and rad>.006:
            S=[x+Vector((0,0,rad*.75)) for x in P[1:]];tube(S,rad*.7,sn,5,rad=lambda t:rad*(.75-.45*t))
        if lv>=5 or rad<.004:return
        for i in range(2+(lv<3)+(r.random()<.5)):
            k=r.uniform(.45,1.) if lv else r.uniform(.55,1.);b=P[min(n,int(k*n))];ax=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.35))).normalized();grow(b,(q*.75+ax*.72).normalized(),L*r.uniform(.60,.80),rad*(1-.5*k)*.62,lv+1)
    grow(p,(r.gauss(0,.04),r.gauss(0,.04),1),h*.38,h*.020,0)
def world(top=(.006,.010,.024),low=(.05,.040,.045),mid=(.020,.021,.036),clouds=1.):
    N=256;r=np.random.default_rng(3);W_=2*N;k1=np.fft.fftfreq(N,1/N);k2=np.fft.fftfreq(W_,1/W_);kx,ky=np.meshgrid(k2,k1);K=np.hypot(kx*.55,ky*1.6);K[0,0]=1;c=np.real(np.fft.ifft2(np.fft.fft2(r.normal(0,1,(N,W_)))*K**-1.75*(K<90)));c=(c-c.mean())/c.std();c=1+clouds*(.42*np.tanh(c*.9));v=np.linspace(-1,1,N)[:,None];e=np.sin(v*math.pi/2);T=np.clip(e/.45,0,1);lo,mi,to=[np.array(x)[None,None] for x in(low,mid,top)];t=T[...,None];col=np.where(t<.12/.45,lo+(mi-lo)*(t/(.12/.45)),mi+(to-mi)*((t-.12/.45)/(1-.12/.45)));P=np.ones((N,W_,4),np.float32);P[...,:3]=col*c[...,None]
    im=bpy.data.images.new('sky',W_,N,float_buffer=True,is_data=True);im.pixels.foreach_set(P.ravel());w=bpy.data.worlds.new('night');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeTexEnvironment');e.image=im;bg=t.nodes.new('ShaderNodeBackground');bg.name='SKY';o=t.nodes.new('ShaderNodeOutputWorld');t.links.new(e.outputs[0],bg.inputs[0]);t.links.new(bg.outputs[0],o.inputs[0]);w.cycles.sampling_method='NONE';return w
