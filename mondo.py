import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,felini,dino,bestioni,rivali; from rivali import *; from mathutils import Vector,Matrix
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
    def __init__(s,n,k,D=None,tinta=None):
        s.n=n; s.D=D or (Serpe() if n=='cob' else mangusta()); P,c=s.D.P,s.D.c; s.c=np.clip(c if tinta is None else tinta(s.D,c),0,1); s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.42 if n!='man' else .8,spec=.38 if n!='man' else .12),f'{n}{i}'); colora(o,s.c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        o=s.o[k]; o.hide_render=False; v,K=s.D.vertici(p,loc,yaw,sc,giro); riempi(o,v); return K
def indiana(D,c):
    """cobra dagli occhiali: piu' chiaro, senza fasce, col disegno sul cappuccio"""
    c=c.copy(); n=D.nb; q=D.sl*D.V; y=abs(D.yz[:,0]); z=D.yz[:,1]; su=z>-.012; g=c[:n].mean(1,keepdims=True); c[:n]=np.where(su[:,None],lin('#9a6a3c')*(.55+g*3.2),lin('#dcc08a')*(.42+g*.62)); e=np.hypot(q-.80,(y-.125)*1.0); m=su&(((e<.085)&(e>.040))|((y<.03+.0*q)&(abs(q-.98)<.10))|((abs(y-(.98-q)*.0-.06)<.03)&(abs(q-.93)<.05))); c[:n][m]=lin('#f6ecd0'); m=su&(e<=.040); c[:n][m]=lin('#1b120a'); c[n:]=c[n:]*np.array([1.18,.95,.80]); return c
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra | erba
 savana=(('#fdf3cf','#cfe8cf','#7cc6cf','#3a8fb8'),'#dfe3b4',.0125,('#fff0d0',4.2),('#e8ffb8',1.6),.62,('#a8854a','#6f5a32'),('#8fb03e','#6c9434','#c4cc5a')),
 sera=(('#ffd070','#ff8f4c','#b9486e','#33275f'),'#ef9a62',.0125,('#ffe0bc',4.5),('#ff9f5a',3.2),.68,('#9a7446','#5f4630'),('#a8a03e','#7f8434','#d8c25a')),
 giungla=(('#dff5c4','#a9dd9a','#5fb58a','#2c7f74'),'#a9d8a6',.026,('#fff7d0',4.0),('#d8ffb0',1.8),.60,('#5f7a35','#4b4426'),('#4fa03a','#3a8030','#83c850')),
 zoo=(('#e8f4fa','#bfe0f0','#7fbfe4','#3f8fd0'),'#d3e8f2',.018,('#fff6e4',4.0),('#ffffff',1.0),.70,('#b9a37e','#a6906c'),('#8fae52','#7a9a44','#a9c468')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,cob_,man_,naj_,MON,TRO,POLV,ERBA,TERRA,ALB,ROC,SOLE,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_,VEL_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    cob_=Bestia('cob',1); man_=Bestia('man',1); naj_=Bestia('naj',1,cob_.D,indiana)
    # terra a blocchi
    PT_=[];DT_=[]
    for c_,x0,x1,y0,y1 in((.125,-11.,13.,-8.,8.5),(.30,-33.,36.,8.5,34.)):
        X,Y=np.meshgrid(np.arange(x0,x1,c_),np.arange(y0,y1,c_),indexing='ij'); H=rumore(X*.35+40,Y*.35+40,0)*1.5+rumore(X*1.3+40,Y*1.3+40,4)*.7+rumore(X*4.6+40,Y*4.6+40,2)*.8; H=np.round((H-H.max())/.25)*.25; H=H*(.030+.10*np.clip((abs(Y)-1.4)/2,0,1)); PT_.append(np.stack([X,Y,H-c_/2],-1).reshape(-1,3)); DT_.append(np.full(X.size,c_))
    P=np.concatenate(PT_); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.05),'terra',True); cubi(TERRA,P,np.concatenate(DT_)*1.06); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(P[:,0]*.85+40,P[:,1]*.85+40,7)-.3)*2.2,0,1),r.uniform(.74,1.20,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # erba: ciuffi di fili fatti di cubetti
    nt=3000; bx=r.uniform(-20,20,nt); by=np.where(r.random(nt)<.45,r.uniform(-4.6,3.5,nt),r.uniform(.9,16,nt)); v=[]
    for i in range(nt):
        for f in range(4 if by[i]<4 else 2):
            a,b=r.normal(0,.075,2); h=int(r.integers(3,9) if by[i]<2.6 else r.integers(8,17)); lx,ly=r.normal(0,.10,2)
            for k in range(h): v.append((bx[i]+a,by[i]+b,k,h,lx,ly,r.integers(0,3),r.uniform(.8,1.15)))
    v=np.array(v); Eb=v; ERBA=rete(len(v),materiale('erba',rug=.8,spec=.1),'erba',True)
    # palme, grandi fichi e un tempio in rovina
    P=[];C=[];D=[]
    def pezzo(p,c,v): P.append(np.atleast_2d(p)); C.append(np.atleast_2d(c)); D.append(np.full(len(np.atleast_2d(p)),v))
    for i,(x,y,g) in enumerate(((-6.2,12,1.05),(5.6,14.5,1.25),(-11,20,1.5),(13,22,1.5),(-20,28,1.7),(22,30,1.7))):
        v=.19*g; n=30+i%3*5; k=np.arange(n); tx=x+1.3*g*np.sin(k/n*1.4+i)*(1 if i%2 else -1); q=np.concatenate([np.stack([tx+a*v,np.full(n,y)+b*v,k*v],1) for a in(0,1) for b in(0,1)]); pezzo(q,lin('#7d5f3e')*np.tile(np.where(k%4==0,.6,1.),4)[:,None]*r.uniform(.8,1.15,(4*n,1)),v)
        T_=np.array([tx[-1],y,n*v])
        for f in range(11):
            a=f*2*math.pi/11+i; m=np.arange(15); l_=m*v*.95; q=T_+np.stack([np.cos(a)*l_,np.sin(a)*l_,l_*.62-(l_**2)*.34/g],1); pezzo(q,np.tile(lin('#5f8f34'),(15,1))*r.uniform(.75,1.2,(15,1)),v)
            for sg in(1,-1): pezzo(q+np.array([-np.sin(a)*v*sg,np.cos(a)*v*sg,-v*.5]),np.tile(lin('#44762c'),(15,1))*r.uniform(.75,1.2,(15,1)),v*.95)
    for i,(x,y,g) in enumerate(((-3.6,24,1.5),(9.5,30,1.8),(-14,36,1.9),(27,40,1.9),(-30,40,1.9))):
        v=.24*g; al=9
        for tr in range(7): dx,dy=r.uniform(-4,4),r.uniform(-1.5,1.5); w=2 if tr==0 else 1; k=np.arange(al+2); [pezzo(np.stack([x+(dx*(tr>0)+a)*v+0*k,y+(dy+b)*v+0*k,k*v],1),lin('#5b4632')*r.uniform(.75,1.15,(al+2,1)),v) for a in range(w+(tr==0)) for b in range(w)]
        G=np.stack(np.meshgrid(np.arange(-13,14),np.arange(-9,10),np.arange(-5,8),indexing='ij'),-1).reshape(-1,3); n_=rumore(G[:,0]*.32+i*3+20,G[:,1]*.32+20,G[:,2]*.36+20); e=(G[:,0]/12)**2+(G[:,1]/8.5)**2+(np.where(G[:,2]<0,G[:,2]*1.5,G[:,2])/6.5)**2; m=(e<.45+.95*n_)&(e>.22); G=G[m]; pezzo(np.stack([x+G[:,0]*v,y+G[:,1]*v,(al+4+G[:,2])*v],1),lin('#4a7a30')*r.uniform(.65,1.2,len(G))[:,None]+np.clip(G[:,2:3],0,6)*.012,v)
    v=.42; G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-5,6),np.arange(0,25),indexing='ij'),-1).reshape(-1,3); X_,Y_,Z_=G.T; lar=np.where(Z_<3,9,np.where(Z_<9,6.2,np.clip(5.4-(Z_-9)*.33+.7*((Z_-9)%4==0),0,9))); ma=np.maximum(abs(X_),abs(Y_)*1.25); m=(ma<=lar)&((ma>lar-1.6)|(Z_%6==2)); m&=~((abs(X_)<=1)&(Z_>=3)&(Z_<8)&(Y_<0)); m&=~((rumore(X_*.4+20,Y_*.4+20,Z_*.4+20)>.60)&(Z_>7)&(X_>0)); m|=(abs(X_)<.5)&(abs(Y_)<.5)&(Z_>=22)&(Z_<24); m&=(Y_<=0); G=G[m]; nn=rumore(G[:,0]*.7+20,G[:,1]*.7+20,G[:,2]*.7+20); c=lin('#a88b60')*(r.uniform(.75,1.12,len(G))*(.7+.6*nn))[:,None]; mu_=nn<.36; c[mu_]=lin('#6f8a44')*r.uniform(.8,1.15,(mu_.sum(),1)); pezzo(np.stack([2.6+G[:,0]*v,38+G[:,1]*v,G[:,2]*v],1),c,v)
    P,C,D=np.concatenate(P),np.concatenate(C),np.concatenate(D); ALB=rete(len(P),materiale('alberi',rug=.9,spec=.05),'alberi',True); colora(ALB,np.clip(C,0,1)); cubi(ALB,P,D*1.02)
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*.62*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=False; P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#5f8a58'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # tronco da sollevare, lungo l'asse y
    v=.030; G=np.stack(np.meshgrid(np.arange(-6,7),np.arange(-26,27),np.arange(-6,7),indexing='ij'),-1).reshape(-1,3); q=G*v; e=np.hypot(q[:,0],q[:,2])/(.118+.012*np.sin(q[:,1]*7)+.010*np.sin(np.arctan2(q[:,2],q[:,0])*5)); m=(e<1)&((e>.72)|(abs(G[:,1])>24)); ram=(np.hypot(q[:,0]-.0,q[:,1]-.42)<.045)&(q[:,2]>.05); G=G[m|ram]; q=G*v; e=np.hypot(q[:,0],q[:,2])/.118; fi=abs(G[:,1])>=26; c=lin('#6d4a2c')*(pr_:=np.random.default_rng(6)).uniform(.70,1.15,len(G))[:,None]; co=abs(np.sin(np.arctan2(q[:,2],q[:,0])*7+q[:,1]*2))<.25; c[co]*=.62; an=fi&(np.sin(e*17)>0); c[fi]=lin('#d9b27a'); c[an]=lin('#b98a52'); rec_['tro']=(q,v); TRO=rete(len(q),materiale('tronco',rug=.85,spec=.1),'tronco'); colora(TRO,np.clip(c,0,1))
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.95,spec=.05),'roccia'); colora(ROC,np.clip(lin('#9c7f63')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#e8c890')*1.6,0,1)); cubi(ROC,G*v-[0,0,.09],v)
    G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-9,10),indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.2]; SOLE=rete(len(G),materiale('disco',emis=1.25,nebbia=0),'disco',True); colora(SOLE,np.tile(lin('#fff0b0'),(len(G),1))); rec_['sole']=G; SOLE.visible_diffuse=SOLE.visible_glossy=SOLE.visible_shadow=False
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    VEL_=rete(40,materiale('veleno',rug=.2,spec=.5,nebbia=0,emis=1.35),'veleno'); VEL_['n']=40; colora(VEL_,np.tile(lin('#a6f52e'),(40,1)))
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
    ALB.hide_render=not(alberi and n in('savana','sera')); TRO.hide_render=True; MON.hide_render=not alberi; ROC.hide_render=True; SOLE.hide_render=n!='sera'; G=rec_['sole']; cubi(SOLE,np.c_[sole[0]+G[:,0]*.62,np.full(len(G),sole[1]),sole[2]+G[:,1]*.62],.60)
def gira(a):
    for o in(ALB,MON,SOLE): o.rotation_euler=(0,0,a)
def tronco(p,giro=np.eye(3),sc=1.):
    P,v=rec_['tro']; TRO.hide_render=False; cubi(TRO,P@np.array(giro).T*sc+np.array(p,float),v*1.06*sc)
def erba(T,alta=1.,dx=0.,togli=None,h=1.,sotto=0,corsia=()):
    """vento nell'erba; togli: [(x,y,raggio)] zone libere; dx sposta tutto (per le corse)"""
    v=Eb; k=v[:,2]; x=(v[:,0]-dx+20)%40-20+dx; y=v[:,1]; w=np.sin(T*2.1+x*.9+y*.6)*.5+np.sin(T*3.7+x*2.3)*.25; u=k/np.maximum(9,v[:,3]); s=np.full(len(v),.034); z=(k+.5)*.034*alta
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
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.25*T,.05*T,.06*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.006,.016,110)); C[:110]=lin('#fff0c0'); k=110
    for j,(t0,p,n,f,*cc_) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; 
        if cc_: C[k:k+n]=lin(cc_[0])*r.uniform(.7,1.25,(n,1))
        D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*(cc_[1] if len(cc_)>1 else 1)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
