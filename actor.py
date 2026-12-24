# actor.py : people who move. Every pose is worked out from recorded movement for the exact moment asked for,
# so movements can be blended, slowed down, and laid on the beat
import bpy,os,math,glob
import numpy as np
from mathutils import Vector,Quaternion,Matrix,Euler
HERE='/home/claude/film/';FPS=30.
CAST={'dad':'Male_Adult_05','girl':'Female_Child_01','mom':'Female_Adult_09','man':'Male_Adult_13','teen':'Male_Adult_18','santa':'Business_Male_07','granny':'Business_Female_02','he':'Male_Adult_07','she':'Female_Adult_11','boy':'Male_Child_01','cop':'Police_Male_03','pyro':'Construction_Female_01','works1':'Construction_Male_07','works2':'Construction_Male_08','driver':'Delivery_Male_01','nurse':'Medical_Female_02','cleaner':'Construction_Male_05','pilot1':'Pilot_Male_01','pilot2':'Pilot_Female_02'}
def qmul(a,b):
    w,x,y,z=np.moveaxis(a,-1,0);W,X,Y,Z=np.moveaxis(b,-1,0);return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def slerp(a,b,k):
    d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.abs(d);k=np.asarray(k,float);th=np.arccos(np.clip(d,-1,1));s=np.sin(th);far=s>1e-3;A=np.where(far,np.sin((1-k)*th)/np.where(far,s,1),1-k);B=np.where(far,np.sin(k*th)/np.where(far,s,1),k);q=a*A+b*B;return q/np.linalg.norm(q,axis=-1,keepdims=True)
def align(a,ref):return np.where((a*ref).sum(-1,keepdims=True)<0,-a,a)
def glide(a,b,k,ra,rb):
    """like slerp, but the way round is given: ra and rb are the two poses half way"""
    a=align(a,ra);b=align(b,rb);d=(a*b).sum(-1,keepdims=True);th=np.arccos(np.clip(d,-1,1));s=np.sin(th);far=s>1e-3;A=np.where(far,np.sin((1-k)*th)/np.where(far,s,1),1-k);B=np.where(far,np.sin(k*th)/np.where(far,s,1),k);o=a*A+b*B;return o/np.maximum(1e-9,np.linalg.norm(o,axis=-1,keepdims=True))
def calm(q,lim=30.,sg=1.7):
    """no joint of a real person turns more than 30 degrees in a thirtieth of a second. Where a recording says so, it is smoothed over"""
    n=len(q);q=q.copy()
    if n<12:return q
    an=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(-1)),0,1)));F,J=np.nonzero(an>lim);T=set()
    for f,j in zip(F,J):T.update((k,j) for k in range(max(0,f-3),min(n,f+5)))
    o={}
    for f,j in T:k=np.arange(max(0,f-6),min(n,f+7));w=np.exp(-.5*((k-f)/sg)**2);v=(align(q[k,j],q[f,j][None])*w[:,None]).sum(0);o[f,j]=v/max(1e-9,np.linalg.norm(v))
    for (f,j),v in o.items():q[f,j]=v
    return q
_c={}
class Clip:
    def __init__(s,n):
        z=np.load(HERE+'moves/'+n+'.npz');s.name=n;s.names=[str(x) for x in z['names']];s.q=z['q'].astype(np.float32);s.q/=np.linalg.norm(s.q,axis=-1,keepdims=True);s.q=calm(s.q);s.loc=z['loc'];s.n=len(s.q);s.len=(s.n-1)/FPS
        r=z['rot'];s.rq=np.array([tuple(Euler(e).to_quaternion()) for e in r],np.float32)
        for i in range(1,s.n):
            if s.rq[i]@s.rq[i-1]<0:s.rq[i]*=-1
        s.idx={n:i for i,n in enumerate(s.names)}
        v=(s.loc[-1]-s.loc[0])/s.len;s.v=float(np.hypot(v[0],v[1]));s.walks=s.v>.4 and s.len<3
        if s.walks:s.loc=s.loc-v[None]*(np.arange(s.n)/FPS)[:,None]*np.array([1,1,0])-s.loc[0]*np.array([1,1,0])
    def at(s,t,loop=True):
        """pose at t seconds. At the end it melts back into the beginning"""
        F=.5;L=s.len-F if loop else s.len
        if s.walks:return s._at(t%s.len)
        if loop:
            u=t%L;Q,l,r=s._at(u)
            if u<F and t>=L:k=u/F;k=k*k*(3-2*k);a=s._at(L+u);Q=slerp(a[0],Q,k);l=a[1]*(1-k)+l*k;r=slerp(a[2],r,k)
            return Q,l,r
        return s._at(min(max(t,0),s.len))
    def _at(s,t):
        f=min(max(t*FPS,0),s.n-1.001);i=int(f);k=f-i;return slerp(s.q[i],s.q[i+1],k),s.loc[i]*(1-k)+s.loc[i+1]*k,slerp(s.rq[i],s.rq[i+1],k)
def clip(n):
    if n[-1]=='~' and n not in _c:
        import perform;perform.mirrored(n[:-1])
    if n not in _c:_c[n]=Clip(n)
    return _c[n]
_lib={}
def load(k):
    if k in _lib:return _lib[k]
    with bpy.data.libraries.load(HERE+'people/'+k+'.blend') as (a,b):b.objects=[o for o in a.objects if o in(k+'_rig',k+'_body')]
    o={x.type:x for x in b.objects};_lib[k]=(o['ARMATURE'],o['MESH'])
    if k=='Business_Female_02':specs(o['MESH'])
    else:extras(k,o['MESH'])
    for m in o['MESH'].data.materials:
        if m and 'opacity' in m.name and not m.get('fixed'):hair(m)
    return _lib[k]
def picture(n):return bpy.data.images.load(HERE+'tex/'+n,check_existing=True)
SLOTS={}
def extras(k,o):
    """hats, helmets and tools have pictures of their own. Nobody brings a gun to a party"""
    import json,re
    if not SLOTS:SLOTS.update(json.load(open(HERE+'slots.json')))
    for i,n in enumerate(SLOTS.get(k,[])):
        if i>=len(o.data.materials) or any(q in n for q in('body','head')) or n.endswith('opacity'):continue
        idn,x=n.split('_',1);x={'equpiment':'equipment'}.get(x,x);f='1024_%s_%s_color.jpg'%(idn,x)
        if x=='pistol' or not os.path.exists(HERE+'tex/'+f):
            m=bpy.data.materials.get('gone') or bpy.data.materials.new('gone')
            if not m.use_nodes or 'T' not in m.node_tree.nodes:m.use_nodes=True;t=m.node_tree;t.nodes.clear();a=t.nodes.new('ShaderNodeBsdfTransparent');a.name='T';b=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(a.outputs[0],b.inputs[0])
            o.data.materials[i]=m;continue
        m=o.data.materials[0].copy();m.name=k+'_'+x;o.data.materials[i]=m
        for nd in m.node_tree.nodes:
            if nd.type=='TEX_IMAGE' and nd.image:
                g=f.replace('_color','_normal') if 'normal' in nd.image.name else f.replace('_color','_specular') if 'specular' in nd.image.name else f
                if os.path.exists(HERE+'tex/'+g):nd.image=picture(g);continue
                for l in list(nd.outputs[0].links):m.node_tree.links.remove(l)
def specs(o):
    """one lady had her glasses on her hair and the other way round"""
    M=o.data.materials;h=M[2];im=next(n for n in h.node_tree.nodes if n.type=='TEX_IMAGE' and n.outputs['Alpha'].is_linked);g=h.copy();g.name='glasses_opacity';M[3]=g;im.image=picture('1024_f015_opacity_color.png');hs=h.node_tree.nodes.get('HS')
    if hs:hs.inputs['Saturation'].default_value=.18;hs.inputs['Value'].default_value=1.75
def hair(m):
    """hair is made of flat strips: light it softly from where we stand, so that no strip turns black"""
    m['fixed']=1;t=m.node_tree;N=t.nodes.new;L=t.links.new;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');g=N('ShaderNodeNewGeometry');a=N('ShaderNodeVectorMath');a.operation='SCALE';a.inputs['Scale'].default_value=.55;L(g.outputs['True Normal'],a.inputs[0]);b=N('ShaderNodeVectorMath');b.operation='SCALE';b.inputs['Scale'].default_value=.45;L(g.outputs['Incoming'],b.inputs[0]);c=N('ShaderNodeVectorMath');c.operation='ADD';L(a.outputs[0],c.inputs[0]);L(b.outputs[0],c.inputs[1]);d=N('ShaderNodeVectorMath');d.operation='NORMALIZE';L(c.outputs[0],d.inputs[0]);L(d.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.55;p.inputs['Specular IOR Level'].default_value=.3
ALL=[]
FACE={'smile':('AK_44','AK_45'),'open':('AK_25',),'blink':('AK_09','AK_10'),'wide':('AK_21','AK_22'),'brow':('AK_03','AK_04','AK_05'),'frown':('AK_30','AK_31'),'angry':('AK_01','AK_02'),'squint':('AK_19','AK_20'),'up':('AK_17','AK_18'),'down':('AK_11','AK_12'),'cheek':('AK_07','AK_08'),'o':('AK_32',)}
ease=lambda x:(lambda k:k*k*(3-2*k))(min(1,max(0,x)))
def eyes(a,q,l,r,at,yaw,p,t=0.):
    """both eyes on a place in the room (None: leave them alone). An eye turns 28 degrees sideways, 14 down (the lid goes with it), 10 up; the head does the rest. Now and then both eyes jump a little, as eyes do"""
    a.lid=0.
    if p is None:return q
    import dance80 as D
    from mathutils import Quaternion as Q
    g=a.rig=getattr(a,'rig',None) or D.Rig(a);k=1.
    if len(p)==2 and np.ndim(p[0]):p,k=p
    V=Vector;q=np.array(q);W,Pp=g.fk(q,V([float(v) for v in l]),Q([float(v) for v in r]));h=g.i['Head'];C=(a.me.matrix_parent_inverse@a.me.matrix_basis).to_quaternion();H=W[h]@a.arm.data.bones['Bip01 Head'].matrix_local.to_quaternion().inverted()@C;T=(Q((0,0,1),-yaw)@(V(p)-V(at)))/a.root.scale[0]
    for s_ in 'LR':
        n=s_+'Eye'
        if n not in g.i:continue
        e=g.i[n];d=(H.inverted()@(T-(Pp[h]+W[h]@g.t[e]))).normalized();j=int((t+len(a.name)*.37)*1.15);y=max(-.49,min(.49,math.atan2(d.x,-d.y)+.030*math.sin(j*12.9898+len(a.name))));u=max(-.25,min(.17,.75*math.asin(max(-1,min(1,d.z)))+.012*math.sin(j*78.233)));a.lid=k*(max(0.,-u-.02)/.23 if u<0 else -u/.17)
        w=H@Q((0,0,1),y)@Q((1,0,0),-u)@C.inverted()@a.arm.data.bones['Bip01 '+n].matrix_local.to_quaternion();o=(W[g.p[e]]@g.R[e]).inverted()@w;q[e]=tuple(Q([float(v) for v in q[e]]).slerp(o,k)) if k<1 else tuple(o)
    return q
class Actor:
    """who, where, facing. play: [(from which second, movement, where in it to start, how fast), ...]"""
    def __init__(s,who,at=(0,0,0),yaw=0,play='m_idle_neutral_01',start=0.,speed=1.,scale=1.,own=False,smooth=False,name=None):
        k=CAST.get(who,who);A,M=load(k);s.name=name or who;C=bpy.context.scene.collection;s.arm=A.copy();s.me=M.copy()
        if own or smooth:s.me.data=M.data.copy()
        for o in(s.arm,s.me):C.objects.link(o)
        s.me.parent=s.arm;s.root=bpy.data.objects.new(s.name+'_at',None);C.objects.link(s.root);s.arm.parent=s.root;s.arm.name=s.name+'_rig';s.me.name=s.name;s.root.scale=(scale,)*3
        for m in list(s.me.modifiers):
            if m.type=='ARMATURE':m.object=s.arm
            else:s.me.modifiers.remove(m)
        s.me.data.polygons.foreach_set('use_smooth',[True]*len(s.me.data.polygons))
        if smooth:m=s.me.modifiers.new('smooth','SUBSURF');m.levels=0;m.render_levels=1
        s.play=[(0.,play,start,speed)] if isinstance(play,str) else play;s.where=at;s.yaw=yaw;s.path=None;s.over=[];s.names=[b.name for b in s.arm.pose.bones];s.leg=A['rest'];s.inv=np.array([tuple(((b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local).to_quaternion().inverted()) for b in A.data.bones],np.float32);s.maps={};s.arm.rotation_mode='QUATERNION';s.extra=[];s.dance=None;ALL.append(s)
        if M.data.shape_keys:s.face(blink=.10,squint=.22)
        s.kid=k=='Female_Child_01'
        if s.kid and s.name!='coatform':
            import props;props.earmuffs(s)
    def mapping(s,c):
        if c.name not in s.maps:s.maps[c.name]=np.array([c.idx.get(n,-1) for n in s.names])
        return s.maps[c.name]
    def raw(s,seg,t):
        t0,n,st,sp=seg;c=clip(n);Q,l,r=c.at(st+(t-t0)*sp);m=s.mapping(c);q=np.zeros((len(s.names),4),np.float32);q[:,0]=1;ok=m>=0;q[ok]=qmul(s.inv[ok],Q[m[ok]]);k=s.leg/(.895 if n[0]=='m' else .923);return q,l*k,r
    def compute(s,t):
        """everything about this person at one moment: joints, hips, place, facing"""
        i=max([j for j,g in enumerate(s.play) if g[0]<=t] or [0]);q,l,r=s.raw(s.play[i],t)
        if i and t-s.play[i][0]<.45:k=ease((t-s.play[i][0])/.45);a=s.raw(s.play[i-1],t);q=slerp(a[0],q,k);l=a[1]*(1-k)+l*k;r=slerp(a[2],r,k)
        for f in s.over:q=f(s,q,t)
        if s.dance:q,l,r=s.dance(q,l,r,t)
        at,yaw=s.path(t) if s.path else (s.where,s.yaw)
        if getattr(s,'gaze',None) and not getattr(s,'_ng',False):q=eyes(s,q,l,r,at,yaw,s.gaze(t),t)
        return q,l,r,at,yaw
    def body(s,t):
        """the same, without asking where the eyes look"""
        k=getattr(s,'_ng',False);s._ng=True
        try:return s.compute(t)
        finally:s._ng=k
    def pose(s,t):
        q,l,r,at,yaw=s.compute(t);s.arm.pose.bones.foreach_set('rotation_quaternion',np.asarray(q).ravel().astype(np.float32));s.arm.location=l;s.arm.rotation_quaternion=r;s.root.location=at;s.root.rotation_euler=(0,0,yaw)
        for f in s.extra:f(s,t)
        s.arm.update_tag(refresh={'OBJECT','DATA'});s.root.update_tag()
    def walk(s,mv,frm,yaw,t0=0.,beats=None,speed=1.,start=0.):
        """walks from somewhere, facing yaw, being there at t0. beats=2: two steps every two beats of the song"""
        c=clip(mv);sp=c.len/(beats*.44836) if beats else speed;v=c.v*sp*s.leg/(.895 if mv[0]=='m' else .923)*s.root.scale[0];d=Vector((math.sin(yaw),-math.cos(yaw),0));s.play=[(0.,mv,start-.3886*sp if beats else start,sp)];s.path=lambda t:(tuple(Vector(frm)+d*v*(t-t0)),yaw);s.v=v;return s
    def face(s,**k):
        """smile=.6, open=.2, blink=1 ..."""
        W=FACE
        for kb in s.me.data.shape_keys.key_blocks[1:]:
            for n,v in k.items():
                if kb.name[:5] in W[n]:kb.slider_max=2.;kb.value=v
    def look(s,target,neck=.35,head=.6):
        for bn,inf in(('Bip01 Neck',neck),('Bip01 Head',head)):
            b=s.arm.data.bones[bn];l=b.matrix_local.to_3x3().inverted()@Vector((1,0,0));ax=max(range(3),key=lambda i:abs(l[i]));c=s.arm.pose.bones[bn].constraints.new('DAMPED_TRACK');c.target=target;c.track_axis=('TRACK_' if l[ax]>0 else 'TRACK_NEGATIVE_')+'XYZ'[ax];c.influence=inf
        return s
    def bone(s,n,local=(0,0,0)):
        dg=bpy.context.evaluated_depsgraph_get();a=s.arm.evaluated_get(dg);return a.matrix_world@a.pose.bones['Bip01 '+n].matrix@Vector(local)
def pose_all(t):
    for a in ALL:a.pose(t)
def on_frame(sc,dg=None):pose_all((sc.frame_current+sc.frame_subframe)/sc.render.fps)
def start():
    bpy.app.handlers.frame_change_pre.clear();bpy.app.handlers.frame_change_pre.append(on_frame)
def reset():
    ALL.clear();_lib.clear()
    import perform;perform.GROUND.clear()
