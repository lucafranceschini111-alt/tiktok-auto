import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,felini,corpi; from corpi import *; from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as wcv
FPS=30; J=json.load(open(QUI+'/tempi.json')); FINE=J[-1]['b']; NF=int(round(FINE*FPS))
U=lambda *a:(lambda v:v/np.linalg.norm(v))(np.array(a,float))
ls=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
MAT=[]
def nodo(T,t,**k):
    n=T.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def materiale(n,rug=.7,spec=.2,emis=0,nebbia=1.):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; L=T.links; b=T.nodes['Principled BSDF']; o=T.nodes['Material Output']; b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=spec; a=nodo(T,'ShaderNodeAttribute',attribute_name='col')
    if emis: L.new(a.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emis; b.inputs['Base Color'].default_value=(0,0,0,1)
    else: L.new(a.outputs['Color'],b.inputs['Base Color'])
    if not nebbia: return m
    cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.name='kneb'; e.inputs[1].default_value=-.03; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); em=nodo(T,'ShaderNodeEmission'); em.name='neb'; mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(em.outputs[0],mi.inputs[1]); L.new(b.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); m['f']=nebbia; MAT.append(m); return m
CFl=[len(f) for f in CF]; CFi=np.concatenate([np.array(f) for f in CF]); NL=len(CFi)
C8=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); F8=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def rete(n,mat,nome,semplice=False):
    F=F8 if semplice else CF; nv=8 if semplice else 24; l0=[len(f) for f in F]; fi=np.concatenate([np.array(f) for f in F]); nl=len(fi)
    me=bpy.data.meshes.new(nome); me.vertices.add(n*nv); me.loops.add(n*nl); me.polygons.add(n*len(F)); me.loops.foreach_set('vertex_index',(fi[None]+np.arange(n)[:,None]*nv).ravel().astype(np.int32)); l=np.concatenate([[0],np.cumsum(l0)[:-1]]); me.polygons.foreach_set('loop_start',(l[None]+np.arange(n)[:,None]*nl).ravel().astype(np.int32)); me.update(calc_edges=False); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(mat); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); o['nv']=nv; return o
def colora(o,c): o.data.attributes['col'].data.foreach_set('color',np.repeat(np.c_[c,np.ones(len(c))].astype(np.float32),o['nv'],0).ravel())
def riempi(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def cubi(o,P,sc): sc=np.asarray(sc,np.float32).reshape(-1,1,1) if np.ndim(sc) else np.float32(sc); riempi(o,(np.asarray(P,np.float32)[:,None]+(C8 if o['nv']==8 else CV).astype(np.float32)[None]*sc))
from bestie import cono as cono_
class Bestia:
    def __init__(s,n,k):
        s.n=n
        if n=='smi': v0=felini.VB; felini.VB=.0265; s.D=felini.felino('smilo'); felini.VB=v0; P,c=s.D[0],s.D[1]
        else: s.D=corpi.mammut(); P,c=s.D.P,s.D.c
        s.c=np.clip(c,0,1); s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.70 if n=='smi' else .85,spec=.2 if n=='smi' else .10),f'{n}{i}'); colora(o,s.c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None,zan=1.):
        o=s.o[k]; o.hide_render=False
        if s.n=='smi':
            v,K=felini.vertici(s.D,p,(0,0,0),yaw,sc)
            if giro is not None: v=v@giro.T; K={q:giro@w for q,w in K.items()}
            v=v+np.array(loc,float); K={q:w+np.array(loc,float) for q,w in K.items()}
        else:
            D=s.D; z0=D.sz
            if zan<1: a,n,u=D.zan; D.sz=z0.copy(); D.sz[a:a+n]*=np.clip((zan-u)/.03,0,1)
            v,K=D.vertici(p,loc,yaw,sc,giro); D.sz=z0
        riempi(o,v); return K
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densita' | sole (colore, forza) | contro | cielo forza | terra
 neve=(('#eef6fb','#b4dcf2','#62abe0','#2768b6'),'#cfe6f4',.012,('#fff0d4',3.6),('#cfe8ff',1.2),.60,('#eaf1f8','#bcd4ea')),
 sera=(('#ffcf86','#ff8c6a','#a94c86','#2f2a66'),'#e79a86',.0135,('#ffdcb8',4.0),('#ff8f6a',3.0),.62,('#e6dcea','#a9a4cf')),
 bosco=(('#f4f3e4','#cfe3ea','#8fbcd8','#4a7fb4'),'#dfe9ec',.020,('#fff2d6',3.7),('#ffe9c0',1.8),.62,('#e8eef5','#c2d2e2')),
 deserto=(('#fff0c8','#ffd890','#74c2e6','#2f7fc8'),'#f2dcae',.0085,('#fff0cc',4.2),('#ffe0b0',1.6),.62,('#e6bd78','#c0904e')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,mam,smi,MON,POLV,TERRA,PINI,ERBA,PIR,DUNE,SOLE,ANELLI,FIOCCHI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    mam=Bestia('mam',4); smi=Bestia('smi',2)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-40,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.55,spec=.35),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>3.2+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#7fa9cc'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # pini carichi di neve
    P=[];C=[];D=[]; pr=np.random.default_rng(12); v=.17
    for i in range(64):
        y=7.5+30*pr.random()**1.4; x=pr.uniform(-1,1)*(5.5+y*.75); h=pr.uniform(2.6,5.0)*(1+.010*y); n=int(h/v); w=v*(1+.022*y)
        if i<9: x,y,h=((-4.6,7.6,4.6),(4.8,7.0,4.0),(-7.4,9.4,5.2),(7.4,9.0,4.8),(2.3,12.0,4.4),(-2.2,13.5,5.),(8.6,13,5.4),(-9.4,13.5,5.6),(.3,17.5,5.4))[i]; n=int(h/v); w=v
        for k in range(n):
            u=k/n
            if u<.16: P.append((x,y,k*w)); C.append(lin('#5a3a26')); D.append(w*1.6); continue
            g=((1-u)/.84); f=(u*7.5)%1; R_=(.24*h*.86*g**.95)*(1.12-.62*f)+.05; m=int(R_/w)
            for a in range(-m,m+1):
                for b in range(-m,m+1):
                    e=math.hypot(a,b)
                    if e>m+.2 or(e<m-1.05 and k<n-3) or b>m*.55: continue
                    ne=(f>.72 and e<m+.1) or pr.random()<.10 or u>.95; P.append((x+a*w,y+b*w,k*w)); C.append((lin('#f3f8fd') if ne else lin('#2f6a4a')*(.7+.5*pr.random()))*pr.uniform(.90,1.05)); D.append(w*1.04)
    PINI=rete(len(P),materiale('pini',rug=.8,spec=.12),'pini',True); colora(PINI,np.clip(np.array(C),0,1)); cubi(PINI,np.array(P),np.array(D)); print('pini',len(P))
    # ciuffi d'erba secca che bucano la neve
    P=[];C=[];D=[]
    for i in range(150):
        x=pr.uniform(-7.5,7.5); y=pr.choice([pr.uniform(1.7,7.),pr.uniform(-3.4,-1.6)],p=[.8,.2]); 
        for j in range(pr.integers(4,9)):
            a=pr.uniform(0,6.28); l=pr.uniform(.10,.30); n=int(l/.032)
            for k in range(n): u=k/n; P.append((x+.05*math.cos(a)+.10*u*u*math.cos(a),y+.05*math.sin(a)+.10*u*u*math.sin(a),k*.032)); C.append(lin(('#b08a4a','#d0ab62','#8c6a3a')[j%3])*(.7+.4*u)); D.append(.030)
    rec_['erba']=(np.array(P),np.array(D)); ERBA=rete(len(P),materiale('erba',rug=.9,spec=.05),'erba',True); colora(ERBA,np.clip(np.array(C),0,1)); cubi(ERBA,np.array(P),np.array(D))
    # sole grande a quadretti, basso all'orizzonte
    q=np.arange(-9,10); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.3]; SOLE=rete(len(G),materiale('solone',emis=1.25,nebbia=0),'solone',True); colora(SOLE,np.tile(lin('#fff0c0'),(len(G),1))); cubi(SOLE,np.c_[G[:,0]*.75,0*G[:,0],G[:,1]*.75],.77); SOLE.visible_shadow=False
    # piramidi a gradoni che si montano strato per strato
    P=[];C=[];D=[];S=[]
    for i,(x,y,N_,v) in enumerate(((.6,24.,22,.40),(13.5,38.,19,.46),(-13.,40.,17,.46))):
        for k in range(N_):
            m=N_-k; q=np.arange(-m,m+1)
            for a in q:
                for b in q:
                    if max(abs(a),abs(b))==m and b<m*.6 or k==N_-1: P.append((x+a*v,y+b*v,(k+.5)*v)); C.append((lin('#f0cf8e') if k<N_-3 or i else lin('#ffdf6a'))*pr.uniform(.78,1.08)*(.90+.10*((a+b+k)%2))); D.append(v*1.0); S.append((i*.18+k/N_)/1.36+.03*pr.random())
    rec_['pir']=(np.array(P),np.array(D),np.array(S)); PIR=rete(len(P),materiale('piramidi',rug=.85,spec=.08),'piramidi',True); colora(PIR,np.clip(np.array(C),0,1)); cubi(PIR,np.array(P),np.array(D)); print('blocchi',len(P))
    # fiocchi di neve che cadono
    FIOCCHI=rete(260,materiale('fiocchi',rug=1,spec=0,emis=1.0,nebbia=.4),'fiocchi',True); colora(FIOCCHI,np.tile(lin('#ffffff'),(260,1)))
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n):
    global AMBO
    cielo,neb,k,sol,con,fc,terra=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*(.55+.45*b[:,None]); colora(TERRA,np.clip(c*1.0,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32))
    de=n=='deserto'; PIR.hide_render=not de; PINI.hide_render=ERBA.hide_render=MON.hide_render=FIOCCHI.hide_render=de; SOLE.hide_render=n!='sera'; TERRA.hide_render=PIANO.hide_render=False
def piramidi(u):
    """u da 0 a 1: i blocchi cadono al loro posto dal basso verso l'alto"""
    P,D,S=rec_['pir']; e=np.clip((u*1.12-S)/.12,0,1); q=P.copy(); q[:,2]+=3.2*(1-e)**2; cubi(PIR,q,np.where(e>0,D*np.clip(e*3,.0,1),0))
def erba(T,togli=(),corsia=()):
    """togli=(x,y,raggio) ; corsia=(y0,y1) senza ciuffi"""
    P,D=rec_['erba']; q=P.copy(); q[:,0]+=.10*q[:,2]*np.sin(T*2.6+P[:,0]*1.3); ok=np.ones(len(P),bool)
    for a,b,c in togli: ok&=np.hypot(P[:,0]-a,P[:,1]-b)>c
    for a,b in corsia: ok&=(P[:,1]<a)|(P[:,1]>b)
    cubi(ERBA,q,np.where(ok,D,0))
def nevica(T,c=(0,0,0),forte=1.,vento=.5):
    r=np.random.default_rng(9); D_=np.array([7.,8.,5.]); u=r.uniform(0,1,(260,3)); p=u*D_+np.array([vento*T,.1*T,-1.05*T])+.10*np.sin(T*1.3+u*6.28*3); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+A(0,0,2.2); d=np.linalg.norm(p-np.array(CAM.location),axis=1); cubi(FIOCCHI,p,np.where((d<3.2)|(p[:,2]<.03)|(np.arange(260)>170*forte),0,r.uniform(.016,.036,260)))
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.35*T,.05*T,-.55*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.010,.030,110)); C[:110]=lin('#ffffff'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
