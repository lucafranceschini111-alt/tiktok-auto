import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,felini,lupo; from bestie import cono as cono_; from mathutils import Vector,Matrix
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
class Bestia:
    def __init__(s,n,k):
        s.n=n; s.M=dict(leo=felini,iena=lupo)[n]; v0=s.M.VB; s.M.VB=.0245 if n=='leo' else .028 if n=='iena' else v0; s.D=s.M.felino(dict(leo='puma',iena='lupo')[n]); s.M.VB=v0; P,c=s.D[0],np.clip(s.D[1],0,1)
        if n=='mic': # gatto di casa: la tigre in grigio
            g=c@np.array([.45,.45,.10]); og=(c[:,0]>.25)&(c[:,1]>.35)&(c[:,2]<.08)&(np.arange(len(c))<0); c=np.clip((.13+.50*np.clip(g,0,.75))[:,None]*np.array([1.0,.97,.95]),0,1)
        s.c=c; s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.72,spec=.18),f'{n}{i}'); colora(o,s.c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        o=s.o[k]; o.hide_render=False; v,K=s.M.vertici(s.D,p,(0,0,0),yaw,sc)
        if giro is not None: v=v@giro.T; K={q:giro@w for q,w in K.items()}
        l=np.array(loc,float); riempi(o,v+l); return {q:w+l for q,w in K.items()}
RAMO=6.90 # altezza del tetto: 18 piedi in proporzione al puma
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra | erba
 savana=(('#f4f8fb','#cfe4f2','#86bde6','#3f86cc'),'#dbe9f4',.0125,('#fff3df',3.1),('#dcecff',1.5),.60,('#f4f8fc','#c3d2e4'),('#cdbb86','#a8985f','#e6eef4')),
 sera=(('#ffd9a0','#ff9d7c','#a565a8','#2c2f6e'),'#e7a79c',.0125,('#ffd6b0',3.3),('#ff9f7a',2.8),.60,('#f0dfe8','#a99cc8'),('#b99a68','#8a7458','#eadbe6')),
 notte=(('#8fb4dc','#4a78b8','#21407e','#0d1a44'),'#4a72a8',.0125,('#cfe2ff',2.5),('#9cc4ff',2.6),.62,('#c9dcf4','#6f90c4'),('#7a8698','#5b6a84','#c3d6ee')),
 giungla=(('#dff5c4','#a9dd9a','#5fb58a','#2c7f74'),'#a9d8a6',.026,('#fff7d0',4.0),('#d8ffb0',1.8),.60,('#5f7a35','#4b4426'),('#4fa03a','#3a8030','#83c850')),
 zoo=(('#e8f4fa','#bfe0f0','#7fbfe4','#3f8fd0'),'#d3e8f2',.018,('#fff6e4',4.0),('#ffffff',1.0),.70,('#b9a37e','#a6906c'),('#8fae52','#7a9a44','#a9c468')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,leo,ien,can,mic,ALBERO,PREDA,OSSO,MON,POLV,ERBA,TERRA,ALB,ROC,SOLE,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    leo=Bestia('leo',3); ien=Bestia('iena',3)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-64,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.05),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # erba: ciuffi di fili fatti di cubetti
    nt=3300; bx=r.uniform(-20,20,nt); by=np.where(r.random(nt)<.45,r.uniform(-4.6,3.5,nt),r.uniform(.9,16,nt)); v=[]
    for i in range(nt):
        for f in range(4 if by[i]<4 else 2):
            a,b=r.normal(0,.075,2); h=int(r.integers(3,9)); lx,ly=r.normal(0,.10,2)
            for k in range(h): v.append((bx[i]+a,by[i]+b,k,h,lx,ly,r.integers(0,3),r.uniform(.8,1.15)))
    v=np.array(v); Eb=v; ERBA=rete(len(v),materiale('erba',rug=.8,spec=.1),'erba',True)
    # pini con la neve
    P=[];C=[];D=[]
    for i,(x,y,g) in enumerate(((-6.2,11,1.),(-9.5,14,1.3),(6.6,12.5,1.15),(10.5,15,1.3),(-3.6,19,1.2),(3.4,21,1.3),(-14,18,1.4),(15,20,1.4),(0.2,27,1.5),(-8,27,1.6),(8.5,28,1.6),(-20,26,1.6),(21,27,1.6),(-3.8,36,1.8),(5,38,1.8),(14,37,1.8),(-14,37,1.8),(27,36,1.8),(-27,35,1.8))):
        v=.20*g; alt=int(27+i*7%6); tr=4
        for k in range(tr+2): P+=[(x+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#4b3526')*r.uniform(.8,1.2) for _ in range(4)]; D+=[v]*4
        G=np.stack(np.meshgrid(np.arange(-10,12),np.arange(-10,12),np.arange(tr,alt+1),indexing='ij'),-1); gx,gy,gz=G[...,0]-.5,G[...,1]-.5,G[...,2]; u=(alt-gz)/(alt-tr); rr=8.6*u**.85*(.70+.42*((alt-gz)%5)/4)+.6; m=np.hypot(gx,gy)<rr*(.82+.36*rumore(G[...,0]*.7+i*3,G[...,1]*.7,G[...,2]*.7)); k_=pelle(m); su_=m&~np.pad(m,((0,0),(0,0),(0,1)))[...,1:]; g3=G[k_]; ne=su_[k_]&(r.random(len(g3))<.80)
        P+=list(np.c_[x+g3[:,0]*v,y+g3[:,1]*v,g3[:,2]*v]); c=lin('#2f5b45')*r.uniform(.6,1.25,len(g3))[:,None]; c[ne]=lin('#f2f7fc')*r.uniform(.86,1.04,ne.sum())[:,None]; C+=list(c); D+=[v]*len(g3)
    ALB=rete(len(P),materiale('alberi',rug=.9,spec=.05),'alberi',True); colora(ALB,np.clip(np.array(C),0,1)); cubi(ALB,np.array(P),np.array(D))
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>4.5+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#7484a0'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # casa di tronchi a due piani: parete sinistra a x=0, facciata a y=0, tetto piano con la neve, cima a z=RAMO
    v=.15; P=[];C=[]; pr=np.random.default_rng(8); nx,ny,nz=int(4.6/v),int(3.0/v),int(round(RAMO/v)); G=np.stack(np.meshgrid(np.arange(nx),np.arange(ny),np.arange(nz),indexing='ij'),-1).reshape(-1,3); m_=(G[:,0]==0)|(G[:,0]==nx-1)|(G[:,1]==0)|(G[:,1]==ny-1); G=G[m_]; n1=pr.uniform(.82,1.12,len(G))
    fila=(G[:,2]//2)%2; c=(lin('#9a6238')*(fila==0)[:,None]+lin('#7d4d2b')*(fila==1)[:,None])*n1[:,None]; f=G[:,1]==0; ang_=((G[:,0]<2)|(G[:,0]>nx-3))&f|((G[:,1]<2)&(G[:,0]==0)); c[ang_]=lin('#5c3820')*n1[ang_][:,None]
    def riq(x0,x1,z0,z1,lato,k1,k2):
        u=G[:,0] if lato=='f' else G[:,1]; w=f if lato=='f' else G[:,0]==0; i_=w&(u>=x0)&(u<=x1)&(G[:,2]>=z0)&(G[:,2]<=z1); bo=i_&((u==x0)|(u==x1)|(G[:,2]==z0)|(G[:,2]==z1)); c[i_]=lin(k2)*n1[i_][:,None]; c[bo]=lin(k1)*n1[bo][:,None]
    zb=int(nz*.56); riq(5,11,7,15,'f','#f3ead8','#ffd777'); riq(18,24,0,15,'f','#f3ead8','#a33b32'); riq(5,11,zb+4,zb+12,'f','#f3ead8','#ffd777'); riq(18,24,zb+4,zb+12,'f','#f3ead8','#ffd777'); riq(6,12,zb+4,zb+12,'s','#f3ead8','#ffd777'); riq(6,12,7,15,'s','#f3ead8','#ffd777'); b_=f&(G[:,2]==zb); c[b_]=lin('#f2f7fc'); P.append(G*v+v/2); C.append(c); D=[np.full(len(G),v*1.02)]
    G=np.stack(np.meshgrid(np.arange(-2,nx+2),np.arange(-2,ny+2),np.arange(nz-3,nz),indexing='ij'),-1).reshape(-1,3); c=np.where((G[:,2]==nz-3)[:,None],lin('#5c3820'),lin('#f4f8fd'))*pr.uniform(.90,1.04,len(G))[:,None]; P.append(G*v+v/2); C.append(c); D.append(np.full(len(G),v*1.03))
    P,C,D=np.concatenate(P),np.concatenate(C),np.concatenate(D); ALBERO=rete(len(P),materiale('casa',rug=.9,spec=.05),'casa',True); colora(ALBERO,np.clip(C,0,1)); cubi(ALBERO,P,D); print('casa',len(P))
    # preda (antilope che penzola): la gola sta nell'origine, il corpo pende verso -z
    v=.030; G=griglia((-.42,-.22,-1.62),(.42,.22,.30),v); f=lambda a,b,r0,r1:cono_(G,A(*a),A(*b),r0,r1); pa=[(ell(G,(0,0,-.72),(.155,.130,.36)),0),(f((0,0,-.42),(0,0,0.),.10,.070),0),(f((0,0,0),(-.10,0,.13),.066,.060),0),(f((-.10,0,.13),(-.26,0,.02),.058,.032),1),(f((-.02,.07,.15),(.09,.12,.20),.020,.010),1),(f((-.02,-.07,.15),(.09,-.12,.20),.020,.010),1)]
    for sg in(1,-1): pa+=[(f((.07,sg*.075,-.50),(.17,sg*.085,-.86),.042,.024),2),(f((.17,sg*.085,-.86),(.10,sg*.075,-1.18),.022,.020),2),(f((-.02,sg*.075,-.98),(.13,sg*.09,-1.22),.060,.026),2),(f((.13,sg*.09,-1.22),(.02,sg*.08,-1.56),.022,.020),2)]
    F_=np.stack([a for a,_ in pa]); m_=F_.min(0)<1; ch=np.array([b for _,b in pa])[F_.argmin(0)]; q=pelle(m_); g3=G[q]; ch=ch[q]; c=np.tile(lin('#c4803e'),(len(g3),1)); c[g3[:,0]>.075]=lin('#f3e6cc'); b=(abs(g3[:,1])>.085)&(abs(g3[:,0]-.05)<.035)&(ch==0); c[b]=lin('#4a2a16'); c[(ch==2)&(g3[:,2]<-1.10)]=lin('#3a2517'); c[(ch==1)&(g3[:,0]<-.24)]=lin('#1d1410'); c*=pr.uniform(.84,1.12,len(g3))[:,None]; rec_['preda']=(g3,v); PREDA=rete(len(g3),materiale('preda',rug=.8,spec=.12),'preda'); colora(PREDA,np.clip(c,0,1))
    # osso grande in due meta', asse y
    v=.0165; G=griglia((-.12,-.42,-.12),(.12,.42,.12),v); f=np.min([cono_(G,A(0,-.30,0),A(0,.30,0),.040,.040)]+[ell(G,(sx*.042,sy*.335,0),(.056,.058,.052)) for sx in(1,-1) for sy in(1,-1)],0); q=pelle(f<1); g3=G[q]; OSSO=[]; rec_['osso']=[]
    for sg in(1,-1):
        w=(g3[:,1]*sg>-.02+.022*np.sin(g3[:,0]*160)); h=g3[w]; o=rete(len(h),materiale(f'osso{sg}',rug=.45,spec=.35),f'osso{sg}'); c=lin('#f4ead2')*pr.uniform(.86,1.05,len(h))[:,None]; c[abs(h[:,1])<.045]=lin('#d98f7a'); colora(o,np.clip(c,0,1)); OSSO.append(o); rec_['osso'].append(h)
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.95,spec=.05),'roccia'); colora(ROC,np.where(((G[:,2]*v>.95)&(n_>.28))[:,None],lin('#f2f7fd')*r.uniform(.9,1.04,len(G))[:,None],np.clip(lin('#8890a0')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35,0,1))); cubi(ROC,G*v-[0,0,.09],v)
    G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-9,10),indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.2]; SOLE=rete(len(G),materiale('disco',emis=1.25,nebbia=0),'disco',True); colora(SOLE,np.tile(lin('#fff0b0'),(len(G),1))); rec_['sole']=G; SOLE.visible_diffuse=SOLE.visible_glossy=SOLE.visible_shadow=False
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n,sole=(6.,46.,9.),alberi=True):
    global AMBO
    for o in(ALB,MON,SOLE): o.rotation_euler=(0,0,0)
    cielo,neb,k,sol,con,fc,terra,erba=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*b[:,None]; colora(TERRA,np.clip(c*1.05,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32)); colora(ERBA,np.clip(np.array([lin(c) for c in erba])[Eb[:,6].astype(int)]*Eb[:,7:8]*(.55+.6*Eb[:,2:3]/Eb[:,3:4]),0,1))
    ALB.hide_render=not(alberi and n in('savana','sera','notte')); ALBERO.hide_render=PREDA.hide_render=True; [setattr(o,'hide_render',True) for o in OSSO]; MON.hide_render=not alberi; ROC.hide_render=True; SOLE.hide_render=n not in('sera','notte'); G=rec_['sole']; cubi(SOLE,np.c_[sole[0]+G[:,0]*.62,np.full(len(G),sole[1]),sole[2]+G[:,1]*.62],.60)
def gira(a):
    for o in(ALB,MON,SOLE): o.rotation_euler=(0,0,a)
def preda(p,giro=np.eye(3),sc=1.):
    P,v=rec_['preda']; PREDA.hide_render=False; cubi(PREDA,P@np.array(giro).T*sc+np.array(p,float),v*1.06*sc)
def osso(i,p,giro=np.eye(3),sc=1.): OSSO[i].hide_render=False; cubi(OSSO[i],rec_['osso'][i]@np.array(giro).T*sc+np.array(p,float),.0165*1.06*sc)
def erba(T,alta=1.,dx=0.,togli=None,h=1.,sotto=0,corsia=()):
    """vento nell'erba; togli: [(x,y,raggio)] zone libere; dx sposta tutto (per le corse)"""
    v=Eb; k=v[:,2]; x=(v[:,0]-dx+20)%40-20+dx; y=v[:,1]; w=np.sin(T*2.1+x*.9+y*.6)*.5+np.sin(T*3.7+x*2.3)*.25; u=k/9; s=np.full(len(v),.034); z=(k+.5)*.034*alta
    P=np.stack([x+(v[:,4]+.16*w+.05)*u*u*alta*1.5,y+v[:,5]*u*u*alta*1.5,z+sotto],1)
    ok=np.ones(len(v),bool)
    for (a,b,r) in togli or []: ok&=np.hypot(x-a,y-b)>r
    for y0,l_ in corsia: ok&=abs(y-y0)>l_
    cubi(ERBA,P,np.where(ok,s*(1-.45*k/v[:,3])*(1+.25*(alta-1)),0)*1.25)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.30*T,.08*T,-.55*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.012,.030,110)); C[:110]=lin('#ffffff'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
