# wear.py : winter clothes, cut to fit whoever wears them: coats, scarves, knitted hats, a Santa suit
import bpy,bmesh,math,random
import numpy as np
from mathutils import Vector
import env as E
def spot(a,bone):
    """where a joint is, in the space the clothes are cut in: centimetres, feet at 0, facing -y"""
    return np.array((a.me.matrix_parent_inverse@a.me.matrix_basis).inverted()@a.arm.data.bones['Bip01 '+bone].head_local)
def cloth(name,c,kind='wool'):
    k='w_%s_%s'%(kind,name);m=bpy.data.materials.get(k)
    if m:return m
    g=E.G(k);b=g.n('BsdfPrincipled');b.inputs['Base Color'].default_value=(*c,1)
    if kind=='puffer':
        b.inputs['Roughness'].default_value=.36;b.inputs['Specular IOR Level'].default_value=.45;b.inputs['Coat Weight'].default_value=.12;b.inputs['Coat Roughness'].default_value=.3;n=g.n('TexNoise',i_Scale=.22,i_Detail=4.,i_Roughness=.5,i_Distortion=.4);tc=g.n('TexCoord');g.set(n.inputs['Vector'],tc.outputs['Object']);k2=g.n('Bump',i_Strength=.35,i_Distance=.9);g.set(k2.inputs['Height'],n.outputs[0]);g.set(b.inputs['Normal'],k2.outputs[0])
    elif kind=='knit':
        b.inputs['Roughness'].default_value=.95;b.inputs['Sheen Weight'].default_value=.12;b.inputs['Sheen Roughness'].default_value=.5;b.inputs['Sheen Tint'].default_value=(*c,1);b.inputs['Specular IOR Level'].default_value=.12;uv=g.n('UVMap',uv_map='wall');sp=g.n('SeparateXYZ',i_0=uv.outputs[0]);a=g.math('SINE',g.math('MULTIPLY',sp.outputs[0],math.tau*1.0));v=g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',sp.outputs[0]),.5));w=g.math('SINE',g.math('MULTIPLY',g.math('ADD',sp.outputs[1],v),math.tau));h=g.math('ADD',g.math('MULTIPLY',a,.5),g.math('MULTIPLY',w,.35));k2=g.n('Bump',i_Strength=.6,i_Distance=.16);g.set(k2.inputs['Height'],h);g.set(b.inputs['Normal'],k2.outputs[0]);dk=g.rng(h,-.8,.6,.42,1.15);x=g.n('VectorMath',operation='SCALE',i_0=c);g.set(x.inputs['Scale'],dk);g.set(b.inputs['Base Color'],x.outputs[0])
    elif kind=='fur':b.inputs['Roughness'].default_value=1.;b.inputs['Sheen Weight'].default_value=1.;n=g.n('TexNoise',i_Scale=2.2,i_Detail=8.,i_Roughness=.8);tc=g.n('TexCoord');g.set(n.inputs['Vector'],tc.outputs['Object']);k2=g.n('Bump',i_Strength=1.,i_Distance=.9);g.set(k2.inputs['Height'],n.outputs[0]);g.set(b.inputs['Normal'],k2.outputs[0])
    else:
        b.inputs['Roughness'].default_value=.92;b.inputs['Sheen Weight'].default_value=.18;b.inputs['Sheen Tint'].default_value=(*c,1);b.inputs['Specular IOR Level'].default_value=.15;b.inputs['Sheen Roughness'].default_value=.4;n=g.n('TexNoise',i_Scale=6.,i_Detail=6.,i_Roughness=.7);tc=g.n('TexCoord');g.set(n.inputs['Vector'],tc.outputs['Object']);q=g.n('TexNoise',i_Scale=.16,i_Detail=3.);g.set(q.inputs['Vector'],tc.outputs['Object']);k2=g.n('Bump',i_Strength=.35,i_Distance=.25);g.set(k2.inputs['Height'],g.math('ADD',n.outputs[0],g.math('MULTIPLY',q.outputs[0],5.)));g.set(b.inputs['Normal'],k2.outputs[0]);x=g.n('VectorMath',operation='SCALE',i_0=c);g.set(x.inputs['Scale'],g.rng(n.outputs[0],.3,.7,.75,1.15));g.set(b.inputs['Base Color'],x.outputs[0])
    return g.surf(b.outputs[0])
_w={}
def weights(o):
    """how much each joint holds each point"""
    k=o.data.name
    if k in _w:return _w[k]
    n=len(o.data.vertices);W={g.name.replace('Bip01 ',''):np.zeros(n,np.float32) for g in o.vertex_groups};nm=[g.name.replace('Bip01 ','') for g in o.vertex_groups]
    for v in o.data.vertices:
        for g in v.groups:W[nm[g.group]][v.index]=g.weight
    P=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',P);_w[k]=(P.reshape(-1,3),W);return _w[k]
def attach(a,name,V,F,mat,bone=None,uv=None,W=None):
    """a new piece of clothing on somebody. bone: all of it follows one joint"""
    o=E.mesh_obj(a.name+'_'+name,V,F,mat,uv=uv,smooth=True);o.parent=a.arm;o.matrix_parent_inverse=a.me.matrix_parent_inverse.copy();o.matrix_basis=a.me.matrix_basis.copy();m=o.modifiers.new('a','ARMATURE');m.object=a.arm
    if bone:o.vertex_groups.new(name='Bip01 '+bone).add(list(range(len(V))),1.,'REPLACE')
    return o
def coat(a,c,name,kind='puffer',hem=None,thick=2.0,open_=False):
    body(a);src=a.me;P,W=weights(src);z=lambda *k:sum(W.get(x,0) for x in k);torso=z('Spine','Spine1','Spine2','L Clavicle','R Clavicle','Neck');arms=z('L UpperArm','R UpperArm','L Forearm','R Forearm');pel=z('Pelvis','L Thigh','R Thigh');top=P[:,2].max();hip=float((P[:,2]*W['Pelvis']).sum()/max(W['Pelvis'].sum(),1e-6));hem=hip-(6 if hem is None else hem);hand=z('L Hand','R Hand',*[k for k in W if 'Finger' in k]);head=z('Head',*[k for k in W if k[:1] in 'MLR' and k not in('L Clavicle',) and any(q in k for q in('Eye','Lip','Mouth','Cheek','Brow','Jaw','Masseter','Caninus','Nose','Tongue','lip'))])
    keep=((torso+arms>.45)|((pel>.4)&(P[:,2]>hem)))&(hand<.35)&(head<.4)
    o=src.copy();o.data=src.data.copy();bpy.context.scene.collection.objects.link(o);o.name=a.name+'_coat';o.parent=a.arm
    if o.data.shape_keys:o.shape_key_clear()
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts) or f.material_index!=0],context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.05)
    # loose bits like buttons and zips go
    seen=set();isl=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];seen.add(v);I=[]
        while st:
            q=st.pop();I.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen:seen.add(w);st.append(w)
        isl.append(I)
    big=max(len(i) for i in isl);bmesh.ops.delete(bm,geom=[v for i in isl if len(i)<big*.25 for v in i],context='VERTS')
    for _ in range(3):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.6,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,smooth=.6);bm.normal_update()
    for _ in range(2):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update();cy=float(np.abs(P[keep][:,1]).max())
    for v in bm.verts:
        if kind=='puffer':
            arm=max(0,min(1,(abs(v.co.x)-17)/6));s=v.co.z*(1-arm)+abs(v.co.x)*1.35*arm;q=abs(math.sin(s*math.pi/6.4));d=thick*(.42+.85*q**.55)
        else:d=thick*(.75+.12*math.sin(v.co.z*.23+v.co.y*.31))
        if v.is_boundary:d*=.8
        v.co+=v.normal*d
    # the open edges turn in, so that you see thickness
    r=bmesh.ops.extrude_edge_only(bm,edges=[e for e in bm.edges if e.is_boundary]);nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:v.co-=v.normal*thick*.9
    bm.to_mesh(o.data);bm.free();o.data.materials.clear();o.data.materials.append(cloth(name,c,kind));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
    hide(a,keep,P);return o
def hide(a,keep,P):
    """what the coat covers is taken away, so that nothing pokes through"""
    if a.me.data.users>1 or not a.me.get('own'):a.me.data=a.me.data.copy();a.me['own']=1
    bm=bmesh.new();bm.from_mesh(a.me.data);bm.verts.ensure_lookup_table();core=keep.copy()
    for f in bm.faces:
        if not all(keep[v.index] for v in f.verts):
            for v in f.verts:core[v.index]=False
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==0 and all(core[v.index] for v in f.verts)],context='FACES');bm.to_mesh(a.me.data);bm.free()
def wet_eyes(a):
    """a thin shell of water over each eye, so that eyes catch the light"""
    P,W=weights(a.me);m=bpy.data.materials.get('cornea')
    if not m:
        g=E.G('cornea');t=g.n('BsdfTransparent');b=g.n('BsdfAnisotropic');b.inputs['Roughness'].default_value=.03;f=g.n('Fresnel',i_IOR=1.42);x=g.n('MixShader');g.set(x.inputs[0],g.math('MULTIPLY',f.outputs[0],1.6,clamp=True));g.t.links.new(t.outputs[0],x.inputs[1]);g.t.links.new(b.outputs[0],x.inputs[2]);m=g.surf(x.outputs[0])
    for s in 'LR':
        k=s+'Eye'
        if k not in W:continue
        Q=P[W[k]>.6]
        if len(Q)<8:continue
        A=np.c_[2*Q,np.ones(len(Q))];b,*_=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None);c=b[:3];r=math.sqrt(max(1e-6,b[3]+c@c))
        if not .6<r<2.2:continue
        V=[];F=[];n=20;H=9
        for i in range(H+1):
            for j in range(n):t=i/H*1.05;p=j/n*math.tau;bulge=1.012+.030*math.exp(-(t/.42)**2);V.append((c[0]+r*bulge*math.sin(t)*math.cos(p),c[1]-r*bulge*math.cos(t),c[2]+r*bulge*math.sin(t)*math.sin(p)))
        for i in range(H):
            for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        o=attach(a,'eye'+s,V,F,m,k);o.visible_shadow=False
def headmap(a,pad=.8,nu=40,nv=14,lo=-.15):
    """how far the head and hair reach in every direction"""
    P,W=weights(a.me);h=W['Head']+sum(w for k,w in W.items() if any(q in k for q in('Eye','Brow','Nose','Cheek')));Q=P[h>.45];e=(spot(a,'LEye')+spot(a,'REye'))/2;top=Q[:,2].max();c=np.array([0.,Q[Q[:,2]>e[2]][:,1].mean(),e[2]+2.2]);D=Q-c;R=np.linalg.norm(D,axis=1);U=D/R[:,None];M=np.zeros((nv+1,nu))
    for i in range(nv+1):
        t=lo+(math.pi/2-lo)*i/nv
        for j in range(nu):
            p=j/nu*math.tau;d=np.array([math.cos(t)*math.cos(p),math.cos(t)*math.sin(p),math.sin(t)]);k=U@d;w=k>.965;M[i,j]=(R*np.maximum(k,0))[w].max() if w.any() else 0
    M[M==0]=np.median(M[M>0])
    for _ in range(4):
        X=np.pad(M,((1,1),(0,0)),'edge');Y=np.concatenate([M[:,-1:],M,M[:,:1]],1);M=np.maximum(M*.0+(X[:-2]+X[2:]+Y[:,:-2]+Y[:,2:]+2*M)/6,M*.985)
    k=next(i for i in range(nv+1) if lo+(math.pi/2-lo)*i/nv>=.34)
    for i in range(k):M[i]=np.minimum(M[i],M[k]*(1.015+.012*(k-i)))      # not over the ears
    return c,M+pad,nu,nv,lo
def body(a):
    """the first look at somebody, before clothes hide them: points and which joints hold them"""
    if not hasattr(a,'_bw'):a._bw=weights(a.me)
    return a._bw
def follow(a,o,V,near=None,src=None):
    """a piece of clothing moves with the skin right under it"""
    P,W=weights(src) if src else body(a);V=np.asarray(V,float);nm=list(W);M=np.stack([W[n] for n in nm],1);ix=np.empty(len(V),int)
    ok=np.ones(len(P),bool) if near is None else near(P,W);I=np.flatnonzero(ok)
    for i in range(0,len(V),256):D=((V[i:i+256,None]-P[None,I])**2).sum(-1);ix[i:i+256]=I[D.argmin(1)]
    G=M[ix]
    for j,n in enumerate(nm):
        k=np.flatnonzero(G[:,j]>.01)
        if len(k):
            g=o.vertex_groups.new(name='Bip01 '+n)
            for i in k:g.add([int(i)],float(G[i,j]),'REPLACE')
    return o
def skull(a):
    """the head felt from outside: skin only, and with hair. Centre, half width, half length to the front, to the back, height, and where the eyes are"""
    if hasattr(a,'_sk'):return a._sk
    from mathutils.bvhtree import BVHTree
    P,W=body(a);me=a.me.data;nm=[(m.name.lower() if m else '') for m in me.materials];hw=W['Head']+sum(w for k,w in W.items() if any(q in k for q in('Eye','Brow','Nose','Cheek','Jaw')));co=[tuple(p) for p in P];skin,hair=[],[]
    for f in me.polygons:
        if min(hw[i] for i in f.vertices)<.4:continue
        n=nm[f.material_index] if f.material_index<len(nm) else ''
        (hair if 'opacity' in n or 'glass' in n else skin if 'head' in n else hair if 'body' not in n else []).append(tuple(f.vertices))
    e=(spot(a,'LEye')+spot(a,'REye'))/2;ix=sorted({i for f in skin for i in f});Q=P[ix];U=Q[Q[:,2]>e[2]+1.];ce=np.array([0.,(U[:,1].min()+U[:,1].max())/2,e[2]+1.5]);T1=BVHTree.FromPolygons(co,skin);T2=BVHTree.FromPolygons(co,skin+hair);nu,nv,lo=48,24,-.75;M=np.zeros((3,nv+1,nu))
    for q,T in enumerate((T1,T2)):
        for i in range(nv+1):
            t=lo+(math.pi/2-lo)*i/nv
            for j in range(nu):
                p=j/nu*math.tau;d=Vector((math.cos(t)*math.cos(p),math.cos(t)*math.sin(p),math.sin(t)));h=T.ray_cast(Vector(ce)+d*45,-d);M[q,i,j]=45-h[3] if h[0] is not None and 45-h[3]>3 else 0
        for i in range(nv,-1,-1):
            z=M[q,i]==0
            if z.any():M[q,i][z]=(M[q,i][~z].mean() if (~z).any() else M[q,min(nv,i+1)].mean())
        for _ in range(2):X=np.pad(M[q],((1,1),(0,0)),'edge');Y=np.concatenate([M[q][:,-1:],M[q],M[q][:,:1]],1);M[q]=np.maximum((X[:-2]+X[2:]+Y[:,:-2]+Y[:,2:]+4*M[q])/8,M[q]*.97)
    H=np.maximum(M[0]+.45,M[1]-1.5)            # a hat presses hair flat, but not all of it
    H=np.minimum(H,np.median(H,1)[:,None]*1.17);H=np.maximum(H,M[0]*.9)
    for _ in range(14):X=np.pad(H,((1,1),(0,0)),'edge');Y=np.concatenate([H[:,-1:],H,H[:,:1]],1);H=(X[:-2]+X[2:]+Y[:,:-2]+Y[:,2:]+4*H)/8;H[-1]=H[-1].mean()
    M[2]=np.maximum(H,M[0]*.99);M[2,-1]=M[2,-1].mean();M[2,-2]=M[2,-2]*.5+M[2,-2].mean()*.5
    k=int((.12-lo)/(math.pi/2-lo)*nv);a._skm=(M,nu,nv,lo);a._sk=(ce,(M[0,k,0]+M[0,k,nu//2])/2,M[0,k,3*nu//4],M[0,k,nu//4],M[0,-1].mean(),e);return a._sk
def felt(a,p,t,hair=0):
    """how far out the head is in one direction"""
    skull(a);M,nu,nv,lo=a._skm;i=max(0.,min(nv-1e-6,(t-lo)/(math.pi/2-lo)*nv));j=(p/math.tau*nu)%nu;i0,j0=int(i),int(j)%nu;f,g=i-i0,j-int(j);j1=(j0+1)%nu;m=M[hair];return (m[i0,j0]*(1-g)+m[i0,j1]*g)*(1-f)+(m[i0+1,j0]*(1-g)+m[i0+1,j1]*g)*f
def shell_at(a,p,t,k=1.,pad=0.,hair=2):
    """a point on the head, seen from its centre at azimuth p and height angle t"""
    ce=skull(a)[0];d=np.array([math.cos(t)*math.cos(p),math.cos(t)*math.sin(p),math.sin(t)]);return ce+d*(felt(a,p,t,hair)*k+pad)
def rim(a,p,front=4.7,back=.4,k=1.,pad=0.):
    """where a hat's edge crosses the head at azimuth p: over the eyebrows, down to the nape"""
    ce,ax,ay,yb,az,e=skull(a);lo_,hi=-.6,1.4
    for _ in range(26):
        m=(lo_+hi)/2;q=shell_at(a,p,m,k,pad);w=(q[1]-(ce[1]-ay))/(ay+yb);z=e[2]+(front+(back-front)*w)*ay/10.
        if q[2]<z:lo_=m
        else:hi=m
    return (lo_+hi)/2
def press(a,where,inset=.3,hair=2):
    """hair under a hat lies flat. where(point) says how much: 0 not at all, 1 completely"""
    if a.me.data.users>1 or not a.me.get('own'):a.me.data=a.me.data.copy();a.me['own']=1
    me=a.me.data;ce=skull(a)[0];n=len(me.vertices);C=np.empty(n*3,np.float32);me.vertices.foreach_get('co',C);C=C.reshape(-1,3);hd={g.index for g in a.me.vertex_groups if g.name.replace('Bip01 ','') in('Head','HeadNub') or any(q in g.name for q in('Ponytail','Hair'))};D=np.zeros((n,3),np.float32)
    for v in me.vertices:
        if v.co.z<ce[2]-6 or not any(g.group in hd and g.weight>.4 for g in v.groups):continue
        k=where(v.co)
        if k<=0:continue
        d=np.array(v.co)-ce;r=np.linalg.norm(d);d/=r;R=felt(a,math.atan2(d[1],d[0])%math.tau,math.asin(max(-1,min(1,d[2]))),hair)-inset
        if r>R:D[v.index]=d*(R-r)*k
    if not np.abs(D).max()>0:return
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:K=np.empty(n*3,np.float32);kb.data.foreach_get('co',K);kb.data.foreach_set('co',(K+D.ravel()))
    me.vertices.foreach_set('co',(C+D).ravel());me.update()
def scalp(a,front=4.7,back=.4,up=.2):
    """everything above a hat's edge goes under the hat"""
    ce,ax,ay,yb,az,e=skull(a);s=ay/10.
    def w(c):q=(c.y-(ce[1]-ay))/(ay+yb);return max(0,min(1,(c.z-(e[2]+(front+(back-front)*q+up)*s))/(1.*s)+.6))
    press(a,w)
def beanie(a,c,name,pom=None,kind='knit',tall=1.07,front=4.5,back=-.2):
    """a knitted hat that sits on the head: a turned-up cuff, a soft crown that slumps back a little"""
    ce,ax,ay,yb,az,e=skull(a);body(a);nu,nv=44,15;V,F,UV=[],[],[];sc=ay/9.8;r=random.Random(len(name)*7+int(ax*100));lean=r.uniform(-.8,.8)
    for i in range(nv+1):
        for j in range(nu):
            p=j/nu*math.tau;t0=rim(a,p,front,back);u=i/nv;t=t0+(math.pi/2-t0)*u;cuff=(.35,.62,.62,.52,.12)[min(i,4)] if i<5 else .1;q=shell_at(a,p,t,1.+.035*(u>.3)*math.sin(min(1,(u-.3)/.5)*math.pi)*(u>.3),cuff*sc);h=max(0,(u-.45)/.55);q=q+np.array([lean*h*h,1.5*h*h,(tall-1)*az*1.35*h**1.4])*sc;q=q+(q-ce)/np.linalg.norm(q-ce)*(.13*math.sin(j*math.tau/4.4)+.12*math.sin(3*p+u*5+lean))*sc*(i>4)*(1-h*.6);V.append(tuple(q))
    for i in range(nv):
        for j in range(nu):k=(j+1)%nu;F.append((i*nu+j,i*nu+k,(i+1)*nu+k,(i+1)*nu+j));u=lambda x:x*1.45;UV.extend(((u(j),i*1.35),(u(j+1),i*1.35),(u(j+1),i*1.35+1.35),(u(j),i*1.35+1.35)))
    o=attach(a,'beanie',V,F,cloth(name,c,kind),'Head',UV);s=o.modifiers.new('t','SOLIDIFY');s.thickness=.55;s.offset=-1;scalp(a,front,back)
    if pom:top=np.array(V[-nu:]).mean(0);ball(a,'pom',top+np.array([0,.2,1.7])*sc,2.6*sc,cloth('pom_'+name,pom,'fur'),'Head',lump=.2)
    return o
def ball(a,name,p,r,mat,bone,N=20,lump=.12,seed=1,sq=(1,1,1)):
    R=random.Random(seed);V,F=[],[];H=N//2
    for i in range(H+1):
        for j in range(N):t=i/H*math.pi;q=j/N*math.tau;k=r*(1+lump*(R.random()-.5)*2*math.sin(t));V.append((p[0]+k*sq[0]*math.sin(t)*math.cos(q),p[1]+k*sq[1]*math.sin(t)*math.sin(q),p[2]+k*sq[2]*math.cos(t)))
    for i in range(H):
        for j in range(N):F.append((i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N))
    return attach(a,name,V,F,mat,bone)
def neckring(a,pad=1.2,n=28,dz=(-3,5)):
    P,W=weights(a.me);c=spot(a,'Neck');H=spot(a,'Head');z=c[2]*.55+H[2]*.45;h=sum(W.get(k,0) for k in('Neck','Spine2','Spine1','L Clavicle','R Clavicle'));Q=P[(h>.3)&(P[:,2]>z+dz[0])&(P[:,2]<z+dz[1])];ce=np.array([0.,Q[:,1].mean()]);D=Q[:,:2]-ce;t=np.arctan2(D[:,1],D[:,0]);r=np.linalg.norm(D,axis=1);R=np.zeros(n)
    for j in range(n):
        p=j/n*math.tau;k=np.abs((t-p+math.pi)%math.tau-math.pi)<.30;R[j]=np.percentile(r[k],80) if k.any() else 6.5
    R=np.minimum(R,9.5)
    for _ in range(3):R=(np.roll(R,1)+np.roll(R,-1)+2*R)/4
    return ce,z,R+pad
def scarf(a,c,name,c2=None,seed=1,pad=2.4,tail=True):
    ce,z,R=neckring(a,pad);n=len(R);r=random.Random(seed);V,F,UV=[],[],[];K=10
    def tube(path,w,h,u0=0):
        k0=len(V);m=len(path)
        for i,(p,nr,up) in enumerate(path):
            for q in range(K):
                t=q/K*math.tau;k=1+.10*math.sin(i*1.9+q*2.3);V.append(tuple(np.array(p)+np.array(nr)*math.cos(t)*w*k+np.array(up)*math.sin(t)*h*k))
        for i in range(m-1):
            for q in range(K):s=(q+1)%K;F.append((k0+i*K+q,k0+i*K+s,k0+(i+1)*K+s,k0+(i+1)*K+q));UV.extend(((q*1.1,i*2.),((q+1)*1.1,i*2.),((q+1)*1.1,i*2.+2),(q*1.1,i*2.+2)))
        F.append(tuple(k0+q for q in range(K))[::-1]);F.append(tuple(k0+(m-1)*K+q for q in range(K)));UV.extend([(0,0)]*(2*K))
    for lp,(dz,ex,ph) in enumerate(((-1.4,.2,.0),(2.0,-.4,1.7))):
        path=[]
        for i in range(n+1):
            t=i/n*math.tau;rr=R[i%n]+ex;d=np.array([math.cos(t),math.sin(t),0]);path.append((np.array([ce[0],ce[1],z+dz])+d*rr+np.array([0,0,.9*math.sin(t+ph)+.4*math.sin(3*t+ph)-1.3*max(0,-math.sin(t))]),d,(0,0,1)))
        tube(path,1.7,2.9)
    n0=len(V)
    if tail:
        P,W=body(a);y=(3.2 if seed%2 else -3.2);path=[];arm=sum(W.get(k,0) for k in('L UpperArm','R UpperArm','L Forearm','R Forearm','L Hand','R Hand'));top=sum(W.get(k,0) for k in('Spine','Spine1','Spine2','Pelvis','L Clavicle','R Clavicle'));cO=bpy.data.objects.get(a.name+'_coat');Cc=np.array([tuple(v.co) for v in cO.data.vertices]) if cO else None
        for i in range(10):
            zz=z-1.2-i*2.9;k=(np.abs(P[:,2]-zz)<2.6)&(np.abs(P[:,0]-y)<4)&(top>.4);x=P[k][:,1].min() if k.any() else ce[1]-9
            if Cc is not None:
                k=(np.abs(Cc[:,2]-zz)<2.6)&(np.abs(Cc[:,0]-y)<4)
                if k.any():x=min(x,Cc[k][:,1].min())
            path.append([y+.45*math.sin(i*.8+seed)-.10*i*(1 if y>0 else -1)*.6,x-.75,zz])
        q=np.array([p[1] for p in path]);q=np.convolve(np.pad(q,1,'edge'),[.25,.5,.25],'valid');q=np.minimum(q,np.array([p[1] for p in path])+.1);path=[((p[0],x,p[2]),(0,-1,.1),(1,0,0)) for p,x in zip(path,q)];tube(path,.62,3.0)
    o=attach(a,'scarf',V,F,cloth(name,c,'knit'),None,UV);o.vertex_groups.new(name='Bip01 Neck').add(list(range(n0)),.45,'REPLACE');o.vertex_groups.new(name='Bip01 Spine2').add(list(range(n0)),.55,'REPLACE')
    if tail:
        t=E.mesh_obj('tmp',V[n0:],[]);P,W=body(a);nm=list(W);T_=np.array(V[n0:]);ok=np.flatnonzero(top>.5)
        ix=[ok[np.argmin(((P[ok]-v)**2).sum(1))] for v in T_];bpy.data.objects.remove(t)
        for j,n_ in enumerate(nm):
            for i,q in enumerate(ix):
                if W[n_][q]>.02:(o.vertex_groups.get('Bip01 '+n_) or o.vertex_groups.new(name='Bip01 '+n_)).add([n0+i],float(W[n_][q]),'REPLACE')
    return o
WOOL=[('red',(.30,.018,.02)),('green',(.015,.10,.045)),('cream',(.55,.47,.36)),('navy',(.012,.022,.07)),('mustard',(.42,.21,.02)),('grey',(.11,.115,.125)),('wine',(.12,.012,.03)),('teal',(.01,.11,.12))]
COAT=[('black',(.012,.013,.016)),('navy2',(.012,.02,.05)),('olive',(.045,.05,.022)),('burgundy',(.10,.012,.02)),('sand',(.28,.20,.12)),('slate',(.05,.06,.075)),('rust',(.25,.07,.02)),('forest',(.012,.05,.03))]
def winter(a,seed,coat_=True,hat=.62,sc=.7):
    """dress somebody for the snow, out of a shared wardrobe"""
    r=random.Random(seed*7+1)
    if coat_:n,c=r.choice(COAT);k=r.choice(('puffer','puffer','wool'));coat(a,c,n,k,hem=r.choice((2,8,16)) if k=='puffer' else r.choice((14,22)),thick=2.3 if k=='puffer' else 1.5)
    if r.random()<hat:n,c=r.choice(WOOL);beanie(a,c,n,pom=(.7,.66,.6) if r.random()<.4 else None)
    if r.random()<sc:n,c=r.choice(WOOL);scarf(a,c,n,seed=seed)
