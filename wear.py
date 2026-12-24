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
    src=a.me;P,W=weights(src);z=lambda *k:sum(W.get(x,0) for x in k);torso=z('Spine','Spine1','Spine2','L Clavicle','R Clavicle','Neck');arms=z('L UpperArm','R UpperArm','L Forearm','R Forearm');pel=z('Pelvis','L Thigh','R Thigh');top=P[:,2].max();hip=float((P[:,2]*W['Pelvis']).sum()/max(W['Pelvis'].sum(),1e-6));hem=hip-(6 if hem is None else hem);hand=z('L Hand','R Hand',*[k for k in W if 'Finger' in k]);head=z('Head',*[k for k in W if k[:1] in 'MLR' and k not in('L Clavicle',) and any(q in k for q in('Eye','Lip','Mouth','Cheek','Brow','Jaw','Masseter','Caninus','Nose','Tongue','lip'))])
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
def beanie(a,c,name,pom=None,kind='knit',tall=1.12):
    ce,M,nu,nv,lo=headmap(a);V,F,UV=[],[],[];brim=3
    rows=[]
    for i in range(nv+1):
        t=lo+(math.pi/2-lo)*i/nv;rows.append((t,M[i]*(1+(tall-1)*(i/nv)**1.5)+(.45,.75,.70,.25)[min(i,3)]+.20*np.sin(np.arange(nu)*.9+i*1.3)*(i>brim)))
    for i,(t,r) in enumerate(rows):
        for j in range(nu):p=j/nu*math.tau;q=t-.17*math.sin(p)*(1-i/nv);V.append(tuple(ce+np.array([math.cos(q)*math.cos(p),math.cos(q)*math.sin(p),math.sin(q)])*r[j]))
    for i in range(nv):
        for j in range(nu):
            k=(j+1)%nu;F.append((i*nu+j,i*nu+k,(i+1)*nu+k,(i+1)*nu+j));u=lambda x:x*1.6;UV.extend(((u(j),i*1.4),(u(j+1),i*1.4),(u(j+1),i*1.4+1.4),(u(j),i*1.4+1.4)))
    o=attach(a,'beanie',V,F,cloth(name,c,kind),'Head',UV);s=o.modifiers.new('t','SOLIDIFY');s.thickness=.7;s.offset=1
    if pom:
        top=np.array(V[-nu:]).mean(0);E_=[];ball(a,'pom',top+np.array([0,0,2.2]),3.3,cloth('pom_'+name,pom,'fur'),'Head')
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
    if tail:
        P,W=weights(a.me);y=(3.2 if seed%2 else -3.2);path=[]
        for i in range(9):
            zz=z-2-i*3.1;k=(np.abs(P[:,2]-zz)<3)&(np.abs(P[:,0]-y)<5);x=(P[k][:,1].min() if k.any() else ce[1]-9)-2.6-.02*i*i;path.append(((y+.5*math.sin(i*.8+seed),x,zz),(0,-1,.12),(1,0,0)))
        tube(path,.75,3.3)
    o=attach(a,'scarf',V,F,cloth(name,c,'knit'),'Spine2',UV);return o
WOOL=[('red',(.30,.018,.02)),('green',(.015,.10,.045)),('cream',(.55,.47,.36)),('navy',(.012,.022,.07)),('mustard',(.42,.21,.02)),('grey',(.11,.115,.125)),('wine',(.12,.012,.03)),('teal',(.01,.11,.12))]
COAT=[('black',(.012,.013,.016)),('navy2',(.012,.02,.05)),('olive',(.045,.05,.022)),('burgundy',(.10,.012,.02)),('sand',(.28,.20,.12)),('slate',(.05,.06,.075)),('rust',(.25,.07,.02)),('forest',(.012,.05,.03))]
def winter(a,seed,coat_=True,hat=.62,sc=.7):
    """dress somebody for the snow, out of a shared wardrobe"""
    r=random.Random(seed*7+1)
    if coat_:n,c=r.choice(COAT);k=r.choice(('puffer','puffer','wool'));coat(a,c,n,k,hem=r.choice((2,8,16)) if k=='puffer' else r.choice((14,22)),thick=2.3 if k=='puffer' else 1.5)
    if r.random()<hat:n,c=r.choice(WOOL);beanie(a,c,n,pom=(.7,.66,.6) if r.random()<.4 else None)
    if r.random()<sc:n,c=r.choice(WOOL);scarf(a,c,n,seed=seed)
