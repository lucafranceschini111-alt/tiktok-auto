"""teste.py lato campioni nomi.. : teste di animali a cubetti, sfondo trasparente"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
def lin(h): c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# parti: (tipo, centro, raggi, colore) tipo: s solido, m solido specchiato, p dipinto, q dipinto specchiato ; y negativo = verso chi guarda
T={}
T['leone']=[('s',(0,.30,.02),(1.02,.42,1.04),'#8a4413'),('s',(0,.10,.02),(.90,.40,.92),'#b9611c'),('m',(.60,-.02,.70),(.20,.16,.20),'#d98f35'),('m',(.60,-.14,.70),(.11,.10,.11),'#5a2c12'),
 ('s',(0,-.12,.05),(.62,.50,.64),'#f0ae45'),('s',(0,-.50,.02),(.17,.30,.30),'#f5bb55'),('m',(.17,-.62,-.24),(.23,.28,.20),'#fff0cf'),('s',(0,-.55,-.46),(.20,.22,.14),'#fff0cf'),('s',(0,-.84,-.04),(.15,.12,.10),'#4a1f14'),
 ('p',(0,-.90,-.24),(.035,.3,.12),'#4a1f14'),('m',(.30,-.54,.20),(.13,.10,.12),'#fff6df'),('m',(.29,-.62,.20),(.075,.08,.10),'#1a0f0a'),('m',(.31,-.56,.36),(.17,.09,.05),'#8a4413')]
T['orca']=[('s',(0,.1,.0),(.86,.85,.80),'#141c2b'),('s',(0,-.42,-.10),(.62,.62,.46),'#141c2b'),('s',(0,-.40,-.40),(.60,.62,.30),'#f4f8fb'),('q',(.60,-.42,.22),(.24,.60,.15),'#f4f8fb'),('m',(.50,-.70,-.05),(.07,.07,.07),'#ffffff'),('q',(.51,-.78,-.06),(.05,.06,.05),'#050608'),('s',(0,.35,.95),(.09,.40,.55),'#141c2b')]
T['aquila']=[('s',(0,.15,-.55),(.80,.55,.55),'#5a3416'),('s',(0,.02,.10),(.66,.62,.70),'#f7f8fa'),('m',(.38,.0,-.35),(.36,.45,.35),'#e6e9ee'),('s',(0,-.62,-.02),(.20,.36,.20),'#ffc020'),('s',(0,-.86,-.18),(.13,.17,.24),'#f59a0c'),('p',(0,-.60,.09),(.3,.3,.03),'#ffd95a'),
 ('m',(.32,-.52,.20),(.13,.10,.12),'#ffd23a'),('m',(.30,-.60,.19),(.07,.08,.08),'#0d0d10'),('m',(.33,-.52,.35),(.22,.14,.06),'#cfd5de')]
T['rana']=[('s',(0,.05,-.18),(.95,.66,.60),'#48b83a'),('m',(.50,-.12,.42),(.32,.32,.32),'#48b83a'),('s',(0,-.12,-.46),(.84,.58,.36),'#e9f7b4'),('p',(0,-.5,-.225),(.80,.5,.035),'#1c4a18'),('m',(.51,-.32,.46),(.23,.20,.23),'#ffd02e'),('m',(.51,-.48,.46),(.09,.10,.17),'#0c1208'),('m',(.11,-.62,.04),(.035,.05,.035),'#1c4a18'),('q',(.55,-.3,-.02),(.10,.5,.08),'#2f8a27'),('q',(.28,-.3,.28),(.08,.5,.06),'#2f8a27')]
T['zampa']=[('s',(0,0,-.30),(.52,.30,.42),'#ffdd33'),('m',(.30,0,-.46),(.26,.28,.24),'#ffdd33'),('m',(.22,0,.42),(.20,.26,.28),'#ffdd33'),('m',(.62,0,.10),(.18,.24,.26),'#ffdd33')]
def cubi(n,V=.058):
    g=np.arange(-1.6,1.6,V); X,Y,Z=np.meshgrid(g,g,g,indexing='ij'); S=np.zeros(X.shape,bool); C=np.zeros(X.shape+(3,)); r=np.random.default_rng(3)
    for t,c,R,col in T[n]:
        for sg in((1,-1) if t in 'mq' else (1,)):
            I=((X-sg*c[0])/R[0])**2+((Y-c[1])/R[1])**2+((Z-c[2])/R[2])**2<=1
            if t in 'pq': I&=S
            S|=I; C[I]=lin(col)
    if n=='leone': # ciuffi della criniera
        a=np.arctan2(Z,X); rr=np.hypot(X,Z); I=S&(rr>.70+.05*np.sin(a*13))&(Y>-.35)&(C[...,0]<.5); C[I]=lin('#6d3210'); S&=~((rr>.93+.08*np.sin(a*11)))
    N=np.ones_like(S); K=S.copy()
    for ax in(0,1,2): K&=np.roll(S,1,ax)&np.roll(S,-1,ax)
    M=S&~K; P=np.stack([X[M],Y[M],Z[M]],-1); return P,C[M]*r.uniform(.86,1.10,len(P))[:,None],V
def mesh(n):
    P,C,V=cubi(n); h=V/2*.97; b=h*.72
    # cubetto smussato: 24 vertici
    v=[];
    for ax in range(3):
        for s in(-1,1):
            for q in((-1,-1),(1,-1),(1,1),(-1,1)):
                p=[0,0,0]; p[ax]=s*h; p[(ax+1)%3]=q[0]*b; p[(ax+2)%3]=q[1]*b; v.append(p)
    v=np.array(v); import itertools
    m=bpy.data.meshes.new('u'); import bmesh; bm=bmesh.new(); [bm.verts.new(p) for p in v]; bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.verts.index_update(); F=[[x.index for x in f.verts] for f in bm.faces]; v=np.array([x.co[:] for x in bm.verts]); bm.free(); F=np.array(F)
    VV=(P[:,None]+v[None]).reshape(-1,3); FF=(F[None]+np.arange(len(P))[:,None,None]*len(v)).reshape(-1,3)
    me=bpy.data.meshes.new(n); me.from_pydata(VV.tolist(),[],FF.tolist()); a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.repeat(np.c_[C,np.ones(len(C))],len(v),0).ravel().astype(np.float32)); return me
L,camp=int(sys.argv[1]),int(sys.argv[2])
for n in sys.argv[3:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; me=mesh(n); o=bpy.data.objects.new(n,me); s.collection.objects.link(o)
    mt=bpy.data.materials.new('m'); mt.use_nodes=True; N=mt.node_tree; bs=N.nodes['Principled BSDF']; at=N.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; N.links.new(at.outputs['Color'],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.42; me.materials.append(mt)
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for e,rot,a in((3.6,(.75,-.45,0),.15),(1.0,(1.3,.6,.3),.6)): l=bpy.data.lights.new('l','SUN'); l.energy=e; l.angle=a; q=bpy.data.objects.new('l',l); q.rotation_euler=rot; s.collection.objects.link(q)
    c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); s.collection.objects.link(k); s.camera=k; da=Vector((1.9 if n!='zampa' else 1.2,-7.4,.75)); k.location=da; k.rotation_euler=(Vector((0,0,.02))-da).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(21)
    s.render.engine='CYCLES'; s.cycles.samples=camp; s.cycles.use_denoising=True; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=s.render.resolution_y=L; s.render.image_settings.color_mode='RGBA'; s.render.filepath=os.path.abspath(f'profilo/t-{n}.png'); bpy.ops.render.render(write_still=True); print('FATTO',n,len(me.vertices),flush=True)
