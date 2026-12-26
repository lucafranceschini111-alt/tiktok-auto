import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; from mathutils import Vector,Matrix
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
class Felino:
    def __init__(s,n,k):
        s.D=felino(n=='tigre'); s.o=[]
        for i in range(k): o=rete(len(s.D[0]),materiale(f'{n}{i}',rug=.62,spec=.25),f'{n}{i}'); colora(o,s.D[1]); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.): o=s.o[k]; o.hide_render=False; v,K=vertici(s.D,p,loc,yaw,sc); riempi(o,v); return K
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra | erba
 savana=(('#ffe9b8','#ffcf87','#8fcbe0','#3f8fca'),'#f6d49a',.022,('#fff0cc',4.3),('#ffd9a0',1.6),.62,('#c99a4e','#946631'),('#dcae45','#c4902f','#f0cf72')),
 sera=(('#ffb35c','#ff7a48','#b2456f','#33285f'),'#f08a58',.026,('#ffd0a0',3.7),('#ff8a50',3.2),.60,('#b0713f','#7d4a29'),('#d9913a','#b9692a','#f0b659')),
 giungla=(('#dff5c4','#a9dd9a','#5fb58a','#2c7f74'),'#a9d8a6',.026,('#fff7d0',4.0),('#d8ffb0',1.8),.60,('#5f7a35','#4b4426'),('#4fa03a','#3a8030','#83c850')),
 zoo=(('#e8f4fa','#bfe0f0','#7fbfe4','#3f8fd0'),'#d3e8f2',.018,('#fff6e4',4.0),('#ffffff',1.0),.70,('#b9a37e','#a6906c'),('#8fae52','#7a9a44','#a9c468')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,leo,tig,POLV,ERBA,TERRA,ALB,GIU,ROC,REC,SOLE,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    leo=Felino('leone',3); tig=Felino('tigre',1)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-40,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.05),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # erba: ciuffi di fili fatti di cubetti
    nt=3300; bx=r.uniform(-20,20,nt); by=np.where(r.random(nt)<.45,r.uniform(-4.6,3.5,nt),r.uniform(.9,16,nt)); v=[]
    for i in range(nt):
        for f in range(4 if by[i]<4 else 2):
            a,b=r.normal(0,.075,2); h=int(r.integers(3,9)); lx,ly=r.normal(0,.10,2)
            for k in range(h): v.append((bx[i]+a,by[i]+b,k,h,lx,ly,r.integers(0,3),r.uniform(.8,1.15)))
    v=np.array(v); Eb=v; ERBA=rete(len(v),materiale('erba',rug=.8,spec=.1),'erba',True)
    # acacie
    P=[];C=[];D=[]
    for i,(x,y,g) in enumerate(((-7.5,13,1.),(6.8,17,1.25),(-15,24,1.5),(1.2,30,1.4),(15,26,1.3),(-3.5,40,1.6),(24,36,1.5),(-26,34,1.4))):
        v=.17*g; alt=int(13+i%3*2)
        for k in range(alt): P+= [(x+math.sin(k*.35+i)*.18*g+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#5b3b25')*r.uniform(.8,1.2) for _ in range(4)]
        G=np.stack(np.meshgrid(np.arange(-14,15),np.arange(-14,15),np.arange(-3,4),indexing='ij'),-1).reshape(-1,3); n_=rumore(G[:,0]*.3+i,G[:,1]*.3,G[:,2]*.4); m=((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)<.35+1.0*n_*1.1; G=G[m]; G=G[(((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)>.25)|(abs(G[:,2])>0)]; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,(alt+1+G[:,2])*v]); C+=list(lin('#6f8a34')*r.uniform(.7,1.2,len(G))[:,None]+np.clip(G[:,2:3],0,3)*.02); D+=[v]*(alt*4+len(G))
    ALB=rete(len(P),materiale('alberi',rug=.9,spec=.05),'alberi',True); colora(ALB,np.clip(np.array(C),0,1)); cubi(ALB,np.array(P),np.array(D))
    # giungla: tronchi, chiome, felci, bambù
    P=[];C=[];D=[]
    def pal(x,y,R,h,v,col):
        G=np.stack(np.meshgrid(np.arange(-3,4),np.arange(-3,4),np.arange(0,int(h/v)),indexing='ij'),-1).reshape(-1,3); q=np.hypot(G[:,0],G[:,1])*v; m=(q<R*(1+.8*np.exp(-G[:,2]*v*1.6)))&(q>R-v*1.2); G=G[m]; P.extend(np.c_[x+G[:,0]*v,y+G[:,1]*v,G[:,2]*v]); C.extend(lin(col)*(r.uniform(.7,1.2,len(G))[:,None])+((rumore(G[:,0]*.6+x,G[:,1]*.6,G[:,2]*.25)>.56)[:,None]*lin('#5f8f3a')*.5)); D.extend([v]*len(G))
    for i in range(26): x=(-1)**i*r.uniform(1.8,13); y=r.uniform(3.2,17); pal(x,y,r.uniform(.22,.46),11,.17,'#4d3a28')
    for i in range(30): x=(-1)**i*r.uniform(1.4,9); y=r.uniform(2.2,8); h=int(r.integers(30,60)); P.extend([(x+k*.012*(i%5-2),y,k*.09) for k in range(h)]); C.extend([lin('#86b13c')*(.45 if k%6==0 else r.uniform(.9,1.1)) for k in range(h)]); D.extend([.085]*h)
    for i in range(95):
        x=r.uniform(-9,9); y=r.uniform(1.0,9); g=r.uniform(.7,1.4); cc=lin(['#3f8f3a','#2f7a3a','#5fae3f'][i%3])
        for f in range(8):
            a=f*math.pi/4+r.uniform(-.2,.2); L_=int(9*g+3)
            for k in range(L_): d=k*.075; z=.10+d*1.15-d*d*.95/g; lar=max(0,(1-abs(k/L_-.45)*1.6)); P+=[(x+math.cos(a)*d-math.sin(a)*w*.07,y+math.sin(a)*d+math.cos(a)*w*.07,max(.03,z)) for w in((-1,0,1) if lar>.45 else (0,))]; m_=3 if lar>.45 else 1; C+=[cc*r.uniform(.75,1.2)]*m_; D+=[.07]*m_
    for i in range(26): # chiome in alto
        x,y,z=r.uniform(-9,9),r.uniform(3,13),r.uniform(5.0,8.5); G=np.stack(np.meshgrid(*[np.arange(-5,6)]*3,indexing='ij'),-1).reshape(-1,3); q=np.linalg.norm(G*[1,1,1.6],axis=1); m=(q<5.6*(.55+.8*rumore(G[:,0]*.4+i,G[:,1]*.4,G[:,2]*.4)))&(q>2); G=G[m]; P.extend(np.c_[x+G[:,0]*.24,y+G[:,1]*.24,z+G[:,2]*.24]); C.extend(lin('#2f7436')*r.uniform(.6,1.3,len(G))[:,None]); D.extend([.24]*len(G))
    GIU=rete(len(P),materiale('giungla',rug=.8,spec=.12),'giungla',True); colora(GIU,np.clip(np.array(C),0,1)); cubi(GIU,np.array(P),np.array(D))
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.95,spec=.05),'roccia'); colora(ROC,np.clip(lin('#9c7f63')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#e8c890')*1.6,0,1)); cubi(ROC,G*v-[0,0,.09],v)
    # recinto dello zoo sul piano x=0: pali e rete con un buco
    P=[];C=[];D=[]
    for y in np.arange(-1.35,9.01,1.5): P+=[(0,y,k*.09) for k in range(27)]; C+=[lin('#5e6b74')*r.uniform(.85,1.1) for _ in range(27)]; D+=[.095]*27
    for y in np.arange(-1.35,9,.05):
        for z in np.arange(.05,2.35,.05):
            i=int(round(y/.05)); j=int(round(z/.05)); buco=((y+.55)/.42)**2+((z-.98)/.34)**2<1
            if ((i+j)%5==0 or (i-j)%5==0) and not buco: P.append((0,y,z)); C.append(lin('#aab6bd')*r.uniform(.85,1.1)); D.append(.036)
    REC=rete(len(P),materiale('recinto',rug=.4,spec=.5),'recinto'); colora(REC,np.array(C)); cubi(REC,np.array(P),np.array(D))
    G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-9,10),indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.2]; SOLE=rete(len(G),materiale('disco',emis=1.25,nebbia=0),'disco',True); colora(SOLE,np.tile(lin('#fff0b0'),(len(G),1))); rec_['sole']=G; SOLE.visible_diffuse=SOLE.visible_glossy=SOLE.visible_shadow=False
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n,sole=(6.,46.,9.),alberi=True):
    global AMBO
    cielo,neb,k,sol,con,fc,terra,erba=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*b[:,None]; colora(TERRA,np.clip(c*1.05,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32)); colora(ERBA,np.clip(np.array([lin(c) for c in erba])[Eb[:,6].astype(int)]*Eb[:,7:8]*(.55+.6*Eb[:,2:3]/Eb[:,3:4]),0,1))
    ALB.hide_render=not(alberi and n in('savana','sera')); GIU.hide_render=n!='giungla'; REC.hide_render=n!='zoo'; ROC.hide_render=True; SOLE.hide_render=n not in('savana','sera'); G=rec_['sole']; cubi(SOLE,np.c_[sole[0]+G[:,0]*.62,np.full(len(G),sole[1]),sole[2]+G[:,1]*.62],.60)
def erba(T,alta=1.,dx=0.,togli=None,h=1.,sotto=0):
    """vento nell'erba; togli: [(x,y,raggio)] zone libere; dx sposta tutto (per le corse)"""
    v=Eb; k=v[:,2]; x=(v[:,0]-dx+20)%40-20+dx; y=v[:,1]; w=np.sin(T*2.1+x*.9+y*.6)*.5+np.sin(T*3.7+x*2.3)*.25; u=k/9; s=np.full(len(v),.034); z=(k+.5)*.034*alta
    P=np.stack([x+(v[:,4]+.16*w+.05)*u*u*alta*1.5,y+v[:,5]*u*u*alta*1.5,z+sotto],1)
    ok=np.ones(len(v),bool)
    for (a,b,r) in togli or []: ok&=np.hypot(x-a,y-b)>r
    cubi(ERBA,P,np.where(ok,s*(1-.45*k/v[:,3])*(1+.25*(alta-1)),0)*1.25)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def polvere(E,t,T,c=(0,0,0)):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin('#d9b27a'),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.25*T,.05*T,.06*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.006,.016,110)); C[:110]=lin('#fff0c0'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
