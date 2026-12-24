# stage.py : the park by the river, with everybody in it, standing about the way people do
import bpy,math,random,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import actor as A,env as E
from mathutils import Vector
def camp_chair(at,yaw,cloth,k=1.):
    """a folding chair with a seat that sags"""
    met=bpy.data.materials.get('tubes') or E.simple('tubes',(.05,.055,.06),.32,.85);m=bpy.data.materials.get('cloth_'+cloth[0]) or E.simple('cloth_'+cloth[0],cloth[1],.85,sheen=.4,bump=(260,.25,.002));c,s=math.cos(yaw),math.sin(yaw);W=lambda p:(at[0]+c*p[0]*k-s*p[1],at[1]+s*p[0]*k+c*p[1],at[2]+p[2]);r=.0125
    for g in(-1,1):
        E.tube([W((g*.27,-.24,0)),W((-g*.24,-.20,.43))],r,met);E.tube([W((g*.27,.24,0)),W((-g*.24,.22,.40))],r,met);E.tube([W((g*.27,-.24,0)),W((g*.255,.20,.42)),W((g*.27,.32,.88))],r,met);E.tube([W((g*.27,.24,0)),W((g*.25,-.20,.43))],r,met);E.tube([W((g*.29,-.20,.43)),W((g*.29,-.20,.62))],r,met);E.tube([W((g*.29,-.24,.63)),W((g*.29,.24,.63))],.020,m)
    def sheet(f,nu=9,nv=9):
        V=[W(f(i/nu,j/nv)) for j in range(nv+1) for i in range(nu+1)];F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)];o=E.mesh_obj('seat',V,F,m,smooth=True);t=o.modifiers.new('t','SOLIDIFY');t.thickness=.006
    sheet(lambda u,v:((u-.5)*.50,-.21+v*.42,.43-.055*math.sin(u*math.pi)*math.sin(v*2.4+.4)));sheet(lambda u,v:((u-.5)*.52,.215+.10*v+.05*math.sin(u*math.pi),.42+v*.45))
CL={'red':('red',(.20,.020,.018)),'blue':('blue',(.018,.045,.12)),'green':('green',(.022,.075,.04)),'grey':('grey',(.05,.052,.058))}
D=math.radians
def park(look=None,trees=True):
    E.world();o,red=E.city();E.water();E.bank();[E.lamp(x,2.6) for x in(-15,-5.4,5.8,15.5)]
    for a,b in((-15,-5.4),(-5.4,5.8),(5.8,15.5)):E.bulbs((a,2.6,3.55),(b,2.6,3.55),.75,30)
    if trees:
        for i,(x,y,h) in enumerate(((-11.5,-3.5,10),(12.5,-2.5,11),(-20,1.0,9),(21,.5,10))):E.tree((x,y,0),h,seed=i+3)
    return red
# who is by the river, what they are doing, where, which way they face (180 is towards the water), and what they wear
#  who, movement, x, y, facing, start, clothes
CROWD=[
 # at the railing
 ('he','m_idle_neutral_01',-1.45,2.72,174,1,'w'),('she','f_idle_breathe_01',-.93,2.70,197,4,'w'),('girl','f_idle_nervous_01',3.35,2.78,184,3,''),('boy','m_idle_look_around_01',.55,2.62,170,8,'h'),('Male_Adult_17','m_cell_phone_textmessage',7.6,2.1,140,2,'h'),('Female_Adult_05','f_idle_neutral_03',-7.2,2.7,188,5,'w'),('Male_Adult_08','m_idle_neutral_05',-7.85,2.62,168,2,'w'),('Business_Male_07','m_idle_breathe_01',11.6,2.7,178,6,'w'),
 # the family, on folding chairs
 ('granny','f_sit_chair_idle_neutral_01',.95,-.55,187,2,'g'),('santa','m_sit_chair_idle_relaxed_01',2.0,-.30,169,7,'s'),('mom','f_sit_chair_idle_neutral_02',-.25,-.35,191,12,'w'),('dad','m_idle_waiting_01',-1.35,-.95,163,4,'d'),('teen','m_sit_chair_idle_neutral_02',3.35,-1.10,201,9,''),
 # friends, close together, half turned to each other
 ('Female_Adult_04','f_gestic_listen_accept_01',-5.05,-1.5,208,1,'w'),('Male_Adult_12','m_idle_neutral_03',-4.35,-1.05,170,9,'w'),('Male_Adult_04','m_drink_idle',-5.75,-.75,222,4,'hs'),
 ('Female_Adult_14','f_idle_waiting_01',5.55,-.55,166,5,'w'),('man','m_idle_neutral_02',9.4,-2.4,186,1,'s2'),('driver','m_drink_idle',6.25,-.15,205,3,'h'),
 ('cop','m_idle_neutral_04',-9.9,.2,148,2,''),('works1','m_idle_shake_leg_01',12.4,-.2,197,7,''),('Female_Adult_11','f_idle_neutral_01',-10.8,-2.4,176,3,'w'),('Male_Adult_02','m_idle_neutral_06',-11.5,-2.0,160,8,'w'),
 # nearest to us
 ('Female_Adult_08','f_idle_breathe_02',-3.35,-5.6,186,2,'w'),('Male_Adult_10','m_idle_breathe_03',-4.05,-5.35,170,6,'w'),('Male_Adult_20','m_idle_neutral_07',4.75,-5.3,193,3,'w'),('Female_Adult_13','f_idle_neutral_05',5.5,-4.9,172,5,'w')]
def dress(a,who,how,k):
    import wear as X
    if how=='w':X.winter(a,k+3)
    elif how=='h':X.winter(a,k+3,coat_=False,hat=1,sc=.5)
    elif how=='hs':X.winter(a,k+3,coat_=False,hat=1,sc=1)
    elif how=='g':X.coat(a,(.10,.012,.02),'burgundy','wool',20,1.6);X.scarf(a,(.55,.47,.36),'cream',seed=2);X.beanie(a,(.55,.47,.36),'cream',(.7,.66,.6))
    elif how=='d':X.beanie(a,(.015,.10,.045),'green');X.scarf(a,(.30,.018,.02),'red',seed=3)
    elif how=='s2':X.scarf(a,(.11,.115,.125),'grey',seed=5)
    elif how=='s':X.coat(a,(.33,.012,.014),'santa','wool',24,3.4)
def people(target=None,smooth=(),only=None,skip=(),moves=None):
    out={}
    for k,(who,mv,x,y,yaw,st,how) in enumerate(CROWD):
        if (only and who not in only) or who in skip:continue
        mv=(moves or {}).get(who,mv);a=A.Actor(who,(x,y,0),D(yaw),mv,st,smooth=who in smooth);out[who]=a;dress(a,who,how,k)
        if target:a.look(target,.35,.62 if 'phone' not in mv else .15)
        if 'sit_chair' in mv:camp_chair((x,y,0),D(yaw),CL[{'granny':'green','santa':'red','mom':'blue','teen':'grey'}.get(who,'grey')])
    return out
def camera(loc,at,lens=35,focus=None,fstop=2.8):
    c=bpy.data.cameras.new('cam');o=E.link(bpy.data.objects.new('cam',c));bpy.context.scene.camera=o;o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=6000;c.clip_start=.03
    if focus:c.dof.use_dof=True;c.dof.focus_distance=focus;c.dof.aperture_fstop=fstop
    return o
def burst_light(p,c,r,power=1.5e6):
    l=bpy.data.lights.new('burst','POINT');l.energy=power;l.color=c;l.shadow_soft_size=r;o=E.link(bpy.data.objects.new('burst',l));o.location=p;o.visible_glossy=False;return o
def card(p,size,img):
    """what water and eyes see of a firework"""
    m=bpy.data.materials.new('card');m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeTexImage');i.image=img;tr=t.nodes.new('ShaderNodeBsdfTransparent');a=t.nodes.new('ShaderNodeAddShader');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],a.inputs[0]);t.links.new(tr.outputs[0],a.inputs[1]);t.links.new(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    s=size;q=E.mesh_obj('card',[(-s,0,-s),(s,0,-s),(s,0,s),(-s,0,s)],[(0,1,2,3)],m,uv=[(0,0),(1,0),(1,1),(0,1)]);q.location=p;q.visible_camera=False;q.visible_diffuse=False;q.visible_shadow=False;q.visible_transmission=False;return q
def setup(w,h,spp,fps=24):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_adaptive_sampling=spp>=12;s.cycles.adaptive_threshold=.05;s.cycles.adaptive_min_samples=6;s.cycles.denoising_prefilter='FAST';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transparent_max_bounces=12;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=3;s.cycles.sample_clamp_direct=0;s.cycles.use_light_tree=False;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=fps;s.render.use_persistent_data=True;s.view_layers[0].use_pass_z=True;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16'
    s.use_nodes=True;t=s.node_tree;t.nodes.clear();r=t.nodes.new('CompositorNodeRLayers');c=t.nodes.new('CompositorNodeComposite');t.links.new(r.outputs[0],c.inputs[0]);A.start();f=t.nodes.new('CompositorNodeOutputFile');f.name='Z';f.format.file_format='OPEN_EXR';f.format.color_mode='RGB';f.format.color_depth='32';t.links.new(r.outputs['Depth'],f.inputs[0]);return s
def matrix(cam,w,h):
    import numpy as np
    dg=bpy.context.evaluated_depsgraph_get();return np.array(cam.calc_matrix_camera(dg,x=w,y=h)@cam.matrix_world.inverted())
