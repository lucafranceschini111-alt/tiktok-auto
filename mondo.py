import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from animali import *; from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as wcv
FPS=30; J=json.load(open(QUI+'/tempi.json')); FINE=J[-1]['b']; NF=int(round(FINE*FPS))
U=lambda *a:(lambda v:v/np.linalg.norm(v))(np.array(a,float))
ls=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
def nodo(T,t,**k):
    n=T.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def acqua(T):
    """colore dell'acqua nella direzione di vista: chiaro verso la superficie, buio sotto"""
    g=nodo(T,'ShaderNodeNewGeometry'); s=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],s.inputs[0]); m=nodo(T,'ShaderNodeMapRange'); m.inputs[1].default_value=1; m.inputs[2].default_value=-1; T.links.new(s.outputs[2],m.inputs[0]); r=nodo(T,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0; e[0].color=(*lin('#02182b'),1); e[1].position=1; e[1].color=(*lin('#b9f3f2'),1)
    for p,c in((.32,'#053456'),(.5,'#0b628f'),(.66,'#1c93b8'),(.82,'#55c6d6')): q=e.new(p); q.color=(*lin(c),1)
    T.links.new(m.outputs[0],r.inputs[0]); return r.outputs[0]
MAT=[]
def materiale(n,col=None,emis=0,rug=.5,nebbia=1.0,caust=1.0,spec=.35):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; L=T.links; b=T.nodes['Principled BSDF']; o=T.nodes['Material Output']; b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=spec
    if col is None: a=nodo(T,'ShaderNodeAttribute',attribute_name='col'); c=a.outputs['Color']
    else: a=nodo(T,'ShaderNodeRGB'); a.outputs[0].default_value=(*lin(col),1); c=a.outputs[0]
    lu=nodo(T,'ShaderNodeValue'); lu.outputs[0].default_value=0; lu.name='luce'
    if emis: L.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emis; b.inputs['Base Color'].default_value=(0,0,0,1)
    else:
        g=nodo(T,'ShaderNodeNewGeometry'); s=nodo(T,'ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],s.inputs[0]); sn=nodo(T,'ShaderNodeVectorMath',operation='SNAP'); sn.inputs[1].default_value=(.13,.13,.13); L.new(g.outputs['Position'],sn.inputs[0]); vo=nodo(T,'ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='F1'); vo.inputs['Scale'].default_value=1; ca=nodo(T,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); ca.name='caust'; ca.inputs[1].default_value=(1.15,1.15,0); L.new(sn.outputs[0],ca.inputs[0]); L.new(ca.outputs[0],vo.inputs['Vector'])
        p=nodo(T,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=3.2; L.new(vo.outputs['Distance'],p.inputs[0]); up=nodo(T,'ShaderNodeMapRange'); up.inputs[1].default_value=-.05; up.inputs[2].default_value=.8; L.new(s.outputs[2],up.inputs[0]); mu=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(p.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=0; L.new(up.outputs[0],mu.inputs[1]); mu.inputs[2].default_value=0
        k=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(mu.outputs[0],k.inputs[0]); k.inputs[1].default_value=5.5*caust; k.inputs[2].default_value=.92; vm=nodo(T,'ShaderNodeVectorMath',operation='SCALE'); L.new(c,vm.inputs[0]); L.new(k.outputs[0],vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value=(*lin('#ffe27a'),1); L.new(lu.outputs[0],b.inputs['Emission Strength'])
    cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.inputs[1].default_value=-.047*nebbia; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); em=nodo(T,'ShaderNodeEmission'); L.new(acqua(T),em.inputs[0]); mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(em.outputs[0],mi.inputs[1]); L.new(b.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); MAT.append(m); return m
CFl=[len(f) for f in CF]; CFi=np.concatenate([np.array(f) for f in CF]); NL=len(CFi)
def rete(n,mat,nome):
    """maglia di n cubetti, coordinate da riempire a ogni fotogramma"""
    me=bpy.data.meshes.new(nome); me.vertices.add(n*24); me.loops.add(n*NL); me.polygons.add(n*len(CF)); me.loops.foreach_set('vertex_index',(CFi[None]+np.arange(n)[:,None]*24).ravel().astype(np.int32)); ls_=np.concatenate([[0],np.cumsum(CFl)[:-1]]); me.polygons.foreach_set('loop_start',(ls_[None]+np.arange(n)[:,None]*NL).ravel().astype(np.int32)); me.update(calc_edges=True); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(mat); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); return o
def colora(o,c): o.data.attributes['col'].data.foreach_set('color',np.repeat(np.c_[c,np.ones(len(c))],24,0).ravel().astype(np.float32))
def riempi(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def cubi(o,P,sc): sc=np.asarray(sc,float).reshape(-1,1,1) if np.ndim(sc) else sc; riempi(o,(P[:,None]+CV[None]*sc))
class Animale:
    def __init__(s,f,tipo,n):
        s.P,c,s.parte,s.sz,L=f(); s.L=L*V; s.tipo=tipo; s.P=s.P*V; s.P[:,0]+=s.L*.45; s.o=[]
        for k in range(n): m=materiale(f'{tipo}{k}',rug=.42 if tipo=='orca' else .55,spec=.5 if tipo=='orca' else .3); o=rete(len(s.P),m,f'{tipo}{k}'); colora(o,c); s.o.append(o)
        x0=s.L*.45; s.chiave={'squalo':dict(naso=(x0,0,.15),denti=(x0-.45,.12,-.12),testa=(x0-.8,0,.5),dorso=(0,0,.6),pinna=(x0-2.9,0,1.6),coda=(x0-6.15,0,.4),centro=(0,0,0)),'orca':dict(naso=(x0,0,-.05),melone=(x0-.45,0,.45),testa=(x0-1,0,.7),dorso=(0,0,.9),pinna=(x0-3.7,0,2.4),coda=(x0-8.0,0,.12),centro=(0,0,0))}[tipo]
    def posa(s,k,loc,av,rollio=0,fase=0,amp=1,piega=0,piegav=0,bocca=0,ali=0,sc=1.,luce=0):
        o=s.o[k]; o.hide_render=False; o.active_material.node_tree.nodes['luce'].outputs[0].default_value=luce
        n=81; S=np.linspace(-.72*s.L,.56*s.L,n); u=np.clip((.38*s.L-S)/(.95*s.L),0,1.15); env=.10+.9*u**1.9; kk=2*np.pi/(s.L*(1.05 if s.tipo=='squalo' else 1.45)); A=amp*(.42 if s.tipo=='squalo' else .55); d=A*env*np.sin(kk*S+fase); a1=np.arctan(np.gradient(d,S)); th=piega*S/s.L; ph=piegav*S/s.L
        if s.tipo=='squalo': th=th+a1
        else: ph=ph+a1
        T=np.stack([np.cos(ph)*np.cos(th),np.cos(ph)*np.sin(th),np.sin(ph)],1); N=np.stack([-np.sin(th),np.cos(th),0*th],1); B=np.cross(T,N); C=np.zeros((n,3)); C[1:]=np.cumsum((T[1:]+T[:-1])/2*np.diff(S)[:,None],0); i0=np.argmin(abs(S)); C-=C[i0]; C[:,1 if s.tipo=='squalo' else 2]+=d[i0]
        def tutto(c,off):
            c=c.copy(); off=off.copy(); h=np.array([s.L*.45-(1.18 if s.tipo=='squalo' else 1.45),0,-.04 if s.tipo=='squalo' else -.2]); m=s_parte==1
            if m.any() and bocca:
                ca,sa=math.cos(bocca),math.sin(bocca); q=c[m]-h; c[m]=np.stack([q[:,0]*ca+q[:,2]*sa,q[:,1],-q[:,0]*sa+q[:,2]*ca],1)+h; q=off[m]; off[m]=np.stack([q[...,0]*ca+q[...,2]*sa,q[...,1],-q[...,0]*sa+q[...,2]*ca],-1)
            for pp,sg in((2,1),(3,-1)):
                m=s_parte==pp
                if m.any() and ali:
                    r=np.array([0,sg*.36 if s.tipo=='squalo' else sg*.55,-.3 if s.tipo=='squalo' else -.48]); ca,sa=math.cos(ali*sg),math.sin(ali*sg); q=c[m]-r; q[:,0]=c[m][:,0]; c[m]=np.stack([q[:,0],q[:,1]*ca-q[:,2]*sa+r[1],q[:,1]*sa+q[:,2]*ca+r[2]],1); q=off[m]; off[m]=np.stack([q[...,0],q[...,1]*ca-q[...,2]*sa,q[...,1]*sa+q[...,2]*ca],-1)
            x=c[:,0]; I=lambda M:np.stack([np.interp(x,S,M[:,j]) for j in range(3)],1); Cc,Tt,Nn,Bb=I(C),I(T),I(N),I(B)
            return Cc[:,None]+off[...,0:1]*Tt[:,None]+(c[:,None,1:2]+off[...,1:2])*Nn[:,None]+(c[:,None,2:3]+off[...,2:3])*Bb[:,None]
        f=U(*av); su=np.array([0,0,1.]) if abs(f[2])<.97 else np.array([1.,0,0]); l=np.cross(su,f); l/=np.linalg.norm(l); w=np.cross(f,l); cr,sr=math.cos(rollio),math.sin(rollio); l2=l*cr+w*sr; w2=w*cr-l*sr; M=np.stack([f,l2,w2],1)*sc
        s_parte=s.parte; v=tutto(s.P,CV[None]*V*s.sz[:,None,None]); riempi(o,v.reshape(-1,3)@M.T+np.array(loc,float))
        K_=np.array(list(s.chiave.values())); s_parte=np.zeros(len(K_),int); q=tutto(K_,np.zeros((len(K_),1,3)))[:,0]@M.T+np.array(loc,float); return dict(zip(s.chiave,q))
def prepara(w=1080,h=1920,camp=16,fili=4):
    global S_,sq,orc,NEVE,BOLLE,PESCI,ANELLI,CAM,rng0,Pp,Pc,FONDO,SUP
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear()
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; bg=T.nodes['Background']; T.links.new(acqua(T),bg.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[3].default_value=1.75; mr.inputs[4].default_value=1.0; T.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); T.links.new(mr.outputs[0],bg.inputs[1])
    # il fondale visto dal mondo ha la direzione opposta
    for nome,e,col,rot,ang in(('sole',4.6,'#fff6dc',(.32,-.28,0),.03),('riemp',.9,'#8fe0f0',(1.25,0,-.5),.6)):
        l=bpy.data.lights.new(nome,'SUN'); l.energy=e; l.color=lin(col); l.angle=ang; o=bpy.data.objects.new(nome,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=300; c.dof.use_dof=True; c.dof.aperture_fstop=1.1
    sq=Animale(squalo,'squalo',4); orc=Animale(orca,'orca',3)
    rng0=np.random.default_rng(1); NEVE=rete(420,materiale('neve','#d9f4f2',emis=.55,nebbia=1.6),'neve'); BOLLE=rete(260,materiale('bolle','#dffbff',emis=.8,nebbia=1.),'bolle'); ANELLI=[rete(150,materiale(f'an{i}',c_,emis=2.2,nebbia=.3),f'an{i}') for i,c_ in enumerate(('#7ff6ff','#ffe14a'))]
    Pp,Pc=pesce_punti(); PESCI=rete(len(Pp)*46,materiale('pesci',rug=.4),'pesci'); colora(PESCI,np.tile(Pc,(46,1))*np.repeat(np.random.default_rng(2).uniform(.75,1.15,46),len(Pp))[:,None])
    # fondale: sabbia a blocchi, rocce e coralli
    r=np.random.default_rng(4); c_=.30; g=np.arange(-52,52); X,Y=np.meshgrid(g,g,indexing='ij'); H=(rumore(X*.09,Y*.09,0)*5.5+rumore(X*.3,Y*.3,5)*1.6); Hq=np.round(H/ .8)*.8*c_; P=np.stack([X*c_,Y*c_,Hq-10.4],-1).reshape(-1,3); q=r.uniform(.82,1.08,len(P))[:,None]; C=(lin('#8f8468')*(1-np.clip(H.ravel()/9,0,1))[:,None]+lin('#c4b58a')*np.clip(H.ravel()/9,0,1)[:,None])*q; Ps=[P,P-[0,0,c_]]; Cs=[C,C*.7]
    for k in range(34):
        x,y=r.uniform(-14,14,2); z=np.interp(0,[0],[0])+Hq[int(np.clip(x/c_+52,0,103)),int(np.clip(y/c_+52,0,103))]-10.4; tipo=k%3
        if tipo==0:
            R=r.uniform(.6,1.5); a=np.stack(np.meshgrid(*[np.arange(-6,7)*.24]*3,indexing='ij'),-1).reshape(-1,3); m=np.linalg.norm(a*[1,1,1.35],axis=1)<R*(.8+.4*rumore(a[:,0]*2+k,a[:,1]*2,a[:,2]*2)); m&=np.linalg.norm(a,axis=1)>R*.55; a=a[m]; Ps.append(a+[x,y,z]); Cs.append((lin('#4d5a5e')*r.uniform(.7,1.2,len(a))[:,None])+np.clip(a[:,2:3],0,1)*lin('#4f7d55')*.6)
        else:
            col=lin(['#e4576b','#f08a3c','#a861c9','#e9c93e','#3fb7a4'][k%5]); q=[]
            for ramo in range(9):
                p=np.array([x,y,z]); d=np.array([*r.normal(0,.45,2),1.]); 
                for i in range(int(r.integers(7,17))): p=p+d/np.linalg.norm(d)*.13; d[:2]+=r.normal(0,.18,2); q.append(p.copy())
            q=np.array(q); q=np.round(q/.13)*.13; Ps.append(q); Cs.append(col*r.uniform(.75,1.15,len(q))[:,None])
    tot=np.concatenate(Ps); dim=np.concatenate([np.full(len(p),d) for p,d in zip(Ps,[c_,c_]+[.24 if k%3==0 else .13 for k in range(34)])]); FONDO=rete(len(tot),materiale('fondo',rug=.85,caust=.75,spec=.1),'fondo'); colora(FONDO,np.concatenate(Cs)); cubi(FONDO,tot,dim)
    # superficie vista da sotto
    me=bpy.data.meshes.new('sup'); me.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(3,2,1,0)]); SUP=bpy.data.objects.new('sup',me); s.collection.objects.link(SUP); SUP.location.z=9.5; m=bpy.data.materials.new('sup'); m.use_nodes=True; T=m.node_tree; L=T.links; o=T.nodes['Material Output']; ge=nodo(T,'ShaderNodeNewGeometry'); sn=nodo(T,'ShaderNodeVectorMath',operation='SNAP'); sn.inputs[1].default_value=(.35,.35,9); L.new(ge.outputs['Position'],sn.inputs[0]); vo=nodo(T,'ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='F1'); vo.inputs['Scale'].default_value=1; ca=nodo(T,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); ca.name='caust'; ca.inputs[1].default_value=(.42,.42,0); L.new(sn.outputs[0],ca.inputs[0]); L.new(ca.outputs[0],vo.inputs['Vector']); p=nodo(T,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=3; L.new(vo.outputs['Distance'],p.inputs[0]); ra=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(p.outputs[0],ra.inputs[0]); ra.inputs[1].default_value=5; ra.inputs[2].default_value=.55; em=nodo(T,'ShaderNodeEmission'); em.inputs[0].default_value=(*lin('#8fe6ea'),1); L.new(ra.outputs[0],em.inputs[1]); cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.inputs[1].default_value=-.045; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); e2=nodo(T,'ShaderNodeEmission'); L.new(acqua(T),e2.inputs[0]); mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(e2.outputs[0],mi.inputs[1]); L.new(em.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); me.materials.append(m); MAT.append(m)
    SUP.visible_shadow=False; SUP.visible_diffuse=False; SUP.visible_glossy=False
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def camera(da,a,ang=36,fuoco=None,scossa=0,t=0,roll=0,f=1.1,luce=.9):
    da,a=np.array(da,float),np.array(a,float); mano=np.array([math.sin(t*1.3)*.05+math.sin(t*2.9)*.02,math.sin(t*1.1+1)*.05,math.sin(t*1.7+2)*.05]); da=da+mano; a=a+mano*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); L_=bpy.data.objects['riemp']; L_.data.energy=luce; L_.data.color=(1,.97,.93) if luce!=.9 else lin('#8fe0f0'); L_.rotation_euler=CAM.rotation_euler if luce!=.9 else (1.25,0,-.5); CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=fuoco or float(np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.12
def neve(c,t,corr=(0,0,0)):
    r=np.random.default_rng(1); D=np.array([9.,14,14]); p=r.uniform(0,1,(420,3))*D+np.array([.12*t,.05*t,-.10*t])+.06*np.sin(t*.8+r.uniform(0,6,(420,3))); c=np.array(c,float); p=(p-c+D/2)%D-D/2+c; d=np.linalg.norm(p-np.array(CAM.location),axis=1); cubi(NEVE,p,np.where(d<1.6,0,r.uniform(.012,.04,420)))
def bolle(E,t):
    """E: lista di (istante, punto, quante, forza)"""
    P=np.zeros((260,3)); D=np.zeros(260); k=0
    for j,(t0,p,n,f) in enumerate(E):
        r=np.random.default_rng(50+j); n=min(n,260-k); e=t-t0-r.uniform(0,.25 if f>1 else 1.2,n); v=r.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.3,1,n)[:,None]*f; ok=(e>0)&(e<3.2); e=np.clip(e,0,9)
        P[k:k+n]=np.array(p)+v*(1-np.exp(-3*e))[:,None]/1.6+np.stack([.08*np.sin(e*5+v[:,0]*9),.08*np.cos(e*4+v[:,1]*9),e*1.1+.2*e*e],1); D[k:k+n]=np.where(ok,r.uniform(.03,.13,n)*np.clip(e*8,0,1)*np.clip((3.2-e)*2,0,1),0); k+=n
    BOLLE.hide_render=not k; cubi(BOLLE,P,D)
def anello(i,c,av,raggio,spess=.07,n=150,arco=2*np.pi):
    o=ANELLI[i]; o.hide_render=False; f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,arco,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def pesci(t,c,av=(1,0,0),largo=(2.2,1.6,1.3),vel=1.2,paura=None):
    PESCI.hide_render=False; r=np.random.default_rng(8); q=r.normal(0,.5,(46,3))*np.array(largo); f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); M=np.stack([f,l,w],1); o=[]
    for i in range(46):
        p=np.array(c)+M@(q[i]+.12*np.sin(t*2+i))+f*vel*t; a=.25*np.sin(t*9+i*1.7); g=.075*r.uniform(.8,1.2); P=Pp.copy()*g; P[:,1]+=np.where(P[:,0]<0,-P[:,0]*a*1.6,0); 
        if paura is not None: d=p-np.array(paura); n_=np.linalg.norm(d); p=p+d/n_*np.clip(3.2-n_,0,3)
        o.append(P@M.T+p)
    v=np.concatenate(o); k=np.repeat([.075]*46,len(Pp)); cubi(PESCI,v,k)
def tempo(t):
    for m in MAT:
        n=m.node_tree.nodes.get('caust')
        if n: n.inputs[2].default_value=(0,0,t*.55)
